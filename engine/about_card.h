#ifndef WF_ABOUT_CARD_H
#define WF_ABOUT_CARD_H

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

// The About card of a level's settings: its name, version and a small picture, read from the level's
// 'ABUT' chunk (scripts/about_art.py writes it; docs/plans/2026-12-12-gompa-about-sheet.md).
// Payload, little endian: u16 version 1 or 2, u16 format 1 (RGB), u16 thumbnail width and height,
// u8 name and version lengths, UTF-8 strings, padding to a multiple of 4 and thumbnail RGB pixels.
// Version 2 follows with u16 artwork width and height, then the full original's RGB pixels.
namespace wfabout {
constexpr std::size_t kMaxSide = 512;

struct Card {
    std::string name, version;
    std::uint16_t width = 0, height = 0;
    std::vector<std::uint8_t> rgb;
    std::uint16_t artWidth = 0, artHeight = 0;
    std::vector<std::uint8_t> artwork;
    bool present() const { return width != 0; }
};

inline bool parse(const std::uint8_t* d, std::size_t size, Card& out) {
    out = {};
    if (!d || size < 10) return false;
    auto u16 = [&](std::size_t at) { return unsigned(d[at]) | (unsigned(d[at + 1]) << 8); };
    const unsigned version = u16(0), format = u16(2), w = u16(4), h = u16(6);
    const std::size_t nameLength = d[8], versionLength = d[9];
    if ((version != 1 && version != 2) || format != 1 || !w || !h || w > kMaxSide || h > kMaxSide) return false;
    std::size_t at = 10 + nameLength + versionLength;
    if (!nameLength || !versionLength || at > size) return false;
    const std::size_t pixels = std::size_t(w) * h * 3;
    at += (4 - at % 4) % 4;
    if (size < at + pixels) return false;
    const std::size_t end = at + pixels;
    unsigned aw = 0, ah = 0;
    if (version == 1 && size != end) return false;
    if (version == 2) {
        if (size < end + 4) return false;
        aw = u16(end); ah = u16(end + 2);
        if (!aw || !ah || aw > 4096 || ah > 4096 || std::size_t(aw) * ah > 2048 * 2048 || size != end + 4 + std::size_t(aw) * ah * 3) return false;
    }
    out.name.assign(reinterpret_cast<const char*>(d) + 10, nameLength);
    out.version.assign(reinterpret_cast<const char*>(d) + 10 + nameLength, versionLength);
    out.width = std::uint16_t(w);
    out.height = std::uint16_t(h);
    out.rgb.assign(d + at, d + end);
    if (version == 2) { out.artWidth = aw; out.artHeight = ah; out.artwork.assign(d + end + 4, d + size); }
    return true;
}

// The running level's card; empty when the level carries none.
inline Card& active() {
    static Card value;
    return value;
}
inline unsigned& revision() { static unsigned value = 0; return value; }

inline bool load(const std::uint8_t* d, std::size_t size) {
    Card parsed;
    if (!parse(d, size, parsed)) return false;
    active() = std::move(parsed);
    ++revision();
    return true;
}

inline void reset() { active() = {}; ++revision(); }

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
