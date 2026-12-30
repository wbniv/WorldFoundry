#pragma once
#include "shader_codes.h"
#include <cstring>

class PixelMap;

namespace wfshader {
// A value copy travels with queued geometry. The level owns the two atlas pages.
struct Binding {
    const PixelMap* relief = nullptr;
    unsigned code = STND;
    float strength = 0, gloss = 0, roughness = 0;
    float scaleU = 1, scaleV = 1, offsetU = 0, offsetV = 0;
    bool receiveLocal = true;
    bool phong = false;
    // METL only, and kept in what was padding so that no material grows. In a material: the group of parts, whether its
    // corners carry a grain, and which other pictures it has (bit 0, bit 1, and bit 2 the relief), whose places relative to
    // the base picture are (scaleU, scaleV), (offsetU, offsetV) and (gloss, roughness) in page UV. In a draw (RenderObject3D::InstanceShader): the highlight
    // model, the surface under it, the chosen picture's place in (offsetU, offsetV), and maps says whether relief is drawn.
    unsigned char group = 0, grain = 0, maps = 0, light = 0, surface = 0;
    bool operator==(const Binding& b) const {
        return phong == b.phong && receiveLocal == b.receiveLocal && code == b.code && relief == b.relief && strength == b.strength &&
            gloss == b.gloss && roughness == b.roughness && scaleU == b.scaleU &&
            scaleV == b.scaleV && offsetU == b.offsetU && offsetV == b.offsetV &&
            group == b.group && grain == b.grain && maps == b.maps && light == b.light && surface == b.surface;
    }
    // The code whose ordinary response lies under a METL draw; any other code is its own.
    unsigned SurfaceCode() const {
        return code != METL ? code : surface == 1 ? CELB : surface == 2 ? WCOL : STND;
    }
};
static_assert(sizeof(Binding) <= 40 + sizeof(void*), "every material holds a Binding: METL must not grow it");

// What a level's Metal and Highlights settings ask of its METL materials (game/metal_settings.hp fills it in on load and
// on live edits, and Level clears it). Inactive, or all defaults, every METL slot draws as the ordinary surface it was
// authored as, with the same programs.
struct MetalControls {
    enum Shader { Plain, Phong, Cel, Wash, Blinn, Ggx, Brushed, Shaders };
    bool active = false;
    unsigned char map = 0;                   // 0 the base picture, 1 ALT1, 2 ALT2
    unsigned char shader[metalGroups] = {};
    float strength = 1.f, roughness = .35f, stretch = .7f, tint = .7f, relief = 0.f, pool = 0.f;
    bool crossways = false, steady = true;
    // The groups whose shader wants the mesh's own normals, where it has them: a static mesh is baked with one kind.
    unsigned Smooth() const {
        unsigned mask = 0;
        for (unsigned i = 0; active && i < metalGroups; ++i)
            mask |= unsigned(shader[i] != Plain && shader[i] != Wash) << i;
        return mask;
    }
    bool Uses(Shader which) const {
        for (unsigned char s : shader) if (active && s == which) return true;
        return false;
    }
};
inline MetalControls& Metal() { static MetalControls controls; return controls; }
}
