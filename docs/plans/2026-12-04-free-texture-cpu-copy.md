# Engine: free each texture page's CPU copy after upload

**Status: for review, 2026‑12‑04.** Nothing is built. It is a follow-up to [one-room levels use the perm page](2026-12-04-single-room-levels-use-perm-vram.md). That plan's work is on the local branch `perm-vram`, in the worktree `.worktrees/perm-vram`, not yet pushed, with its Simulated PR waiting for Will's review. This change is a separate commit on top, so that review stays as it is.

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
  D["level file<br/>(perm or room page)"] --> T["decode into a<br/>temporary buffer"]
  T --> U["upload into the slot's<br/>texture (preallocated at level load)"]
  U --> F["free the buffer"]
  L["GL context lost"] --> R["re-read the page<br/>from the level file"]
  R --> T
  C["texture updated by code<br/>(UpdateRGBA8)"] --> K["keeps its CPU copy<br/>(content is not in the file)"]
```

- **Static pages** (every cooked perm and room page) decode into a temporary buffer, upload, and free it. The slot keeps only its GPU texture. A slot remembers where its page came from: the level file, its offset, and the page's chunk within it.
- **Context loss**: a slot without a CPU copy restores by re-reading its page from the level file. It goes through the same path `AssetManager` uses at level and room load, then uploads. That is slower than a memory copy, but loss is rare (a Dream starts with a fresh context), and the restore happens at most once per page per loss.
- **Textures updated by code** keep `_pixelBuffer`. They are created with a flag saying so, and today's restore path is unchanged for them. They are small and few.
- **Room changes** reuse the same temporary decode buffer, sized to the largest page, allocated at level load and freed at level shutdown. So a room change allocates nothing, as the perm-VRAM plan requires.

```mermaid
sequenceDiagram
  participant G as GL backend
  participant P as PixelMap (static page)
  participant A as AssetManager
  participant F as level file
  G->>P: generation changed (context lost)
  P->>A: restore page (file, offset, chunk)
  A->>F: read the page
  A->>P: decoded pixels in the temporary buffer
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

1. **Readers.** List every use of `_pixelBuffer` and `UpdateRGBA8`, and record which textures must keep a copy.
2. **Free after upload.** Add the shared decode buffer (largest page, level lifetime). Static `PixelMap`s drop their copy after upload and remember their page's source.
3. **Restore.** `RestoreTextureAfterContextLoss` reads the page back through `AssetManager` when a map has no copy.
4. **Tests and device.**
   - Desktop: force a context loss with `WF_STATIC_MESH_TEST=loss:N` in a one-room level and a multi-room level, and compare named test colours before and after.
   - Desktop: a fire level (`UpdateRGBA8`) shows its newest frame after a loss.
   - cast1: re-run `gl-vram-probe` and confirm each 2048² page now costs about 16 MiB of `MemAvailable`.

## Verification

1. The engine's tests in the Linux container: the context-loss restores pass in the one-room, multi-room and code-updated cases.
2. `gl-vram-probe` on cast1: about 16 MiB of `MemAvailable` per 2048² page (was 32). Raw output is kept next to the first run's.
3. Gompa and every clock on cast1, after a forced level switch from the chooser 10 times: no `FatalError`, and PSS and fps recorded.

## Files

- `wfsource/source/gfx/pixelmap.{hp,cc}`: free after upload, keep-copy flag, restore from the source.
- `wfsource/source/asset/assslot.cc`, `assets.cc`: the shared decode buffer; the read-back used by the restore.
- The engine's tests, and `gl-vram-probe` (from the perm-VRAM work).
