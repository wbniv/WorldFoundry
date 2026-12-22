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
    bool operator==(const Binding& b) const {
        return phong == b.phong && receiveLocal == b.receiveLocal && code == b.code && relief == b.relief && strength == b.strength &&
            gloss == b.gloss && roughness == b.roughness && scaleU == b.scaleU &&
            scaleV == b.scaleV && offsetU == b.offsetU && offsetV == b.offsetV;
    }
};
}
