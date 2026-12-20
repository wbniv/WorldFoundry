#pragma once
// Shared on-disk actor and face-normal checks for the deformation tests.
#include <renderassets/rendacto.hp>
#include <gfx/pixelmap.hp>
#include <gfx/material.hp>
#include <memory/lmalloc.hp>
#include <hal/halbase.h>
#include <streams/binstrm.hp>

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <string>
#include <vector>

namespace {

struct TestCallbacks : public GfxCallbacks
{
    PixelMap pixelMap{PixelMap::MEMORY_VIDEO, 256, 256};
    // emptyTexture has zero extent and u=320, outside this 256-pixel mock page.
    Texture texture = emptyTexture;
    TestCallbacks() {
        texture.u = texture.v = 0;
        texture.w = texture.h = 256;
    }
    LookupTextureStruct LookupTexture(const char*, int32) const override
    {
        return LookupTextureStruct(texture, pixelMap);
    }
protected:
    void _Validate() const override {}
};

std::vector<char> ReadFile(const std::string& path)
{
    std::vector<char> bytes;
    FILE* f = std::fopen(path.c_str(), "rb");
    if (!f) { std::fprintf(stderr, "deformer test: cannot open %s\n", path.c_str()); std::exit(2); }
    char buffer[65536];
    size_t n;
    while ((n = std::fread(buffer, 1, sizeof(buffer), f)) > 0) bytes.insert(bytes.end(), buffer, buffer + n);
    std::fclose(f);
    return bytes;
}

// One recorded state: positions as raw float bits, then each material's palette;
// with colours (the Morph kind), then every vertex colour as 0x00RRGGBB.
void Capture(RenderActor3D& actor, std::vector<uint32_t>& out, bool colours = false)
{
    RenderObject3D& object = const_cast<RenderObject3D&>(*actor.GetRenderObject());
    const int count = object.GetVertexCount();
    const Vertex3D* vertices = object.GetWrittableVertexList();
    out.push_back(uint32_t(count));
    for (int i = 0; i < count; ++i) {
        const float xyz[3] = {vertices[i].position.X().AsFloat(), vertices[i].position.Y().AsFloat(),
                              vertices[i].position.Z().AsFloat()};
        for (float f : xyz) { uint32_t bits; std::memcpy(&bits, &f, 4); out.push_back(bits); }
    }
    out.push_back(uint32_t(object.GetMaterialCount()));
    for (int i = 0; i < object.GetMaterialCount(); ++i) {
        out.push_back(object.GetMaterial(i).PaletteDark());
        out.push_back(object.GetMaterial(i).PaletteLight());
    }
    if (colours)
        for (int i = 0; i < count; ++i)
            out.push_back((uint32_t(vertices[i].color.Red()) << 16) | (uint32_t(vertices[i].color.Green()) << 8) |
                          uint32_t(vertices[i].color.Blue()));
}

// Largest component difference between each face's stored normal and a fresh
// CalculateNormal of its current vertices. Returns the number of faces checked.
int CheckNormals(RenderActor3D& actor, float& maxError)
{
    RenderObject3D& object = const_cast<RenderObject3D&>(*actor.GetRenderObject());
    const Vertex3D* vertices = object.GetWrittableVertexList();
    const TriFace* faces = object.GetWritableFaceList();
    int checked = 0;
    for (int f = 0; f < object.GetFaceCount(); ++f) {
        const Vector3 v0 = PSToVector3(vertices[faces[f].v1Index].position);
        const Vector3 v1 = PSToVector3(vertices[faces[f].v2Index].position);
        const Vector3 v2 = PSToVector3(vertices[faces[f].v3Index].position);
        const Vector3 cross = (v1 - v0).CrossProduct(v2 - v0);
        const float len = std::sqrt(cross.X().AsFloat()*cross.X().AsFloat() + cross.Y().AsFloat()*cross.Y().AsFloat()
                                    + cross.Z().AsFloat()*cross.Z().AsFloat());
        if (!(len > 1e-12f)) continue;                   // degenerate: keeps its last normal
        const Vector3 fresh = CalculateNormal(v0, v1, v2);
        const Vector3 stored = PSToVector3(faces[f].normal);
        for (int k = 0; k < 3; ++k) {
            const float e = std::fabs(fresh[k].AsFloat() - stored[k].AsFloat());
            if (!(e <= maxError)) maxError = std::isfinite(e) ? e : std::numeric_limits<float>::infinity();
        }
        ++checked;
    }
    return checked;
}

const float NormalTolerance = 1e-4f;

} // namespace
