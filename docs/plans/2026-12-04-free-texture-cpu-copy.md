# Engine: free each texture page's CPU copy after upload

**Status (2026‑12‑17): `e3ad88eb4` was merged into `2026-new-level` with the perm-page work (`55c6b179e`, 2026‑12‑05); step 3 is not recorded as run.** Earlier: verification steps 1 and 2 PASS 2026‑12‑05; the diff was past the ~100-line stop and waited for Will (see [Simulated PR](#simulated-pr)).** It was reviewed as a plan first. It is a follow-up to [one-room levels use the perm page](2026-12-04-single-room-levels-use-perm-vram.md). That plan's work is on the local branch `perm-vram`, in the worktree `.worktrees/perm-vram`, not yet pushed, with its Simulated PR waiting for Will's review. This change is a separate commit on top, so that review stays as it is.

Will, 2026‑12‑04: "any reason not to free after upload?" and "so you recommend we do?" Answer: yes, with the stricter cast1 budget.

There is no visible surface, so there are no mockups. What changes is memory.

## Why

cast1 was measured on 2026‑12‑04 (job J‑5b7a652fb450, record `docs/diagnostics/perm-vram-cast1-2026-12-04/` on branch `perm-vram`). Each 2048 × 2048 page took **32 MiB** off `MemAvailable`: 16 MiB of GPU texture and 16 MiB of CPU copy. That gives two possible budgets:

| Counting | cast1 ceiling | Per-level budget (half) | Gompa's 2048² page today | After this change |
|---|---|---|---|---|
| PSS only (no texture memory) | 128 MiB | 64 MiB | 32 MiB, fits | 16 MiB |
| Texture memory too (as `dumpsys` and `MemAvailable` show) | 32 MiB | 16 MiB | 32 MiB, **does not fit** | **16 MiB, fits** |

Memory is cast1's tight resource, and `MemAvailable` is what really runs out. So the plan takes the stricter row. That row only works if a page stops costing twice.

## What keeps the copy today

`PixelMap` (`wfsource/source/gfx/pixelmap.{hp,cc}`) allocates `_pixelBuffer` (`w × h × 4` bytes) in its constructor and frees it only in its destructor. Three things use it:

1. **GL context loss.** On Android the EGL context can be lost, and every texture with it. `PixelMap::RestoreTextureAfterContextLoss` re-creates each texture mid-frame from `_pixelBuffer`. This is the one real reason for the copy.
2. **Textures updated by code.** `UpdateRGBA8` writes rows into `_pixelBuffer` and uploads them, for example a fire drawn at run time. The copy holds the newest frame for a restore.
3. **Loading.** `LoadTexture` decodes a page into `_pixelBuffer`, then `PixelMap::Load` uploads it. This only needs a temporary buffer.

## Change

```mermaid
flowchart LR
  D["level file<br/>(perm or room page)"] --> T["decode a strip of rows<br/>into a 256 KiB buffer"]
  T --> U["upload the strip into the slot's<br/>texture (preallocated at level load)"]
  U --> F["next strip reuses the buffer"]
  L["GL context lost"] --> R["re-read the page<br/>from the level file"]
  R --> T
  C["texture updated by code<br/>(UpdateRGBA8)"] --> K["keeps its CPU copy<br/>(content is not in the file)"]
```

- **Static pages** (every cooked perm and room page) decode a strip of rows at a time into one fixed 256 KiB buffer and upload each strip into the slot's texture (`glTexSubImage2D`). The slot never has a page-sized CPU buffer and keeps only its GPU texture. A slot remembers where its page came from: the level file, its offset, and the page's chunk within it.
- **Context loss**: a slot without a CPU copy restores by re-reading its page from the level file. It goes through the same path `AssetManager` uses at level and room load, then uploads. That is slower than a memory copy, but loss is rare (a Dream starts with a fresh context), and the restore happens at most once per page per loss.
- **Textures updated by code** keep a copy. The fire writes into a material's page, which is an ordinary level slot, so the flag cannot be set when the slot is made: the first `UpdateRGBA8` on a page without a copy allocates one and reads the page into it from the level file. From then on today's restore path applies to that page.
- **Room changes** reuse the same strip buffer, so a room change allocates nothing, as the perm-VRAM plan requires.
- **Metal (iOS, macOS)** keeps the copy: its `CreateTexture` needs pixels, there is no context loss there, and that path cannot be built or tested here.

**Changed in implementation, 2026‑12‑04:** the review draft had one shared decode buffer, sized to the largest page and kept from level load to level shutdown. Rejected: for a level whose only page is the perm page (Gompa) that buffer is the same 16 MiB the change sets out to free, so cast1 would still pay 32 MiB a page. A fixed 256 KiB strip buffer (64 rows of a 1024-wide page, 8 rows at 8192) frees it and still allocates nothing on a room change.

```mermaid
sequenceDiagram
  participant G as GL backend
  participant P as PixelMap (static page)
  participant A as AssetManager
  participant F as level file
  G->>P: generation changed (context lost)
  P->>A: restore page (file, offset, chunk)
  A->>F: read the page
  A->>P: LoadTexture: decode and upload, a strip at a time
  P->>G: CreateTexture at the slot's size
  Note over P: the buffer is reused, nothing kept
```

## Budget rule after the change

- **Per-level budget:** 16 MiB of texture memory on cast1 (half of the 32 MiB ceiling, counting texture memory). Each page now costs only its GPU texture.
- **Gompa:** one 2048 × 2048 perm page = 16 MiB. It fits.
- **Checks:** the perm-VRAM plan's rule (textile-rs warns, a test fails) uses this figure. The engine still fails loudly if a level's pages go over the device's limits.
- **The new default:** as Will asked, cast1's measured limits become the new default: `GL_MAX_TEXTURE_SIZE` 16383 (power-of-two pages up to 8192) and this budget. That lives in the perm-VRAM plan's defaults step, not here.

## Risk

- **A restore that reads the file mid-frame takes longer.** It only happens after a context loss, which today already re-uploads every texture. Desktop can force a loss with `WF_STATIC_MESH_TEST=loss:N`, and the test uses that.
- **A path that reads `_pixelBuffer` after upload** (a debug dump, `ClearSlot` under `DESIGNER_CHEATS`, or a screenshot). Grep for every reader first. Any one found either moves to the GPU (`glReadPixels`) or is marked as needing the copy.
- **Palettes and indexed textures** (the yak coats, the Discus) use palette pages. Those stay small and keep their copies.

## Size

About 30–60 lines in `pixelmap.{hp,cc}`, `assslot.cc` and `assets.cc`, plus the test. The perm-VRAM plan's Simulated PR rule applies: this plan gets its own Simulated PR section with the full diff inline. If the diff passes about 100 lines, stop and explain.

## Phases

```mermaid
flowchart LR
  P0["0. Review"] --> P1["1. Find every<br/>_pixelBuffer reader"]
  P1 --> P2["2. Temporary decode buffer;<br/>free after upload"]
  P2 --> P3["3. Restore from the<br/>level file on loss"]
  P3 --> P4["4. Tests; cast1 probe re-run"]
```

1. ~~**Readers.** List every use of `_pixelBuffer` and `UpdateRGBA8`, and record which textures must keep a copy.~~ **Done 2026‑12‑04:** only `pixelmap.{hp,hpi,cc}` touch `_pixelBuffer` (constructor, destructor, `Validate`, `Load`, `Upload`, `UpdateRGBA8`, the restore). `VideoMemory::ClearSlot` calls `PixelMap::Clear`, which is empty; no screenshot or debug dump reads it. The one writer by code is `Material::UpdateTextureRGBA8` → `PixelMap::UpdateRGBA8` (the Doom fire, `doom_fire.cc`), and it writes into an ordinary level page, so that page gets its copy on the first update.
2. **Free after upload.** Level slots are made with no CPU copy; `Load` decodes through the strip buffer. Each slot remembers its page's source.
3. **Restore.** `RestoreTextureAfterContextLoss` reads the page back through `AssetManager` when a map has no copy.
4. **Tests and device.**
   - Desktop: force a context loss with `WF_STATIC_MESH_TEST=loss:N` in a one-room level and a multi-room level, and compare named test colours before and after.
   - Desktop: a fire level (`UpdateRGBA8`) shows its newest frame after a loss.
   - cast1: re-run `gl-vram-probe` and confirm each 2048² page now costs about 16 MiB of `MemAvailable`.

## Verification

1. The engine's tests in the Linux container: the context-loss restores pass in the one-room, multi-room and code-updated cases.

    **PASS, 2026‑12‑05** (Debug + ASan dev build of `b958fc121`, with the `Drain` fix, `-g1` to save disk; worktree container). `pixelmap_context_loss_gl` with `ASAN_OPTIONS=detect_leaks=0`:

    ```
    pixelmap_context_loss rc=0
    backend_factory.cc:274:55: runtime error: member access within null pointer of type 'struct LMalloc'
    backend_factory.cc:274:55: runtime error: reference binding to null pointer of type 'struct Memory'
    pixelmap_context_loss_gl: ok
    level_texture_slots rc=0
    13
    level_texture_slots: PASS
    pixelmap_context_loss with leak check rc=1
    pixelmap_context_loss_gl: ok
    Direct leak of 640 byte(s) in 1 object(s) allocated from:
    ```

    The UBSan lines and the leak are the test harness, not this change: it never starts the HAL, so `HALLmalloc` is null when `RendererBackendGet` builds its `CompositingBackend`, and the 640 bytes are `XGetVisualInfo` from the test's own `glXChooseVisual`. With leak detection on, the test still prints `ok` and exits 1 only for that leak.

    Desktop levels (old cooks), `build-docker/losstest/run.sh`: each level run twice with no loss and once with `WF_STATIC_MESH_TEST=loss:20`, frame 50 captured:

    ```
    monastery_village none: rc=0 PixelMap::Load=4 asan=0 fatal=0 png=yes
    monastery_village none2: rc=0 PixelMap::Load=4 asan=0 fatal=0 png=yes
    monastery_village loss:20: rc=0 PixelMap::Load=6 asan=0 fatal=0 png=yes
    monastery_village: frame 50, none vs none2: 306676 differing pixels of 307200, bbox (0, 0, 640, 480)
    monastery_village: frame 50, none vs loss20: 307072 differing pixels of 307200, bbox (0, 0, 640, 480)
    monastery_village: near-black pixels none=0 loss20=0
    moon_site01 none: rc=0 PixelMap::Load=4 asan=0 fatal=0 png=yes
    moon_site01 none2: rc=0 PixelMap::Load=4 asan=0 fatal=0 png=yes
    moon_site01 loss:20: rc=0 PixelMap::Load=6 asan=0 fatal=0 png=yes
    moon_site01: frame 50, none vs none2: 0 differing pixels of 307200, bbox None
    moon_site01: frame 50, none vs loss20: 0 differing pixels of 307200, bbox None
    moon_site01: near-black pixels none=120915 loss20=120915
    ```

    - **Moon (multi-room):** deterministic, and the frame after the loss is pixel-identical to the frame with no loss, though both of its pages were read again from the file (6 loads against 4).
    - **Gompa (one room):** re-read both pages, no `Drain` assertion, no sanitizer report. Its camera moves, so two runs with no loss already differ almost everywhere and a pixel comparison proves nothing; the frame after the loss shows the whole scene textured (sky, buildings, clock face, flags), checked by eye on a side-by-side of the three captures.
    - **Lava lamp:** draws no level texture after the loss, so it re-reads nothing and is not evidence.
    - **Code-updated page:** the unit test only; no level in this tree calls `doom-fire-frame`.
    - Before the `Drain` fix the same Gompa run ended rc 255: `LMalloc::Free` asserted `mem < _endMemory` in `Drain` ← `FlushTranslucency` ← `RenderCamera::RenderEnd`.

    **Correction to the 2026‑12‑04 entry:** it said the first rebuild was "killed from outside and its build tree deleted". Wrong. I had deleted my own tree, and that rebuild (and one more) ran in the main checkout, not the worktree: a `cd <worktree> && (watcher) &` put the `cd` in the background, so `scripts/in-linux-container.sh` ran from the main checkout. Those two runs refreshed `build-docker/wf-game-dev/src` there from the main checkout's own sources and set `CMAKE_C(XX)_FLAGS_DEBUG=-g1` in its `CMakeCache.txt`; both flags are put back to CMake's default `-g`, and that tree's `wf_game` (2026‑12‑04 21:04) was never relinked. Its next build recompiles the objects built with `-g1`.

    **The re-read and the level file's position.** `ReloadPixelMap` seeks the level's `_DiskFile`. A restore reads only a page that has a source, and a page gets its source in `AssetSlot`'s constructor, inside `LoadPermanents` or `LoadRoomSlot`. Every sequential read of a level (`LoadLevelData`'s `SeekForward`s, `level.cc` lines 1954–1995) runs in the `Level` constructor before `LoadPermanents` (line 841, after `LoadLevelData` at 757), and nothing reads `_levelFile` after it in the constructor. `LoadRoomSlot` seeks at random and reads before it builds the `AssetSlot`, and it draws nothing in between. The next level starts with `SeekRandom` (`game.cc` 346) after the old level is gone (`assert(!_curLevel)` before `new Level`), and its slots have no source until its own `LoadPermanents`. So no restore can fall between a seek and its read, and the reload needs no save and restore of the position.
2. `gl-vram-probe` on cast1: about 16 MiB of `MemAvailable` per 2048² page (was 32). Raw output is kept next to the first run's.

    **PASS, 2026‑12‑05**, coordinator job `J‑4b4f019c18e8` on cast1 (WF Native Tests package, not the Clocks app). Raw output: [`gl-vram-probe-nocopy-2026-12-05.txt`](../diagnostics/perm-vram-cast1-2026-12-04/gl-vram-probe-nocopy-2026-12-05.txt).

    ```
    nocopy: edge=2048 mib_each=16 (GPU only) strip_rows=32 baseline_pss_kb=19783 avail_kb=491528
    nocopy: n=1 error=GL_NO_ERROR pss_kb=28474 (+8691) avail_kb=471928 (-19600)
    nocopy: n=2 error=GL_NO_ERROR pss_kb=28499 (+8716) avail_kb=459352 (-32176)
    nocopy: n=3 error=GL_NO_ERROR pss_kb=28499 (+8716) avail_kb=446768 (-44760)
    nocopy: n=4 error=GL_NO_ERROR pss_kb=28503 (+8720) avail_kb=430144 (-61384)
    nocopy: pages=4 avail_kib_per_page=15346
    page: n=1 error=GL_NO_ERROR pss_kb=44931 (+16428) rss_kb=97312 avail_kb=401996
    page: n=2 error=GL_NO_ERROR pss_kb=61327 (+32824) rss_kb=113708 avail_kb=420488
    page: n=3 error=GL_NO_ERROR pss_kb=77715 (+49212) rss_kb=130096 avail_kb=387476
    page: n=4 error=GL_NO_ERROR pss_kb=94111 (+65608) rss_kb=146492 avail_kb=354464
    ```

    | Per 2048 × 2048 page | With the CPU copy (2026‑12‑04) | No copy (2026‑12‑05) |
    |---|---|---|
    | smaps PSS | +16.4 MiB | +8.5 MiB once at the first page, then +25 kB and +4 kB (flat) |
    | MemAvailable | −32 MiB | −15.0 MiB (mean of four: 19.1, 12.3, 12.3, 16.2) |

    The first page's 8.5 MiB of PSS is not per page: it does not repeat, and the probe's own strip is 256 KiB, so it is the driver's first-texture setup. This run's copy pass, after the no-copy pass, repeats the old +16.4 MiB PSS a page; its MemAvailable column is noisy (it rose at page 2), because the no-copy pages were just freed. After the job cast1 still had the Clocks Dream selected and running, with Clock = `monastery_village` (`task chromecast:screensaver-list`).

    **Strip upload time** (Will: "how long does the 256 KiB strip upload take?"). Same run, a 2048 × 2048 page, each measurement ending with a sampled draw and `glFinish`, median of five:

    ```
    timing: page=2048x2048 strip_rows=32 strips=64 error=GL_NO_ERROR load_strips_ms=35.38 load_whole_ms=16.30 restore_strips_ms=34.43 restore_whole_ms=16.74 (median of 5; a sampled draw and glFinish included)
    timing: samples load_strips=35.4,32.6,34.3,44.3,44.5 load_whole=14.8,14.8,22.5,17.4,16.3
    ```

    | Path | 64 strips of 256 KiB | One whole upload | Extra |
    |---|---|---|---|
    | Level load and room change (into the slot's existing texture) | 35.4 ms | 16.3 ms | +19 ms (2.2×) |
    | Restore after a context loss (new texture, then the page) | 34.4 ms | 16.7 ms | +18 ms (2.1×) |

    That is about 0.3 ms per `glTexSubImage2D` call on the Mali‑G31. It is GL time only: the 1555-to-RGBA8 decode is the same work either way, and the restore also reads the page from the file. **Proposal, not made:** a larger strip. At about 0.3 ms a call, 1 MiB (128 rows of a 2048-wide page, 16 calls) should cost about 16 + 5 ≈ 21 ms a page, and 2 MiB (8 calls) about 19 ms, for 1–2 MiB of static buffer instead of 256 KiB. It is a one-line change (`strip[256 * 1024]`); the estimate wants the probe rerun at that size first. A room change already uploading 16 MiB in one frame costs a frame either way; level load and a restore happen once per page.
3. Gompa and every clock on cast1, after a forced level switch from the chooser 10 times: no `FatalError`, and PSS and fps recorded.

## Files

- `wfsource/source/gfx/pixelmap.{hp,cc}`: free after upload, keep-copy flag, restore from the source.
- `wfsource/source/gfx/vmem.cc`: level slots are made with no CPU copy.
- `wfsource/source/asset/assslot.cc`, `assets.cc`: each page's source (offset and size in the level file); the read-back used by the restore.
- The engine's tests, and `gl-vram-probe` (from the perm-VRAM work).

## Simulated PR

**Status:** the diff below is the real one, commit `e3ad88eb4` on branch `perm-vram` (`.worktrees/perm-vram`), restricted to the engine. It is **131 changed lines (103 added, 28 removed), about 109 of them code**, which is past this plan's ~100-line stop. Nothing is pushed. Reported for review rather than trimmed further.

**Title:** Level texture pages keep no CPU copy; a context loss re-reads them from the level file.

**Why it is bigger than 30–60 lines:**
- **The page's source has to travel** from the room stream to the slot: `AssetSlot` gets the page source and the stream's file offset (+7/−3 across `assslot.{hp,cc}` and the two `AssetSlot` calls), and `AssetManager` re-reads a page from whole sectors (+17).
- **The interface** (`PixelMapSource`, `SetSource`, the `keepPixels` flag, three members): +17 in `pixelmap.hp`.
- **Strip decoding in `Load`**, restore from the source, and the copy made on a page's first `UpdateRGBA8`: about +30/−12 in `pixelmap.cc`.
- **A fix the change exposed (+6/−4, `backend_factory.cc`).** `CompositingBackend::Drain` draws the queued translucent triangles; a draw can now restore a texture, the restore's upload goes through `UpdateTextureRGBA8`, which drains first, and that nested `Drain` freed the queue under the outer loop. Found by the Gompa run below: `LMalloc::Free` asserted `mem < _endMemory` from `Drain`, called from `FlushTranslucency` in `RenderCamera::RenderEnd`. `Drain` now takes the queue before it draws. Verified 2026‑12‑05: the same Gompa run completes.
- **Metal keeps its copy** (`vmem.cc`, +7/−2): its `CreateTexture` needs pixels and that path cannot be built here.

**Effect per target.**

| Target | Effect |
|---|---|
| Desktop (Linux GL) | Level pages keep no CPU copy. Unit tests pass; the moon is pixel-identical after a forced loss, and Gompa shows its textures after one. |
| cast1 (Android GL ES) | Measured with the probe: a 2048 × 2048 page costs 15.0 MiB of `MemAvailable` and no PSS, against 32 MiB and 16.4 MiB with its copy. A page upload takes 35 ms in strips against 16 ms whole. The engine itself on cast1 (verification step 3) is not run. |
| Tablet, Pixel | Same code path as cast1. Offline and unmeasured. |
| iOS, macOS (Metal) | None: slots keep their copy. |

**Tests** (`tests/pixelmap_context_loss_gl.cc`, +60/−2, not inlined): a 1024 × 130 page with no copy is loaded in three strips (64 + 64 + 2 rows) into the texture made at slot creation; after a real loss the next bind re-reads the source exactly once, with blend and depth state kept; the first `UpdateRGBA8` reads the page into a new copy, and a later loss restores the updated texels without reading the source again.

```diff
diff --git a/wfsource/source/asset/assets.cc b/wfsource/source/asset/assets.cc
index 5827aafa6..e0e47a47e 100755
--- a/wfsource/source/asset/assets.cc
+++ b/wfsource/source/asset/assets.cc
@@ -26,6 +26,7 @@
 #include <cpplib/libstrm.hp>
 #include "assets.hp"
 #include "assslot.hp"
+#include <gfx/texture.hp>
 #include <gfx/static_mesh.hp>
 
 //=============================================================================
@@ -163,7 +164,8 @@ AssetManager::LoadPermanents()
 	binistream roomStream((void*)(((char*)streamBuffer)+sizeof(CHUNKHDR)),chdr.size);
 
 	// PERM memory is at offset 0 (constant, independent of the room-slot count).
-	_assets[PERM_SLOT_INDEX] = new (_memory) AssetSlot(PERM_SLOT_INDEX, AssetManager::ROOM_PERM_INDEX,roomStream, maxAsset, (void*)&_assetMemory[0],_cbPermMemory,_videoMemory);
+	_assets[PERM_SLOT_INDEX] = new (_memory) AssetSlot(PERM_SLOT_INDEX, AssetManager::ROOM_PERM_INDEX,roomStream, maxAsset, (void*)&_assetMemory[0],_cbPermMemory,_videoMemory,
+		*this, _levelTOC.GetTOCEntry(TOC_PERM_INDEX)._offsetInDiskFile + int32(sizeof(CHUNKHDR)));
 	assert(ValidPtr(_assets[PERM_SLOT_INDEX]));
 	HALLmalloc.Free(streamBuffer,_levelTOC.GetTOCEntry(TOC_PERM_INDEX)._size);
 }
@@ -220,7 +222,8 @@ AssetManager::LoadRoomSlot(int roomIndex, int slotNum)
 	binistream roomStream((void*)(((char*)streamBuffer)+sizeof(CHUNKHDR)),chdr.size);
 
 	// Room slots stream in AFTER the perm block: offset cbPerm + slotNum × cbRoom.
-	_assets[slotNum] = new (_memory) AssetSlot(slotNum, roomIndex,roomStream, maxAsset, (void*)&_assetMemory[_cbPermMemory + _cbRoomMemory*slotNum],_cbRoomMemory,_videoMemory);
+	_assets[slotNum] = new (_memory) AssetSlot(slotNum, roomIndex,roomStream, maxAsset, (void*)&_assetMemory[_cbPermMemory + _cbRoomMemory*slotNum],_cbRoomMemory,_videoMemory,
+		*this, entry._offsetInDiskFile + int32(sizeof(CHUNKHDR)));
 	assert(ValidPtr(_assets[slotNum]));
 	HALLmalloc.Free(streamBuffer);
 	StaticMeshAtlasChanged();	// this room's textures now occupy the slot's VRAM: baked UVs may be stale
@@ -228,6 +231,24 @@ AssetManager::LoadRoomSlot(int roomIndex, int slotNum)
 
 //==============================================================================
 
+void
+AssetManager::ReloadPixelMap(PixelMap& map, int32 offset, int32 size)
+{
+	// Whole sectors, as LoadRoomSlot reads; heap, as it runs mid-frame. Starting
+	// 4 bytes early keeps LoadTexture's 2-byte alignment shift in the buffer.
+	const int32 sector = DiskFileCD::_SECTOR_SIZE;
+	const int32 start = (offset - 4) / sector * sector;
+	const int32 span = (offset + size - start + sector - 1) / sector * sector;
+	char* buffer = new char[span];
+	_diskFile.SeekRandom(start);
+	_diskFile.ReadBytes(buffer, span);
+	binistream page(buffer + (offset - start), size);
+	LoadTexture(page, map);
+	delete [] buffer;
+}
+
+//==============================================================================
+
 void
 AssetManager::FreeRoomSlot(int slotNum)
 {
diff --git a/wfsource/source/asset/assets.hp b/wfsource/source/asset/assets.hp
index a2fff9906..fff13cbc1 100644
--- a/wfsource/source/asset/assets.hp
+++ b/wfsource/source/asset/assets.hp
@@ -73,7 +73,7 @@ struct AssetStringMap
 //=============================================================================
 // only one per level
 
-class AssetManager
+class AssetManager : public PixelMapSource
 {
 public:
 	AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numActiveRoomSlots, int roomPageWidth, int roomPageHeight, VideoMemory& videoMemory, _DiskFile& diskFile, Memory& memory, AssetCallback& callback);
@@ -88,6 +88,7 @@ public:
 	void FreeRoomSlot(int slotNum);
 
 	AssetSlot& GetAssetSlot(int slotNum);
+	void ReloadPixelMap(PixelMap& map, int32 offset, int32 size) override;	// a page, after a context loss
 	binistream GetAssetStream(packedAssetID asset) const;  // return a binistream which will iterate the given asset
 
    void ReadAssetMap(binistream& in);
diff --git a/wfsource/source/asset/assslot.cc b/wfsource/source/asset/assslot.cc
index d7cf8b752..239618813 100644
--- a/wfsource/source/asset/assslot.cc
+++ b/wfsource/source/asset/assslot.cc
@@ -32,7 +32,7 @@
 
 //=============================================================================
 
-AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int maxAsset, void* memory, int memorySize, VideoMemory& videoMemory) :
+AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int maxAsset, void* memory, int memorySize, VideoMemory& videoMemory, PixelMapSource& pageSource, int32 streamFileOffset) :
 	_slotIndex(slotIndex),
 	_texturePixelMap(NULL),
 	_assetsMemory(memory, memorySize MEMORY_NAMED( COMMA "Assets Memory " ) ),
@@ -53,6 +53,7 @@ AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int m
 	assert(ValidPtr(_assetMap));
 
 	assert(roomStream.good());
+	const char* streamBase = (const char*)roomStream.GetMemoryPtr(0);	// at streamFileOffset in the level file
 
 #if defined(DESIGNER_CHEATS)
 	_videoMemory.ClearSlot(slotIndex);
@@ -102,6 +103,8 @@ AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int m
 						_texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(VideoMemory::PERMANENT_SLOT);
 					else
 						LoadTexture(textureStream, *(_texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(slotIndex)));
+					if(header.Width && header.Height)	// a page with no CPU copy is read again from here
+						_texturePixelMap->SetSource(&pageSource, streamFileOffset + int32(tga - streamBase), size);
 					break;
 				}
 				default:
diff --git a/wfsource/source/asset/assslot.hp b/wfsource/source/asset/assslot.hp
index d95c4df28..21499b9ca 100644
--- a/wfsource/source/asset/assslot.hp
+++ b/wfsource/source/asset/assslot.hp
@@ -69,7 +69,7 @@ class AssetSlot
 {
 public:
 public:
-	AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int assetCount, void* memory, int memorySize, VideoMemory& videoMemory);
+	AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int assetCount, void* memory, int memorySize, VideoMemory& videoMemory, PixelMapSource& pageSource, int32 streamFileOffset);
 	~AssetSlot();
 
 	const RMUV& GetRMUV() const;
diff --git a/wfsource/source/gfx/glpipeline/backend_factory.cc b/wfsource/source/gfx/glpipeline/backend_factory.cc
index 124bfaf88..02393a6cb 100644
--- a/wfsource/source/gfx/glpipeline/backend_factory.cc
+++ b/wfsource/source/gfx/glpipeline/backend_factory.cc
@@ -104,11 +104,14 @@ class CompositingBackend : public RendererBackend
     void Drain()
     {
         if (!_triangles) return;
-        std::qsort(_triangles, _count, sizeof(Triangle), Compare);
+        // Taken first: a draw can restore a texture after a context loss, and its upload drains again.
+        Triangle* const triangles = _triangles; const int32 count = _count;
+        _triangles = NULL; _count = 0;
+        std::qsort(triangles, count, sizeof(Triangle), Compare);
         _backend.ResetModelView(); // flush opaque work before blending
         int32 state = -1;
-        for (int32 i = 0; i < _count; ++i) {
-            const Triangle& t = _triangles[i];
+        for (int32 i = 0; i < count; ++i) {
+            const Triangle& t = triangles[i];
             if (t.state != state) { ApplyState(_states[t.state], state >= 0 ? &_states[state] : NULL); state = t.state; }
             _backend.SetOpacity(t.opacity);
             _backend.DrawTriangle(t.vertices[0],t.vertices[1],t.vertices[2],
@@ -117,9 +120,8 @@ class CompositingBackend : public RendererBackend
         _backend.SetOpacity(1); // flush last blended batch
         ApplyState(_state, state >= 0 ? &_states[state] : NULL); // directions already in eye space
         if (!_identity) _backend.SetModelView(_modelView);
-        _memory.Free(_triangles);
-        _triangles = NULL;
-        _count = _stateCount = 0;
+        _memory.Free(triangles);
+        _stateCount = 0;
     }
 public:
     CompositingBackend(RendererBackend& backend, Memory& memory)
diff --git a/wfsource/source/gfx/pixelmap.cc b/wfsource/source/gfx/pixelmap.cc
index 16a98e681..5e7cf3471 100755
--- a/wfsource/source/gfx/pixelmap.cc
+++ b/wfsource/source/gfx/pixelmap.cc
@@ -44,7 +44,7 @@ struct RGB_pixel
 
 #include <wf_lifetime_gl.hpp>
 
-PixelMap::PixelMap(int flags, int xSize, int ySize)
+PixelMap::PixelMap(int flags, int xSize, int ySize, bool keepPixels)
 {
 	assert(flags == MEMORY_VIDEO);
 
@@ -58,12 +58,13 @@ PixelMap::PixelMap(int flags, int xSize, int ySize)
 	_ySize = ySize;
 
     _parent = NULL;
+    _source = NULL;
+    _sourceOffset = _sourceSize = 0;
 #if SIXTEEN_BIT_VRAM
      _pixelBuffer = new uint16[xSize*ySize];
 #else
-    _pixelBuffer = new GLubyte[xSize*ySize*4];
+    _pixelBuffer = keepPixels ? new GLubyte[xSize*ySize*4] : NULL;
 #endif		                            // sixteen_bit
-    ValidatePtr(_pixelBuffer);
 
     // No GPU texture yet — it is created on the first Load(), which is the
     // only place the pixels exist. Before D4/O3 this ran glGenTextures here
@@ -102,6 +103,8 @@ PixelMap::PixelMap(PixelMap& parent,int xPos, int yPos, int xSize, int ySize)
 	_ySize = ySize;
     _parent = &parent;
     _pixelBuffer = NULL;
+    _source = NULL;
+    _sourceOffset = _sourceSize = 0;
     // A sub-pixelmap owns no texture; it samples the parent's. This member was
     // previously left UNINITIALISED here, and ~PixelMap then passed the garbage
     // to glDeleteTextures — which silently deletes an unrelated texture if the
@@ -153,15 +156,14 @@ PixelMap::RestoreTextureAfterContextLoss() const
     // Only a root video map that has been uploaded owns a texture. Generation 0
     // is a backend that never loses textures (Metal, the headless stub, and the
     // static-mesh recorder, which is the current backend only while baking).
-    if (_parent || !_textureHandle || !_pixelBuffer || _flags != MEMORY_VIDEO)
+    if (_parent || !_textureHandle || _flags != MEMORY_VIDEO)
         return;
     RendererBackend& backend = RendererBackendGet();
     const unsigned generation = backend.TextureGeneration();
     if (generation == 0 || generation == _textureGeneration)
         return;
-    // _pixelBuffer is the resident image this map has always kept (allocated
-    // in the constructor, freed only in the destructor, and kept in step by
-    // Load and UpdateRGBA8), so the restore costs no extra memory.
+    // From _pixelBuffer (kept in step by Load and UpdateRGBA8), or a level
+    // page with no copy is read again from its source.
 #if !defined(WF_TARGET_IOS) && !defined(WF_TARGET_MACOS)
     // The GL backend's CreateTexture enables GL_DEPTH_TEST and GL_BLEND and
     // leaves the new texture bound (harmless at level load, where it has always
@@ -176,6 +178,8 @@ PixelMap::RestoreTextureAfterContextLoss() const
 #endif
     _textureHandle = backend.CreateTexture(_xSize, _ySize, PixelMapTextureFormat(), _pixelBuffer);
     _textureGeneration = generation;
+    if (!_pixelBuffer && _source)
+        _source->ReloadPixelMap(const_cast<PixelMap&>(*this), _sourceOffset, _sourceSize);
 #if !defined(WF_TARGET_IOS) && !defined(WF_TARGET_MACOS)
     if (depth) glEnable(GL_DEPTH_TEST); else glDisable(GL_DEPTH_TEST);
     if (blend) glEnable(GL_BLEND); else glDisable(GL_BLEND);
@@ -224,7 +228,6 @@ PixelMap::Load(const void* memory, int xOffset, int yOffset, int xSize, int ySiz
     rect.h = ySize;
 
     uint32 * _p = (uint32 *)memory;
-    ValidatePtr(_pixelBuffer);
     GLubyte* pPB = _pixelBuffer;
 
 //	std::cout << "loading image into vram:" << rect.x << "," << rect.y << ";" << rect.w << "," << rect.h << std::endl;
@@ -240,12 +243,16 @@ PixelMap::Load(const void* memory, int xOffset, int yOffset, int xSize, int ySiz
 	assert(rect.y >= 0);
 	assert(y2 <= GetYSize());
 
+	static GLubyte strip[256 * 1024];	// no CPU copy: decode here, upload a strip of rows at a time
+	const int stripRows = rect.w > 0 ? int(sizeof(strip)) / (rect.w * 4) : 1;
+	if(!pPB)
+		Upload();	// the slot's texture, made at level load (or again after a loss)
 	for ( int y=rect.y; y<y2; ++y )
 	{
 		for ( int x=rect.x; x<x2; ++x )
 		{
-            assert(pPB);
-            GLubyte* destPixel = pPB + ((y*_xSize) + x)*4;            // 4 bytes per pixel: R, G, B, A
+            GLubyte* destPixel = pPB ? pPB + ((y*_xSize) + x)*4            // 4 bytes per pixel: R, G, B, A
+                                     : strip + (((y - rect.y) % stripRows) * rect.w + (x - rect.x))*4;
 #if SIXTEEN_BIT_VRAM
 			*destPixel = *pixels;
 #else
@@ -264,12 +271,24 @@ PixelMap::Load(const void* memory, int xOffset, int yOffset, int xSize, int ySiz
 #endif // SIXTEEN_BIT_VRAM
 			++pixels;
 		}
+		const int row = (y - rect.y) % stripRows;
+		if(!pPB && _textureHandle && (row == stripRows - 1 || y == y2 - 1) &&
+		   !RendererBackendGet().UpdateTextureRGBA8(_textureHandle, _ySize, rect.x, y - row, rect.w, row + 1, strip))
+			FatalError("PixelMap::Load: upload into the slot's texture failed\n");
 	}
 
-    if(_flags == MEMORY_VIDEO)
+    if(pPB && _flags == MEMORY_VIDEO)
         Upload();
 }
 
+void
+PixelMap::SetSource(PixelMapSource* source, int32 offset, int32 size)
+{
+    _source = source;
+    _sourceOffset = offset;
+    _sourceSize = size;
+}
+
 //==============================================================================
 
 void
@@ -284,7 +303,7 @@ PixelMap::Upload()
     RendererBackend& backend = RendererBackendGet();
     if (_textureHandle && _textureGeneration == backend.TextureGeneration())
     {
-        if (!backend.UpdateTextureRGBA8(_textureHandle, _ySize, 0, 0, _xSize, _ySize, _pixelBuffer))
+        if (_pixelBuffer && !backend.UpdateTextureRGBA8(_textureHandle, _ySize, 0, 0, _xSize, _ySize, _pixelBuffer))
             FatalError("PixelMap::Upload: re-upload into the slot's texture failed\n");
         return;
     }
@@ -310,8 +329,16 @@ PixelMap::UpdateRGBA8(int x, int y, int width, int height, const unsigned char*
         return false;
     if (_parent)
         return _parent->UpdateRGBA8(_xPos + x, _yPos + y, width, height, pixels);
-    if (_flags != MEMORY_VIDEO || !_pixelBuffer)
+    if (_flags != MEMORY_VIDEO)
         return false;
+    if (!_pixelBuffer)
+    {
+        // A page updated by code keeps a copy from now on, so a restore keeps its newest frame.
+        if (!_source)
+            FatalError("PixelMap::UpdateRGBA8: a page with no CPU copy has no source\n");
+        _pixelBuffer = new GLubyte[_xSize*_ySize*4];
+        _source->ReloadPixelMap(*this, _sourceOffset, _sourceSize);
+    }
 
     // PixelMap's resident buffer is RGBA8 in this build. Keep the CPU image in
     // step with the GPU so a lost GL context can recreate the newest fire frame.
diff --git a/wfsource/source/gfx/pixelmap.hp b/wfsource/source/gfx/pixelmap.hp
index 003320890..6a64aef50 100755
--- a/wfsource/source/gfx/pixelmap.hp
+++ b/wfsource/source/gfx/pixelmap.hp
@@ -43,6 +43,16 @@
             
 //============================================================================
 
+class PixelMap;
+// Re-reads a page that keeps no CPU copy (AssetManager: from the level file).
+class PixelMapSource
+{
+public:
+    virtual void ReloadPixelMap(PixelMap& map, int32 offset, int32 size) = 0;
+protected:
+    ~PixelMapSource() {}
+};
+
 class PixelMap
 {
     WF_LIFETIME_OBJECT("PixelMap")
@@ -51,7 +61,8 @@ class PixelMap
 #endif
 public:
 
-	PixelMap(int flags, int xSize, int ySize);
+	// keepPixels false: no CPU copy; Load decodes a strip at a time into the texture.
+	PixelMap(int flags, int xSize, int ySize, bool keepPixels = true);
 	PixelMap(PixelMap& parent,int xPos, int yPos, int xSize, int ySize);
     ~PixelMap();
 
@@ -63,6 +74,8 @@ public:
 	// Update RGBA8 pixels in-place. The GPU texture handle remains stable
 	// (until a context loss, when the texture is re-created from the buffer).
 	bool UpdateRGBA8(int x, int y, int width, int height, const unsigned char* pixels);
+	// Where a map with no CPU copy re-reads its page.
+	void SetSource(PixelMapSource* source, int32 offset, int32 size);
 
 	int GetFlags() const;
 	int GetXSize() const;
@@ -120,10 +133,12 @@ private:
     // names nothing (or, after a real loss, possibly another object), so it is
     // re-created from _pixelBuffer and never passed to DestroyTexture.
     mutable unsigned _textureGeneration;
-    // Re-creates a root map's texture from _pixelBuffer after a context loss.
+    // Re-creates a root map's texture after a context loss, from _pixelBuffer or its source.
     void RestoreTextureAfterContextLoss() const;
     // DestroyTexture(_textureHandle) only while it belongs to the live context.
     void DestroyLiveTexture();
+    PixelMapSource* _source;
+    int32 _sourceOffset, _sourceSize;
 
 #if SIXTEEN_BIT_VRAM
      uint16* _pixelBuffer;
diff --git a/wfsource/source/gfx/vmem.cc b/wfsource/source/gfx/vmem.cc
index cabb8b83b..ce4012b41 100644
--- a/wfsource/source/gfx/vmem.cc
+++ b/wfsource/source/gfx/vmem.cc
@@ -88,8 +88,14 @@ LevelSlot(const char* page, int width, int height, int limitWidth, int limitHeig
 		FatalError(error);
 	}
 	// Heap, not HALLmalloc: the slot outlives the LIFO allocations made while
-	// the level loads. Its texture is created now, never during play.
-	PixelMap* slot = new PixelMap(PixelMap::MEMORY_VIDEO, width > 0 ? width : 1, height > 0 ? height : 1);
+	// the level loads. Its texture is created now, never during play. No CPU
+	// copy (pages are re-read after a context loss), but Metal needs pixels.
+#if defined(WF_TARGET_IOS) || defined(WF_TARGET_MACOS)
+	const bool keepPixels = true;
+#else
+	const bool keepPixels = false;
+#endif
+	PixelMap* slot = new PixelMap(PixelMap::MEMORY_VIDEO, width > 0 ? width : 1, height > 0 ? height : 1, keepPixels);
 	slot->Upload();
 	return slot;
 }
```
