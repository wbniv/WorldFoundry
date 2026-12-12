#ifndef WF_ABOUT_CARD_H
#define WF_ABOUT_CARD_H

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

// The About card of a level's settings: its name, version and a small picture, read from the level's
// 'ABUT' chunk (scripts/about_art.py writes it; docs/plans/2026-12-12-gompa-about-sheet.md).
// Payload, little endian: u16 version 1, u16 format 1 (RGB), u16 width, u16 height, u8 name length,
// u8 version length, name and version (UTF-8), zero padding to a multiple of 4, then width*height*3 bytes.
namespace wfabout {
constexpr std::size_t kMaxSide = 512;

struct Card {
    std::string name, version;
    std::uint16_t width = 0, height = 0;
    std::vector<std::uint8_t> rgb;
    bool present() const { return width != 0; }
};

inline bool parse(const std::uint8_t* d, std::size_t size, Card& out) {
    out = {};
    if (!d || size < 10) return false;
    auto u16 = [&](std::size_t at) { return unsigned(d[at]) | (unsigned(d[at + 1]) << 8); };
    const unsigned version = u16(0), format = u16(2), w = u16(4), h = u16(6);
    const std::size_t nameLength = d[8], versionLength = d[9];
    if (version != 1 || format != 1 || !w || !h || w > kMaxSide || h > kMaxSide) return false;
    std::size_t at = 10 + nameLength + versionLength;
    if (!nameLength || !versionLength || at > size) return false;
    const std::size_t pixels = std::size_t(w) * h * 3;
    at += (4 - at % 4) % 4;
    if (size != at + pixels) return false;
    out.name.assign(reinterpret_cast<const char*>(d) + 10, nameLength);
    out.version.assign(reinterpret_cast<const char*>(d) + 10 + nameLength, versionLength);
    out.width = std::uint16_t(w);
    out.height = std::uint16_t(h);
    out.rgb.assign(d + at, d + at + pixels);
    return true;
}

// The running level's card; empty when the level carries none.
inline Card& active() {
    static Card value;
    return value;
}

inline bool load(const std::uint8_t* d, std::size_t size) {
    Card parsed;
    if (!parse(d, size, parsed)) return false;
    active() = std::move(parsed);
    return true;
}

inline void reset() { active() = {}; }

// The picture as horizontal runs of one colour on a `cols` x `rows` grid (area-averaged, 4 bits a channel, so
// runs are long): {column, row, run length, 0xRRGGBB}. A form draws each run as one rectangle.
struct Run { std::uint16_t col, row, length; std::uint32_t rgb; };

inline std::vector<Run> runs(const Card& card, int cols, int rows) {
    std::vector<Run> out;
    if (!card.present() || cols <= 0 || rows <= 0) return out;
    for (int r = 0; r < rows; ++r) {
        std::uint32_t previous = 0xffffffffu;
        for (int c = 0; c < cols; ++c) {
            const int x0 = c * card.width / cols, x1 = std::max(x0 + 1, (c + 1) * card.width / cols);
            const int y0 = r * card.height / rows, y1 = std::max(y0 + 1, (r + 1) * card.height / rows);
            unsigned sum[3] = {0, 0, 0}, n = 0;
            for (int y = y0; y < y1 && y < card.height; ++y)
                for (int x = x0; x < x1 && x < card.width; ++x, ++n)
                    for (int k = 0; k < 3; ++k) sum[k] += card.rgb[(std::size_t(y) * card.width + x) * 3 + k];
            auto q = [&](int k) { const unsigned v = n ? sum[k] / n : 0; return ((v >> 4) << 4) | (v >> 4); };
            const std::uint32_t rgb = (q(0) << 16) | (q(1) << 8) | q(2);
            if (rgb == previous && !out.empty() && out.back().row == r) ++out.back().length;
            else out.push_back({std::uint16_t(c), std::uint16_t(r), 1, rgb});
            previous = rgb;
        }
    }
    return out;
}
}
#endif
