# Færy Garden · Smaller riverbank sections

24 December 2026 · Cast1 · Cottage Walk · 800 × 450 scene · 1080p output

## Cast1 result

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

Only one pair ran, whole first. The small FPS differences could be run variation. Before testing a default change, try six sections by keeping the three lengths on each side and dropping the inner/outer division. Check whether fewer submissions preserve the GPU savings. Repeat in reverse order if the moving minima improve.

## Test question

**Can we improve the 20 FPS stretch at 170–175 seconds by keeping distant porch lights off the banks?** With per-draw filtering enabled, the banks accounted for [1,148,747 of 3,930,845 passing local-light static samples](../diagnostics/faery-garden-lap-2026-12-22/fixture-receivers.json) across those five desktop views. Every one of those bank samples belonged to a draw with six possible lights. The percentage measures coverage. It cannot predict a 29% frame-rate gain.

## Implemented layout

![Top view of the Garden mesh, with each bank divided across and along the river. The stream stays continuous.](2026-12-24-faery-garden-riverbanks/layout.svg)

The [generator](../../wflevels/faery_garden/scene.py) makes a single Garden mesh from eight stretches of river. Water, both slopes and ten strips of ground per side share the same bounds. A cottage near one edge can therefore keep its light active for a draw that spans the entire valley.

- Keep the original Garden for the control. In the test layout, keep one continuous water surface. Divide each bank into three lengths at the existing rows at y = −5 m and 14 m. Separate the slope and first two ground strips from the outer ground at 20.65 m from the water. That makes twelve independent bank sections.
- Copy the existing triangles, UVs, material assignments and winding. Keep every piece at the original mesh origin. Copy each baked triangle's chart by its source face number. Preserve the original bake and skip the alternate geometry when baking.
- Expose **Split riverbanks** as a live Færy Garden checkbox, initially off. One director update selects exactly one layout. Check switching both ways. Reuse the existing GL bounds and light-list code. The renderer is unchanged.

## Test the picture first

1. Reassemble the split triangles in source order and check exact positions, textures, lightmap coordinates and coverage. Check that every original face appears once.
2. Compare all 292 one-second desktop samples against the uninterrupted original route. Check the water, bridge, sloped borders and distant banks, including any differing pixels. Verify that the shader sees shorter lists on the actual draws.
3. Record passing samples, fixture counts and draw counts for 120, 170, 215, 225 and 255 seconds. Use GPU readbacks for diagnostics only.

## Measure the moving route

Use one frozen cast1 APK. Keep **Filter lights per draw**, **Skip unreachable lights**, **Specialize vertex lighting**, static batching and frustum culling on in both entries. Filtering stays off in normal settings. Keep seed 121, twelve houses, five residents, mipmaps, translucent wings, normal spill and three bloom levels. Change only the riverbank switch. Show FPS and hide the panel.

Start the diagnostic clock at 22:04:26. Warm up for 15 seconds and capture 355 seconds. Score 22:05:16–22:10:08. Check the installed hash, camera, live setting and presentation timestamps. Compare the full lap, rolling five- and 15-second minima, long gaps and both runs' slowest stretches.

| Moving window | What determines success |
|---|---|
| 120–125 and 215–220 s | The original GPU workload is high. Check whole-frame GPU cost and FPS. |
| 170–175 s | The original shot held 20 FPS in all [four lighting runs](2026-12-24-faery-garden-light-filter-validation.html). Check whether the smaller lists improve presented FPS. |
| 225–230 and 255–260 s | Count extra draws. Check main-thread CPU and time waiting for the display swap separately. |

Report normalized scanline equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Each processor has 2,250 scanlines at 30 FPS.


## What reached the shader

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

## Decision criteria

Keep the split optional unless the slow shots improve with matching images and no repeatable CPU regression. Reverse the run order before enabling it. If extra draws erase the savings, measure a coarser layout before considering any renderer change.

[Previous experiment](2026-12-24-faery-garden-light-filter-validation.html) · [Full investigation](../investigations/2026-12-22-faery-garden-lap.html)
