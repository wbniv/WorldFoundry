# Cloudgate Gompa: 30 FPS, snow and atlas repeat, summarized

2026‑12‑12 · Summary of the investigations run on cast1 from 2026‑12‑05 to 2026‑12‑06. It replaces three evidence sets that were never committed: the `2026-12-05-gompa-30-fps/` folder (141 files, 135 MB of profiler samples, logcat, SurfaceFlinger timestamps, Perfetto traces and full-screen captures), the snow page and its `2026-12-05-gompa-snow/` folder, and the atlas texture-repeat page. Will, 2026‑12‑12: "we don't need all those details. profiler samples, full-screen screenshots." The detailed narrative stays in the committed [path to 30 FPS](2026-12-05-gompa-path-to-30-fps.md); the images below are cropped from the original captures.

## The answer in brief

- **The level sat at almost exactly 20 FPS in the fixed view because of how the terrace stone and earth textures were sampled** (the measurements locate the cost; they do not name the hardware mechanism), not because of geometry, snow, smoke or the waterfall. Switching on a mip chain for the 4096 × 4096 atlas moved presented FPS from **19.98 to 29.74** and back to **19.97** when switched off again.
- That result led to **production mipmapping**: Textile builds the mip levels at asset build time ([plan](../plans/2026-12-06-production-mipmapping.md), commit `5d2c651b9`), and the engine has a live **Mipmapping** global setting, on by default (`wfsource/source/oas/global_settings.inc`).
- The **simplified waterfall** (3 wider streaks per layer instead of 7) gave a small, real gain and is the level default (`timeline.py`, setting **Simplified waterfall** = 1).
- The **original snow** (small crossed triangles) was restored after Will rejected a textured replacement. No measurement showed either snow design to be faster.
- **Reducing terrace geometry did not raise FPS.** Two atlas-repeat spikes cut submitted triangles but stayed near 20 FPS.
- **Not shown:** sustained 30 FPS through the moving Journey. The best Journey sample with mipmaps was 22.8–30.0 FPS in five-second intervals, with no matched mipmaps-off run.

## Question and method

**Target.** At least 30 FPS through the Journey on cast1 (the Chromecast HD, 1920 × 1080 surface, 59.94 Hz) with the normal scene: weather, smoke and default settings, inside the 64 MB engine arena and a single 4096 × 4096 permanent texture page.

**The fixed view.** Most comparisons use the Still camera below, so that one setting can change while the view stays put. Animation, snow and the clock keep moving, so no two frames are identical.

![The fixed Still view on cast1: clock tower, cliff with waterfall, village and terraces at lower left](2026-12-12-gompa-30-fps-and-snow-summary/still-view.png)

*The fixed Still view used for every A/B below (downscaled to half size). The terraces are the stone-walled earth steps at the lower left; most of the crops below come from that corner.*

**Two kinds of measurement.**

| Measurement | What it counts | Used for |
|---|---|---|
| **Presented FPS** | Frames SurfaceFlinger actually put on screen, over 30 s after a 20 s warm-up; also the number of display refreshes each frame lasted | The A/B/A experiments from 2026‑12‑06 on |
| **Engine windows** | Engine frames per five-second window, with thread-CPU time per profiler scope (update, render, page flip) | The early isolation runs and the CPU breakdown |

The on-screen FPS counter in every capture is an instantaneous reading, not either of these averages. Windows that overlap the settings menu are excluded, because the original profiler accumulated time while updates were paused.

**Scanline equivalents.** CPU times are quoted as 1/1,080 of a 59.94 Hz refresh period, about 15.45 µs. 30 FPS allows about 2,158 per frame; 20 FPS is about 3,237. This is a time unit, not a count of real scanlines.

![Frame budget: the 30 FPS interval compared with the observed 20 FPS interval](2026-12-12-gompa-30-fps-and-snow-summary/frame-budget.svg)

**How the work proceeded.**

```mermaid
flowchart TD
    A["Fixed view ≈ 20 FPS"] --> B["Isolate scene groups<br/>(waterfall, smoke, snow, cliffs, terraces)"]
    B -->|"waterfall: small gain"| W["Simplified waterfall<br/>made default"]
    B -->|"terraces hidden: 21–23 FPS"| C["Terrace lead"]
    C --> D["Geometry: hidden faces,<br/>pre-tiled, shader repeat"]
    D -->|"still ≈ 20 FPS"| X["Geometry ruled out"]
    C --> E["Surface: colour-atlas control<br/>28.94 FPS"]
    E --> F["Texture size: 512² images<br/>23.81 FPS"]
    F --> G["Stone + earth together<br/>26.47 FPS"]
    G --> H["Mipmap spike<br/>29.74 FPS"]
    H --> I["Precomputed stone/earth mips<br/>26.78 FPS"]
    I --> P["Production mipmapping<br/>(Textile, 5d2c651b9)"]
```

## Where the frame time goes

In the fixed view with the original waterfall (job J‑f08c346b31d5), a representative five-second window ran at 18.87 FPS:

| Per engine frame, window mean | Original waterfall | Simplified waterfall |
|---|---:|---:|
| Elapsed frame interval | 3,430 (18.87 FPS) | 3,243 (19.97 FPS) |
| Update CPU | 216 | 173 |
| Render CPU | 1,849 | 1,442 |
| Update + render CPU | 2,064 | 1,615 |
| Interval minus measured CPU | 1,366 | 1,628 |
| Draw calls | 286.5 | 228.2 |

![Measured CPU sections and the unattributed remainder per frame](2026-12-12-gompa-30-fps-and-snow-summary/measured-time-breakdown.svg)

The remainder is **not** GPU time: CPU and GPU overlap, and the profiler measures thread CPU against wall-clock windows. Three further measurements narrowed it (separate runs, so their numbers do not add up with the table):

- **Display cadence** (J‑6aff5d872407, moving Journey, 35 s): 21.53 presented FPS; 74.7 % of frames lasted three refreshes, 17.8 % two.
- **Scheduler trace** (Perfetto, J‑1061beb0699f, repeated in J‑817d539121af): the render thread was **running** for about 2,050 of 2,245 scanline equivalents per swap interval (repeat: 2,085), runnable but waiting about 98, sleeping about 97. The thread was busy, not idle; the trace does not name the functions.
- **Page-flip scopes** (J‑48adcd2de192, an engine patch Will authorized): page flip about 134 elapsed, of which swap about 108 and the final backend flush under 1. The flush is cheap; the render scope stays the largest measured cost. That profiler patch is kept in [Gompa renderer spikes](2026-12-06-gompa-renderer-spikes/README.md).

## Scene isolation (engine windows)

Each row toggled one live setting in the same APK and fixed view, except where noted.

| Change | FPS before → after | Reading |
|---|---|---|
| Original → simplified waterfall (J‑f08c346b31d5) | 18.87–19.58 → 19.74–20.00; draws 284–287 → 225–234 | Small real gain; **adopted as default** |
| Waterfall streaks and foam off (J‑3324ae14ff04) | 18.42–19.24 → 19.90–20.00; draws ≈300 → ≈125 | Diagnostic only; removes the waterfall |
| Hidden terrace faces removed (J‑f0c1c7ffe204) | 18.92–19.97 → 18.96–19.59 | No gain |
| Scene groups hidden (J‑32fdcf1c6ea8) | Whole scene 17–20; cliffs/court hidden 19–20; **terraces hidden 21–23** | First pointer at terraces |
| Retaining walls off (J‑6c9540ac3e36) | 19.6–20.0 → 18.8–20.0 → 19.1–20.0 | No gain |
| Smoke off, then snow off too (J‑64582c182469) | 18.5–19.8 → 19.3–19.9 → 18.7–20.0 | Neither effect is the limit |
| 1280 × 720 surface (J‑308aef237ee9, separate run) | 18.5–19.8 at 1080p → 20.8–22.7 at 720p | Softer image, still short of 30; not adopted |

![Original waterfall with seven streak columns beside the simplified one with three wider streaks](2026-12-12-gompa-30-fps-and-snow-summary/waterfall-original-simplified.png)

*Waterfall, same fixed view, different instants. Look at the falling sheet: the simplified version (right) has fewer, wider streak columns but keeps the brink, the moving layers, the foam and the spray.*

![The clock tower at a 1920×1080 surface beside the same tower rendered at 1280×720](2026-12-12-gompa-30-fps-and-snow-summary/resolution-720p.png)

*Same crop at native capture size. The 720p surface (right) blurs the dial numerals and the prayer flags; it gained only about 2 FPS.*

## The terrace surface experiments (presented FPS)

All runs: fixed view, 30 s after a 20 s warm-up, profiler on, no SurfaceFlinger sampling holes. The bundles in each A/B/A differ only in the initial value of one setting. Triangle positions were identical across surface variants (10,252 terrace triangles).

| Experiment (jobs) | Baseline | Candidate | Baseline again | Candidate pacing |
|---|---:|---:|---:|---|
| Terraces off (J‑f7d1f908e820; one run, three windows) | 19.98 | 25.58 | 19.98 | Uneven: 1–4 refreshes |
| Colour-atlas control instead of textures (J‑11b673e5f727, J‑db4645a39de6, J‑d5f98c2d13f1) | 19.98 | **28.94** | 19.98 | Mostly 2 refreshes |
| Stone and earth images at 512² instead of 1024² (J‑49372be23fa9, J‑1828565a6e9f, J‑1a52e76e2975) | 19.98 | 23.81 | 19.98 | Uneven: 1–5 refreshes |
| Smaller stone only / earth only / both (J‑09eacc094c02, J‑25fabdef51be, J‑59b7860f847f) | 19.98 | 19.98 / 19.98 / **26.47** | 19.98 | Both: mostly 2 refreshes |
| Mipmap chain for the whole atlas (J‑9d8f518e1bff, J‑8acb62618b74, J‑f8903150da58) | 19.98 | **29.74** | 19.97 | Mostly 2 refreshes |
| Precomputed stone/earth mip pages (J‑8f9a0ac28c94) | 19.98 | 26.78 | 19.97 | Weakest 5 s window 25.6 |

Every baseline frame lasted three refreshes (exactly 19.98 FPS). Halving the image size of stone or earth alone did nothing; both together crossed into two-refresh frames. That pattern fits a presentation threshold rather than a linear cost, and the measurements cannot say whether the limit is GPU execution, texture-cache behaviour or scheduling.

![Terraces on beside terraces switched off, wide crop](2026-12-12-gompa-30-fps-and-snow-summary/terraces-on-off.png)

*Terraces off (right) removes the village ground entirely, so it is a diagnostic, not a fix. It still reached only 25.58 FPS.*

![Original textured terraces beside the flat colour-atlas control](2026-12-12-gompa-30-fps-and-snow-summary/terrace-surface-control.png)

*Same geometry, different surface. The control (right) samples a colour atlas instead of the 1024² stone and earth images, which is what showed the texture sampling, not the triangles, was the lead.*

![Terrace close-up with 1024-pixel images beside 512-pixel images](2026-12-12-gompa-30-fps-and-snow-summary/terrace-texture-size.png)

*Native-resolution crop. The 512² images (right) keep the stone pattern at this distance; close-up quality on the Journey was never approved.*

![Terrace close-up with mipmaps off beside mipmaps on](2026-12-12-gompa-30-fps-and-snow-summary/mipmap-off-on.png)

*Mipmaps off (left) versus on (right), native-resolution crop. Look at the earth: without mips the distant ground is noisy and grainy; with mips it is smoother. This is the frame-rate change from 19.98 to 29.74.*

**Memory.** Single GL mtrack snapshots for the mipmap spike were 116,632 KiB off and 134,996 KiB on, about 17.9 MiB more; the precomputed-mip runs drifted upward (116,624 → 121,076 → 123,416 KiB) and cannot attribute a delta. These are GPU-accounted memory, separate from the 64 MB engine arena. The precomputed separate-page format exceeded a nominal 64 MiB texel budget at RGBA8, which the [production plan](../plans/2026-12-06-production-mipmapping.md) answers with a Textile-packed 16-bit page (a candidate under validation when that plan was written).

**Journey.** A 100 s Journey run with the mipmap spike (J‑3eca90267d13) gave 22.8–30.0 FPS in selected five-second intervals. There was no matched mipmaps-off run.

## Atlas texture repeat

The terrace generator clips every textured face at four-metre tile boundaries, because `GL_REPEAT` wraps the whole 4096 page rather than one packed image. That turns the 1,662 source faces into about 5,966 fragments and 10,252 triangles. Three ways to repeat inside a packed rectangle were weighed: a shader `origin + fract(uv) * size`, pre-tiling the image 2 × 2 and clipping at 8 m, or separate repeatable textures or texture arrays. Two were tried on cast1:

| Spike (job) | FPS original before | Spike | Original after | Render CPU, spike |
|---|---:|---:|---:|---|
| 2 × 2 pre-tiled at 256² per tile, clipped at 8 m (J‑edb0c75d4c64) | 19.64–19.99 | 20.13–21.31 | 19.81–19.97 | Higher: 1,717–1,817 vs about 1,500 |
| Shader repeat on unfragmented faces, GL/GLES only (J‑08b179623201) | 19.20–19.73 | 19.88–20.01 | 19.68–20.00 | Lower: 1,320–1,468; about 4,920 fewer submitted triangles |

The 512² pre-tiled version did not fit in the page, hence 256². Neither spike moved FPS meaningfully, which is the evidence that geometry is not the limit. The shader-repeat engine patch is kept, for reference only, in [Gompa renderer spikes](2026-12-06-gompa-renderer-spikes/README.md); it is not on the branch, and Metal was never implemented.

![Terrace close-up: original clipped geometry, 2×2 pre-tiled 256-pixel images, and shader repeat](2026-12-12-gompa-30-fps-and-snow-summary/atlas-repeat-variants.png)

*The pre-tiled version (middle) loses detail in the stone walls because each tile is 256²; the shader version (right) keeps the full-resolution images. A wide still does not prove seams or orientation up close.*

## Snow

The level first used many small untextured flakes. After Will noticed their triangular shape, they were replaced by fewer, larger cards textured with three soft flecks; Will judged the replacement worse and suspected it was slower, so the original was restored. It is the committed version (`town.py`, `snow`: 8 groups × 70 flakes, two crossed triangles each).

| | Restored original (committed) | Textured replacement (removed) |
|---|---|---|
| Geometry | 560 flakes, 1,120 triangles | 160 cards, 320 triangles |
| Material | Existing prelit white, no image | 128-pixel cluster image, alpha cutout, double-sided |
| Size | Half-width 0.07–0.12 m | Half-width 0.28–0.42 m |
| Journey FPS, five-second windows | 17.9–22.5 (J‑048d6f943fa5; recording ended early) | 18.5–23.9 (J‑b472d9d9e4c3) |

The two Journey runs had different camera positions, so they do not establish that either design is faster. In the fixed view, turning snow off (with smoke already off) gave no gain. Motion is per group, not per flake: the director drops each group from z = 36 through 40 m with a 13, 15.5 or 18 s cycle and a sinusoidal sway. **Snowfall** is a live setting (Winter months, On, Off).

![Restored small snow triangles in the sky beside the rejected textured three-fleck cards near the houses](2026-12-12-gompa-30-fps-and-snow-summary/snow-restored-textured.png)

*Different views and times, so only the look compares. Left, the restored flakes: small bright specks against the sky. Right, the rejected cards: sparse clusters of three flecks, most visible against the house walls.*

## Conclusions

1. The fixed-view 20 FPS ceiling is tied to sampling the full-size terrace stone and earth images without mip levels: changing only that surface sampling moved presented FPS, and mipmaps raised it to 29.74 in that view. The exact hardware mechanism (GPU execution, texture cache or scheduling) was not measured. Production mipmapping followed.
2. Geometry is not the limit: hiding faces, pre-tiling and shader repeat all left the level near 20 FPS.
3. The simplified waterfall is a small, kept gain. Smoke, snow, cliffs and retaining walls are not the limit in the fixed view.
4. The original snow stays for its look; nothing measured favours either design on speed.
5. Lowering the surface to 720p is not needed and was not adopted.

## Open items

- [ ] Sustained 30 FPS through the whole Journey, with mipmapping on and a matched off run, has not been measured in this work. Track it under the [production mipmapping plan](../plans/2026-12-06-production-mipmapping.md).
- [ ] Profiler overhead was never compared with a matched unprofiled run.
- [ ] Close-up quality of the terrace textures, and seams at atlas tile edges under mipmapping, were not reviewed on the Journey.
- [ ] No GPU timing source was found for cast1, so the remainder of the frame interval is still unattributed.
- [ ] A matched snow comparison (same build, fixed camera, original, textured, off) was never run.
- [ ] Advent's stone-front texture, also unusually expensive, stays off by default; a shared cause with Gompa is a hypothesis.

## Pointers

- Narrative and every number in more detail: [path to 30 FPS](2026-12-05-gompa-path-to-30-fps.md).
- Engine patches for the mipmap spike, shader repeat and page-flip profiling: [Gompa renderer spikes](2026-12-06-gompa-renderer-spikes/README.md). The cast1 frames the FPS readings came from: [Gompa input frames](../diagnostics/2026-12-05-gompa-input-frames/README.md).
- Production follow-up: [production mipmapping plan](../plans/2026-12-06-production-mipmapping.md); raw evidence for the precomputed-mip runs in [2026-12-06-gompa-production-mip](../diagnostics/2026-12-06-gompa-production-mip/).
- Commits: `808a76f07` (Gompa level refinements: simplified-waterfall and Snowfall settings, terrace texture variants), `5d2c651b9` (Textile-packed mipmaps), `b7620040b` (settings pause and mipmapping sweep groundwork), `65e20ee1f` (merge of the two).
- Level review plan: [Cloudgate Gompa texture review and flags](../plans/2026-12-05-gompa-texture-review-and-flags.md).
- Coordinator jobs are quoted by ID (J‑…) so their artifacts can be looked up if more detail is ever needed.
