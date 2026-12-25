#pragma once
#include "shader_codes.h"
#include <cstring>
#include <vector>

namespace wfshader {
struct Slot {
    unsigned code = STND, strength = defaultSTRN, gloss = defaultGLOS, roughness = defaultRGHN;
    char relief[256]{};
    // METL: strength is the material's shine, and these are other pictures of the same tile.
    char other[2][256]{};
    unsigned grain = 0, group = 0;
};

inline unsigned word(const unsigned char* p) {
    return unsigned(p[0]) | unsigned(p[1]) << 8 | unsigned(p[2]) << 16 | unsigned(p[3]) << 24;
}

inline bool textureName(const unsigned char* p, size_t n, char (&out)[256]) {
    if (n != sizeof(out) || !*p || p[n-1]) return false;
    size_t j = 0;
    for (; j<n && p[j]; ++j) if (p[j]<32 || p[j]>126) return false;
    for (; j<n; ++j) if (p[j]) return false;
    std::memcpy(out,p,n);
    return true;
}

// All supported fields have word-aligned sizes. Validate the whole assignment
// before looking up any textures so an invalid record cannot partially apply.
inline bool decode(const unsigned char* p, size_t bytes, size_t count,
                   std::vector<Slot>& slots, unsigned& badTag) {
    badTag = 0;
    for (size_t i=0; i<count; ++i) {
        if (bytes < 8) return false;
        Slot slot;
        badTag = slot.code = word(p);
        size_t length = word(p+4);
        if (length > bytes-8 || length%4) return false;
        p += 8;
        bytes -= length+8;
        if (slot.code == STND || slot.code == WATR || slot.code == WCOL || slot.code == WLIN || slot.code == CELB) {
            if (length) return false;
        } else if (slot.code == EMIS) {
            if (length != 12 || word(p) != ESTR || word(p+4) != 4 || word(p+8) > 16*65536) return false;
            slot.strength = word(p+8);
            p += length;
        } else if (slot.code == METL) {
            slot.strength = metalShine;
            unsigned seen = 0;
            while (length) {
                if (length < 8) return false;
                badTag = word(p);
                size_t n = word(p+4);
                p += 8;
                if (n > length-8) return false;
                unsigned bit = 0;
                if (badTag == ALT1 || badTag == ALT2) {
                    const int i = badTag == ALT2;
                    bit = 1u << i;
                    if (!textureName(p,n,slot.other[i])) return false;
                } else {
                    if (n != 4) return false;
                    const unsigned value = word(p);
                    switch (badTag) {
                    case STRN: bit=4; slot.strength=value; if (value > 65536) return false; break;
                    case GRAN: bit=8; slot.grain=value; if (value >= metalGrains) return false; break;
                    case GRUP: bit=16; slot.group=value; if (value >= metalGroups) return false; break;
                    default: return false;
                    }
                }
                if (seen & bit) return false;
                seen |= bit;
                p += n;
                length -= n+8;
            }
        } else if (slot.code == IMPA || slot.code == SKYI || slot.code == LMAP) {
            unsigned seen = 0;
            while (length) {
                if (length < 8) return false;
                badTag = word(p);
                size_t n = word(p+4);
                p += 8;
                if (n > length-8) return false;
                unsigned bit = 0;
                if (badTag == RLF) {
                    bit = 1;
                    if (!textureName(p,n,slot.relief)) return false;
                } else {
                    if (slot.code == LMAP || n != 4 || word(p)>65536) return false;
                    switch (badTag) {
                    case STRN: bit=2; slot.strength=word(p); break;
                    case GLOS: bit=4; slot.gloss=word(p); break;
                    case RGHN: bit=8; slot.roughness=word(p); break;
                    default: return false;
                    }
                }
                if (seen & bit) return false;
                seen |= bit;
                p += n;
                length -= n+8;
            }
            if (!(seen & 1)) { badTag = RLF; return false; }
        } else return false;
        slots.push_back(slot);
    }
    return bytes == 0;
}
}
