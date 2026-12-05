// VideoMemory's texture slots belong to the level: created at level load at the
// level's page sizes, re-uploaded (never re-created) on a room change, freed at
// level shutdown. A one-room level cooked into the perm page creates no room
// slot, and a page over its limit is a FatalError.
// docs/plans/2026-12-04-single-room-levels-use-perm-vram.md
#include <pigsys/pigsys.hp>
#include <gfx/pixelmap.hp>
#include <gfx/vmem.hp>
#include <gfx/display.hp>
#include <gfx/renderer_backend.hp>
#include <hal/halbase.h>
#include <memory/lmalloc.hp>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <new>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace {
int failures = 0;
void check(bool ok, const char* what)
{
    std::printf("%s %s\n", ok ? "PASS" : "FAIL", what);
    if (!ok) ++failures;
}

// Counts texture traffic; every texture gets a distinct non-NULL handle.
struct CountingBackend : RendererBackend
{
    int created = 0, updated = 0, destroyed = 0;
    std::vector<int> widths, heights;
    void SetProjection(float, float, float, float) override {}
    void SetModelView(const Matrix34&) override {}
    void ResetModelView() override {}
    void SetAmbient(float, float, float) override {}
    void SetDirLight(int, float, float, float, float, float, float) override {}
    void SetLightingEnabled(bool) override {}
    void SetFog(float, float, float, float, float) override {}
    void SetFogEnabled(bool) override {}
    void DrawTriangle(const RBVertex&, const RBVertex&, const RBVertex&,
                      float, float, float, const PixelMap*, bool, bool) override {}
    void EndFrame() override {}
    RBTextureHandle CreateTexture(int w, int h, RBTextureFormat, const void*) override
    {
        widths.push_back(w); heights.push_back(h);
        return (RBTextureHandle)(uintptr_t)(++created);
    }
    bool UpdateTextureRGBA8(RBTextureHandle h, int, int, int, int, int, const unsigned char*) override
    {
        if (!h) return false;
        ++updated;
        return true;
    }
    void DestroyTexture(RBTextureHandle h) override { if (h) ++destroyed; }
    void Reset() { created = updated = destroyed = 0; widths.clear(); heights.clear(); }
};

// A room change: Load a small page into the slot, as AssetSlot does.
void LoadPage(PixelMap& slot, int w, int h)
{
    std::vector<uint16> pixels(w * h, 0x7fff);
    slot.Load(pixels.data(), w, h);
}

// Runs `body` in a child; true when the child died (FatalError) rather than returning.
template <class F> bool DiesLoudly(F body)
{
    std::fflush(stdout);
    const pid_t pid = fork();
    if (pid == 0) { body(); _exit(0); }
    int status = 0;
    waitpid(pid, &status, 0);
    return !(WIFEXITED(status) && WEXITSTATUS(status) == 0);
}
}  // namespace

int main()
{
    // VideoMemory keeps its palette maps on HALLmalloc; no HAL runs here, so give it one.
    alignas(16) static char halHeap[1 << 20];
    static LMalloc halLmalloc(halHeap, sizeof halHeap MEMORY_NAMED(COMMA "test HALLmalloc"));
    _HALLmalloc = &halLmalloc;
    CountingBackend backend;
    RendererBackendSetRecorder(&backend);
    // The modern build never touches the Display (only the legacy packed-VRAM
    // build does), so a placeholder reference is enough here.
    alignas(16) static char displayStorage[64];
    VideoMemory videoMemory(*reinterpret_cast<Display*>(displayStorage));
    Display::VRAMWidth = 4096;	// PixelMap::Validate keeps every map inside the VRAM box
    Display::VRAMHeight = 4096;
    VideoMemory::VRAMTransientWidth = 1024;
    VideoMemory::VRAMTransientHeight = 1024;
    VideoMemory::VRAMPermanentWidth = 2048;
    VideoMemory::VRAMPermanentHeight = 2048;
    check(backend.created == 0, "no texture slot exists before a level loads");

    // A multi-room level: SLOT 3, largest room page 512x256, perm page 256x128.
    videoMemory.AllocateRoomSlots(3, 512, 256);
    PixelMap& perm = videoMemory.AllocatePermSlot(256, 128);
    check(backend.created == 4, "multi-room: 3 room slots + 1 perm slot, created at level load");
    check(videoMemory.GetSlotTexturePixelMap(2).GetXSize() == 512 && videoMemory.GetSlotTexturePixelMap(2).GetYSize() == 256,
          "multi-room: room slots take the level's largest room page size");
    check(perm.GetXSize() == 256 && perm.GetYSize() == 128, "perm slot takes the perm page's size");
    backend.Reset();
    for (int change = 0; change < 5; ++change)
        LoadPage(videoMemory.GetSlotTexturePixelMap(change % 3), 128, 64);
    check(backend.created == 0 && backend.destroyed == 0 && backend.updated == 5,
          "multi-room: five room changes upload into existing textures and create none");
    videoMemory.FreeLevelSlots();
    check(backend.destroyed == 4, "level shutdown frees every texture slot");

    // A one-room level cooked into the perm page: SLOT 1, room page 0x0.
    backend.Reset();
    videoMemory.AllocateRoomSlots(1, 0, 0);
    videoMemory.AllocatePermSlot(2048, 768);
    check(backend.created == 1 && backend.widths[0] == 2048 && backend.heights[0] == 768,
          "one-room: only the perm slot is created, at the perm page's size");
    check(DiesLoudly([&] { videoMemory.GetSlotTexturePixelMap(0); }),
          "one-room: asking for a room slot that was not declared is a FatalError");

    // Level switch: the next level gets its own sizes, not the previous level's.
    videoMemory.FreeLevelSlots();
    backend.Reset();
    videoMemory.AllocateRoomSlots(2, 256, 256);
    videoMemory.AllocatePermSlot(64, 64);
    check(backend.created == 3 && videoMemory.GetSlotTexturePixelMap(1).GetXSize() == 256 &&
          videoMemory.GetSlotTexturePixelMap(VideoMemory::PERMANENT_SLOT).GetXSize() == 64,
          "level switch: slots are created again at the new level's sizes");
    videoMemory.FreeLevelSlots();
    videoMemory.AllocateRoomSlots(1, 0, 0);
    videoMemory.AllocatePermSlot(2048, 768);
    check(videoMemory.GetSlotTexturePixelMap(VideoMemory::PERMANENT_SLOT).GetXSize() == 2048,
          "level switch back: the one-room level's perm page again");
    videoMemory.FreeLevelSlots();

    // Limits stay loud.
    check(DiesLoudly([&] { videoMemory.AllocatePermSlot(4096, 2048); }),
          "a perm page over --vram-perm-* is a FatalError");
    check(DiesLoudly([&] { videoMemory.AllocateRoomSlots(1, 2048, 1024); }),
          "a room page over --vram-slot-* is a FatalError");
    VideoMemory::MaxTextureSize = 1024;
    check(DiesLoudly([&] { videoMemory.AllocatePermSlot(2048, 512); }),
          "a page over GL_MAX_TEXTURE_SIZE is a FatalError");
    VideoMemory::MaxTextureSize = 0;

    RendererBackendSetRecorder(nullptr);
    std::printf("%s\n", failures ? "level_texture_slots: FAIL" : "level_texture_slots: PASS");
    return failures ? 1 : 0;
}
