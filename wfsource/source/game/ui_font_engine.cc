//==============================================================================
// game/ui_font_engine.cc — load the UI atlas from cd.iff, draw its quads
// Copyright ( c ) 2026 World Foundry Group
// This program is free software; you can redistribute it and/or modify it
// under the terms of the GNU General Public License Version 2.
// This program is distributed without ANY WARRANTY. See www.fsf.org.
//==============================================================================
// Description: the engine half of wfui (ui_font.hp): the F6 start-up check
// and the atlas texture's lifetime. Plan: docs/plans/2026-10-17-settings-editor-font.md.
//==============================================================================
#include "ui_font.hp"
#include "runtime_property_touch.h"
#include "plant_ui.h"
#include "level_menu.h"

#include <gfx/renderer_backend.hp>
#include <hal/asset_accessor.hp>
#include "../../../engine/about_card.h"
#include "../../../engine/runtime_property_host.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#if defined(__ANDROID__)
#include <android/log.h>
#endif

namespace wfui
{
namespace
{
std::vector<uint8_t> gBytes;         // the bundle, kept for the process's lifetime
RBTextureHandle gTexture = nullptr;
unsigned gGeneration = 0;

[[noreturn]] void Unavailable(const std::string& reason)
{
    std::fprintf(stderr, "UI_FONT unavailable: %s\n", reason.c_str());
    std::fflush(stderr);
#if defined(__ANDROID__)
    __android_log_print(ANDROID_LOG_ERROR, "wf_game", "UI_FONT unavailable: %s", reason.c_str());
#endif
    std::exit(1);
}

uint32_t U32(const uint8_t* p) { return uint32_t(p[0]) | uint32_t(p[1]) << 8 | uint32_t(p[2]) << 16 | uint32_t(p[3]) << 24; }

// The whole asset, or false if the accessor cannot open it.
bool ReadAll(AssetAccessor& a, AssetHandle* h, int64_t offset, int64_t size, std::vector<uint8_t>& out)
{
    out.assign(size_t(size), 0);
    return a.SeekAbsolute(h, offset) == offset && a.Read(h, out.data(), size) == size;
}

// The UIFT chunk of a GAME bundle (cdpack writes it as the last TOC entry).
std::string FromBundle(AssetAccessor& a, AssetHandle* h, const char* name)
{
    uint8_t sector[2048];
    const int64_t size = a.Size(h);
    if (size < int64_t(sizeof(sector)) || a.SeekAbsolute(h, 0) != 0 || a.Read(h, sector, sizeof(sector)) != int64_t(sizeof(sector)))
        return std::string(name) + " is shorter than its TOC sector";
    if (std::memcmp(sector + 8, "TOC\0", 4) != 0) return std::string(name) + " has no TOC";
    const uint32_t tocBytes = U32(sector + 12);
    if (tocBytes % 12 != 0 || 16 + size_t(tocBytes) > sizeof(sector)) return std::string(name) + " has a malformed TOC";
    for (uint32_t at = 16; at < 16 + tocBytes; at += 12)
    {
        if (U32(sector + at) != kChunkTag) continue;
        const uint32_t offset = U32(sector + at + 4), bytes = U32(sector + at + 8);
        std::vector<uint8_t> chunk;
        if (bytes < 8 || int64_t(offset) + int64_t(bytes) > size || !ReadAll(a, h, offset, bytes, chunk))
            return std::string(name) + "'s UIFT chunk lies outside the file";
        if (U32(chunk.data()) != kChunkTag || size_t(U32(chunk.data() + 4)) + 8 != chunk.size())
            return std::string(name) + "'s UIFT chunk header does not match its TOC entry";
        gBytes.assign(chunk.begin() + 8, chunk.end());
        return "";
    }
    return std::string(name) + " has no UIFT chunk (repack it with cdpack, which adds wfsource/source/game/ui-font.wfga)";
}

// Reads `name` (a GAME bundle or a bare WFGA file) into gBytes. Returns false if
// it cannot be opened, so the next candidate is tried; a file that opens but
// holds no usable font is final.
bool TryRead(AssetAccessor& a, const char* name, std::string& error)
{
    AssetHandle* h = a.OpenForRead(name);
    if (!h) return false;
    uint8_t magic[4] = {};
    const int64_t size = a.Size(h);
    if (size < 4 || a.Read(h, magic, 4) != 4) error = std::string(name) + " is empty";
    else if (!std::memcmp(magic, "GAME", 4)) error = FromBundle(a, h, name);
    else if (!std::memcmp(magic, "WFGA", 4)) { if (!ReadAll(a, h, 0, size, gBytes)) error = std::string("cannot read ") + name; }
    else error = std::string(name) + " is neither a GAME bundle nor a WFGA atlas";
    a.Close(h);
    return true;
}
}

void LoadOrDie(bool levelOverride)
{
    if (Loaded()) return;
    AssetAccessor& accessor = HALGetAssetAccessor();
    // cd.iff is every app's bundle; the web build preloads the bare atlas; Linux desktop
    // -L runs from any directory fall back to the source tree's own bake.
    const char* candidates[] = {"cd.iff", kFileName,
#if defined(WF_UI_FONT_SOURCE_PATH)
                                WF_UI_FONT_SOURCE_PATH,
#endif
    };
    std::string first;
    bool found = false;
    for (const char* name : candidates)
    {
        std::string error;
        if (!TryRead(accessor, name, error)) continue;
        if (error.empty()) { found = true; break; }
        // The game's own cd.iff must carry the font. A -L run plays no cd.iff, so one
        // that happens to sit in its directory (wflevels/cd.iff, say) is not its bundle.
        if (!levelOverride) Unavailable(error);
        if (first.empty()) first = error;
    }
    if (!found && first.empty())
        if (AssetHandle* marker = accessor.OpenForRead(kNoFontName))
        {
            accessor.Close(marker);
            LoadNone();
            std::fprintf(stderr, "UI_FONT none: this package leaves the font out, so text draws nothing\n");
            return;
        }
    if (!found) Unavailable(!first.empty() ? first : std::string("no cd.iff or ") + kFileName + " among the packaged assets");
    const char* invalid = nullptr;
    if (!Load(gBytes.data(), gBytes.size(), invalid)) Unavailable(std::string("invalid atlas: ") + invalid);
    std::fprintf(stderr, "UI_FONT %dx%d atlas, %zu bytes\n", Catalog().Width(), Catalog().Height(), gBytes.size());
}

namespace
{
RBTextureHandle Atlas(RendererBackend& rb)
{
    if (!Loaded()) Unavailable("text drawn before PIGSMain loaded the font");
    if (!gTexture || gGeneration != rb.TextureGeneration())
    {
        // A new GL context (Android context loss) already freed the old name.
        gGeneration = rb.TextureGeneration();
        gTexture = rb.CreateTexture(Catalog().Width(), Catalog().Height(), RB_TEX_COVERAGE8, Catalog().Pixels());
        if (!gTexture) Unavailable("the atlas texture could not be created");
    }
    return gTexture;
}
}

void Draw(const bitmaptext::Quad* quads, int count, int width, int height)
{
    if (count <= 0 || width <= 0 || height <= 0) return;
    RendererBackend& rb = RendererBackendGet();
    if (!Loaded()) Unavailable("text drawn before PIGSMain loaded the font");
    if (!rb.BitmapTextSupported()) return;     // the headless backend draws nothing at all
    rb.DrawGlyphs(quads, count, width, height, Atlas(rb), false);
}

void DrawAboutArtwork(int width, int height)
{
    auto& host = wfprops::host();
    if (!host.modal || host.picker || !host.form.artwork || width <= 24 || height <= 24) return;
    const auto& card = wfabout::active();
    if (!card.present()) return;
    const bool full = !card.artwork.empty();
    const int iw = full ? card.artWidth : card.width, ih = full ? card.artHeight : card.height;
    const auto& rgb = full ? card.artwork : card.rgb;
    static RBTextureHandle texture = nullptr;
    static unsigned generation = 0, revision = ~0u;
    RendererBackend& rb = RendererBackendGet();
    if (!rb.BitmapTextSupported()) return;
    if (!texture || revision != wfabout::revision() || generation != rb.TextureGeneration()) {
        if (texture && generation == rb.TextureGeneration()) rb.DestroyTexture(texture);
        std::vector<uint8_t> rgba(size_t(iw) * ih * 4);
        for (size_t i = 0; i < size_t(iw) * ih; ++i) {
            rgba[i*4] = rgb[i*3]; rgba[i*4+1] = rgb[i*3+1]; rgba[i*4+2] = rgb[i*3+2]; rgba[i*4+3] = 255;
        }
        texture = rb.CreateTexture(iw, ih, RB_TEX_RGBA8, rgba.data());
        generation = rb.TextureGeneration(); revision = wfabout::revision();
    }
    if (!texture) return;
    const float scale = std::min((width - 24.f) / iw, (height - 24.f) / ih);
    const float x = (width - iw * scale) * .5f, y = (height - ih * scale) * .5f;
    const bitmaptext::Quad quad{x, y, x + iw * scale, y + ih * scale, 0, 0, 1, 1, 0, 0xffffffffu};
    rb.DrawImage(&quad, width, height, texture);
    if (propertyui::touchEnabled()) {
        const auto close = propertyui::touchArtworkCloseRect(width, height);
        const PhonepadRect backdrop{close.x0, close.y0, close.x1, close.y1, 0x233e31ffu};
        rb.DrawOverlay(&backdrop, 1, width, height);
    }
}

namespace
{
// Coverage textures belong to a GL context; `made` is false after a loss, when the old name is already gone.
struct Coverage
{
    RBTextureHandle texture = nullptr;
    unsigned generation = 0;
    int size = 0;
    bool current(RendererBackend& rb, int wanted) const { return texture && generation == rb.TextureGeneration() && size == wanted; }
    void make(RendererBackend& rb, int width, int height, int key, const uint8_t* pixels)
    {
        if (texture && generation == rb.TextureGeneration()) rb.DestroyTexture(texture);
        texture = rb.CreateTexture(width, height, RB_TEX_COVERAGE8, pixels);
        generation = rb.TextureGeneration();
        size = key;
        if (!texture) Unavailable("a coverage texture could not be created");
    }
};

RBTextureHandle White(RendererBackend& rb)
{
    static Coverage white;
    const uint8_t texel = 255;
    if (!white.current(rb, 1)) white.make(rb, 1, 1, 1, &texel);
    return white.texture;
}

std::vector<bitmaptext::Quad> Quads(const std::vector<PhonepadRect>& rects)
{
    std::vector<bitmaptext::Quad> quads;
    quads.reserve(rects.size());
    for (const auto& r : rects) quads.push_back({r.x0, r.y0, r.x1, r.y1, 0, 0, 1, 1, 0, r.rgba});
    return quads;
}

// Four steps of a 16-bit depth buffer, the coarsest the engine asks for: enough for a mark to win over its background.
constexpr float kLayer = 4 * 2 / 65535.f;

// The form's own depth, -1 near .. 1 far, with room for its marks in front of it.
bool FormDepth(const wfprops::FormPlace& place, float& depth)
{
    const float nearest = -1 + 2 * kLayer;
    depth = nearest;
    if (place.depth <= 0) return true;
    wfpick::Camera camera;
    float distance = 0;
    if (!RendererBackendGet().CameraMatrices(camera.view, camera.proj)) return false;
    if (!wfprops::host().placeDistance(place, camera, distance)) return false;
    const float eye[4] = {0, 0, -distance, 1};
    float clip[4];
    wfpick::transform(camera.proj, eye, clip);
    if (clip[3] > 0) depth = std::min(1 - kLayer, std::max(nearest, clip[2] / clip[3]));
    return true;
}

bool DrawStandingForm(const wfprops::FormPlace& place, int width, int height)
{
    RendererBackend& rb = RendererBackendGet();
    float depth = 0;
    if (!FormDepth(place, depth)) return false;
    std::vector<PhonepadRect> under;
    std::vector<bitmaptext::Quad> underText;
    propertyui::FormLayers form;
    propertyui::buildHost(width, height, under, &underText, &form);
    const RBTextureHandle white = White(rb);
    // Nearest the viewer first: each point keeps the first background that reaches it, and the ones under it draw nothing.
    auto backgrounds = Quads(form.backgrounds);
    std::reverse(backgrounds.begin(), backgrounds.end());
    const unsigned alpha = unsigned(std::lround(255 * std::min(1.f, std::max(0.f, place.opacity))));
    for (auto& quad : backgrounds) quad.rgba = (quad.rgba & 0xffffff00u) | alpha;
    if (!rb.DrawBackdrop(backgrounds.data(), int(backgrounds.size()), width, height, white, depth)) return false;
    const auto marks = Quads(form.marks), front = Quads(form.front);
    rb.DrawGlyphs(marks.data(), int(marks.size()), width, height, white, true, 0, 0, depth - kLayer);
    if (!form.words.empty())
    {
        rb.DrawGlyphs(form.words.data(), int(form.words.size()), width, height, Atlas(rb), true, 0, 0, depth - kLayer);
    }
    rb.DrawGlyphs(front.data(), int(front.size()), width, height, white, false);
    Draw(form.frontWords, width, height);
    return true;
}
}

void DrawSettings(int width, int height)
{
    auto& host = wfprops::host();
    host.checkOwner();
    const auto place = host.place();
    // A level that keeps running also takes the standing form when it is solid and in front: the same picture, for less work.
    if (host.modal && !host.picker && !host.form.artwork && (host.live() || !place.solid()) && RendererBackendGet().BitmapTextSupported())
    {
        if (DrawStandingForm(place, width, height)) return;
        static bool told = false;
        if (!told) std::fprintf(stderr, "Settings form: no scene depths to stand among here, drawn solid in front\n");
        told = true;
    }
    std::vector<PhonepadRect> rects;
    std::vector<bitmaptext::Quad> glyphs;
    planted::buildUI(width, height, rects, &glyphs);
    levelmenu::Drawer()(rects.data(), int(rects.size()), width, height);
    DrawAboutArtwork(width, height);
    Draw(glyphs, width, height);
}

AimDial& aimDial() { static AimDial dial; return dial; }

void DrawAimDial(int width, int height)
{
    const AimDial dial = aimDial();
    aimDial() = {};
    RendererBackend& rb = RendererBackendGet();
    if (dial.opacity <= 0 || width <= 0 || height <= 0 || !rb.BitmapTextSupported()) return;
    // Three pictures side by side at the size they are shown: a disc, its ring with cross hairs, and the dot.
    const int size = std::max(24, height / 9);
    const float radius = size * .5f - 1, dot = size * .07f;
    static Coverage shapes;
    if (!shapes.current(rb, size))
    {
        std::vector<uint8_t> pixels(size_t(size) * 3 * size);
        for (int y = 0; y < size; ++y)
            for (int x = 0; x < size; ++x)
            {
                const float dx = x + .5f - size * .5f, dy = y + .5f - size * .5f, r = std::sqrt(dx * dx + dy * dy);
                const auto cover = [](float inside) { return std::min(1.f, std::max(0.f, inside + .5f)); };
                const float line = std::max(1.f, size / 60.f);
                const float ring = cover(radius - r) * cover(r - (radius - 2 * line));
                const float hairs = r < radius ? .3f * std::max(cover(line * .5f - std::fabs(dx)), cover(line * .5f - std::fabs(dy))) : 0;
                const float shape[3] = {cover(radius - r), std::max(ring, hairs), cover(dot - r)};
                for (int i = 0; i < 3; ++i) pixels[size_t(y) * size * 3 + i * size + x] = uint8_t(std::lround(255 * shape[i]));
            }
        shapes.make(rb, size * 3, size, size, pixels.data());
    }
    const float left = std::round(width * .04f), top = std::round(height * .06f), reach = radius * .84f;
    const auto alpha = [&](float a) { return unsigned(std::lround(255 * a * std::min(1.f, dial.opacity))); };
    const auto quad = [&](int shape, float dx, float dy, uint32_t rgb, float a) {
        const float x = left + std::round(dx), y = top + std::round(dy);
        return bitmaptext::Quad{x, y, x + size, y + size, shape / 3.f, 0, (shape + 1) / 3.f, 1, 0, rgb << 8 | alpha(a)};
    };
    const bitmaptext::Quad quads[] = {
        quad(0, 0, 0, 0x000000, .6f), quad(1, 0, 0, 0xefce83, 1),
        quad(2, reach * dial.x, -reach * dial.z, dial.y > 0 ? 0x7c6a45 : 0xefce83, 1)};   // dim: the lamp is behind
    rb.DrawGlyphs(quads, 3, width, height, shapes.texture, false);
}
}
