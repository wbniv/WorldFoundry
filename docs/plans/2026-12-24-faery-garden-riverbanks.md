# Færy Garden · Smaller riverbank sections

24 December 2026 · Cast1 · Cottage Walk · 800 × 450 scene · 1080p output

## Six sections · cast1 result

**The full lap rose from 24.08 to 24.38 FPS. The worst five seconds stayed at 19.8 FPS.** The worst 15 seconds went from 19.93 to 20.00 FPS, a difference of one frame. The split produced 88 extra frames over 292 seconds, but gaps of four refreshes or more rose from 578 to 696. **Keep Split riverbanks off by default.**

![Rolling five-second FPS, whole-frame GPU cost and main-thread CPU cost on cast1 with whole banks and six sections](../diagnostics/faery-garden-lap-2026-12-22/six.svg)

[Whole, J‑99619d24b949](../diagnostics/faery-garden-lap-2026-12-22/repeat-six-off.json) ran first. Another coordinator job removed Clocks between runs, so [six sections, J‑29056b62ce81](../diagnostics/faery-garden-lap-2026-12-22/repeat-six-on.json) started with a fresh installation of the same verified APK. Both runs passed checks for the camera path, bench cuts, twelve lit cottages, per-draw filtering, bank switch and 800 × 450 scene at 1080p output. Installation state and run order could influence small differences.

| Moving interval | FPS, whole → six | GPU, whole → six | Main thread, whole → six | Draws per frame, whole → six |
|---|---:|---:|---:|---:|
| Full lap | 24.08 → 24.38 | 2,175 → 2,115 | 2,295 → 2,294 | 109.6 → 113.2 |
| 120–125 s | 20.0 → 20.0 | 2,605 → 2,520 | 2,241 → 2,247 | 108.0 → 110.7 |
| **170–175 s** | **20.0 → 20.2** | **2,459 → 2,342** | 2,007 → 2,027 | 70.1 → 73.9 |
| 215–220 s | 19.8 → 20.0 | 3,062 → 2,966 | 2,337 → 2,309 | 100.1 → 103.6 |
| 225–230 s | 22.8 → 22.8 | 2,218 → 2,152 | 2,758 → 2,786 | 150.2 → 154.2 |
| 255–260 s | 23.2 → 23.8 | 2,310 → 2,255 | 2,443 → 2,435 | 124.7 → 128.9 |

Timing uses normalized scanline equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS budget is 2,250 scanlines per processor. FPS and main-thread CPU use the indicated intervals. Draws and GPU use the nearest complete engine windows. The GPU means include 6,776 and 6,868 samples with no disjoint queries.

- **At 170 seconds**, GPU cost fell 4.7%, leaving it 92 scanlines over budget. The five seconds contained 100 frames with whole banks and 101 with six sections. At 215 seconds GPU cost still exceeded budget by 716 scanlines.
- **At 225 seconds**, every measured main-thread frame exceeded budget in both runs. At 255 seconds the counts were 114 of 115 and 118 of 118. Across the lap the main thread spent 221 → 195 scanlines off CPU in the display swap.
- **The low point moved.** At 131–136 seconds, 19.8 FPS became 20.2. At 149–154 seconds, 20.0 FPS became 19.8. The longest presentation gap fell from 6,757 scanlines at 109.9 seconds to 5,631 at 110.2 seconds. The 99th percentile stayed at 5,631. Peak main-thread cost rose from 3,487 scanlines at 6.3 seconds to 3,527 at 232.9 seconds.

**Six versus twelve.** Relative to each layout's own control, six added 3.5 draws per frame and saved 60 GPU scanlines on average. Twelve added 7.0 draws and saved 66. The renderer and launch arguments were identical across the [two builds](../diagnostics/faery-garden-lap-2026-12-22/builds.json). Both pairs ran whole first. Neither improved the five-second minimum, and both produced more long gaps. A reverse-order pair on one uninterrupted installation would be needed before reconsidering the default.

## First test · twelve sections

**Cast1 ran the full lap at 24.04 FPS with whole banks and 24.07 FPS with split banks.** The slowest five seconds stayed at **19.8 FPS** and the slowest 15 at **20.0 FPS**. The split delivered eight extra frames over 292 seconds, with more long gaps. Keep **Split riverbanks** off.

![Rolling five-second FPS, whole-frame GPU and main-thread CPU over a moving night lap with whole and split banks](../diagnostics/faery-garden-lap-2026-12-22/banks.svg)

[Whole, J‑b641a63c7b88](../diagnostics/faery-garden-lap-2026-12-22/repeat-banks-off.json) ran first. [Split, J‑619ac0a7ae0e](../diagnostics/faery-garden-lap-2026-12-22/repeat-banks-on.json) reused the same installed APK. Both used per-draw filtering at 800 × 450 with 1080p output. The scorer verified the build, camera path, bench cuts and live settings. The ordinary level keeps both experimental switches off.

| Moving interval | FPS, whole → split | GPU, whole → split | Main thread, whole → split | Draws per frame, whole → split |
|---|---:|---:|---:|---:|
| Full lap | 24.04 → 24.07 | 2,176 → 2,110 | 2,287 → 2,320 | 109.7 → 116.7 |
| 120–125 s | 20.0 → 20.2 | 2,593 → 2,507 | 2,256 → 2,281 | 108.0 → 114.4 |
| **170–175 s** | **19.8 → 20.2** | **2,461 → 2,324** | 2,021 → 2,031 | 70.1 → 76.3 |
| 215–220 s | 20.0 → 20.0 | 3,089 → 2,971 | 2,309 → 2,316 | 100.2 → 106.8 |
| 225–230 s | 22.4 → 22.4 | 2,232 → 2,151 | 2,797 → 2,814 | 149.7 → 158.1 |
| 255–260 s | 22.8 → 23.0 | 2,309 → 2,255 | 2,437 → 2,448 | 124.8 → 132.0 |

CPU and GPU costs are normalized scanline equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Each processor has 2,250 scanlines at 30 FPS. FPS and CPU use the indicated route windows. GPU and draw counts use the nearest complete engine windows. The full GPU means cover 6,768 and 6,781 samples with no disjoint queries.

- **At 170 seconds** GPU cost fell 5.6%, still 74 scanlines over budget. The five one-second counts went from 20, 20, 19, 20, 20 to 20, 20, 20, 20, 21. The main thread spent 714 → 582 scanlines off CPU in the display swap.
- **At 225 seconds** all 111 measured main-thread frames exceeded budget in both runs. At 255 seconds the count went from 111 of 113 to 114 of 114. Across the lap, mean scene CPU rose by 41 scanlines while director work stayed near 414.
- **The worst stretch moved.** At 168–173 seconds the whole layout's 19.8 FPS became 20.0. At 90–95 seconds the split dropped from 20.0 to 19.8. Both ran at 20.0 FPS over 121–136 seconds.
- **Presentation gaps of four refreshes or more rose from 584 to 724.** The longest lasted 6,757 scanlines in each run, at 226.4 and 116.7 seconds respectively. The 99th percentile was 5,631 scanlines in both. Peak main-thread cost rose from 3,481 scanlines at 83.5 seconds to 3,651 at 4.8 seconds.

The twelve-section pair ran whole first. Its small FPS differences could be run variation. The follow-up kept the three lengths on each side and joined each inner strip to its outer ground.

## Test question

**Can we improve the 20 FPS stretch at 170–175 seconds by keeping distant porch lights off the banks?** With per-draw filtering enabled, the banks accounted for [1,148,747 of 3,930,845 passing local-light static samples](../diagnostics/faery-garden-lap-2026-12-22/fixture-receivers.json) across those five desktop views. Every one of those bank samples belonged to a draw with six possible lights. The percentage measures coverage. It cannot predict a 29% frame-rate gain.

## How the two layouts differ

![The twelve-section banks on the left have a separate inner strip along the river. The six-section banks on the right keep the same three lengths on each side.](2026-12-24-faery-garden-riverbanks/sections.svg)

The [generator](../../wflevels/faery_garden/scene.py) makes a single Garden mesh from eight stretches of river. Water, both slopes and ten strips of ground per side share the same bounds. A cottage near one edge can therefore keep its light active for a draw that spans the entire valley.

- Keep the original Garden for the control. In the test layout, keep one continuous water surface. Divide each bank into three lengths at the existing rows at y = −5 m and 14 m. The [original twelve-section test](2026-12-24-faery-garden-riverbanks/layout.svg) separated the slope and first two ground strips from the outer ground at 20.65 m from the water. The six-section test joins them again, preserving the three lengths on each side.
- Copy the existing triangles, UVs, material assignments and winding. Keep every piece at the original mesh origin. Copy each baked triangle's chart by its source face number. Preserve the original bake and skip the alternate geometry when baking.
- Expose **Split riverbanks** as a live Færy Garden checkbox, initially off. One director update selects exactly one layout. Check switching both ways. Reuse the existing GL bounds and light-list code. The renderer is unchanged.

## Test the picture first

1. Reassemble the split triangles in source order and check exact positions, textures, lightmap coordinates and coverage. Check that every original face appears once.
2. Compare all 292 one-second desktop samples against the uninterrupted original route. Check the water, bridge, sloped borders and distant banks, including any differing pixels. Verify that the shader sees shorter lists on the actual draws.
3. Record passing samples, fixture counts and draw counts for 120, 170, 215, 225 and 255 seconds. Use GPU readbacks for diagnostics only.

## Measure the moving route

Use one frozen cast1 APK per comparison. Keep **Filter lights per draw**, **Skip unreachable lights**, **Specialize vertex lighting**, static batching and frustum culling on in both entries. Filtering stays off in normal settings. Keep seed 121, twelve houses, five residents, mipmaps, translucent wings, normal spill and three bloom levels. Change only the riverbank switch. Show FPS and hide the panel.

Start the diagnostic clock at 22:04:26. Warm up for 15 seconds and capture 355 seconds. Score 22:05:16–22:10:08. Check the installed hash, camera, live setting and presentation timestamps. Compare the full lap, rolling five- and 15-second minima, long gaps and both runs' slowest stretches.

| Moving window | What determines success |
|---|---|
| 120–125 and 215–220 s | The original GPU workload is high. Check whole-frame GPU cost and FPS. |
| 170–175 s | The original shot held 20 FPS in all [four lighting runs](2026-12-24-faery-garden-light-filter-validation.html). Check whether the smaller lists improve presented FPS. |
| 225–230 and 255–260 s | Count extra draws. Check main-thread CPU and time waiting for the display swap separately. |

Report normalized scanline equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Each processor has 2,250 scanlines at 30 FPS.


## Desktop check · six sections

All [292 sampled views](../diagnostics/faery-garden-lap-2026-12-22/six-images.json) matched the whole layout and the original filtered route pixel for pixel. The geometry test checks all 352 bank triangles and 16 water triangles. The three sections per side contain 66, 66 and 44 triangles from south to north. The director test switched off, on and off again. The original layout remains the Blender preview and the runtime default.

At 170–175 seconds the [section trace](../diagnostics/faery-garden-lap-2026-12-22/six-receivers.json) identified 1,148,747 passing bank samples. They averaged **3.86 candidate lights**, down from six with whole banks. The twelve-section trace averaged 3.30 across the bank samples it could identify.

| Desktop views | Indexed draws, whole → six | Estimated light checks, whole → six | Reduction with six | Reduction with twelve |
|---|---:|---:|---:|---:|
| Full lap | 104.7 → 108.4 | 3,253,345 → 2,760,433 | 15.2% | 22.2% |
| 120–125 s | 103.8 → 106.8 | 4,296,109 → 3,803,530 | 11.5% | 17.7% |
| 170–175 s | 62.8 → 66.4 | 3,650,374 → 3,140,126 | 14.0% | 17.8% |
| 215–220 s | 91.8 → 95.2 | 2,439,428 → 2,060,276 | 15.5% | 17.7% |
| 225–230 s | 146.4 → 151.4 | 4,052,067 → 3,336,444 | 17.7% | 27.6% |
| 255–260 s | 117.8 → 121.8 | 3,301,838 → 2,899,799 | 12.2% | 15.9% |

For each view, multiply every indexed static draw's passing samples by its light count and sum across draws. The [six-section measurements](../diagnostics/faery-garden-lap-2026-12-22/six-counts.json) and [twelve-section measurements](../diagnostics/faery-garden-lap-2026-12-22/bank-counts.json) have identical whole-bank controls. Six sections retained 68% of the estimated savings across the lap while adding 3.72 draws per view, down from 7.33. These counts describe the desktop shader inputs. The Chromecast timing includes the work of issuing those draws.

## What reached the shader with twelve sections

The geometry check accounted for the 352 bank triangles and 16 water triangles exactly once. Positions, winding, materials, UVs and baked charts matched. The director test switched the layout off, on and off again. The original, whole-bank and split-bank desktop replays produced [identical RGB output](../diagnostics/faery-garden-lap-2026-12-22/bank-images.json) at all 292 sampled seconds, including both bench cutaways. These are desktop GL checks at 1080p output. They do not cover every frame on cast1.

At 170–175 seconds each [original bank sample](../diagnostics/faery-garden-lap-2026-12-22/fixture-receivers.json) had six candidate lights. The [split trace](../diagnostics/faery-garden-lap-2026-12-22/bank-receivers.json) identified 1,129,007 bank samples with one to four candidates, averaging **3.30**. Ambiguous draws were left unassigned.

| Desktop samples | Candidate lights per view, whole → split | Reduction | Indexed draws per view, whole → split |
|---|---:|---:|---:|
| Full lap | 3,253,345 → 2,531,182 | 22.2% | 104.7 → 112.0 |
| 120–125 s | 4,296,109 → 3,533,841 | 17.7% | 103.8 → 110.8 |
| 170–175 s | 3,650,374 → 2,999,736 | 17.8% | 62.8 → 68.8 |
| 215–220 s | 2,439,428 → 2,006,799 | 17.7% | 91.8 → 98.2 |
| 225–230 s | 4,052,067 → 2,932,327 | 27.6% | 146.4 → 156.4 |
| 255–260 s | 3,301,838 → 2,775,573 | 15.9% | 117.8 → 124.6 |

The [sample counts](../diagnostics/faery-garden-lap-2026-12-22/bank-counts.json) cover all indexed static draws. Multiply each draw's passing samples by its light count, then sum across the view. A draw with no local lights contributes zero. This estimates the work in the lighting loop. Overdraw and branching affect actual GPU cost.

[Reproduction instructions](../diagnostics/faery-garden-lap-2026-12-22/README.md#split-riverbanks)

## Decision criteria for any future layout

Keep the split optional unless the slow shots improve with matching images and no repeatable CPU regression. Reverse the run order before enabling it. If extra draws erase the savings, measure a coarser layout before considering any renderer change.

[Previous experiment](2026-12-24-faery-garden-light-filter-validation.html) · [Full investigation](../investigations/2026-12-22-faery-garden-lap.html)
