// Build and run from the repository root as described in ../ui-font.md.
// Use the same layout and coverage bytes as the engine at 1:1. Only the
// compositor is local to this example, so it works without a GPU or display.
#include <game/ui_font.hp>
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <fstream>
#include <iterator>

namespace {
constexpr int width = 1200, height = 952;
unsigned char pixels[height][width][3];
constexpr unsigned paper = 0x102529ff, ink = 0xf6f4eaff, accent = 0x87e2caff;
constexpr unsigned muted = 0xb4c8c7ff, rule = 0x355055ff, gold = 0xffd28fff;

void paint(int x, int y, unsigned color, int coverage = 255) {
    assert(0 <= x && x < width && 0 <= y && y < height);
    int alpha = coverage * (color & 255) / 255;
    for (int i = 0; i < 3; ++i) {
        int source = (color >> (24 - 8*i)) & 255;
        auto& dest = pixels[y][x][i];
        dest = (source * alpha + dest * (255 - alpha) + 127) / 255;
    }
}
void box(int x, int y, int w, int h, unsigned color) {
    for (int j = y; j < y+h; ++j)
        for (int i = x; i < x+w; ++i) paint(i, j, color);
}
void render(const std::vector<bitmaptext::Quad>& quads) {
    const auto& atlas = wfui::Catalog();
    for (const auto& q : quads) {
        int u = int(q.u0 * atlas.Width()), v = int(q.v0 * atlas.Height());
        for (int y = 0; y < q.y1 - q.y0; ++y)
            for (int x = 0; x < q.x1 - q.x0; ++x)
                paint(int(q.x0)+x, int(q.y0)+y, q.rgba,
                      atlas.Pixels()[(v+y)*atlas.Width()+u+x]);
    }
}
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::ifstream input(argv[1], std::ios::binary);
    std::vector<char> bytes{std::istreambuf_iterator<char>(input), {}};
    const char* error = nullptr;
    if (bytes.empty() || !wfui::Load(bytes.data(), bytes.size(), error)) {
        std::fprintf(stderr, "%s\n", error ? error : "Cannot read atlas");
        return 1;
    }
    using namespace wfui;
    std::vector<bitmaptext::Quad> glyphs;
    box(0, 0, width, height, paper);
    box(48, 38, 7, 42, accent);
    Text(glyphs, 76, 59, Title, ink, "Atkinson Hyperlegible Next", Middle);
    Text(glyphs, 1152, 59, Small, muted, "World Foundry   /   UI atlas", Middle, Right);
    const char* names[] = {"Small", "Body", "BodyBold", "Title", "Menu", "MenuBold", "Display"};
    for (int i = 0; i < VariantCount; ++i) {
        auto v = Variant(i);
        auto metrics = Catalog().GetVariant(i);
        int y = 110 + 92*i;
        box(48, y, 1104, 1, rule);
        Text(glyphs, 48, y+29, BodyBold, accent, names[i], Middle);
        std::string face = metrics.face == 0 ? "Regular" : "SemiBold";
        Text(glyphs, 48, y+65, Small, muted, face+"   "+std::to_string(metrics.pixels)+" px", Middle);
        Text(glyphs, 326, y+46, v, ink, "Tide Harbour  08:45", Middle);
    }
    box(48, 767, 1104, 1, rule);
    for (int i = 0; i < 2; ++i) {
        auto pitch = i ? Pitch::Fixed : Pitch::Proportional;
        const int x = 48 + i*570;
        Text(glyphs, x, 809, Small, gold, i ? "Fixed" : "Proportional", Middle);
        for (int j = 0; j < 2; ++j) {
            int y = 858 + j*52;
            float advance = Text(glyphs, x, y, Title, ink, j ? "08:48" : "11:11",
                                 Middle, Left, Transform{}, pitch);
            box(x+int(advance)+4, y-18, 2, 36, accent);
            Text(glyphs, x+220, y, Small, muted, std::to_string(int(advance+0.5f))+" px", Middle);
        }
    }
    render(glyphs);
    std::printf("P6\n%d %d\n255\n", width, height);
    return std::fwrite(pixels, 1, sizeof pixels, stdout) == sizeof pixels ? 0 : 1;
}
