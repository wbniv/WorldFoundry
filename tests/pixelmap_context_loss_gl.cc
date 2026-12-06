// PixelMap textures across a GL context loss. Run on private Xvfb.
//
// A real loss (Android EGL_CONTEXT_LOST) destroys every texture; the engine
// learns of it through ModernRendererBackend::OnSurfaceLost, which bumps
// TextureGeneration(). The level's PixelMaps must re-create their textures
// from their resident pixel buffers on the next bind or update, keep the
// newest UpdateRGBA8 pixels, leave the caller's GL state alone, and never
// pass a pre-loss name to glDeleteTextures (after a loss that name can belong
// to an unrelated new texture). Before the fix the bind used the dead name and
// sampled nothing (finding-your-way docs/plans/2026-10-31-context-loss-tests.md).
// Xlib's `Display` typedef clashes with the engine's Display class (pulled in
// by pixelmap.hp), so the X11 headers come first under another name.
#define Display X11Display
#include <GL/gl.h>
#include <GL/glx.h>
#include <X11/Xlib.h>
#undef Display
#include <gfx/renderer_backend.hp>
#include <gfx/pixelmap.hp>
#include <gfx/texture.hp>
#include <gfx/rmuv.hp>
#include <hal/diskfile.hp>
#include <asset/diskrange.hp>
#include <asset/mipstream.hp>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

extern void ModernBackendSimulateSurfaceLoss();

static void Require(bool ok, const char* what)
{
    if (!ok) { std::fprintf(stderr, "pixelmap_context_loss_gl: %s\n", what); std::exit(1); }
}

static const int W = 4, H = 4;

static GLuint Bound()
{
    GLint name = 0;
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &name);
    return GLuint(name);
}

// The texture's level-0 RGBA bytes, read through a scratch binding.
static std::vector<unsigned char> Read(GLuint name, int w = W, int h = H)
{
    std::vector<unsigned char> out(w * h * 4, 0xEE);
    const GLuint before = Bound();
    glBindTexture(GL_TEXTURE_2D, name);
    glGetTexImage(GL_TEXTURE_2D, 0, GL_RGBA, GL_UNSIGNED_BYTE, out.data());
    glBindTexture(GL_TEXTURE_2D, before);
    return out;
}

// What PixelMap::Load makes of a 1555 source pixel (pixelmap.cc).
static void Expect(std::vector<unsigned char>& rgba, int i, uint16_t p)
{
    rgba[i * 4 + 0] = ((p >> 10) & 0x1f) << 3;
    rgba[i * 4 + 1] = ((p >> 5) & 0x1f) << 3;
    rgba[i * 4 + 2] = (p & 0x1f) << 3;
    rgba[i * 4 + 3] = p == 0x8000 ? 255 : p == 0 ? 0 : (p & 0x8000) ? 128 : 255;
}

static void KillTexture(GLuint name)
{
    // The real thing: the driver's objects die with the context. The engine's
    // own hook only forgets names, so the texture is deleted here as well.
    ModernBackendSimulateSurfaceLoss();
    glDeleteTextures(1, &name);
    Require(!glIsTexture(name), "test setup: the texture survived its deletion");
}

class MemoryDisk : public _DiskFile
{
public:
    std::vector<unsigned char> bytes;
    int reads = 0;
    bool seeked = false;
    MemoryDisk() : _DiskFile("mip-test"), bytes(6144, 0) {
        _currentFilePosition = 2048;
#if DO_ASSERTIONS
        _fileSize = static_cast<int32>(bytes.size());
#endif
    }
    void SeekRandom(int32 position) override {
        Require(position >= 0 && position % 2048 == 0 && position <= int32(bytes.size()), "unaligned mip seek");
        _currentFilePosition = position;
        seeked = true;
    }
    void ReadBytes(void* output, int32 count) override {
        Require(seeked && count > 0 && count % 2048 == 0 && _currentFilePosition + count <= int32(bytes.size()),
                "unaligned or out-of-range mip read");
        std::memcpy(output, bytes.data() + _currentFilePosition, static_cast<size_t>(count));
        _currentFilePosition += count;
        seeked = false;
        ++reads;
    }
};

// A level page with no CPU copy (vmem.cc's slots): Load decodes a strip of rows
// at a time straight into the texture, a loss re-reads the page from its
// source, and the first UpdateRGBA8 gives the page a copy, so a later restore
// keeps the newest frame without reading the source again.
struct CountingSource : PixelMapSource
{
    const uint16_t* pixels = nullptr;
    int w = 0, h = 0, reads = 0;
    void ReloadPixelMap(PixelMap& map, int32 offset, int32 size) override
    {
        Require(offset == 4096 + 20 && size == 18 + w * h * 2, "the source was asked for another page");
        ++reads;
        map.Load(pixels, w, h);
    }
};

static void StaticPage()
{
    const int SW = 1024, SH = 130;          // 256 KiB strips of 64 rows: 64 + 64 + 2
    std::vector<uint16_t> source(SW * SH);
    std::vector<unsigned char> expected(SW * SH * 4);
    for (int i = 0; i < SW * SH; ++i)
    {
        source[i] = uint16_t((i * 0x2B47) ^ (i & 3 ? 0x8000 : 0));
        Expect(expected, i, source[i]);
    }
    CountingSource page;
    page.pixels = source.data(); page.w = SW; page.h = SH;
    PixelMap* map = new PixelMap(PixelMap::MEMORY_VIDEO, SW, SH, false);
    map->Upload();                          // as VideoMemory makes a slot at level load
    const GLuint made = GLuint(uintptr_t(map->GetTextureHandle()));
    map->SetSource(&page, 4096 + 20, 18 + SW * SH * 2);
    map->Load(source.data(), SW, SH);
    const unsigned revision = map->TextureRevision();
    Require(GLuint(uintptr_t(map->GetTextureHandle())) == made, "static page: Load re-created the slot's texture");
    Require(Read(made, SW, SH) == expected, "static page: wrong texels after Load");
    Require(page.reads == 0, "static page: Load read the source");

    KillTexture(made);
    glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST);
    map->SetGLTexture();
    const GLuint second = Bound();
    Require(second && glIsTexture(second) && page.reads == 1, "static page: the loss did not re-read the source once");
    Require(map->TextureRevision() == revision && map->MipSourceValid(),
            "restoring an unchanged page invalidated its mip source");
    Require(Read(second, SW, SH) == expected, "static page: wrong texels after the loss");
    Require(!glIsEnabled(GL_BLEND) && !glIsEnabled(GL_DEPTH_TEST), "static page: the restore changed blend or depth state");

    const unsigned char fire[2 * 4] = {250, 120, 10, 255, 240, 90, 0, 255};
    Require(map->UpdateRGBA8(500, 129, 2, 1, fire), "static page: UpdateRGBA8 failed");
    Require(!map->MipSourceValid() && map->TextureRevision() != revision,
            "updating a page did not invalidate its baked mip source");
    Require(page.reads == 2, "static page: the first update did not read the page into a copy");
    for (int c = 0; c < 8; ++c) expected[(129 * SW + 500) * 4 + c] = fire[c];
    Require(Read(second, SW, SH) == expected, "static page: wrong texels after the update");
    KillTexture(second);
    map->SetGLTexture();
    Require(Read(Bound(), SW, SH) == expected && page.reads == 2,
            "static page: the restore after an update lost the frame or re-read the source");
    delete map;
}

int main()
{
    Require(sizeof(_RMUV) == 48, "unexpected RMUV size");
    unsigned char encodedRMUV[48] = {};
    encodedRMUV[46] = 5; // mip enabled, standalone page 2
    _RMUV decodedRMUV = {};
    std::memcpy(&decodedRMUV, encodedRMUV, sizeof decodedRMUV);
    Require(decodedRMUV.bMipmapped == 1 && decodedRMUV.mipPage == 2 && decodedRMUV.bTranslucent == 0,
            "incorrect RMUV mip flag layout");
    X11Display* dpy = XOpenDisplay(nullptr);
    Require(dpy, "XOpenDisplay failed");
    int attributes[] = {GLX_RGBA, GLX_RED_SIZE, 8, GLX_GREEN_SIZE, 8, GLX_BLUE_SIZE, 8, GLX_DOUBLEBUFFER, None};
    XVisualInfo* visual = glXChooseVisual(dpy, DefaultScreen(dpy), attributes);
    Require(visual, "glXChooseVisual failed");
    XSetWindowAttributes attr = {};
    attr.colormap = XCreateColormap(dpy, RootWindow(dpy, visual->screen), visual->visual, AllocNone);
    Window win = XCreateWindow(dpy, RootWindow(dpy, visual->screen), 0, 0, 16, 16, 0,
                               visual->depth, InputOutput, visual->visual, CWColormap, &attr);
    XMapWindow(dpy, win); XSync(dpy, False);
    GLXContext context = glXCreateContext(dpy, visual, nullptr, GL_TRUE);
    Require(context && glXMakeCurrent(dpy, win, context), "GL context setup failed");

    RendererBackend& backend = RendererBackendGet();
    uint16_t source[W * H];
    std::vector<unsigned char> expected(W * H * 4);
    for (int i = 0; i < W * H; ++i)
    {
        source[i] = uint16_t((i * 0x0843) ^ (i & 1 ? 0x8000 : 0));
        Expect(expected, i, source[i]);
    }

    PixelMap* map = new PixelMap(PixelMap::MEMORY_VIDEO, W, H);
    map->Load(source, W, H);
    const GLuint first = GLuint(uintptr_t(map->GetTextureHandle()));
    Require(first && glIsTexture(first), "no texture after Load");
    Require(Read(first) == expected, "wrong texels after Load");
    // Uploading a chain must preserve the caller's binding and unpack state.
    // Check the level contents as well as the sampler so an allocated but
    // uninitialized level cannot pass this test.
    GLuint sentinel = 0;
    glGenTextures(1, &sentinel);
    glBindTexture(GL_TEXTURE_2D, sentinel);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    const unsigned char mip[] = {
        255, 0, 0, 255,   0, 255, 0, 255,
        0, 0, 255, 255,   255, 255, 0, 255
    };
    RBTextureHandle handle = map->GetTextureHandle();
    Require(backend.UploadTextureMipRGBA8(handle, 1, 2, 2, mip), "mip upload failed");
    Require(Bound() == sentinel, "mip upload changed binding");
    GLint unpack = 0;
    glGetIntegerv(GL_UNPACK_ALIGNMENT, &unpack);
    Require(unpack == 1, "mip upload changed unpack alignment");
    Require(backend.SetTextureMipFiltering(handle, 1, true), "mip filtering failed");
    Require(Bound() == sentinel, "mip filtering changed binding");
    glBindTexture(GL_TEXTURE_2D, first);
    unsigned char mipRead[sizeof mip] = {};
    glGetTexImage(GL_TEXTURE_2D, 1, GL_RGBA, GL_UNSIGNED_BYTE, mipRead);
    for (size_t i = 0; i < sizeof mip; ++i)
        Require(mipRead[i] == mip[i], "wrong mip texels");
    GLint minFilter = 0, maxLevel = 0;
    glGetTexParameteriv(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, &minFilter);
    glGetTexParameteriv(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, &maxLevel);
    Require(minFilter == GL_LINEAR_MIPMAP_LINEAR && maxLevel == 1, "wrong mip sampler");
    glBindTexture(GL_TEXTURE_2D, sentinel);
    Require(backend.SetTextureMipFiltering(handle, 1, false), "disabling mip filtering failed");
    Require(Bound() == sentinel, "disabling mip filtering changed binding");
    glDeleteTextures(1, &sentinel);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);

    const uint16_t mip555[] = {0x7c00, 0x03e0, 0x001f, 0x8000};
    unsigned char mipTga[18 + sizeof mip555] = {};
    mipTga[2] = 2;
    mipTga[12] = 2;
    mipTga[14] = 2;
    mipTga[16] = 16;
    for (size_t i = 0; i < 4; ++i) {
        mipTga[18 + i * 2] = mip555[i] & 0xff;
        mipTga[19 + i * 2] = mip555[i] >> 8;
    }
    PixelMap restored(PixelMap::MEMORY_VIDEO, W, H);
    restored.Load(source, W, H);
    MemoryDisk disk;
    {
        MemoryDisk packed;
        unsigned char* p = packed.bytes.data() + 2048;
        std::memcpy(p, "PERM", 4);
        MipWriteLE32(p + 4, 104);
        std::memcpy(p + 8, "ASS\0", 4);
        MipWriteLE32(p + 12, 8);
        MipWriteLE32(p + 16, 0x1ffffff);
        MipWriteLE32(p + 20, 0x12345678);
        std::memcpy(p + 24, "ASS\0", 4);
        MipWriteLE32(p + 28, 8);
        MipWriteLE32(p + 32, 0x1fffd01);
        MipWriteLE32(p + 36, 0xaabbccdd);
        std::memcpy(p + 40, "ASS\0", 4);
        MipWriteLE32(p + 44, 64);
        MipWriteLE32(p + 48, 0x5ffffff);
        std::memcpy(p + 52, "rmuv", 4);
        MipWriteLE32(p + 56, 52);
        MipWriteLE32(p + 60, 1);
        p[110] = 3; // mipmapped standalone page 1
        CompactMipAssets compact;
        Require(ReadCompactMipAssets(packed, 2048, 2048, compact), "compact mip stream read failed");
        Require(compact.hasMipLevels && compact.offsets.size() == 3 && compact.bytes.size() == 108,
                "compact mip stream has incorrect entries");
        Require(MipReadLE32(compact.bytes.data() + 12) == 0x12345678 &&
                MipReadLE32(compact.bytes.data() + 28) == 2084 &&
                MipReadLE32(compact.bytes.data() + 32) == 4,
                "compact mip stream has incorrect payload or descriptor");
        p[110] = 0;
        Require(ReadCompactMipAssets(packed, 2048, 2048, compact) &&
                !compact.hasMipLevels && compact.bytes.size() == 104,
                "unmarked asset ID was mistaken for a mip level");
        p[110] = 3;
        MipWriteLE32(p + 28, 4096);
        Require(!ReadCompactMipAssets(packed, 2048, 2048, compact), "accepted a truncated mip asset");
    }
    for (size_t i = 0; i < disk.bytes.size(); ++i)
        disk.bytes[i] = static_cast<unsigned char>(i % 251);
    std::vector<unsigned char> diskSlice(4100);
    Require(ReadAlignedFileRange(disk, 9, diskSlice.data(), diskSlice.size()), "unaligned disk range failed");
    Require(disk.FilePos() == 2048 &&
            std::memcmp(diskSlice.data(), disk.bytes.data() + 9, diskSlice.size()) == 0,
            "disk range returned incorrect bytes or changed file position");
    Require(!ReadAlignedFileRange(disk, -1, diskSlice.data(), diskSlice.size()), "accepted negative disk range");
    Require(ReadAlignedFileRange(disk, 2048, diskSlice.data(), 2048, false) && disk.FilePos() == 4096,
            "sequential disk range needlessly restored the previous position");
    disk.SeekRandom(2048);
    disk.reads = 0;
    const int mipOffset = 2030; // header and texels cross a sector boundary
    std::memcpy(disk.bytes.data() + mipOffset, mipTga, sizeof mipTga);
    Require(RestoreTextureMip(disk, mipOffset, sizeof mipTga, restored, 1), "disk mip restore failed");
    Require(disk.FilePos() == 2048 && disk.reads == 2, "disk mip restore did not preserve position");
    Require(restored.UploadedMipLevels() == 1, "disk mip restore omitted level");
    Require(!RestoreTextureMip(disk, -1, sizeof mipTga, restored, 1), "accepted invalid disk offset");
    Require(!map->SetMipFiltering(1, true), "enabled an incomplete chain");
    Require(!map->UploadMipLevel(mip555, 2, 1, 1), "accepted an out-of-order mip");
    Require(!map->UploadMipLevel(mip555, 1, 1, 1), "accepted wrong mip dimensions");
    Require(!LoadTextureMip(mipTga, sizeof mipTga - 1, *map, 1), "accepted truncated mip TGA");
    Require(LoadTextureMip(mipTga, sizeof mipTga, *map, 1), "TGA mip upload failed");
    Require(map->SetMipFiltering(1, true), "PixelMap mip filtering failed");
    glBindTexture(GL_TEXTURE_2D, first);
    glGetTexImage(GL_TEXTURE_2D, 1, GL_RGBA, GL_UNSIGNED_BYTE, mipRead);
    std::vector<unsigned char> expectedMip(sizeof mipRead);
    for (int i = 0; i < 4; ++i) Expect(expectedMip, i, mip555[i]);
    for (size_t i = 0; i < sizeof mipRead; ++i)
        Require(mipRead[i] == expectedMip[i], "wrong converted mip texels");
    glBindTexture(GL_TEXTURE_2D, GLuint(uintptr_t(restored.GetTextureHandle())));
    glGetTexImage(GL_TEXTURE_2D, 1, GL_RGBA, GL_UNSIGNED_BYTE, mipRead);
    for (size_t i = 0; i < sizeof mipRead; ++i)
        Require(mipRead[i] == expectedMip[i], "wrong mip texels after disk restore");
    Require(map->UpdateRGBA8(0, 0, 1, 1, expected.data()), "mip invalidating update failed");
    Require(!map->MipSourceValid(), "update did not invalidate mip source");
    glBindTexture(GL_TEXTURE_2D, first);
    glGetTexParameteriv(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, &maxLevel);
    Require(maxLevel == 0, "update left stale mip filtering enabled");
    Require(!map->SetMipFiltering(1, true), "update retained a stale mip chain");
    const unsigned generation = backend.TextureGeneration();
    Require(generation != 0, "the GL backend reports no texture generation");

    // 1. No loss: binding keeps the same name (the normal path is unchanged).
    map->SetGLTexture();
    Require(Bound() == first && GLuint(uintptr_t(map->GetTextureHandle())) == first,
            "the handle changed without a context loss");

    // 2. Loss, then an unrelated texture that may reuse the dead name.
    Require(map->UploadMipLevel(mip555, 1, 2, 2), "mip upload before loss failed");
    Require(map->SetMipFiltering(1, true), "mip enable before loss failed");
    KillTexture(first);
    Require(backend.TextureGeneration() != generation, "OnSurfaceLost did not bump the generation");
    GLuint unrelated = 0;
    glGenTextures(1, &unrelated);
    glBindTexture(GL_TEXTURE_2D, unrelated);
    unsigned char marker[4] = {1, 2, 3, 4};
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, marker);
    glBindTexture(GL_TEXTURE_2D, 0);

    // 3. The next bind re-creates the texture from the resident buffer and
    //    leaves blend and depth as the draw had set them.
    glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST);
    map->SetGLTexture();
    const GLuint second = Bound();
    Require(second && second != unrelated && glIsTexture(second), "no live texture bound after the loss");
    Require(GLuint(uintptr_t(map->GetTextureHandle())) == second, "the handle is not the bound texture");
    Require(Read(second) == expected, "wrong texels after the loss");
    Require(!map->MipSourceValid(), "context loss forgot mip source invalidation");
    Require(!map->SetMipFiltering(1, true), "context loss retained a stale mip chain");
    Require(!glIsEnabled(GL_BLEND) && !glIsEnabled(GL_DEPTH_TEST), "the restore changed blend or depth state");
    Require(glIsTexture(unrelated), "the restore deleted an unrelated texture");

    // 4. An update straight after a loss (the brazier fire writes every frame)
    //    lands in a re-created texture with every earlier pixel kept.
    KillTexture(second);
    const unsigned char fire[4] = {250, 120, 10, 255};
    Require(map->UpdateRGBA8(1, 2, 1, 1, fire), "UpdateRGBA8 failed after the loss");
    const GLuint third = GLuint(uintptr_t(map->GetTextureHandle()));
    // (GL may hand the freed name out again, so only liveness and texels count.)
    Require(third && glIsTexture(third), "UpdateRGBA8 did not re-create the texture");
    for (int c = 0; c < 4; ++c) expected[(2 * W + 1) * 4 + c] = fire[c];
    Require(Read(third) == expected, "wrong texels after an update across the loss");

    // 5. A reload after a loss must not delete the dead name either.
    KillTexture(third);
    GLuint reused = 0;
    glGenTextures(1, &reused);              // glIsTexture is false until a name is first bound
    glBindTexture(GL_TEXTURE_2D, reused);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, marker);
    glBindTexture(GL_TEXTURE_2D, 0);
    map->Load(source, W, H);
    Require(map->MipSourceValid(), "base reload did not reset mip source validity");
    Require(glIsTexture(reused), "Load deleted a texture it did not own");

    // 6. Destruction after a loss must not delete whatever reuses the name.
    const GLuint fourth = GLuint(uintptr_t(map->GetTextureHandle()));
    KillTexture(fourth);
    GLuint later = 0;
    glGenTextures(1, &later);
    glBindTexture(GL_TEXTURE_2D, later);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, marker);
    delete map;
    Require(glIsTexture(later), "~PixelMap deleted a texture it did not own");
    StaticPage();
    Require(glGetError() == GL_NO_ERROR, "GL error");
    std::puts("pixelmap_context_loss_gl: ok");
    return 0;
}
