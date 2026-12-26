#include <wf_lifetime.hpp>
//=============================================================================
// gfx/glpipeline/static_mesh.cc: E3 phase 1 — static mesh buffers
// Copyright ( c ) 2026 World Foundry Group
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//==============================================================================
// Bake each RenderObject3D once into a GPU buffer and, per frame, do only the
// part that depends on the camera: the back-face cull. Plan: finding-your-way
// docs/plans/2026-10-08-e3-static-vertex-buffers.md ("Phase 1").
//
// Parity by construction:
//  * Bake by recording. A recording RendererBackend is installed and the
//    object's normal per-face loop (StreamFaces) runs; the recorder keeps every
//    DrawTriangle call with the state current at that call. So the baked
//    triangles are exactly what the streaming path would send.
//  * Draw through the real batching. The static path makes the same state
//    calls per material run as StreamFaces, then hands the surviving triangle
//    numbers to DrawStaticTriangles, which joins the backend's own batch logic
//    (same flush boundaries, same uniforms, same submission order).
//  * Same cull. The decision comes from WfFaceIsBackfacing on the same floats
//    (gfx/backface_cull.hp), unless the measured `fast` form is selected.
//  * Every run is baked, whatever its opacity, and opacity is not part of the
//    bake: it is read from the material at draw time. A run that is
//    translucent now (opacity < 1) is streamed through the compositing layer's
//    sorted queue, in place, as before; when it is opaque again it is drawn
//    from the bake. So a fade neither re-bakes nor demotes the object.
//
// What makes a bake stale, and what happens then:
//  * content: the primitives were rebuilt (ApplyMaterials bumps a version:
//    SetMaterialColor, the scarecrow flipbook), a material's flags or
//    palette changed, or the face/vertex/primitive/material arrays moved
//    -> re-bake; a second content invalidation demotes the object to
//    streaming for good (STATIC_CHURN), since re-baking per frame costs more
//    than streaming.
//  * environment: VRAM texture placement changed (StaticMeshAtlasChanged), or
//    the GL context was lost (StaticMeshLive) -> re-bake, not counted as churn.
//  * never baked: writable vertices were handed out (animation, fish, fins,
//    jelly, lion), runtime geometry (plants), copy-constructed objects that
//    share data (particles), or no opaque run at all.
//
// Memory: the engine's pools cannot hold the persistent part. HALLmalloc is an
// LMalloc, a stack: Free(p) releases p and everything allocated after it, so a
// block that must outlive later allocations (a bake made lazily mid-frame, and
// freed whenever its object dies) cannot live there; HALDmalloc, the one
// general-purpose pool, is 1000 bytes. So the persistent per-object
// bookkeeping (run table, plus one float per baked face only when the fast cull
// is selected) and the scratch list of surviving triangles come from the C++
// heap, and every byte is counted (StaticMeshCpuBytes, the static-cpu-bytes
// frame counter). The transient recording does use HALLmalloc, allocated and
// freed in strict LIFO order inside one call. No CPU copy of the packed
// vertices is kept (except in the self-check mode).
//============================================================================

#include <gfx/static_mesh.hp>
#include <gfx/rendobj3.hp>
#include <gfx/material.hp>
#include <gfx/renderer_backend.hp>
#include <gfx/backface_cull.hp>
#include <gfx/backface_cull_neon.hp>
#include <game/runtime_profile.hp>
#include <hal/halbase.h>
#include <memory/lmalloc.hp>
#include <cstdio>
#include <cstdlib>
#include <cstring>

extern RendererVariables globalRendererVariables;

//============================================================================
// Switch, cull selection, atlas generation, accounting

namespace
{
	int sSwitchOverride = -1;			// -1 = not given on the command line
	int sFastCullOverride = -1;
	int sCheckOverride = -1;			// --static-mesh-check (Android has no environment)
	int sSharedIndexOverride = -1;
	int sBakeBudgetOverride = -1;
	int32 sBakedFacesThisFrame = 0;
	unsigned sAtlasGeneration = 1;
	size_t sCpuBytes = 0;

	unsigned* sScratch = NULL;			// surviving triangle numbers of one run
	int sScratchCapacity = 0;

	bool
	EnvFlag(const char* name, bool fallback)
	{
		const char* e = getenv(name);
		return e ? atoi(e) != 0 : fallback;
	}

	bool
	FastCull()
	{
		static const bool fast = []() {
			if(sFastCullOverride >= 0)
				return sFastCullOverride != 0;
			const char* e = getenv("WF_STATIC_MESH_CULL");
			return e && strcmp(e, "fast") == 0;
		}();
		return fast;
	}

	int32
	BakeBudget()
	{
		static const int32 budget = []() {
			if(sBakeBudgetOverride >= 0)
				return int32(sBakeBudgetOverride);
			const char* e = getenv("WF_STATIC_MESH_BAKE_BUDGET");
			return e ? int32(atoi(e)) : int32(4000);
		}();
		return budget;
	}

	bool
	CheckMode()
	{
		static const bool check = sCheckOverride >= 0 ? sCheckOverride != 0 : EnvFlag("WF_STATIC_MESH_CHECK", false);
		return check;
	}

	// Transient, strictly LIFO (HALLmalloc is a stack allocator).
	void*
	TransientAllocate(size_t bytes)
	{
		return HALLmalloc.Allocate(bytes ASSERTIONS(COMMA __FILE__ COMMA __LINE__));
	}

	void
	TransientFree(void* block)
	{
		HALLmalloc.Free(block);
	}

	unsigned*
	Scratch(int count)
	{
        wflifetime::Scope cache(wflifetime::Persistent);
		if(count > sScratchCapacity)
		{
			if(sScratch)
			{
				wflifetime::freeExternal(sScratch);
				sCpuBytes -= size_t(sScratchCapacity) * sizeof(unsigned);
			}
			sScratchCapacity = count < 1024 ? 1024 : count;
			sScratch = static_cast<unsigned*>(wflifetime::allocateExternal(size_t(sScratchCapacity) * sizeof(unsigned),"Static mesh scratch",__FILE__,__LINE__));
			assert(ValidPtr(sScratch));
			sCpuBytes += size_t(sScratchCapacity) * sizeof(unsigned);
		}
		return sScratch;
	}

	// Self-check totals (WF_STATIC_MESH_CHECK=1), printed once at exit.
	struct CheckTotals
	{
		unsigned long objectDraws, triangles, triangleMismatches;
		unsigned long cullFaces, cullExactMismatches;
		unsigned long fastFaces, fastMismatches, nonSimilarDraws;
		unsigned long atlasChanges, atlasRebakes, atlasRebakeChangedTriangles;
	unsigned long simulatedLosses, liveBakesAtExit;
		// Baked cull inputs (StaticMeshBake::cull) against today's exact test
		// on the resident face and vertices: the inputs bit for bit, then the
		// decision under this frame's matrix, under seeded random matrices, and
		// under this frame's matrix moved so the face is (nearly) edge-on.
		unsigned long soaFaces, soaInputMismatches, soaMismatches;
		unsigned long soaRandomFaces, soaRandomMismatches;
		unsigned long soaEdgeFaces, soaEdgeMismatches, soaEdgeNearZero;
		// The four-lane kernel (gfx/backface_cull_neon.hp; NEON on 32-bit ARM,
		// the scalar lanes model elsewhere) against the scalar test: each face
		// in all four lanes under the same matrices as above, every run's
		// survivor list under the frame's matrix, and the synthetic self-test.
		unsigned long kernelFaces, kernelMismatches, kernelRuns, kernelRunMismatches;
		WfCullSelfTest selfTest;
	};
	long sLiveBakes = 0;
	CheckTotals sCheck = {};

	void
	PrintCheckTotals()
	{
		fprintf(stderr, "static-mesh-check: object-draws=%lu triangles=%lu triangle-mismatches=%lu "
		        "cull-faces=%lu cull-exact-mismatches=%lu fast-faces=%lu fast-mismatches=%lu "
		        "non-similar-draws=%lu atlas-changes=%lu atlas-rebakes=%lu atlas-rebake-changed-triangles=%lu "
		        "simulated-losses=%lu live-bakes=%ld cpu-bytes=%zu "
		        "soa-faces=%lu soa-input-mismatches=%lu soa-mismatches=%lu "
		        "soa-random-faces=%lu soa-random-mismatches=%lu "
		        "soa-edge-faces=%lu soa-edge-mismatches=%lu soa-edge-near-zero=%lu "
		        "kernel=%s kernel-faces=%lu kernel-mismatches=%lu kernel-runs=%lu kernel-run-mismatches=%lu "
		        "selftest-runs=%lu selftest-faces=%lu selftest-mismatches=%lu selftest-edge-runs=%lu selftest-edge-mismatches=%lu "
		        "selftest-nan-runs=%lu selftest-nan-mismatches=%lu selftest-denormal-runs=%lu selftest-denormal-mismatches=%lu\n",
		        sCheck.objectDraws, sCheck.triangles, sCheck.triangleMismatches,
		        sCheck.cullFaces, sCheck.cullExactMismatches, sCheck.fastFaces, sCheck.fastMismatches,
		        sCheck.nonSimilarDraws, sCheck.atlasChanges, sCheck.atlasRebakes, sCheck.atlasRebakeChangedTriangles,
		        sCheck.simulatedLosses, sLiveBakes, sCpuBytes,
		        sCheck.soaFaces, sCheck.soaInputMismatches, sCheck.soaMismatches,
		        sCheck.soaRandomFaces, sCheck.soaRandomMismatches,
		        sCheck.soaEdgeFaces, sCheck.soaEdgeMismatches, sCheck.soaEdgeNearZero,
		        WF_CULL_NEON ? "neon" : "model", sCheck.kernelFaces, sCheck.kernelMismatches,
		        sCheck.kernelRuns, sCheck.kernelRunMismatches,
		        sCheck.selfTest.runs, sCheck.selfTest.faces, sCheck.selfTest.mismatches,
		        sCheck.selfTest.edgeRuns, sCheck.selfTest.edgeMismatches,
		        sCheck.selfTest.nanRuns, sCheck.selfTest.nanMismatches,
		        sCheck.selfTest.denormalRuns, sCheck.selfTest.denormalMismatches);
	}

	bool
	SameBits(float a, float b)
	{
		return memcmp(&a, &b, sizeof(float)) == 0;
	}

	bool
	SameTriangle(const RBStaticTriangle& a, const RBStaticTriangle& b)
	{
		for(int k = 0; k < 3; ++k)
		{
			const RBVertex& x = a.v[k];
			const RBVertex& y = b.v[k];
			if(!SameBits(x.x, y.x) || !SameBits(x.y, y.y) || !SameBits(x.z, y.z)
			   || !SameBits(x.r, y.r) || !SameBits(x.g, y.g) || !SameBits(x.b, y.b)
			   || x.normal != y.normal || x.uv2 != y.uv2 || !SameBits(x.u, y.u) || !SameBits(x.v, y.v))
				return false;
		}
		// Not opacity: it is not baked (a static draw takes the material's
		// current opacity as a constant), so a fade since the bake is no change.
		return SameBits(a.nx, b.nx) && SameBits(a.ny, b.ny) && SameBits(a.nz, b.nz)
		    && a.paletteDark == b.paletteDark && a.paletteLight == b.paletteLight
		    && a.paletteEnabled == b.paletteEnabled;
	}
}

void
StaticMeshSetSwitch(bool on)
{
	sSwitchOverride = on ? 1 : 0;
}

bool
StaticMeshEnabled()
{
	static const bool enabled = []() {
		if(sSwitchOverride >= 0)
			return sSwitchOverride != 0;
		return EnvFlag("WF_STATIC_MESH", true);		// default ON (Will, 2026-10-08)
	}();
	return enabled;
}

bool StaticMeshFastCullEnabled() { return FastCull(); }
int StaticMeshBakeBudget() { return BakeBudget(); }

void
StaticMeshSetFastCull(bool fast)
{
	sFastCullOverride = fast ? 1 : 0;
}

void
StaticMeshSetCheck(bool on)
{
	sCheckOverride = on ? 1 : 0;
}

void
StaticMeshSetSharedIndex(bool on)
{
	sSharedIndexOverride = on ? 1 : 0;
}

bool
StaticMeshSharedIndex()
{
	static const bool shared = sSharedIndexOverride >= 0
		? sSharedIndexOverride != 0 : EnvFlag("WF_STATIC_MESH_SHARED_INDEX", true);
	return shared;
}

void
StaticMeshAtlasChanged()
{
	++sAtlasGeneration;
	++sCheck.atlasChanges;
}

size_t
StaticMeshCpuBytes()
{
	return sCpuBytes;
}

void
StaticMeshSetBakeBudget(int faces)
{
	sBakeBudgetOverride = faces < 0 ? 0 : faces;
}

void
StaticMeshSampleGauges()
{
	size_t gpu = 0, staging = 0;
	RendererBackendGet().StaticMeshBytes(gpu, staging);
	wf_profile::count(wf_profile::StaticGpuBytes, gpu);
	wf_profile::count(wf_profile::StaticCpuBytes, sCpuBytes + staging);
	size_t vertex = 0, index = 0;
	RendererBackendGet().StaticMeshGpuSplit(vertex, index);
	wf_profile::count(wf_profile::StaticGpuVertexBytes, vertex);
	wf_profile::count(wf_profile::StaticGpuIndexBytes, index);
}

bool
StaticMeshEndFrame()
{
	sBakedFacesThisFrame = 0;
	static const char* test = getenv("WF_STATIC_MESH_TEST");
	static unsigned long frame = 0;
	++frame;
	if(!test)
		return false;
	if(strncmp(test, "atlas:", 6) == 0)
	{
		const unsigned long every = strtoul(test + 6, NULL, 10);
		if(every && frame % every == 0)
			StaticMeshAtlasChanged();
	}
	else if(strncmp(test, "loss:", 5) == 0 && frame == strtoul(test + 5, NULL, 10))
	{
		++sCheck.simulatedLosses;
		return true;
	}
	return false;
}

//============================================================================
// The recorder: what the eight renderers submit for one object, with the
// backend state each triangle would have been packed under.

struct RecordedFace
{
	const PixelMap* texture;
	uint8 cullExempt, prelit, alphaCutout, modulate;
};

namespace
{
	class StaticMeshRecorder : public RendererBackend
	{
	public:
		StaticMeshRecorder(RendererBackend& real, RBStaticTriangle* triangles, RecordedFace* faces, int capacity)
			: _real(real), _triangles(triangles), _faces(faces), _capacity(capacity) {}

		int Count() const { return _count; }
		bool Overflowed() const { return _overflowed; }

		void SetProjection(float, float, float, float) override {}
		void SetModelView(const Matrix34&) override {}
		void ResetModelView() override {}
		void SetAmbient(float, float, float) override {}
		void SetDirLight(int, float, float, float, float, float, float) override {}
		void SetLamps(const RBLamps&) override {}
		void SetLightingEnabled(bool) override {}
		void SetFog(float, float, float, float, float) override {}
		void SetFogEnabled(bool) override {}
		// Baking records geometry. Shader selection happens on the real backend at draw time.
		void SetMaterialShader(const wfshader::Binding&) override {}
		void SetAlphaCutout(bool enabled) override { _alphaCutout = enabled; }
		void SetTextureModulation(bool enabled) override { _modulate = enabled; }
		void SetTexturePalette(bool enabled, unsigned dark, unsigned light) override
		{ _paletteEnabled = enabled; _paletteDark = dark; _paletteLight = light; }
		void SetOpacity(float opacity) override { _opacity = opacity; }
		void EndFrame() override {}
		RBTextureHandle CreateTexture(int w, int h, RBTextureFormat f, const void* p) override
		{ return _real.CreateTexture(w, h, f, p); }
		bool UpdateTextureRGBA8(RBTextureHandle handle, int textureHeight, int x, int y, int w, int h,
		                        const unsigned char* pixels) override
		{ return _real.UpdateTextureRGBA8(handle, textureHeight, x, y, w, h, pixels); }
		void DestroyTexture(RBTextureHandle handle) override { _real.DestroyTexture(handle); }

		void DrawTriangle(const RBVertex& v0, const RBVertex& v1, const RBVertex& v2,
		                  float nx, float ny, float nz, const PixelMap* texture,
		                  bool cullExempt, bool prelit) override
		{
			if(_count >= _capacity)
			{
				_overflowed = true;
				return;
			}
			RBStaticTriangle& t = _triangles[_count];
			t.v[0] = v0; t.v[1] = v1; t.v[2] = v2;
			t.nx = nx; t.ny = ny; t.nz = nz;
			// What the GL backend packs: the compositing layer hands opaque
			// triangles on with opacity 1 (translucent runs are never baked).
			t.opacity = _opacity;
			t.paletteDark = _paletteDark;
			t.paletteLight = _paletteLight;
			t.paletteEnabled = _paletteEnabled ? 1 : 0;
			RecordedFace& f = _faces[_count];
			f.texture = texture;
			f.cullExempt = cullExempt;
			f.prelit = prelit;
			f.alphaCutout = _alphaCutout;
			f.modulate = _modulate;
			++_count;
		}

	private:
		RendererBackend& _real;
		RBStaticTriangle* _triangles;
		RecordedFace* _faces;
		int _capacity;
		int _count = 0;
		bool _overflowed = false;
		float _opacity = 1.0f;
		bool _alphaCutout = false, _modulate = false, _paletteEnabled = false;
		unsigned _paletteDark = 0, _paletteLight = 0xffffff;
	};
}

//============================================================================
// The bake

struct StaticMeshGroup
{
	int32 firstFace, endFace;			// faces [firstFace, endFace) of the face list
	int32 firstTriangle;				// its first triangle in the static mesh
	int32 materialIndex;
	int32 materialFlags;				// snapshot, compared at every draw
	float opacity;						// at bake time: only to check the run is uniform
	uint32 paletteDark, paletteLight;
	const PixelMap* texture;
	uint8 prelit, cullExempt, paletteEnabled;
};

struct StaticMeshBake
{
	RBStaticMeshHandle mesh;
	const TriFace* faceList;
	const Vertex3D* vertexList;
	const Primitive* primList;
	const Material* materialList;
	int32 faceCount;
	int32 groupCount;
	int32 triangleCount;
	int32 largestGroup;
	uint32 atlasGeneration;
	uint16 version;
	uint16 metalNormals;				// MetalNormals() when baked: a METL group's shader decides which normals
	StaticMeshGroup* groups;			// same allocation, after this struct
	float* planeD;						// per baked triangle; fast cull or check mode only
	// The exact cull's inputs per baked triangle, structure of arrays: six
	// runs of triangleCount floats (normal x, y, z, then centre x, y, z), from
	// the resident face and vertices with WfFaceCentroid. NULL when culling is
	// off (WF_CULL=0). 24 bytes per triangle.
	float* cull;
	RBStaticTriangle* check;			// check mode only: the recording, kept
	size_t bytes;						// main RAM held (all of the above)
};

namespace
{
	// Check mode only. Deterministic, so a mismatch reproduces.
	uint32 sCheckRandom = 0x9e3779b9u;

	// The lanes the target's kernel uses (NEON on 32-bit ARM), or the scalar
	// lanes model where the target runs the scalar loop.
#if WF_CULL_NEON
	typedef WfLanes4Neon CheckLanes;
#else
	typedef WfLanes4Model CheckLanes;
#endif

	// One face in all four lanes: every lane must give the scalar answer.
	bool
	KernelLanesDiffer(const float m[16], float nx, float ny, float nz, float cx, float cy, float cz)
	{
		const float a[6][4] = {{nx, nx, nx, nx}, {ny, ny, ny, ny}, {nz, nz, nz, nz},
		                       {cx, cx, cx, cx}, {cy, cy, cy, cy}, {cz, cz, cz, cz}};
		unsigned recheck;
		unsigned mask = WfCullBaked4<CheckLanes>(m, a[0], a[1], a[2], a[3], a[4], a[5], recheck);
		if(recheck)					// as WfCullBakedRun does: the scalar test decides those lanes
			mask = (mask & ~recheck) | (WfFaceIsBackfacingAt(m, nx, ny, nz, cx, cy, cz) ? recheck : 0u);
		const unsigned want = WfFaceIsBackfacingAt(m, nx, ny, nz, cx, cy, cz) ? 0xfu : 0u;
		++sCheck.kernelFaces;
		return mask != want;
	}

	float
	CheckRandom(float lo, float hi)
	{
		sCheckRandom = sCheckRandom * 1664525u + 1013904223u;
		return lo + (hi - lo) * (float(sCheckRandom >> 8) * (1.0f / 16777216.0f));
	}

	// Check mode: baked triangle t against the resident face it came from
	// (normal n, vertices p0..p2, as RenderStatic reads them). The inputs must
	// match bit for bit, and the baked test (WfFaceIsBackfacingAt) must give
	// WfFaceIsBackfacing's answer under this frame's matrix, four seeded random
	// matrices, and this frame's matrix with its translation moved so that the
	// face is edge-on to the camera (dot(Ne, Pe) near zero, where rounding
	// decides the answer).
	void
	CheckBakedCull(const float mv[16], const StaticMeshBake& bake, int32 t,
	               float nx, float ny, float nz,
	               float x0, float y0, float z0, float x1, float y1, float z1, float x2, float y2, float z2)
	{
		const int32 n = bake.triangleCount;
		const float* c = bake.cull;
		const float bnx = c[t], bny = c[n + t], bnz = c[2*n + t];
		const float bcx = c[3*n + t], bcy = c[4*n + t], bcz = c[5*n + t];
		float cx, cy, cz;
		WfFaceCentroid(x0, y0, z0, x1, y1, z1, x2, y2, z2, cx, cy, cz);
		++sCheck.soaFaces;
		if(!SameBits(bnx, nx) || !SameBits(bny, ny) || !SameBits(bnz, nz)
		   || !SameBits(bcx, cx) || !SameBits(bcy, cy) || !SameBits(bcz, cz))
			++sCheck.soaInputMismatches;
		auto differ = [&](const float m[16]) {
			if(KernelLanesDiffer(m, bnx, bny, bnz, bcx, bcy, bcz))
				++sCheck.kernelMismatches;
			return WfFaceIsBackfacing(m, nx, ny, nz, x0, y0, z0, x1, y1, z1, x2, y2, z2)
				!= WfFaceIsBackfacingAt(m, bnx, bny, bnz, bcx, bcy, bcz);
		};
		if(differ(mv))
			++sCheck.soaMismatches;
		float r[16];
		for(int k = 0; k < 4; ++k)
		{
			for(int i = 0; i < 16; ++i)
				r[i] = CheckRandom(-2.0f, 2.0f);
			r[3] = r[7] = r[11] = 0.0f;
			r[12] = CheckRandom(-50.0f, 50.0f);
			r[13] = CheckRandom(-50.0f, 50.0f);
			r[14] = CheckRandom(-50.0f, 50.0f);
			r[15] = 1.0f;
			++sCheck.soaRandomFaces;
			if(differ(r))
				++sCheck.soaRandomMismatches;
		}
		const float nex = mv[0]*nx + mv[4]*ny + mv[8]*nz;
		const float ney = mv[1]*nx + mv[5]*ny + mv[9]*nz;
		const float nez = mv[2]*nx + mv[6]*ny + mv[10]*nz;
		const float nn = nex*nex + ney*ney + nez*nez;
		if(!(nn > 0.0f))
			return;
		const float pex = mv[0]*cx + mv[4]*cy + mv[8]*cz  + mv[12];
		const float pey = mv[1]*cx + mv[5]*cy + mv[9]*cz  + mv[13];
		const float pez = mv[2]*cx + mv[6]*cy + mv[10]*cz + mv[14];
		const float along = (nex*pex + ney*pey + nez*pez) / nn;
		float e[16];
		memcpy(e, mv, sizeof(e));
		e[12] -= along * nex;
		e[13] -= along * ney;
		e[14] -= along * nez;
		++sCheck.soaEdgeFaces;
		if(differ(e))
			++sCheck.soaEdgeMismatches;
		const float qx = pex - along * nex, qy = pey - along * ney, qz = pez - along * nez;
		const float dot = nex*qx + ney*qy + nez*qz;
		if(std::fabs(dot) <= 1e-4f * std::sqrt(nn * (qx*qx + qy*qy + qz*qz)))
			++sCheck.soaEdgeNearZero;
	}

	enum { STALE_NONE = 0, STALE_CONTENT, STALE_ENVIRONMENT };

	bool
	RecordObject(RenderObject3D& object, void (RenderObject3D::*stream)(int,int), int faceCount,
	             RBStaticTriangle* triangles, RecordedFace* faces)
	{
		StaticMeshRecorder recorder(RendererBackendGet(), triangles, faces, faceCount);
		RendererBackendSetRecorder(&recorder);
		(object.*stream)(0, faceCount);
		RendererBackendSetRecorder(NULL);
		// Every face makes exactly one DrawTriangle call (each renderer ends in
		// one); anything else means a renderer we do not understand.
		return !recorder.Overflowed() && recorder.Count() == faceCount;
	}
}

bool
RenderObject3D::BakeStatic()
{
    StaticMeshBake*& slot = BakeSlot();
	assert(slot == NULL);
	const double started = wf_profile::cpu_ms();
	const int32 faceCount = _faceCount;

	// Transient recording (LIFO: triangles, then faces; freed in reverse at
	// the single exit below).
	RBStaticTriangle* triangles = static_cast<RBStaticTriangle*>(TransientAllocate(size_t(faceCount) * sizeof(RBStaticTriangle)));
	RecordedFace* faces = static_cast<RecordedFace*>(TransientAllocate(size_t(faceCount) * sizeof(RecordedFace)));
	assert(ValidPtr(triangles) && ValidPtr(faces));		// LMalloc is fatal when exhausted
	StaticMeshBake* bake = BakeFromRecording(triangles, faces);
	TransientFree(faces);
	TransientFree(triangles);
	if(!bake)
		return false;

	bake->faceList = _faceList;
	bake->vertexList = _vertexList;
	bake->primList = _primList[0];
	bake->materialList = _materialList;
	bake->faceCount = _faceCount;
	bake->atlasGeneration = sAtlasGeneration;
	bake->version = _staticVersion;
	bake->metalNormals = uint16(MetalNormals());
	slot = bake;
	sCpuBytes += bake->bytes;
	++sLiveBakes;

	wf_profile::count(wf_profile::StaticBakes);
	wf_profile::count(wf_profile::StaticBakeUs, (unsigned long)((wf_profile::cpu_ms() - started) * 1000.0 + 0.5));
	return true;
}

//============================================================================
// Builds the bake from one recording; NULL (with _staticState set) when the
// object cannot be baked. Owns no transient memory.

StaticMeshBake*
RenderObject3D::BakeFromRecording(RBStaticTriangle* triangles, RecordedFace* faces)
{
	const int32 faceCount = _faceCount;
	if(!RecordObject(*this, &RenderObject3D::StreamFaces, faceCount, triangles, faces))
	{
		_staticState = STATIC_UNBAKEABLE;
		return NULL;
	}

	// Material runs, exactly as StreamFaces walks them.
	int32 groupCount = 0;
	for(int32 f = 0; f < faceCount; ++f)
		if(f == 0 || _faceList[f].materialIndex != _faceList[f-1].materialIndex)
			++groupCount;

	const size_t bakeBytes = sizeof(StaticMeshBake) + size_t(groupCount) * sizeof(StaticMeshGroup);
	StaticMeshBake* bake = static_cast<StaticMeshBake*>(wflifetime::allocateExternal(bakeBytes,"Static mesh bake",__FILE__,__LINE__));
	if(!bake)
	{
		_staticState = STATIC_UNBAKEABLE;
		return NULL;
	}
	memset(bake, 0, bakeBytes);
	bake->groups = reinterpret_cast<StaticMeshGroup*>(bake + 1);
	bake->groupCount = groupCount;
	bake->bytes = bakeBytes;

	// Fill the runs, check that the state is constant inside each (it is set
	// per material run; a renderer that varied it per face could not be
	// drawn as one run), and pack the opaque runs' triangles to the front,
	// in face order.
	bool consistent = true;
	int32 out = 0, group = -1;
	for(int32 f = 0; f < faceCount && consistent; ++f)
	{
		if(f == 0 || _faceList[f].materialIndex != _faceList[f-1].materialIndex)
		{
			StaticMeshGroup& g = bake->groups[++group];
			const Material& mat = _materialList[_faceList[f].materialIndex];
			g.firstFace = f;
			g.endFace = f;
			g.materialIndex = _faceList[f].materialIndex;
			g.materialFlags = mat.GetMaterialFlags();
			g.opacity = triangles[f].opacity;
			g.paletteDark = triangles[f].paletteDark;
			g.paletteLight = triangles[f].paletteLight;
			g.texture = faces[f].texture;
			g.prelit = faces[f].prelit;
			g.cullExempt = faces[f].cullExempt;
			g.paletteEnabled = uint8(triangles[f].paletteEnabled);
			// Every run is baked; RenderStatic streams one that is translucent
			// at draw time.
			g.firstTriangle = out;
			// The recorded state must be the material's (what the snapshot checks).
			consistent = g.opacity == mat.GetOpacity()
				&& g.paletteDark == mat.PaletteDark() && g.paletteLight == mat.PaletteLight();
		}
		StaticMeshGroup& g = bake->groups[group];
		const RecordedFace& first = faces[g.firstFace];
		const RecordedFace& face = faces[f];
		consistent = consistent && face.texture == first.texture && face.prelit == first.prelit
			&& face.cullExempt == first.cullExempt && face.alphaCutout == first.alphaCutout
			&& face.modulate == first.modulate
			&& SameBits(triangles[f].opacity, g.opacity)
			&& triangles[f].paletteDark == g.paletteDark && triangles[f].paletteLight == g.paletteLight
			&& triangles[f].paletteEnabled == g.paletteEnabled;
		g.endFace = f + 1;
		if(g.firstTriangle >= 0)
		{
			if(out != f)
				triangles[out] = triangles[f];
			++out;
		}
	}
	if(consistent)
		for(int32 i = 0; i < groupCount; ++i)
		{
			const int32 size = bake->groups[i].endFace - bake->groups[i].firstFace;
			if(bake->groups[i].firstTriangle >= 0 && size > bake->largestGroup)
				bake->largestGroup = size;
		}

	if(!consistent || out == 0)
	{
		wflifetime::freeExternal(bake);
		_staticState = consistent ? STATIC_NO_OPAQUE : STATIC_UNBAKEABLE;
		return NULL;
	}
	bake->triangleCount = out;

	if(FastCull() || CheckMode())
	{
		bake->planeD = static_cast<float*>(wflifetime::allocateExternal(size_t(out) * sizeof(float),"Static mesh planes",__FILE__,__LINE__));
		assert(ValidPtr(bake->planeD));
		for(int32 t = 0; t < out; ++t)
		{
			const RBStaticTriangle& tri = triangles[t];
			bake->planeD[t] = WfFacePlaneD(tri.nx, tri.ny, tri.nz,
				tri.v[0].x, tri.v[0].y, tri.v[0].z, tri.v[1].x, tri.v[1].y, tri.v[1].z,
				tri.v[2].x, tri.v[2].y, tri.v[2].z);
		}
		bake->bytes += size_t(out) * sizeof(float);
	}

	if(WfBackfaceCullEnabled())
	{
		// The exact test's per-face inputs, read from the same resident face
		// and vertices (and the same AsFloat) that RenderStatic used to read
		// every frame, and the centre from the same expression. The per-frame
		// test then evaluates identical arithmetic on identical floats.
		bake->cull = static_cast<float*>(wflifetime::allocateExternal(size_t(out) * 6 * sizeof(float),"Static mesh culling",__FILE__,__LINE__));
		assert(ValidPtr(bake->cull));
		float* const nx = bake->cull;
		float* const ny = nx + out;
		float* const nz = ny + out;
		float* const cx = nz + out;
		float* const cy = cx + out;
		float* const cz = cy + out;
		for(int32 i = 0; i < groupCount; ++i)
		{
			const StaticMeshGroup& g = bake->groups[i];
			if(g.firstTriangle < 0)
				continue;
			for(int32 f = g.firstFace; f < g.endFace; ++f)
			{
				const int32 t = g.firstTriangle + (f - g.firstFace);
				const TriFace& face = _faceList[f];
				const Vector3& p0 = _vertexList[face.v1Index].position;
				const Vector3& p1 = _vertexList[face.v2Index].position;
				const Vector3& p2 = _vertexList[face.v3Index].position;
				nx[t] = face.normal.X().AsFloat();
				ny[t] = face.normal.Y().AsFloat();
				nz[t] = face.normal.Z().AsFloat();
				WfFaceCentroid(p0.X().AsFloat(), p0.Y().AsFloat(), p0.Z().AsFloat(),
				               p1.X().AsFloat(), p1.Y().AsFloat(), p1.Z().AsFloat(),
				               p2.X().AsFloat(), p2.Y().AsFloat(), p2.Z().AsFloat(),
				               cx[t], cy[t], cz[t]);
			}
		}
		bake->bytes += size_t(out) * 6 * sizeof(float);
	}

	bake->mesh = RendererBackendGet().CreateStaticMesh(triangles, out);
	if(!bake->mesh)
	{
		wflifetime::freeExternal(bake->planeD);
		wflifetime::freeExternal(bake->cull);
		wflifetime::freeExternal(bake);
		_staticState = STATIC_UNBAKEABLE;
		return NULL;
	}

	if(CheckMode())
	{
		// Debug only: keep the recording to compare against at every draw.
		bake->check = static_cast<RBStaticTriangle*>(wflifetime::allocateExternal(size_t(out) * sizeof(RBStaticTriangle),"Static mesh check",__FILE__,__LINE__));
		assert(ValidPtr(bake->check));
		memcpy(bake->check, triangles, size_t(out) * sizeof(RBStaticTriangle));
		bake->bytes += size_t(out) * sizeof(RBStaticTriangle);
	}
	return bake;
}

//============================================================================

void
RenderObject3D::StaticMeshDiscard()
{
    StaticMeshBake*& slot = BakeSlot();
	StaticMeshBake* bake = slot;
	if(!bake)
		return;
	slot = NULL;
	RendererBackendGet().DestroyStaticMesh(bake->mesh);
	sCpuBytes -= bake->bytes;
	--sLiveBakes;
	wflifetime::freeExternal(bake->planeD);
	wflifetime::freeExternal(bake->cull);
	wflifetime::freeExternal(bake->check);
	wflifetime::freeExternal(bake);
}

//============================================================================

int
RenderObject3D::StaticBakeStale()
{
    StaticMeshBake*& slot = BakeSlot();
	const StaticMeshBake& bake = *slot;
	if(bake.version != _staticVersion || bake.faceList != _faceList || bake.vertexList != _vertexList
	   || bake.primList != _primList[0] || bake.materialList != _materialList || bake.faceCount != _faceCount)
		return STALE_CONTENT;
	for(int32 i = 0; i < bake.groupCount; ++i)
	{
		const StaticMeshGroup& g = bake.groups[i];
		const Material& mat = _materialList[g.materialIndex];
		if(mat.GetMaterialFlags() != g.materialFlags
		   || mat.PaletteDark() != g.paletteDark || mat.PaletteLight() != g.paletteLight)
			return STALE_CONTENT;
	}
	if(bake.atlasGeneration != sAtlasGeneration)
		return STALE_ENVIRONMENT;
	if(!RendererBackendGet().StaticMeshLive(bake.mesh))
		return STALE_ENVIRONMENT;
	return STALE_NONE;
}

//============================================================================

bool
RenderObject3D::RenderStatic(const Matrix34& position)
{
    StaticMeshBake*& slot = BakeSlot();
    wf_profile::RenderScope setup(wf_profile::Part::StaticMesh);
	// An indexed material bakes like any other: its flag is part of the
	// group's materialFlags (a change makes the bake stale) and the run below
	// sets it before drawing, as StreamFaces does. The table itself is level
	// state the backend reads at draw time, so a coat change needs no rebake.
	// (Streaming every indexed yak cost cast1 ~5 ms a frame; gompa-yak-coats.)
	if(!StaticMeshEnabled())
		return false;
	if(_staticState != STATIC_BAKEABLE)
	{
		if(slot)
			StaticMeshDiscard();
		wf_profile::count(wf_profile::StaticExcludedObjects);
		return false;
	}
	RendererBackend& backend = RendererBackendGet();
	if(!backend.StaticMeshSupported())
		return false;

	// The viewer picked a METL shader that needs the other kind of normals. Like SetPhong, not churn.
	if(slot && slot->metalNormals != MetalNormals())
		StaticMeshDiscard();
	if(slot)
	{
		const int stale = StaticBakeStale();
		if(stale != STALE_NONE)
		{
			if(CheckMode() && stale == STALE_ENVIRONMENT && slot->atlasGeneration != sAtlasGeneration)
			{
				// Was this rebake needed? Record now and count the baked
				// triangles a room change actually altered (e.g. UVs).
				RBStaticTriangle* now = static_cast<RBStaticTriangle*>(TransientAllocate(size_t(_faceCount) * sizeof(RBStaticTriangle)));
				RecordedFace* faces = static_cast<RecordedFace*>(TransientAllocate(size_t(_faceCount) * sizeof(RecordedFace)));
				const bool recorded = RecordObject(*this, &RenderObject3D::StreamFaces, _faceCount, now, faces);
				const StaticMeshBake& old = *slot;
				++sCheck.atlasRebakes;
				for(int32 i = 0; i < old.groupCount; ++i)
					for(int32 f = old.groups[i].firstFace; old.groups[i].firstTriangle >= 0 && f < old.groups[i].endFace; ++f)
						if(!recorded || !SameTriangle(now[f], old.check[old.groups[i].firstTriangle + (f - old.groups[i].firstFace)]))
							++sCheck.atlasRebakeChangedTriangles;
				TransientFree(faces);		// LIFO
				TransientFree(now);
			}
			StaticMeshDiscard();
			if(stale == STALE_CONTENT && ++_staticInvalidations >= 2)
			{
				_staticState = STATIC_CHURN;
				wf_profile::count(wf_profile::StaticExcludedObjects);
				return false;
			}
		}
	}
	if(!slot)
	{
		const int32 budget = BakeBudget();
		if(budget > 0 && sBakedFacesThisFrame > 0 && sBakedFacesThisFrame + _faceCount > budget)
		{
			wf_profile::count(wf_profile::StaticDeferredObjects);
			return false;				// stream this frame, bake on a later one
		}
		sBakedFacesThisFrame += _faceCount;
		if(!BakeStatic())
		{
			wf_profile::count(wf_profile::StaticExcludedObjects);
			return false;
		}
	}
	const StaticMeshBake& bake = *slot;

    // Mixed bakes can stream translucent groups outside the opaque bounds.
    if (bake.triangleCount == _faceCount && !CheckMode() && backend.StaticMeshOutside(bake.mesh)) {
        wf_profile::count(wf_profile::FrustumMeshes);
        wf_profile::count(wf_profile::FrustumFaces, bake.triangleCount);
        return true;
    }

	float mv[16];
	WfMatrix34ToGL(position, mv);
    backend.PlanarCullEye(mv);
	const bool cull = WfBackfaceCullEnabled();
	WfCullFrame frame;
	WfCullFramePrepare(mv, frame);
	const bool fast = cull && FastCull() && frame.similarity;

	if(CheckMode())
	{
		// Re-record now, under this frame's matrix and globals, and compare
		// with the bake: the triangles, the static path's cull input (the
		// resident vertices) against DrawTriangle's (the recorded ones), and
		// the fast form against the exact one.
		RBStaticTriangle* now = static_cast<RBStaticTriangle*>(TransientAllocate(size_t(_faceCount) * sizeof(RBStaticTriangle)));
		RecordedFace* faces = static_cast<RecordedFace*>(TransientAllocate(size_t(_faceCount) * sizeof(RecordedFace)));
		assert(ValidPtr(now) && ValidPtr(faces));
		const bool recorded = RecordObject(*this, &RenderObject3D::StreamFaces, _faceCount, now, faces);
		static const bool registered = (atexit(PrintCheckTotals) == 0);
		(void)registered;
		++sCheck.objectDraws;
		// Android is killed rather than exiting, so atexit never prints there.
		if(sCheck.objectDraws % 2048 == 0)
			PrintCheckTotals();
		static bool selfTested = false;
		if(!selfTested)
		{
			selfTested = true;
			WfCullKernelSelfTest<CheckLanes>(sCheck.selfTest);
		}
		if(bake.cull && cull)
		{
			// Every run's survivor list: the kernel run against the scalar run.
			unsigned* a = static_cast<unsigned*>(TransientAllocate(size_t(bake.largestGroup) * 2 * sizeof(unsigned)));
			unsigned* b = a + bake.largestGroup;
			const int32 n = bake.triangleCount;
			for(int32 i = 0; i < bake.groupCount; ++i)
			{
				const StaticMeshGroup& g = bake.groups[i];
				if(g.firstTriangle < 0 || g.cullExempt)
					continue;
				const float* gnx = bake.cull + g.firstTriangle;
				int32 ca = 0, cb = 0;
				const int32 faces = g.endFace - g.firstFace;
				const int32 na = WfCullBakedRun<CheckLanes, int32>(mv, gnx, gnx + n, gnx + 2*n, gnx + 3*n, gnx + 4*n, gnx + 5*n,
				                                            faces, unsigned(g.firstTriangle), a, ca);
				const int32 nb = WfCullBakedRunScalar<int32>(mv, gnx, gnx + n, gnx + 2*n, gnx + 3*n, gnx + 4*n, gnx + 5*n,
				                                      faces, unsigned(g.firstTriangle), b, cb);
				++sCheck.kernelRuns;
				if(na != nb || ca != cb || memcmp(a, b, size_t(na) * sizeof(unsigned)) != 0)
					++sCheck.kernelRunMismatches;
			}
			TransientFree(a);
		}
		if(!frame.similarity)
			++sCheck.nonSimilarDraws;
		for(int32 i = 0; i < bake.groupCount; ++i)
		{
			const StaticMeshGroup& g = bake.groups[i];
			if(g.firstTriangle < 0)
				continue;
			for(int32 f = g.firstFace; f < g.endFace; ++f)
			{
				const int32 t = g.firstTriangle + (f - g.firstFace);
				++sCheck.triangles;
				if(!recorded || !SameTriangle(now[f], bake.check[t]))
					++sCheck.triangleMismatches;
				if(g.cullExempt || !recorded)
					continue;
				const TriFace& face = _faceList[f];
				const Vector3& p0 = _vertexList[face.v1Index].position;
				const Vector3& p1 = _vertexList[face.v2Index].position;
				const Vector3& p2 = _vertexList[face.v3Index].position;
				const bool mine = WfFaceIsBackfacing(mv, face.normal.X().AsFloat(), face.normal.Y().AsFloat(), face.normal.Z().AsFloat(),
					p0.X().AsFloat(), p0.Y().AsFloat(), p0.Z().AsFloat(), p1.X().AsFloat(), p1.Y().AsFloat(), p1.Z().AsFloat(),
					p2.X().AsFloat(), p2.Y().AsFloat(), p2.Z().AsFloat());
				const RBStaticTriangle& r = now[f];
				const bool streaming = WfFaceIsBackfacing(mv, r.nx, r.ny, r.nz,
					r.v[0].x, r.v[0].y, r.v[0].z, r.v[1].x, r.v[1].y, r.v[1].z, r.v[2].x, r.v[2].y, r.v[2].z);
				++sCheck.cullFaces;
				if(mine != streaming)
					++sCheck.cullExactMismatches;
				if(bake.cull)
					CheckBakedCull(mv, bake, t, face.normal.X().AsFloat(), face.normal.Y().AsFloat(), face.normal.Z().AsFloat(),
						p0.X().AsFloat(), p0.Y().AsFloat(), p0.Z().AsFloat(), p1.X().AsFloat(), p1.Y().AsFloat(), p1.Z().AsFloat(),
						p2.X().AsFloat(), p2.Y().AsFloat(), p2.Z().AsFloat());
				if(frame.similarity)
				{
					++sCheck.fastFaces;
					if(WfFaceIsBackfacingFast(frame, r.nx, r.ny, r.nz, bake.planeD[t]) != streaming)
						++sCheck.fastMismatches;
				}
			}
		}
		TransientFree(faces);		// LIFO
		TransientFree(now);
	}

	unsigned* surviving = Scratch(bake.largestGroup);
	for(int32 i = 0; i < bake.groupCount; ++i)
	{
		const StaticMeshGroup& g = bake.groups[i];
		const Material& mat = _materialList[g.materialIndex];
		mat.Validate();
		const float opacity = mat.GetOpacity();
		if(opacity < 1 && !backend.MattePass())
		{
			// Translucent now: stream it in place, through the sorted queue.
			StreamFaces(g.firstFace, g.endFace);
			continue;
		}
		if(opacity <= 0)
			continue;					// faded out: nothing to draw
		// Opaque, or a Mesh matte in the matte pass: from the bake, at this opacity.
		// The state calls StreamFaces makes at the start of a material run.
		backend.SetAlphaCutout(mat.IsAlphaCutout());
		backend.SetTextureModulation((mat.GetMaterialFlags() & Material::TEXTURE_MODULATE) != 0);
		backend.SetMaterialShader(InstanceShader(mat));
		backend.SetTexturePalette((mat.GetMaterialFlags() & Material::TEXTURE_PALETTE) != 0, mat.PaletteDark(), mat.PaletteLight());
		backend.SetIndexedPalette((mat.GetMaterialFlags() & Material::TEXTURE_INDEXED) != 0);
		backend.SetMipmapped(mat.HasMipLevels());
		// The renderers set this before every triangle; one call per run leaves
		// the compositing layer in the same state.
		backend.SetOpacity(opacity);

		int32 count = 0, culled = 0;
        wf_profile::RenderScope test(wf_profile::Part::Faces);
		const TriFace* face = _faceList + g.firstFace;
		unsigned triangle = unsigned(g.firstTriangle);
		if(!cull || g.cullExempt)
		{
			wf_profile::count(wf_profile::StaticCullOffFaces, (unsigned long)(g.endFace - g.firstFace));
			for(int32 f = g.firstFace; f < g.endFace; ++f)
				surviving[count++] = triangle++;
		}
		else if(fast)
		{
			wf_profile::count(wf_profile::StaticCullFastFaces, (unsigned long)(g.endFace - g.firstFace));
			const float* planeD = bake.planeD;
			for(int32 f = g.firstFace; f < g.endFace; ++f, ++face, ++triangle)
			{
				if(WfFaceIsBackfacingFast(frame, face->normal.X().AsFloat(), face->normal.Y().AsFloat(),
				                          face->normal.Z().AsFloat(), planeD[triangle]))
					++culled;
				else
					surviving[count++] = triangle;
			}
		}
		else
		{
			// The exact test on the baked inputs (BakeFromRecording): the same
			// arithmetic on the same floats as WfFaceIsBackfacing on the
			// resident face, read sequentially instead of through three vertex
			// indices per face.
			wf_profile::count(wf_profile::StaticCullExactFaces, (unsigned long)(g.endFace - g.firstFace));
			const int32 n = bake.triangleCount;
			const float* nx = bake.cull + g.firstTriangle;
			const float* ny = nx + n;
			const float* nz = ny + n;
			const float* cx = nz + n;
			const float* cy = cx + n;
			const float* cz = cy + n;
			const int32 faces = g.endFace - g.firstFace;
			// Four faces at a time in NEON on 32-bit ARM; the scalar test
			// elsewhere (gfx/backface_cull_neon.hp says why arm64 is scalar).
#if WF_CULL_NEON
			count = WfCullBakedRun<WfLanes4Neon, int32>(mv, nx, ny, nz, cx, cy, cz, faces, triangle, surviving, culled);
#else
			count = WfCullBakedRunScalar<int32>(mv, nx, ny, nz, cx, cy, cz, faces, triangle, surviving, culled);
#endif
		}
		wf_profile::count(wf_profile::FacesSubmitted, (unsigned long)(g.endFace - g.firstFace));
		wf_profile::count(wf_profile::FacesCulled, (unsigned long)culled);
		wf_profile::count(wf_profile::StaticFacesCulled, (unsigned long)culled);
        wf_profile::RenderScope indices(wf_profile::Part::Indices);
		backend.DrawStaticTriangles(bake.mesh, surviving, count, g.texture, g.prelit != 0);
	}
	backend.SetIndexedPalette(false);		// as StreamFaces leaves it: later draws that never set it stay direct
	backend.SetMipmapped(false);
	wf_profile::count(wf_profile::StaticObjects);
	return true;
}

//============================================================================

// The scratch array belongs to the renderer, not any one bake. Its lifetime
// ends with WFGame, rather than relying on process reclamation of C malloc.
void StaticMeshReleaseScratch()
{
    if(sScratch){wflifetime::freeExternal(sScratch);sScratch=nullptr;
        sCpuBytes-=size_t(sScratchCapacity)*sizeof(unsigned);sScratchCapacity=0;}
}
