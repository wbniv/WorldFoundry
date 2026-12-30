//=============================================================================
// RenderObject3D.cc: 3D renderable object
// Copyright ( c ) 1997,1998,1999,2000,2001,2002 World Foundry Group  
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//==============================================================================
// This program is free software; you can redistribute it and/or
// modify it under the terms of the GNU General Public License
// Version 2 as published by the Free Software Foundation
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program; if not, write to the Free Software
// Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
// or see www.fsf.org

// ===========================================================================
// Description:
//
// Original Author: Kevin T. Seghetti
//============================================================================

#include <hal/hal.h>
#include <cstdio>
#include <gfx/rendobj3.hp>
#include <math/vector3.hp>
#include <iff/iffread.hp>
#include "handle.hp"
#include "material.hp"
#include "callbacks.hp"
#include <gfx/pixelmap.hp>
#include <gfx/shader_slots.h>
#include <renderassets/pose_deform.h>


	#include <gfx/glpipeline/rendobj3.cc>

//============================================================================
// Decoded arrays live in the room arena. A model has one bake slot so
// atlas/context invalidation replaces the buffer for every instance at once.
struct SharedStaticModel
{
    Memory* arena;
    const void* source;
    int bytes;
    int vertices, faces, materials, handles;
    Vertex3D* vertexList;
    TriFace* faceList;
    Material* materialList;
    Handle* handleList;
    const unsigned* lightUV;
    const unsigned* normals;
    Primitive* primitives;
    uint16 version;
    StaticMeshBake* bake = nullptr;
};

struct PrivateModelData
{
    std::vector<Vertex3D> vertices;
    std::vector<TriFace> faces;
    std::vector<Material> materials;
};

wfshader::Binding RenderObject3D::MetalShader(const Material& material) const
{
    using Controls = wfshader::MetalControls;
    const wfshader::Binding& authored = material.Shader();
    const Controls& controls = wfshader::Metal();
    const unsigned pick = controls.active ? controls.shader[authored.group] : unsigned(Controls::Plain);
    const unsigned map = controls.active && controls.map && (authored.maps & (1u << (controls.map-1))) ? controls.map : 0;
    wfshader::Binding b;
    b.surface = pick == Controls::Cel ? 1 : pick == Controls::Wash ? 2 : 0;
    b.light = pick >= Controls::Blinn ? (unsigned char)(pick - Controls::Blinn + 1) : 0;
    b.phong = _normals && (controls.Smooth() >> authored.group & 1);
    if (!b.light && !map) {
        b.code = b.surface == 1 ? wfshader::CELB : b.surface == 2 ? wfshader::WCOL : wfshader::STND;
        b.surface = 0;
        return b;
    }
    b.code = wfshader::METL;
    b.strength = authored.strength;
    b.grain = authored.grain;
    b.scaleU = b.scaleV = b.offsetU = b.offsetV = 0;
    if (b.light && controls.relief > 0 && authored.maps & 4) {
        b.maps = 4;
        b.gloss = authored.gloss;
        b.roughness = authored.roughness;
    }
    if (map) {
        b.offsetU = map == 1 ? authored.scaleU : authored.offsetU;
        b.offsetV = map == 1 ? authored.scaleV : authored.offsetV;
    }
    return b;
}

unsigned RenderObject3D::MetalNormals() const
{
    if (!_normals) return 0;
    const unsigned smooth = wfshader::Metal().Smooth();
    unsigned mask = 0;
    for (int i=0; smooth && i<_materialCount; ++i)
        if (_materialList[i].Shader().code == wfshader::METL) mask |= smooth & (1u << _materialList[i].Shader().group);
    return mask;
}

StaticMeshBake*& RenderObject3D::BakeSlot()
{
    return _sharedModel ? _sharedModel->bake : _staticBake;
}

void RenderObject3D::DetachModel()
{
    if (!_sharedModel) return;
    if (_sharedModel.use_count() == 1) {
        // Withdraw the cache entry before editing the arena arrays in place.
        StaticMeshDiscard();
    } else {
        // A write may occur long after the room arena was sealed.
        _privateModel.reset(new PrivateModelData);
        _privateModel->vertices.assign(_vertexList, _vertexList + _vertexCount);
        _privateModel->faces.assign(_faceList, _faceList + _faceCount + 1);
        _privateModel->materials.assign(_materialList, _materialList + _materialCount);
        _vertexList = _privateModel->vertices.data();
        _faceList = _privateModel->faces.data();
        _materialList = _privateModel->materials.data();
        _runtimePrimitives.assign(_primList[0], _primList[0] + ORDER_TABLES * _faceCount);
        for (int p = 0; p < ORDER_TABLES; ++p)
            _primList[p] = _runtimePrimitives.data() + p * _faceCount;
    }
    _sharedModel.reset();
}

// keeps pointers to facelist and vertexlist

RenderObject3D::RenderObject3D( Memory& memory, int vertexCount,Vertex3D* vertexList, int faceCount, TriFace* faceList, Material* materialList )
{
	_handleCount = 0;
	_materialCount = 0;	// caller path; materialCount unknown — SetMaterialColor will reject out-of-range writes via the (idx >= _materialCount) check
	Construct(memory, vertexCount,vertexList,faceCount,faceList,materialList);
}

//=============================================================================

void
RenderObject3D::_InitPrimList( Memory& memory )
{
	_primList[0] = new (memory) Primitive[ORDER_TABLES*_faceCount];
	assert(ValidPtr(_primList[0]));
	for(int index=1;index<ORDER_TABLES;++index)
	{
		_primList[index] = _primList[0] + (_faceCount*index);			// kts to reduce # of allocations
	}
}

//=============================================================================

RenderObject3D::RenderObject3D( Memory& memory, const RenderObject3D& obj3d )
{
#pragma message( __FILE__ ": use reference counting" )

    _lionRig=obj3d._lionRig;
	_dfrm=obj3d._dfrm;
	_morph=obj3d._morph;
	_pose=obj3d._pose;
	_materialList = obj3d._materialList;
	_materialCount = obj3d._materialCount;

	_handleCount = obj3d._handleCount;
	_handleList = obj3d._handleList;
	// Shares vertices, faces and (usually) materials with obj3d, so a change
	// made through either would not be seen by the other's bake. Particles
	// are the user; they are short-lived, so a bake each would churn anyway.
	_staticState = STATIC_SHARED_COPY;
	_vertexCount = obj3d._vertexCount;
	_vertexList = obj3d._vertexList;
    _lightUV = obj3d._lightUV;
    _normals = obj3d._normals;
    if(!_lionRig.empty() || obj3d._sharedModel || obj3d._privateModel) {
        _vertexList=new(memory) Vertex3D[_vertexCount];
        for(int i=0;i<_vertexCount;i++) _vertexList[i]=obj3d._vertexList[i];
        _materialList=new(memory) Material[_materialCount];
        for(int i=0;i<_materialCount;i++) _materialList[i]=obj3d._materialList[i];
    }
	_faceCount = obj3d._faceCount;
	_faceList = obj3d._faceList;
	if(_dfrm || _morph || _pose || obj3d._sharedModel || obj3d._privateModel) {
		// Composed poses, DFRM and MRPH need private positions, colours and face normals.
        if (_vertexList == obj3d._vertexList) {
            _vertexList=new(memory) Vertex3D[_vertexCount];
            for(int i=0;i<_vertexCount;i++) _vertexList[i]=obj3d._vertexList[i];
        }
		_faceList=new(memory) TriFace[_faceCount+1];
		for(int i=0;i<=_faceCount;i++) _faceList[i]=obj3d._faceList[i];
	}

	// ApplyMaterials writes each page on every backend, just as in Construct.
	_InitPrimList( memory );
	ApplyMaterials(_materialList);
	Validate();				// make sure we built a good one
}

//=============================================================================

void
RenderObject3D::Construct( Memory& memory, int vertexCount,Vertex3D* vertexList, int faceCount, TriFace* faceList, Material* materialList )
{
	assert(vertexCount > 0);
	assert(faceCount > 0);

	_vertexCount = vertexCount;
	_vertexList = vertexList;

	_faceCount = faceCount;
	_faceList = faceList;

#if DO_ASSERTIONS
	for(int debugIndex = 0;debugIndex < _faceCount;++debugIndex)
	{
		assert(_faceList[debugIndex].v1Index < _vertexCount);
		assert(_faceList[debugIndex].v2Index < _vertexCount);
		assert(_faceList[debugIndex].v3Index < _vertexCount);
	}
#endif
	_InitPrimList( memory );
	ApplyMaterials(materialList);
	Validate();				// make sure we built a good one
}

//============================================================================

RenderObject3D::~RenderObject3D()
{
    if (!_sharedModel || _sharedModel.use_count() == 1)
        StaticMeshDiscard();
}

//============================================================================

void
RenderObject3D::ApplyMaterials(Material* materialList )
{
    if (_sharedModel) {
        const bool own = materialList == _materialList;
        DetachModel();
        if (own) materialList = _materialList;
    }
	++_staticVersion;		// primitives (colours, texture pages) are rebuilt: a bake is stale
	_materialList = materialList;
	for(int page=0;page<ORDER_TABLES;++page)
		for(int index=0;index<_faceCount;++index)
		{
			const TriFace& face = _faceList[index];
			const Material* pMaterial = &( materialList[face.materialIndex] );
			assert( pMaterial );
			assert(ValidPtr(&_primList[page][index]));
			pMaterial->InitPrimitive(_primList[page][index],
				_vertexList[face.v1Index],
				_vertexList[face.v2Index],
				_vertexList[face.v3Index] );
		}

}


//============================================================================
// construct to load from disk

RenderObject3D::RenderObject3D(Memory& memory, binistream& input,int32 userData, const GfxCallbacks& callbacks,
    std::weak_ptr<SharedStaticModel>* slot)
{
    const void* source = slot ? input.GetMemoryPtr(0) : nullptr;
    const int bytes = input.getFilelen() - input.tellg();
    if (slot) {
        auto model = slot->lock();
        if (model && model->arena == &memory && model->source == source && model->bytes == bytes) {
            _vertexCount = model->vertices;
            _faceCount = model->faces;
            _materialCount = model->materials;
            _handleCount = model->handles;
            _vertexList = model->vertexList;
            _faceList = model->faceList;
            _materialList = model->materialList;
            _handleList = model->handleList;
            _lightUV = model->lightUV;
            _normals = model->normals;
            _staticVersion = model->version;
            for (int p = 0; p < ORDER_TABLES; ++p)
                _primList[p] = model->primitives + p * _faceCount;
            _sharedModel = std::move(model);
            input.GetMemoryPtr(bytes);
            Validate();
            return;
        }
    }
    IFFChunkIter meshIter(input);
	assert(meshIter.GetChunkID().ID() == IFFTAG('M','O','D','L'));
	// create RenderObject3D from model on disk data
	int vertexCount = 0;
	Vertex3D* vertexList = NULL;
	Material* materials = NULL;
	int materialCount = 0;
    std::vector<unsigned char> shaderBytes;
    std::vector<uint8_t> poseBytes;
    bool hasPose = false, badPose = false;
    const char* morphError = nullptr;
    bool hasShaderSlots = false, badShaderSlots = false;
	TriFace* faceList = NULL;
	int faceCount = 0;
	_handleCount = 0;
	_handleList = NULL;

//#pragma message ("KTS: memory leak, these news are never freed")
// now tracked with LMalloc
	while(meshIter.BytesLeft() > 0)
	{
		IFFChunkIter* chunkIter = meshIter.GetChunkIter(HALScratchLmalloc);
//		ciffread << "chunkid = " << chunkIter->GetChunkID() << std::endl;
		switch(chunkIter->GetChunkID().ID())
		{
			case IFFTAG('V','R','T','X'):
			{
				assert(vertexList == NULL);  // if this fires, there is more than one VRTX chunk
//				ciffread << "VRTX: ";
				vertexCount = chunkIter->Size()/sizeof(Vertex3DOnDisk );
//				ciffread << "Count = " << vertexCount << std::endl;
				assert(chunkIter->Size()%sizeof(Vertex3DOnDisk) == 0);
				assert(vertexCount);
				vertexList = new (memory) Vertex3D[vertexCount];
				assert(ValidPtr(vertexList));
				Vertex3DOnDisk tempVertex;
				for(int count=0;count<vertexCount;++count)
				{
					chunkIter->ReadBytes(&tempVertex,sizeof(Vertex3DOnDisk));

					vertexList[count].u = Scalar::FromFixed32(tempVertex.u);
					vertexList[count].v = Scalar::FromFixed32(tempVertex.v);
					vertexList[count].color = tempVertex.color;
					vertexList[count].position = Vector3_PS(Scalar::FromFixed32(tempVertex.x),Scalar::FromFixed32(tempVertex.y),Scalar::FromFixed32(tempVertex.z));
				}
				assert(chunkIter->BytesLeft() == 0);
				break;
			}
#pragma message ("KTS: figure out how to share common resources between multiple models (or at least more than instance of the same model)")
			case IFFTAG('M','A','T','L'):
			{
				assert(materials == NULL);  // if this fires, there is more than one MATL chunk
				materialCount = chunkIter->Size()/sizeof(_MaterialOnDisk);
				assert(chunkIter->Size()%sizeof(_MaterialOnDisk) == 0);
//				ciffread << "materialCount = " << materialCount << std::endl;
				materials = new (memory) Material[materialCount];
				assert(ValidPtr(materials));
				for(int index=0;index < materialCount; ++index)
				{
#pragma message ("KTS: this causes two memory copies, is there a better way?")
					_MaterialOnDisk mod;
					chunkIter->ReadBytes(&mod,sizeof(_MaterialOnDisk));
//					ciffread << "Read material, bytes left = " << chunkIter->BytesLeft() << std::endl;

					const Texture* texture = &emptyTexture;
                    const PixelMap* texturePixelMap = NULL;
					if(mod._materialFlags & Material::TEXTURE_MAPPED)
					{
						AssertMsg(strlen(mod.textureName),"invalid texture name in material");
						LookupTextureStruct lts = callbacks.LookupTexture(mod.textureName,userData);
                        texture = &lts.texture;
                        texturePixelMap = &lts.texturePixelMap;
					}
					new (&materials[index]) Material(mod,*texture,texturePixelMap);
					materials[index].Validate();
				}
				assert(chunkIter->BytesLeft() == 0);
				break;
			}
            case IFFTAG('L','R','I','G'):
            {
                badPose = true; // exclusive with POSE, even when this rig is malformed
                // v1: version/count followed by region, weight and pivot XYZ (16.16).
                // Invalid optional metadata is discarded, never partially applied.
                uint32 version=0,count=0;
                if(chunkIter->BytesLeft()<8) break;
                chunkIter->ReadBytes(&version,4); chunkIter->ReadBytes(&count,4);
                if(version!=1 || count!=uint32(vertexCount) || count>32767 ||
                    chunkIter->BytesLeft()!=count*20 || !_lionRig.empty()) break;
                std::vector<wf_render::LionRig> rig; rig.reserve(count); bool valid=true;
                for(uint32 i=0;i<count;i++) {
                    int32 v[5]; chunkIter->ReadBytes(v,sizeof(v));
                    if(v[0]<0 || v[0]>=wf_render::LionRegionCount || v[1]<0 || v[1]>65536) valid=false;
                    rig.push_back({unsigned(v[0]),v[1]/65536.f,v[2]/65536.f,v[3]/65536.f,v[4]/65536.f});
                }
                if(valid) _lionRig.swap(rig);
                break;
            }
            case IFFTAG('D','F','R','M'):
            {
                badPose = true; // exclusive with POSE, even when this rig is malformed
                // DFRM v1 (renderassets/dfrm_deform.h). Same rule as LRIG: invalid
                // optional metadata is discarded, never partially applied.
                std::vector<uint8> bytes(chunkIter->BytesLeft());
                if(!bytes.empty()) chunkIter->ReadBytes(bytes.data(),int(bytes.size()));
                auto data=std::make_shared<wf_render::DfrmData>();
                const char* reason="";
                if(!_dfrm && wf_render::ParseDfrm(bytes.data(),bytes.size(),vertexCount,*data,reason)) _dfrm=data;
                else std::fprintf(stderr,"DFRM: chunk dropped, mesh keeps its rest pose (%s)\n",_dfrm?"duplicate chunk":reason);
                break;
            }
            case IFFTAG('M','R','P','H'):
            {
                // MRPH v1 (renderassets/morph_deform.h): morph targets for the Morph
                // deformer. The exporter writes it from shape keys, so a bad one is a
                // tool bug: fail loud (a Release build drops it whole and says so).
                std::vector<uint8> bytes(chunkIter->BytesLeft());
                if(!bytes.empty()) chunkIter->ReadBytes(bytes.data(),int(bytes.size()));
                auto data=std::make_shared<wf_render::MorphData>();
                const char* reason="duplicate chunk";
                if(!_morph && wf_render::ParseMorph(bytes.data(),bytes.size(),vertexCount,*data,reason)) _morph=data;
                else {
                    std::fprintf(stderr,"MRPH: chunk dropped (%s)\n",reason);
                    morphError = reason; // a composite will discard all its stages together
                }
                break;
            }
            case IFFTAG('P','O','S','E'):
            {
                // Wait for VRTX and optional MRPH before validating stage dependencies.
                if (hasPose || chunkIter->BytesLeft() > wf_render::PoseMaxBytes) badPose = true;
                hasPose = true;
                if (!badPose) {
                    poseBytes.resize(chunkIter->BytesLeft());
                    if (!poseBytes.empty()) chunkIter->ReadBytes(poseBytes.data(), int(poseBytes.size()));
                }
                break;
            }
            case IFFTAG('N','O','R','M'):
            {
                const size_t bytes = chunkIter->BytesLeft();
                if (!vertexList || _normals || bytes != size_t(vertexCount)*4) {
                    badShaderSlots = true;
                    break;
                }
                auto* normals = new (memory) unsigned[vertexCount];
                chunkIter->ReadBytes(normals,int(bytes));
                _normals = normals;
                for (int i=0; i<vertexCount; ++i)
                    if (!normals[i] || normals[i] >> 30) badShaderSlots = true;
                break;
            }
            case IFFTAG('U','V','2',' '):
            {
                const size_t bytes = chunkIter->BytesLeft();
                if (!vertexList || _lightUV || bytes != size_t(vertexCount)*4) {
                    badShaderSlots = true;
                    break;
                }
                auto* coords = new (memory) unsigned[vertexCount];
                chunkIter->ReadBytes(coords,int(bytes));
                _lightUV = coords;
                break;
            }
            case IFFTAG('M','S','H','D'):
            {
                if (hasShaderSlots) { badShaderSlots = true; break; }
                hasShaderSlots = true;
                shaderBytes.resize(chunkIter->BytesLeft());
                if (!shaderBytes.empty()) chunkIter->ReadBytes(shaderBytes.data(),int(shaderBytes.size()));
                break;
            }
            case IFFTAG('O','P','A','C'):
            {
                uint32 version, count;
                assert(materials != NULL);
                chunkIter->ReadBytes(&version, sizeof(version));
                chunkIter->ReadBytes(&count, sizeof(count));
                assert(version == 1 && count == uint32(materialCount));
                assert(chunkIter->BytesLeft() == count * sizeof(uint32));
                for (uint32 index = 0; index < count; ++index) {
                    uint32 opacity;
                    chunkIter->ReadBytes(&opacity, sizeof(opacity));
                    assert(opacity <= 65536);
                    materials[index].SetOpacity(float(opacity) / 65536.0f);
                }
                break;
            }
			case IFFTAG('F','A','C','E'):
			{
				assert(ValidPtr(vertexList));  			// need vertex list so we can calc normals
				assert(faceList == NULL);  // if this fires, there is more than one FACE chunk
				assert(ValidPtr(materials));  // for debugging purposes, we want to know how many materials there are (so we can validate the material indecies)

				faceCount = chunkIter->Size()/sizeof(_TriFaceOnDisk);
				assert(faceCount);
				assert(chunkIter->Size() % sizeof(_TriFaceOnDisk) == 0);
				faceList = new(memory) TriFace[faceCount+1];  // plus one dummy face
				assert(ValidPtr(faceList));
				TriFace* tempFaceList = new(memory) TriFace[faceCount];
				assert(ValidPtr(tempFaceList));
				for(int index=0;index < faceCount; ++index)
				{
#pragma message ("KTS: this causes two memory copies, is there a better way?")
					// kts since TriFaceOnDisk is a sub-set of triface, this works
					chunkIter->ReadBytes(&tempFaceList[index],sizeof(_TriFaceOnDisk));
					Vector3 v0( PSToVector3(vertexList[tempFaceList[index].v1Index].position));
					Vector3 v1( PSToVector3(vertexList[tempFaceList[index].v2Index].position));
					Vector3 v2( PSToVector3(vertexList[tempFaceList[index].v3Index].position));
					tempFaceList[index].normal = Vector3ToPS12(CalculateNormal(v0,v1,v2));
					AssertMsg(tempFaceList[index].materialIndex < materialCount,"Object ??? tried to refernce material index " << tempFaceList[index].materialIndex  << " when there are only " << materialCount << " materials");
					RangeCheck(0,tempFaceList[index].materialIndex,materialCount);
				}
				assert(chunkIter->BytesLeft() == 0);
				const int MATERIAL_CLEARED = -1;
				int materialIndex = MATERIAL_CLEARED-1;

				// sort faces by material index
				int nextFreeFace=0;
				while(materialIndex != MATERIAL_CLEARED)
				{
					// find next unused material index
					materialIndex = MATERIAL_CLEARED;
					for(int faceIndex=0;faceIndex < faceCount&&materialIndex == MATERIAL_CLEARED;++faceIndex)
						materialIndex = tempFaceList[faceIndex].materialIndex;

					if(materialIndex != MATERIAL_CLEARED)
					{
						// now copy all of the faces which use this material to the facelist
						for(int index=0;index< faceCount;++index)
						{
							if(tempFaceList[index].materialIndex == materialIndex)
							{
								faceList[nextFreeFace] = tempFaceList[index];
								tempFaceList[index].materialIndex = MATERIAL_CLEARED;
								++nextFreeFace;
							}
						}
					}
				}
				AssertMsg(nextFreeFace == faceCount,"nextFreeFace = " << nextFreeFace << ", faceCount+1 = " << faceCount+1);
				faceList[faceCount].materialIndex = -1;  // kts 3/27/98 9:45AM
				memory.Free(tempFaceList,sizeof(TriFace)*faceCount);
				break;
			}

			case IFFTAG('H','N','D','L'):
			{
				assert(_handleList == NULL);  // if this fires, there is more than one HNDL chunk
				_handleCount = chunkIter->Size() / sizeof(Handle);
				assert(chunkIter->Size()%sizeof(Handle) == 0);
				assert(_handleCount);
				_handleList = new(memory) Handle[_handleCount];
				assert(ValidPtr(_handleList));
				chunkIter->ReadBytes(_handleList,chunkIter->Size());
				assert(chunkIter->BytesLeft() == 0);
				break;
			}

			default:
//				ciffread << "ignoring chunk with ID of " << chunkIter->GetChunkID() << std::endl;
				break;
		}
		MEMORY_DELETE(HALScratchLmalloc,chunkIter,IFFChunkIter);
		//delete chunkIter;
//		meshIter.NextChunk();
//		ciffread << "meshIter bytes left = " << meshIter.BytesLeft() << std::endl;
	}
	assert( meshIter.BytesLeft() == 0 );
    if (hasPose) {
        auto pose = std::make_shared<wf_render::PoseData>();
        const char* reason = "duplicate, oversized or conflicting rig";
        if (badPose || morphError ||
            !wf_render::ParsePose(poseBytes.data(), poseBytes.size(), vertexCount, bool(_morph), *pose, reason)) {
            std::fprintf(stderr, "POSE model %d dropped (%s)\n", userData, reason);
            _morph.reset();  // never bind only part of a composite
            _dfrm.reset();
            _lionRig.clear();
        } else {
            pose->rest.resize(3 * vertexCount);
            if (_morph) pose->colours.resize(3 * vertexCount);
            for (int i = 0; i < vertexCount; ++i) {
                const auto& v = vertexList[i];
                pose->rest[3*i]   = v.position.X().AsFloat();
                pose->rest[3*i+1] = v.position.Y().AsFloat();
                pose->rest[3*i+2] = v.position.Z().AsFloat();
                if (_morph) {
                    pose->colours[3*i]   = uint8_t(v.color.Red());
                    pose->colours[3*i+1] = uint8_t(v.color.Green());
                    pose->colours[3*i+2] = uint8_t(v.color.Blue());
                }
            }
            _pose = pose;
        }
    } else if (morphError) {
        AssertMsg(0, "MRPH chunk is invalid: " << morphError);
    }
    if (hasShaderSlots) {
        std::vector<wfshader::Slot> slots;
        unsigned tag = 0;
        if (badShaderSlots || !wfshader::decode(shaderBytes.data(),shaderBytes.size(),materialCount,slots,tag)) {
            std::fprintf(stderr,"MSHD model %d slot %zu invalid tag 0x%08x, using STND\n",userData,slots.size(),tag);
        } else {
            for (int i=0; i<materialCount; ++i) {
                const auto& slot = slots[i];
                if (slot.code == wfshader::STND || (slot.code == wfshader::IMPA && !slot.strength)) continue;
                Material& mat = materials[i];
                if (slot.code == wfshader::EMIS || slot.code == wfshader::WATR ||
                    slot.code == wfshader::WCOL || slot.code == wfshader::WLIN || slot.code == wfshader::CELB) {
                    mat._shader.code = slot.code;
                    mat._shader.strength = slot.strength / 65536.f;
                    continue;
                }
                const auto& base = mat._texture;
                if (slot.code == wfshader::METL) {
                    const bool textured = mat._texturePixelMap && (mat.GetMaterialFlags() & Material::TEXTURE_MAPPED);
                    if (mat.GetOpacity() != 1 || (!textured && (slot.other[0][0] || slot.other[1][0] || slot.other[2][0])) ||
                        mat.GetMaterialFlags() & (Material::LIGHTING_PRELIT | Material::TEXTURE_PALETTE | Material::TEXTURE_INDEXED | Material::TEXTURE_MODULATE)) {
                        std::fprintf(stderr,"MSHD model %d slot %d incompatible shader surface, using STND\n",userData,i);
                        continue;
                    }
                    wfshader::Binding b;
                    b.code = slot.code;
                    b.strength = slot.strength / 65536.f;
                    b.group = (unsigned char)slot.group;
                    // Which way it is brushed, one direction a corner, travels where a lightmap's coordinates would.
                    b.grain = _lightUV != nullptr;
                    for (int n=0; b.grain && n<faceCount; ++n)
                        if (faceList[n].materialIndex == i)
                            b.grain = _lightUV[faceList[n].v1Index] && _lightUV[faceList[n].v2Index] && _lightUV[faceList[n].v3Index];
                    // Another picture is drawn by moving the UVs, so it must be the same size and share the page.
                    float* const place[3][2] = {{&b.scaleU,&b.scaleV},{&b.offsetU,&b.offsetV},{&b.gloss,&b.roughness}};
                    bool fits = true;
                    for (int n=0; n<3; ++n) {
                        *place[n][0] = *place[n][1] = 0;
                        if (!slot.other[n][0]) continue;
                        const auto map = callbacks.LookupTexture(slot.other[n],userData);
                        if (&map.texturePixelMap != mat._texturePixelMap || map.texture.w != base.w || map.texture.h != base.h) {
                            std::fprintf(stderr,"METL model %d slot %d: %s must be the base picture's size and on its page, using STND\n",
                                         userData,i,slot.other[n]);
                            fits = false;
                            break;
                        }
                        *place[n][0] = float(map.texture.u - base.u) / mat._texturePixelMap->GetBaseXSize();
                        *place[n][1] = float(map.texture.v - base.v) / mat._texturePixelMap->GetBaseYSize();
                        b.maps |= 1 << n;
                    }
                    if (fits) mat._shader = b;
                    continue;
                }
                if (!mat._texturePixelMap || base.w<2 || base.h<2 || mat.GetOpacity()!=1 ||
                    bool(mat.GetMaterialFlags() & Material::LIGHTING_PRELIT) != (slot.code == wfshader::SKYI) ||
                    mat.GetMaterialFlags() & (Material::TEXTURE_PALETTE | Material::TEXTURE_INDEXED | Material::TEXTURE_MODULATE | Material::ALPHA_CUTOUT)) {
                    std::fprintf(stderr,"MSHD model %d slot %d incompatible shader surface, using STND\n",userData,i);
                    continue;
                }
                const auto map = callbacks.LookupTexture(slot.relief,userData);
                const auto& r = map.texture;
                if (r.w<2 || r.h<2) continue;
                if (slot.code == wfshader::LMAP) {
                    if (!_lightUV) {
                        std::fprintf(stderr,"LMAP missing UV2, drawing ordinary material\n");
                        continue;
                    }
                    auto& b = mat._shader;
                    b.code = slot.code;
                    b.relief = &map.texturePixelMap;
                    b.scaleU = float(r.w-1)/b.relief->GetBaseXSize();
                    b.scaleV = float(r.h-1)/b.relief->GetBaseYSize();
                    b.offsetU = (r.u+.5f)/b.relief->GetBaseXSize();
                    b.offsetV = (r.v+.5f)/b.relief->GetBaseYSize();
                    continue;
                }
                // Material::InitPrimitive maps each axis to origin + UV * (size-1).
                // Undo that transform before applying the companion atlas rectangle.
                auto& b = mat._shader;
                b.code = slot.code;
                b.relief = &map.texturePixelMap;
                b.strength = slot.strength / 65536.f;
                b.gloss = slot.gloss / 65536.f;
                b.roughness = slot.roughness / 65536.f;
                const float u = float(r.w-1)/(base.w-1), v = float(r.h-1)/(base.h-1);
                b.scaleU = u * mat._texturePixelMap->GetBaseXSize() / b.relief->GetBaseXSize();
                b.scaleV = v * mat._texturePixelMap->GetBaseYSize() / b.relief->GetBaseYSize();
                b.offsetU = (r.u - u*base.u) / b.relief->GetBaseXSize();
                b.offsetV = (r.v - v*base.v) / b.relief->GetBaseYSize();
            }
        }
    }
	assert(vertexCount > 0);
	assert(faceCount > 0);
	_materialCount = materialCount;	// captured for SetMaterialColor() range checks
    Construct(memory,vertexCount,vertexList,faceCount,faceList, materials);
    // Any trailing cycle map, pose or deformer needs private mutable data.
    if (slot && input.tellg() == input.getFilelen() && !_pose && !_morph &&
        !_dfrm && _lionRig.empty()) {
        _sharedModel = std::make_shared<SharedStaticModel>(SharedStaticModel{
            &memory, source, bytes, _vertexCount, _faceCount, _materialCount, _handleCount,
            _vertexList, _faceList, _materialList, _handleList, _lightUV, _normals, _primList[0], _staticVersion});
        *slot = _sharedModel;
    }
}

//============================================================================

void
RenderObject3D::SetMaterialColor(int idx, const Color& color)
{
	if (idx < 0 || idx >= _materialCount) return;	// silently ignore out-of-range
	if (!ValidPtr(_materialList)) return;
	if (_materialList[idx].GetColor() == color) return;	// no-op shortcut
    DetachModel();
	_materialList[idx].SetColor(color);
	// Re-bake the prim list so the next Render() picks up the new color.
	// SetColor() already updated Material._cdColor; this re-runs InitPrimitive
	// for every face × ORDER_TABLES, which writes the new RGB into each Primitive.
	ApplyMaterials(_materialList);
}

void RenderObject3D::SetMaterialOpacity(int idx, float opacity)
{
    if (idx < 0 || idx >= _materialCount || !ValidPtr(_materialList)) return;
    if (opacity < 0) opacity = 0;
    if (opacity > 1) opacity = 1;
    // Match the material's 8-bit display precision and avoid re-baking the
    // primitive list every frame while a slow transition barely changes.
    opacity = static_cast<int>(opacity * 255.0f + 0.5f) / 255.0f;
    if (_materialList[idx].GetOpacity() == opacity) return;
    DetachModel();
    _materialList[idx].SetOpacity(opacity);
    ApplyMaterials(_materialList);
}

bool
RenderObject3D::UpdateMaterialTextureRGBA8(int idx, int x, int y, int width, int height,
                                           const unsigned char* pixels)
{
    if (idx < 0 || idx >= _materialCount)
        return false;
    return _materialList[idx].UpdateTextureRGBA8(x, y, width, height, pixels);
}

//============================================================================

// Level-owned runtime buffers; publication happens between scene renders.
bool RenderObject3D::SetRuntimeGeometry(int vertices, Vertex3D* vertexList, int faces, TriFace* faceList, bool textured)
{
 if(_pose || vertices<1||vertices>=32000||faces<1||faces>=32000||!vertexList||!faceList)return false;
 for(int i=0;i<faces;i++)if(faceList[i].v1Index<0||faceList[i].v2Index<0||faceList[i].v3Index<0||faceList[i].v1Index>=vertices||faceList[i].v2Index>=vertices||faceList[i].v3Index>=vertices||faceList[i].materialIndex!=0)return false;
    DetachModel();
 _staticState=STATIC_RUNTIME_GEOMETRY;	// its vertices are rewritten in place each frame
 _runtimePrimitives.resize(size_t(faces)*ORDER_TABLES);
 _vertexCount=vertices;_vertexList=vertexList;_faceCount=faces;_faceList=faceList;
 for(int page=0;page<ORDER_TABLES;page++)_primList[page]=_runtimePrimitives.data()+size_t(page)*faces;
 // Preserve the exported texture binding when replacing runtime geometry.
 _materialList[0].SetMaterialFlags(Material::GOURAUD_SHADED|(textured?Material::TEXTURE_MODULATE:0)|(textured?(_materialList[0].GetMaterialFlags()&Material::TEXTURE_MAPPED):0)|Material::LIGHTING_PRELIT);
 ApplyMaterials(_materialList);return true;
}

void RenderObject3D::SetLionPalette(unsigned dark,unsigned light)
{
    DetachModel();
    for(int i=0;i<_materialCount;i++) if(_materialList[i].GetMaterialFlags() & Material::TEXTURE_PALETTE)
        _materialList[i].SetTexturePalette(dark,light);
}
