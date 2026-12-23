#pragma once
#include <cstddef>
#include <stdexcept>

// The caller supplies the output buffer. Matches can overlap their source.
inline void decode(const unsigned char* src, size_t size, unsigned char* dst, size_t total) {
    size_t p = 0, i = 0;
    auto read = [&]() {
        if (p >= size) throw std::runtime_error("truncated input");
        return src[p++];
    };
    while (i < total) {
        const unsigned flags = read();
        for (unsigned bit = 1; bit < 256 && i < total; bit <<= 1) {
            if (flags & bit) {
                dst[i++] = read();
            } else {
                const unsigned lo = read();
                const unsigned hi = read();
                const unsigned distance = 1 + lo + ((hi & 15) << 8);
                const unsigned length = 3 + (hi >> 4);
                if (distance > i || length > total-i)
                    throw std::runtime_error("invalid match");
                for (unsigned k = 0; k < length; ++k, ++i)
                    dst[i] = dst[i-distance];
            }
        }
    }
    if (p != size) throw std::runtime_error("trailing bytes");
}
