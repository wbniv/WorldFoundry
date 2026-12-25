# Færy Garden · Cottage Walk by day and night on cast1

22–24 December 2026 · Chromecast HD · 800 × 450 scene · 1920 × 1080 output

**Old oak.** The [three-section oak](#old-oak) averaged **24.06 FPS** against **24.13 FPS** for the whole oak. All four laps bottomed out at **19.8 FPS** over five seconds. Both split layouts produced more long gaps and changed some pixels. Keep **Split old oak** off.

**Riverbank tests.** The [six-section layout](../plans/2026-12-24-faery-garden-riverbanks.html) averaged **24.38 FPS** against **24.08 FPS** for its control. Both this test and the earlier twelve-section pair held a low of 19.8 FPS over five seconds. Both produced more long gaps. Splitting stays off by default.

**Per-draw lighting.** The [per-draw light filter](../plans/2026-12-24-faery-garden-light-filter-validation.html) improved the full lap in both orders, by **1.57 and 0.85 FPS**. At 255 seconds it added about three FPS each time. At 170 seconds all four laps ran at 20 FPS. The slowest 15 seconds stayed at **19.93 FPS**. Filtering therefore remains off by default. See the [lighting controls](../howto/lighting.md#choose-which-lights-a-draw-needs).

**24 December update.** The [dedicated interpolated-lighting shader](../diagnostics/faery-garden-lap-2026-12-22/interpolated.svg) brought the second bench bottleneck from **15.0 to 20.0 FPS** on cast1. The slowest five seconds anywhere on the route improved from 15.0 to **19.8 FPS**, and the full lap rose from 21.81 to **22.78 FPS**. Færy Garden now enables **Rendering → Specialize vertex lighting** by default.

**Bottleneck check.** At 170–175 seconds the [resolution test](../diagnostics/faery-garden-lap-2026-12-22/bottlenecks.svg) raised 19.8 FPS to 30.0 FPS. At 255–260 seconds the same test reached 24.6 FPS. Draw submission and face selection are the largest costs that grew in the slower CPU stretch. At 800 × 450, a separate [moving spill test](../diagnostics/faery-garden-lap-2026-12-22/spill.json) reached 29.63 FPS with porch-light power gated off and 20.00 FPS with it on. The default garden keeps its lighting.

**23 December update.** The default textured garden reached **15.2 FPS at worst and 22.11 FPS overall** at night. In a separate matched pair with light skipping enabled, switching from opaque to translucent wings cost one frame across the slowest five seconds. The [native library comparison](../diagnostics/faery-garden-lap-2026-12-22/repeat.svg) traced the earlier slowdown to the shader merge interval.

**On 22 December, the slowest five seconds in the revised garden ran at 20.2 FPS at night and 24.8 FPS by day.** At night the largest delay came during the second bench shot. Most of the extra elapsed time there occurred inside the display-buffer swap. GPU timings for scene rendering and bloom both peaked in that shot. Five seconds after the shot, every measured frame exceeded the main-thread CPU budget. Grouping cottage materials reduced draw calls by 14.8% on cast1. The slowest five seconds went from 20.2 to 20.0 FPS, so we kept the original materials in their authored order.

**In daylight, the slowest five seconds went from 20.0 to 24.8 FPS.** The original garden slowed most at 85–90 seconds, just before the first bench cut. The revised garden delivered **25.8 FPS** in that same stretch. Its new low came at 113–118 seconds, where both gardens delivered 24.8 FPS.

The full 292 seconds went from **25.63 to 28.61 FPS** (11.6%). The revised garden improved 55 of 58 non-overlapping five-second windows and tied the other three. The target is 30 FPS throughout the route.

[Inspect both laps and compare the opening view](../diagnostics/faery-garden-lap-2026-12-22/index.html) · [Reproduce the measurements](../diagnostics/faery-garden-lap-2026-12-22/README.md) · [Earlier CPU checks](2026-12-22-faery-garden-cpu.html)

![FPS, main-thread CPU and render costs on the full 292-second Cottage Walk lap](../diagnostics/faery-garden-lap-2026-12-22/lap.svg)

The advancing garden clock ran from **10:05:16 to 10:10:08**. We checked all 292 camera positions sampled once per second on each run against the authored path. Both bench cuts are part of the lap, at 90–102 and 210–222 seconds. The final non-overlapping FPS sample covers two seconds. The earlier [18.40 FPS Auto check](2026-12-22-faery-garden-performance.html) covered a different 35-second stretch. Each comparison holds the route, clock and render size constant.

## What changed in the level?

The resident limit fell from six to five. Removing the berry carrier kept the lantern keeper, the evening light and the collector’s handoff with the gardener. The remaining five animated meshes and their props match their original assets byte for byte.

The meadow now has 24 decorative blooms, the banks have 72 trios and the pond has nine lilies, half the previous counts. All 91 oak clusters are off. The twelve animated hour flowers, dial surround, 24 tall bellflowers and 12 river bellflowers are unchanged. The live planting controls can restore the previous counts.

| Full lap | Original | Revised |
|---|---:|---:|
| Slowest single second | 19 FPS | 23 FPS |
| Slowest five seconds | 20.0 FPS | 24.8 FPS |
| Slowest fifteen seconds | 20.93 FPS | 25.87 FPS |
| 113–118 seconds · revised minimum | 24.8 FPS | 24.8 FPS |
| Presented frames | 7,485 | 8,355 |
| Average FPS | 25.63 | 28.61 |
| First five seconds | 21.4 FPS | 26.2 FPS |
| 85–90 seconds · before the bench | 20.0 FPS | 25.8 FPS |
| 90–95 seconds · bench | 27.0 FPS | 28.8 FPS |
| 285–290 seconds · return | 20.6 FPS | 26.4 FPS |
| Presentation intervals longer than two refreshes | 2,172 of 7,484 (29.0%) | 1,138 of 8,354 (13.6%) |
| Main-thread frames above the 30 FPS CPU budget | 3,956 of 7,484 (52.9%) | 1,736 of 8,354 (20.8%) |

Only the two pacing runs are used to compare the gardens. The old resident slider hides the lantern keeper first, so it cannot reproduce the revised roster. We used the same native binaries and two level exports. One lap per garden establishes the observed combined difference. It cannot assign an FPS gain to each change or measure run-to-run variation.

## Where does the CPU time go?

All timings below are **normalized scanlines** at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. At 30 FPS the budget is **2,250 scanlines per frame**. The device reported a display refresh of 59.94 Hz. Presentation intervals use that measured refresh.

| Per frame | Original | Revised | Change |
|---|---:|---:|---:|
| Elapsed scanlines | 2,634 | 2,359 | -10.4% |
| Main-thread CPU scanlines | 2,346 | 2,030 | -13.5% |
| Scene CPU scanlines | 1,583 | 1,312 | -17.1% |
| Update CPU scanlines | 611 | 568 | -7.1% |
| Director CPU scanlines within update | 347 | 306 | -11.8% |
| Draws | 105.5 | 95.8 | -9.3% |
| Exact face tests | 51,534 | 41,046 | -20.4% |
| Static index bytes | 185,450 | 144,573 | -22.0% |
| Streamed vertex bytes | 1,524,408 | 1,270,416 | -16.7% |

### Where the revised garden still misses 30 FPS

At **113–118 seconds** both runs presented 124 frames. The revised garden saved only 71 CPU scanlines per frame here, compared with 704 at the old minimum. The following means use complete main-thread intervals in the exact five-second spans.

| Lap seconds | Original CPU | Revised CPU | Revised scene | Revised update | Revised frames above budget |
|---|---:|---:|---:|---:|---:|
| 85–90 · original minimum | 3,114 | 2,410 | 1,678 | 582 | 125 of 128 |
| 113–118 · revised minimum | 2,530 | 2,460 | 1,551 | 742 | 87 of 123 |
| 225–230 · after second bench cut | 2,955 | 2,411 | 1,563 | 701 | 123 of 127 |

The revised minimum still averaged **210 CPU scanlines above budget**. The nearby 114.7–119.8 second engine window attributed 438 scanlines to the director. That dropped to 302 in the next window. Scene CPU also fell, from 1,514 to 1,306. Replay the departures from both bench shots, including the longest presentation gap at 117.4 seconds, and break down director work alongside submission. These counters cannot identify a single responsible director function.

### Frame spikes

| Scanlines | Original | Revised |
|---|---:|---:|
| Presentation gap · 99th percentile | 5,631 | 4,505 |
| Longest presentation gap | 6,757 at 223.5 s | 5,631 at 117.4 s |
| Main-thread CPU · 99th percentile | 3,301 | 2,721 |
| Peak main-thread CPU | 3,788 at 81.9 s | 3,153 at 82.6 s |

The longest gap and the highest CPU sample can come from different frames. Treat isolated spikes as candidates to reproduce. A second pass with detailed timers also found the original garden slow near the first bench cut and the return to the oak. Its lowest rolling five-second average was 19.6 FPS at 82–87, 83–88, 84–89 and 286–291 seconds.

### Inside the renderer before and after the reduction

The revised garden’s **slowest five seconds with detailed timers were 24.0 FPS at 84–89 seconds**. That pass averaged 27.73 FPS. The original pass averaged 24.52 FPS. Draw submission remained the largest measured render cost. Face selection and preparing animated geometry now cost about the same across the lap, but face selection still rises sharply on the approach to the bench.

| CPU scanlines per sampled frame | Original | Revised | Share of revised render |
|---|---:|---:|---:|
| Draw submission · static and streamed GL calls | 499 | 414 | 23.9% |
| Face selection · test baked faces for visibility | 347 | 265 | 15.3% |
| Streamed geometry · prepare changing vertices | 312 | 259 | 15.0% |
| State · prepare batches outside transfers and draws | 167 | 142 | 8.2% |
| Index construction · expand and queue surviving triangles | 123 | 91 | 5.3% |
| Index upload · transfer static indices | 97 | 83 | 4.8% |
| Vertex upload · transfer streamed vertices | 59 | 43 | 2.5% |

Other scopes include transforms, traversal, static mesh setup, bloom and compositing. Draws and transfers have separate timers. The director runs outside the renderer. In the pacing runs its mean fell from **347 to 306 scanlines**, about 54% of the revised update. It covers position prediction and update, including settings, camera, choreography, lights and the diagnostic clock markers.

| Render CPU calibration | Original | Revised |
|---|---:|---:|
| Detailed samples | 1,408 | 1,590 |
| Control frames | 4,224 | 4,769 |
| Mean detailed render in scanlines | 2,239 | 1,729 |
| Mean control render in scanlines | 1,565 | 1,279 |
| Additional CPU in detailed frames | 43% | 35% |

The renderer rotates through detailed timers, GPU probes and control frames. Those extra timers affect both the cost and when the slowest section occurs. Use the pacing runs to judge FPS. The table below locates work around each slow stretch. It pairs the complete engine windows containing seconds 87, 115 and 227 in each run. Their boundaries differ slightly. The [interactive timeline](../diagnostics/faery-garden-lap-2026-12-22/index.html) gives the exact spans.

| Near lap second · original → revised | Draw | Face | Build | Upload | Director |
|---|---:|---:|---:|---:|---:|
| 87 · before first bench | 737 → 588 | 738 → 481 | 254 → 162 | 145 → 124 | 383 → 328 |
| 115 · after first bench | 542 → 451 | 330 → 277 | 119 → 98 | 108 → 89 | 474 → 438 |
| 227 · after second bench | 697 → 553 | 546 → 362 | 191 → 127 | 136 → 111 | 496 → 441 |

All five columns use normalized CPU scanlines. The first four come from render samples. The director comes from the pacing runs. The revised garden spent considerably more on face selection near second 87 than at second 115. At second 115, the director cost rose while face selection fell. Compare both sections to avoid improving one bottleneck while leaving the other in place.

### The slow section just before the bench

The original garden reached its lowest five-second average of **20.0 FPS at 85–90 seconds**. The nearby engine window shows why. The table pairs each pacing window with the nearest window of the detailed pass. The timers have independent boundaries. Draw, face, build and upload columns are CPU scanlines from the detailed run. The director and main thread come from the pacing run.

| Lap seconds | FPS | Draws | Exact face tests | Index bytes | Draw | Face | Build | Upload | Director | Main thread |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4.4–9.4 | 20.97 | 149 | 87,440 | 338,293 | 777 | 595 | 214 | 143 | 367 | 2,993 |
| 54.6–59.6 | 29.87 | 79 | 33,142 | 114,568 | 338 | 222 | 78 | 65 | 243 | 1,888 |
| 84.7–89.7 | 20.18 | 145 | 100,785 | 307,817 | 737 | 738 | 254 | 145 | 383 | 3,104 |
| 94.7–99.7 · bench | 27.57 | 95 | 38,515 | 143,697 | 416 | 237 | 83 | 82 | 436 | 2,220 |
| 154.8–159.9 | 30.01 | 52 | 23,519 | 77,075 | 234 | 137 | 43 | 43 | 284 | 1,709 |

The original main thread used **854 scanlines more than the budget** in the 84.7–89.7 second engine window. By the bench close-up, the director was 53 scanlines more expensive and the whole frame had become 885 scanlines cheaper on the CPU. The scene explains the slowdown. The opening and pre-bench views also have similar draw counts, yet the latter tests 13,345 more faces. Static index reuse that depends on an unmoving camera would miss this work.

## Which changes remove geometry?

These are [desktop counters](../diagnostics/faery-garden-lap-2026-12-22/desktop.json) at two frozen Cottage Walk positions. The rows are cumulative. The first view is at 10:05:16. The second is at 10:06:42, just before the bench. The frames contain the same lighting and camera within each comparison.

| Garden | Opening draws | Opening face tests | Opening index bytes | Pre-bench draws | Pre-bench face tests | Pre-bench index bytes |
|---|---:|---:|---:|---:|---:|---:|
| Original | 148 | 87,637 | 338,910 | 142 | 99,979 | 293,718 |
| Five residents | 146 | 87,469 | 338,430 | 140 | 99,811 | 293,262 |
| Also remove canopy flowers | 140 | 61,369 | 224,184 | 134 | 81,251 | 236,022 |
| Also halve meadow, bank and pond flowers | 133 | 55,743 | 203,772 | 127 | 67,254 | 194,292 |

Removing the canopy flowers saved six draws in both views and eliminated **26,100** and **18,560** exact face tests. Halving the other decorative flowers saved **5,626** and **13,997** more. The resident change chiefly affects animation and streaming. Streamed bytes per frame fell from 1,524,408 to 1,270,416 in both views.

## The night walk changes the bottleneck

**The slowest five seconds fell from 24.8 FPS in daylight to 20.2 FPS at night.** With the reduced planting and five residents, the second bench shot is now the most demanding part of these two walks. It dropped from **28.8 to 20.2 FPS at 215–220 seconds**. Starting the window one or two seconds later also gave 20.2 FPS. The night walk was slower in all 58 complete, non-overlapping five-second intervals.

![Rolling day and night FPS, time off CPU during EGL swap and cottage draw calls saved in the desktop experiment](../diagnostics/faery-garden-lap-2026-12-22/materials.svg)

The first two plots show the two normal cast1 pacing runs. The third shows the separate desktop experiment at the same camera positions. The paired cast1 test below measures the FPS effect.

| Revised garden · 292 seconds | Day · 10:05:16 | Night · 22:05:16 |
|---|---:|---:|
| Slowest second | 23 FPS | 20 FPS |
| Slowest five seconds | 24.8 FPS | 20.2 FPS |
| Slowest fifteen seconds | 25.87 FPS | 21.13 FPS |
| Whole lap | 28.61 FPS | 24.29 FPS |
| Presented frames | 8,355 | 7,094 |
| Gaps longer than two refreshes | 13.6% | 45.7% |
| Longest gap in scanlines | 5,631 at 117.4 s | 6,757 at 219.3 s |

All twelve visible window gates were on throughout the night walk. The two runs use the same camera path and animation schedule twelve hours apart. Both include the original porch ranking. The comparison includes every natural change in the night scene, so it cannot price the lamps alone.

### Where the extra frame time went

The bench shot and its departure need different fixes. At the bench, **92 of 100 night frames used less than the CPU budget**, yet presentations fell to 20.2 FPS. Immediately after the cut, all 117 complete frames exceeded the CPU budget. Use both stretches when judging an optimization.

| Lap seconds | FPS | Elapsed | Thread CPU | Off CPU during swap | CPU over budget |
|---|---:|---:|---:|---:|---:|
| 215–220 · day | 28.8 | 2,338 | 2,030 | 74 | 6 of 143 |
| 215–220 · night | 20.2 | 3,334 | 2,115 | 869 | 8 of 100 |
| 225–230 · day | 25.6 | 2,632 | 2,411 | 46 | 123 of 127 |
| 225–230 · night | 23.6 | 2,867 | 2,458 | 105 | 117 of 117 |

Times are mean normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. At the bench, elapsed time rose by 996 scanlines. Of that increase, **794 scanlines** were spent off the main CPU inside EGL swap, about 80%. This is elapsed time between swap markers minus the CPU consumed by the thread during that call. It can include waiting for available buffers, display pacing and scheduling. It cannot identify a particular GPU pass by itself.

### What changes on the GPU at night?

**The second bench shot fell from 28.8 to 20.2 FPS at 215–220 seconds.** Both the scene and bloom GPU timers reached their highest five-second medians there. Relative to the same daylight shot, the scene interval grew by **88%** and the bloom interval by **95%**. The final composite was faster at that spot and almost unchanged across the full lap.

![Matched day and night GPU query medians for scene rendering, bloom and final composite across Cottage Walk](../diagnostics/faery-garden-lap-2026-12-22/night-gpu.svg)

| Lap seconds · day → night | Presented FPS | Scene | Bloom | Composite | Valid queries |
|---|---:|---:|---:|---:|---:|
| 95–100 · first bench | 29.0 → 21.0 | 1,694 → 2,986 | 1,467 → 2,759 | 291 → 218 | 28 → 20 |
| 205–210 · approach | 29.8 → 28.6 | 1,380 → 1,751 | 1,184 → 1,523 | 217 → 252 | 29 → 26 |
| 210–215 · second bench | 29.2 → 21.0 | 1,642 → 3,015 | 1,440 → 2,780 | 217 → 218 | 29 → 21 |
| 215–220 · second bench | 28.8 → 20.2 | 1,692 → 3,179 | 1,468 → 2,860 | 288 → 218 | 28 → 19 |
| 225–230 · departure | 25.6 → 23.6 | 1,570 → 2,113 | 1,238 → 1,802 | 217 → 218 | 25 → 22 |
| Full lap | 28.61 → 24.29 | 1,556 → 2,089 | 1,243 → 1,766 | 217 → 217 | 1,620 → 1,351 |

FPS comes from the pacing runs. The three timing columns show median GPU elapsed queries in normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The [day](../diagnostics/faery-garden-lap-2026-12-22/garden-render.json) and [night](../diagnostics/faery-garden-lap-2026-12-22/night-render.json) render profiles used the same native libraries and 800 × 450 scene size. Both discarded disjoint queries during warm-up. Every scored interval had valid measurements. The instrumented night lap averaged 23.14 FPS and bottomed out at 19.4 FPS over seconds 217–222, confirming the location of the slowdown.

The scene and bloom medians rose at night in all 58 complete five-second intervals. Across the whole lap the scene median rose 34% and bloom rose 42%. GPU work can cross timer boundaries, as the [earlier bloom toggle](2026-12-22-faery-garden-performance.html) demonstrated. **Do not add the columns or translate either increase directly into potential FPS.** In particular, the bloom timer can include waiting for earlier scene work.

### What did the earlier lighting switches show?

The [21 December Færy Garden comparison](../diagnostics/faery-garden-2026-12-21/cast1-lighting.md) already tested both features separately on cast1. Job J‑54d7381e34c9 froze Journey at 22:08:33 with seven houses and six residents at 640 × 360. Each complete window counted four seconds of presentations after the switch settled.

| Frozen Journey view | First window | Second window |
|---|---:|---:|
| Both effects on | 26.25 FPS | 26.50 FPS |
| Cottage spill off | 26.75 FPS | 27.25 FPS |
| Bloom off | 26.00 FPS | Incomplete |

Turning off spill gained 0.50 and 0.75 FPS. The single complete bloom-off window showed no gain. A [separate native 1080p test](2026-12-22-faery-garden-performance.html) raised cast1 from 8.05 to 9.08 FPS with bloom disabled. The cost depends on the workload. Neither earlier test isolates the two effects on the moving 800 × 450 bench shot with twelve cottages and five residents.

Keep both effects enabled. A comparison on the current route would need to hold the visible windows and camera fixed across repetitions, change one setting at a time and check both the bench and the departure. Disabling spill now also skips the director’s light selection, so its FPS difference would include CPU and GPU work.

### Porch light cleanup

The director used to search for the nearest nine doorways when all windows were dark. It now clears the sixteen light powers, then skips that search when no visible window is lit or Cottage spill is disabled. It uses the actual window gates, including twilight and live settings. With lights on it still ranks the candidates, lights up to eight doorways and uses the ninth distance to fade the cutoff. The level tests cover transitions from night to day and back, disabling spill, and changing the house count.

This is cleanup. The fully lit path still does the work. Neither pacing reference includes the shortcut, and both material variants include it. No FPS gain is attributed to it.

## Do fewer cottage draws help on top of the reduction?

**No FPS gain showed up on cast1.** At the night bench, 215–220 seconds stayed at **20.2 FPS**. The slowest five seconds anywhere on the route went from 20.2 to 20.0 FPS, a difference of one presented frame. The CPU-heavy departure gained one frame. Over the whole lap, grouping saved 14.8% of draw calls and 4.2% of render CPU, yet the device presented twelve fewer frames.

| Night walk on cast1 | Original order | Grouped |
|---|---:|---:|
| Slowest second | 20 FPS | 20 FPS |
| Slowest five seconds · 217–222 | 20.2 FPS | 20.0 FPS |
| Slowest fifteen seconds · 210–225 | 21.07 FPS | 21.00 FPS |
| 85–90 seconds · first bench approach | 24.2 FPS | 24.4 FPS |
| 113–118 seconds · daylight minimum | 23.6 FPS | 23.0 FPS |
| 215–220 seconds · second bench | 20.2 FPS | 20.2 FPS |
| 225–230 seconds · second departure | 23.4 FPS | 23.6 FPS |
| Whole lap · 292 seconds | 24.29 FPS | 24.25 FPS |
| Presentations | 7,093 | 7,081 |
| Gaps longer than two refreshes | 45.8% | 46.4% |
| Draws per frame | 108.71 | 92.66 |
| Render CPU in scanlines | 1,352 | 1,294 |
| Director CPU in scanlines | 328 | 329 |

The grouped lap was faster in 20 of 58 complete non-overlapping five-second windows, tied in 13 and slower in 25. The largest changes in either direction were 0.8 FPS. The 99th-percentile presentation gap stayed at 4,505 scanlines and the longest stayed at 6,757. All timing figures are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout.

Both laps used the same diagnostic APK, with the original order first and grouped second. The clock replayed 22:05:16–22:10:08 with twelve lit cottages. We verified the live switch, both bench cutaways and 292 camera samples per lap. The extra hidden models and profiling settings were present on both laps. The earlier night pacing run is a separate reference. One paired run cannot establish a small regression or exclude run-to-run variation.

**Keep the original cottage order.** The test removed submission work but failed to improve either sustained performance or the worst stretch. Revisit grouping if a moving scene shows that submission limits its frame rate.

### Desktop checks on the reordered meshes

The grouped models saved 5–23 indexed triangle draws per view in the twelve-house garden. The most expensive night bench shot saved fewer than the departure.

| Matched night views | Average draws saved per view on desktop |
|---|---:|
| 85–90 seconds · before first bench | 17.8 |
| 113–118 seconds · daylight minimum | 21.0 |
| 215–220 seconds · night minimum | 13.4 |
| 225–230 seconds · CPU-heavy departure | 21.2 |
| 285–290 seconds · return to the oak | 23.0 |
| All 292 samples | 16.4 |

A diagnostic export used a live switch to group opaque cottage faces by texture and lighting. It changed triangle order while retaining each triangle, its material, vertices and world transform. We inspected the full 1920 × 1080 RGB capture buffer before desktop scaling. The engine’s own PNG provided an independent check of the readback. Each sample matched in pixels and submitted index count across all three comparisons.

| Desktop GL comparison | Identical views | Draws saved per view |
|---|---:|---:|
| [Day · 12 houses](../diagnostics/faery-garden-lap-2026-12-22/image-check-10-12.json) | 292 of 292 | 5–23 |
| [Night · 12 houses](../diagnostics/faery-garden-lap-2026-12-22/image-check-22-12.json) | 292 of 292 | 5–23 |
| [Night · 16 houses](../diagnostics/faery-garden-lap-2026-12-22/image-check-22-16.json) | 292 of 292 | 5–31 |

These checks cover one view per second on one GL implementation. Sorting can still change equal-depth overlaps on other meshes or hardware. The production models keep their original order. The [generic renderer proposal](../plans/2026-12-22-static-mesh-prelit-batching.html) would instead carry the lighting choice per vertex and preserve triangle order. It requires its own measurement of eligible batch boundaries and its own speed test.

## Does skipping unreachable lights help?

**The slowest five seconds rose from 15.2 to 18.2 FPS (+19.7%) on cast1.** Both minima occurred at 217–222 seconds, the end of the second bench shot. At 225–230 seconds the gain was only 0.2 FPS. The main thread exceeded the 30 FPS budget on every measured frame of that departure in both runs.

![Five-second FPS on cast1, time off CPU during swap and desktop shader coverage](../diagnostics/faery-garden-lap-2026-12-22/visibility.svg)

| Moving night lap, 23 December | Off | On |
|---|---:|---:|
| First approach, 85–90 s | 23.6 FPS | 24.0 FPS |
| First bench, 95–100 s | 18.6 FPS | 20.0 FPS |
| First departure, 113–118 s | 20.0 FPS | 19.8 FPS |
| Second bench, 215–220 s | 16.6 FPS | 18.4 FPS |
| Worst five seconds, 217–222 s | 15.2 FPS | 18.2 FPS |
| Second departure, 225–230 s | 20.2 FPS | 20.4 FPS |
| Worst 15 seconds, 210–225 s | 18.13 FPS | 19.40 FPS |
| Full 292 seconds | 21.82 FPS | 22.33 FPS |

The enabled run presented 147 more frames (+2.3%). Of 58 non-overlapping five-second windows, 37 improved, 17 tied and four lost 0.2 FPS each. The worst single second rose from 15 to 18 FPS. Gaps longer than two refreshes fell from 70.8% to 66.1% of presentations, although gaps of five refreshes or longer rose from 56 to 74. The 99th percentile gap increased from 4,505 to 5,631 scanlines. The longest gap stayed at 6,757 scanlines.

At 217–222 seconds, time off CPU inside EGL swap fell from 1,266 to 760 scanlines per frame. Main-thread CPU fell from 2,307 to 2,224 scanlines there and averaged 2,174 and 2,182 across the lap. The largest observed saving was in waiting for presentation. These profiles cannot isolate GPU execution time. All scanline figures are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The device reported 59.94 Hz.

**What the switch changes.** A mesh outside the reach of every local light can use a shader that omits local lighting. Cottage spill, lit windows and three levels of bloom stayed active. On desktop GL, all [292 sampled RGB images](../diagnostics/faery-garden-lap-2026-12-22/visibility-images.json) matched exactly and each view retained the same indexed draw and index counts. The simpler shader handled 8,532 draws and 23.6% of submitted triangle indices across the lap, including just 6.7% of indices at 217–222 seconds. These counts do not measure shaded pixels. Pixel equality was checked on desktop only.

**Initial test.** The reverse-order follow-up below supersedes the initial decision to wait. This pair used the same APK, first off and then on, with the level clock advancing from 22:05:16 to 22:10:08. The scorer verified 292 camera positions, all twelve lit cottages and the live value on each pass. The earlier build reached 20.2 FPS at its worst and averaged 24.29 FPS. Even the faster of these new runs fell short of both numbers. The follow-up separates the library change from the level and repeats the test in reverse order.

## Cast1 follow-up · 23 December

**With the new fairy textures, translucent wings and light skipping, the slowest five seconds reached 15.2 FPS.** The [combined lap](../diagnostics/faery-garden-lap-2026-12-22/repeat-combined.json) averaged 22.11 FPS and its worst 15 seconds averaged 17.67 FPS. The low point still comes at the second bench. The 30 FPS goal remains open.

![Cast1 frame showing the blue and green fairies, the bridge visible through the green wings and the solid pearl rims](../diagnostics/faery-garden-lap-2026-12-22/bench.jpg)

[Watch the cast1 bench sequence](../diagnostics/faery-garden-lap-2026-12-22/bench.mp4). The garden remains visible through the membranes while the bodies and rims stay opaque. I saw no obvious texture sliding or disappearing wing panels in the sampled frames. The first recording missed the close-up. Job J‑3117628fc992 looped a moving daytime segment to capture it. The full recording contains 143 frames over 28.72 seconds, too sparse to establish smooth motion or exclude brief flicker. The FPS measurements below come from separate unrecorded nighttime runs.

### How much did the wings cost?

All runs scored the same moving Cottage Walk from 22:05:16 to 22:10:08, including both bench cutaways. The scene was 800 × 450 with 1920 × 1080 output, twelve lit cottages, five residents, seed 121, bloom and spill on, FPS visible and the settings panel hidden. After 15 seconds of warm-up the coordinator captured 355 seconds. Each 292-second lap passed camera, lighting, setting and presentation coverage checks. The opacity test uses the same textured meshes in both modes. Only the 48 membrane triangles per fairy switch between opaque and 56% opacity.

![Rolling five-second FPS for the native library comparison and both orders of the wing experiment](../diagnostics/faery-garden-lap-2026-12-22/repeat.svg)

| Light skipping | Wings in run order | Slowest 5 s | Second bench, 210–222 s | Slowest 15 s | Lap FPS | Gaps ≥5 refreshes |
|---|---|---:|---:|---:|---:|---:|
| Off | [Translucent](../diagnostics/faery-garden-lap-2026-12-22/repeat-glass.json) | 15.0 | 15.75 | 16.93 | 21.54 | 79 |
| Off | [Opaque](../diagnostics/faery-garden-lap-2026-12-22/repeat-solid.json) | 15.0 | 16.58 | 17.60 | 21.68 | 101 |
| Off | [Opaque](../diagnostics/faery-garden-lap-2026-12-22/repeat-solid2.json) | 15.0 | 16.25 | 17.40 | 21.76 | 74 |
| Off | [Translucent](../diagnostics/faery-garden-lap-2026-12-22/repeat-glass2.json) | 15.0 | 16.00 | 17.20 | 21.62 | 84 |
| On | [Opaque](../diagnostics/faery-garden-lap-2026-12-22/repeat-lit-solid.json) | 15.6 | 17.33 | 18.27 | 22.17 | 99 |
| On | [Translucent](../diagnostics/faery-garden-lap-2026-12-22/repeat-lit-glass.json) | 15.4 | 16.67 | 17.67 | 22.09 | 93 |

**Keep the translucent wings.** With light skipping enabled, opacity changed the minimum by just one frame over five seconds and the mean by 0.08 FPS. A single pair cannot distinguish such a small difference from run variation. The 12-second bench result favors opaque wings in all three comparisons. The separate 15.2 FPS result above uses the usual material order without the diagnostic wing switch.

With light skipping off, both run orders showed a 0.14 FPS average cost and no measurable change to the five-second minimum. Over the whole bench shot the cost ranged from 0.25 to 0.83 FPS. Rare long gaps changed direction between pairs. Each value counts intervals between presentations on the 59.94 Hz output.

### Should light skipping default on?

**Yes for Færy Garden.** Reversing the order in the original APK reproduced the improvement on the untextured fairies. The [enabled replay](../diagnostics/faery-garden-lap-2026-12-22/repeat-reverse-on.json) ran first at 18.2 FPS worst and 22.43 FPS overall. The [disabled replay](../diagnostics/faery-garden-lap-2026-12-22/repeat-reverse-off.json) followed at 15.4 and 21.90 FPS. Both minima were at 217–222 seconds. Gaps lasting five refreshes or more went from 61 off to 54 on, reversing the direction of the first pair. Enabling the setting did not change any of the [292 sampled desktop images with textured fairies](../diagnostics/faery-garden-lap-2026-12-22/combined-images.json). Desktop parity does not establish exact pixel identity on cast1.

### What caused the earlier 20.2 to 15.2 FPS drop?

**The native library alone reproduced the drop.** The old level and all of its assets stayed byte-identical. The APK replays changed only the ARMv7 library used by cast1 and packaging signatures. The fairy artwork postdates this regression.

| Original level | Worst 5 s | Full lap | Departure, 225–230 s |
|---|---:|---:|---:|
| [Original APK replay](../diagnostics/faery-garden-lap-2026-12-22/repeat-old.json) | 20.2 | 24.41 | 23.6 |
| [Immediately before the shader merge](../diagnostics/faery-garden-lap-2026-12-22/repeat-pre.json) | 20.0 | 24.39 | 23.4 |
| [Newer library](../diagnostics/faery-garden-lap-2026-12-22/repeat-cross.json) | 15.2 | 21.87 | 20.2 |

At 217–222 seconds main-thread CPU rose from 2,080 to 2,307 scanlines. Time off CPU inside EGL swap rose from 1,006 to 1,256 scanlines. Both contributed to the slower frames. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of measured physical scanout.

The unmodified parent `d1d00857a` includes static-model sharing. It stayed within 0.2 FPS of the original minimum. The later diagnostic library includes shader merge `5e07c7ca9`. That narrows the regression to the merge interval, which includes changes to normals, lighting, fog and materials. It does not identify an individual instruction. The default fragment shader in [backend_modern.cc](../../wfsource/source/gfx/glpipeline/backend_modern.cc) now has a runtime choice between interpolated and per-pixel lighting. Watercolor is conditional at shader compilation. The 24 December test below holds the rest of the renderer fixed and specializes this choice at compile time.

The [detailed run](../diagnostics/faery-garden-lap-2026-12-22/repeat-cross-render.json) and its [retry](../diagnostics/faery-garden-lap-2026-12-22/repeat-retry-render.json) both reported all GPU queries pending and returned zero completed elapsed queries. Neither supplies a GPU cost breakdown. The CPU figures and presentation counts come from the separate pacing runs. The earlier GPU chart applies only to the older renderer.

### Dedicated interpolated lighting on 24 December

![Rolling five-second FPS before and after the merge, followed by the paired shader test and time off CPU in EGL swap](../diagnostics/faery-garden-lap-2026-12-22/interpolated.svg)

**The shader recovered the five FPS lost at the second bench.** The original 20.2 FPS measurement used earlier artwork. With the current artwork the dedicated shader reached 20.0 FPS at the same point, matching the pre-merge replay. The full lap still trails the older 24.39 FPS replay. This single pair measures the effect of the variant on the current build. It cannot attribute the entire historical slowdown to one change.

| Nighttime cast1 interval | [General shader](../diagnostics/faery-garden-lap-2026-12-22/repeat-shader-off.json) | [Dedicated shader](../diagnostics/faery-garden-lap-2026-12-22/repeat-shader-on.json) |
|---|---:|---:|
| First bench, 90–102 s | 19.92 FPS | 20.00 FPS |
| Second bench, 210–222 s | 16.25 FPS | 20.00 FPS |
| Previous bottleneck, 217–222 s | 15.00 FPS | 20.00 FPS |
| Departure, 225–230 s | 20.20 FPS | 22.00 FPS |
| Worst rolling 5 s | 15.00 FPS | 19.80 FPS |
| Worst rolling 15 s | 17.27 FPS | 19.93 FPS |
| Full 292 s | 21.81 FPS | 22.78 FPS |

Of 58 complete non-overlapping five-second intervals, 44 improved, 11 tied and three lost one frame each. The three losses were at 120–125, 170–175 and 255–260 seconds. They coincide with the new minimum. Gaps of five or more refreshes fell from 121 to 109. The longest gap stayed at six refreshes, moving from 93.7 to 288.0 seconds.

At 217–222 seconds the mean time off CPU in EGL swap fell from 1,362 to 899 scanlines and main-thread CPU fell from 2,459 to 2,300 scanlines. Across the specialized lap, 3,742 of 6,651 measured frames still exceeded the 30 FPS main-thread budget of 2,250 scanlines. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The next CPU comparison should replay the three slow stretches above.

Both cast1 jobs ran the same [diagnostic APK](../diagnostics/faery-garden-lap-2026-12-22/builds.json). Job J‑5ae26ee3ab19 ran first with specialization enabled. J‑3eadd99075c3 reused that installation with the switch off. Both advanced from 22:05:16 through 22:10:08 with the textured fairies, translucent wings, twelve lit cottages, bloom, batching, frustum culling and unreachable-light skipping. The [scorer](../diagnostics/faery-garden-lap-2026-12-22/analyze.py) checks the switch, route and lighting once a second. All four specialized programs linked on cast1.

The general shader chooses between vertex lighting and per-pixel lighting at runtime. The dedicated GL program lets the compiler discard the Phong normal transform and per-pixel diffuse calculation. It keeps the same vertex illumination, local lights, textures and alpha. Separate programs cover batched and individual draws with and without local lights. Phong materials, style effects and diagnostic workload modes keep their existing paths. A link failure falls back to the general program.

[Desktop GL checks](../diagnostics/faery-garden-lap-2026-12-22/interpolated-images.json) matched all 292 full-resolution RGB samples exactly. The specialized programs handled 30,569 indexed draws across those views. The check also passed after moving the live switch from the experimental descriptor into Rendering and rebuilding the level. These are software-rendered desktop samples. The cast1 measurements count presented frames and do not establish device pixel identity or isolate individual GPU instructions.

### Where does the CPU time go at 255–260 seconds?

**At 800 × 450, all three slow stretches averaged 19.8 FPS.** They differ in what limits the frame rate. Draw submission and face selection grew most at 255–260 seconds relative to the GPU-heavy stretch at 170–175 seconds. The director cost slightly less at 255 seconds.

| Moving night lap | 50–55 s | 120–125 s | 170–175 s | 255–260 s |
|---|---:|---:|---:|---:|
| Presented FPS | 29.6 | 19.8 | 19.8 | 19.8 |
| Main-thread CPU | 2,019 | 2,295 | 2,021 | 2,470 |
| Scene CPU | 1,193 | 1,424 | 1,132 | 1,599 |
| Update CPU | 681 | 729 | 747 | 712 |
| Off CPU in EGL swap | 83 | 848 | 1,027 | 355 |
| Whole-frame GPU | 1,779 | 3,123 | 2,840 | 2,572 |

All times in this section are normalized scanline equivalents at 60 Hz and 1,125 scanlines per refresh. They do not measure physical scanout. The 30 FPS budget is **2,250 scanlines**. CPU and GPU work overlap. Time off CPU in swap can include scheduling and waiting for presentation.

The [pacing run](../diagnostics/faery-garden-lap-2026-12-22/repeat-shader-on.json) measured 98 of 99 complete frames above the main-thread budget at 255–260 seconds. The earlier 99 of 100 count used the adjacent engine window at 255.138–260.180 seconds. At 170–175 seconds only 2 of 99 exceeded the budget. The whole-frame GPU figures use the closest complete engine windows, with 99 and 98 valid queries respectively.

| Per-frame work | 50–55 s | 120–125 s | 170–175 s | 255–260 s |
|---|---:|---:|---:|---:|
| Draw submission · CPU scanlines | 325 | 443 | 293 | **515** |
| Face selection · CPU scanlines | 193 | 256 | 164 | **306** |
| Index construction · CPU scanlines | 72 | 99 | 62 | **119** |
| Index upload · CPU scanlines | 63 | 89 | 60 | 105 |
| Streamed geometry · CPU scanlines | 276 | 279 | 287 | 276 |
| Director · CPU scanlines | 438 | 462 | 471 | **455** |
| Draw calls | 77.7 | 107.7 | 70.1 | 124.6 |
| Exact face tests | 30,417 | 40,530 | 24,714 | 47,229 |
| Static index bytes uploaded | 103,582 | 151,487 | 85,506 | 170,486 |

[Detailed render job J‑8a31ab6ad448](../diagnostics/faery-garden-lap-2026-12-22/repeat-shader-render.json) used the same ARMv7 library and assets as the pacing run. Its 292-second average was 22.38 FPS versus 22.78 FPS with pacing. The five-second minimum was 19.8 FPS in both. The detailed scope timers ran on one frame in five. At 255.005–260.049 seconds those 20 frames averaged 2,071 render CPU scanlines against 1,553 on controls, a 33.4% instrumentation penalty. Use the individual scopes to rank costs. Summing them with the pacing figures would overstate the cost of ordinary rendering.

- [Draw calls](../../wfsource/source/gfx/glpipeline/backend_modern.cc) measure CPU work inside `glDrawElements` and `glDrawArrays`. State setup used another 184 scanlines at 255 seconds.
- [Face selection and index construction](../../wfsource/source/gfx/glpipeline/static_mesh.cc) test baked faces and queue indices for the surviving triangles. The index upload has its own timer.
- [Director work](../../wfsource/source/game/level.cc) covers position prediction and update, including the [night script](../../wflevels/faery_garden/director.py) and diagnostic clock markers. It used 455 of 710 update scanlines in the adjacent pacing window. This timer does not distinguish camera, choreography and light ranking.

The renderer submits about 54 additional draws and tests about 22,500 additional faces per frame compared with 170 seconds. In contrast, the streamed geometry cost changes by just 11 scanlines. A useful CPU test would reject more invisible static geometry **before** selecting faces and submitting draws. Check the approach at 84–90 seconds too. It peaked near 68,000 exact face tests per frame, and the longest main-thread CPU frame on this lap occurred at 88.5 seconds.


### Does the 170–175 second slowdown depend on pixel count?

**Yes. Reducing the scene to one quarter as many pixels brought this stretch from 19.8 to 30.0 FPS.** The [400 × 225 diagnostic lap](../diagnostics/faery-garden-lap-2026-12-22/repeat-quarter-pacing.json) used the same level bundle, native library, specialized lighting and 1920 × 1080 output. Only the requested scene dimensions changed. The normal scene remains 800 × 450.

![FPS over the moving lap, whole-frame GPU costs at both resolutions and CPU costs at 800 × 450. Shading marks the three slow stretches.](../diagnostics/faery-garden-lap-2026-12-22/bottlenecks.svg)

| Matched interval | 800 × 450 | 400 × 225 | GPU scanlines at 800 × 450 | GPU scanlines at 400 × 225 |
|---|---:|---:|---:|---:|
| 120–125 s | 19.8 FPS | 25.4 FPS | 3,123 | 1,107 |
| 170–175 s | **19.8 FPS** | **30.0 FPS** | **2,840** | **957** |
| 215–220 s | 20.0 FPS | 24.8 FPS | 3,419 | 1,174 |
| 255–260 s | **19.8 FPS** | **24.6 FPS** | **2,572** | **1,013** |
| Worst rolling 5 s | 19.8 FPS | 22.2 FPS | — | — |
| Worst rolling 15 s | 19.93 FPS | 22.93 FPS | — | — |
| Full lap | 22.78 FPS | 26.27 FPS | 2,409¹ | 932¹ |

¹ Sample-weighted means over the 57 complete engine windows inside each lap. The pacing logs returned 6,397 and 7,448 whole-frame GPU measurements, respectively, with no disjoint windows. GPU scanlines are normalized to 60 Hz and 1,125 scanlines per refresh. A 30 FPS frame has a budget of 2,250 scanlines on each processor.

At **170 seconds**, the main thread changed from 2,021 to 2,010 scanlines. Draw counts stayed near 70 and face tests near 24,700. Time off CPU inside EGL swap fell from 1,027 to 75 scanlines. The GPU timer fell by 66%. Together these observations support a pixel-dependent bottleneck. The resolution change affects scene fragments, render-target traffic and the bloom chain together.

At **255 seconds**, both processors exceeded budget at the normal resolution. Reducing GPU work alone helped, but all 122 complete frames in the smaller scene still exceeded the CPU budget. Main-thread CPU averaged 2,509 scanlines. At 225–230 seconds it exceeded budget on every measured frame at both resolutions. The smaller scene's worst five seconds started at 226 and 227 seconds. Include this departure in the next CPU test.

The longest presentation gap fell from six refreshes at 288.0 seconds to five at 89.9 seconds. Gaps of at least five refreshes fell from 109 to one. The output ran at 59.94 Hz. These were separate complete laps with one run per resolution.

**What covers the screen?** The [desktop GL replay](../diagnostics/faery-garden-lap-2026-12-22/coverage.json) counted about 794,300 passing samples per view at 170–175 seconds, or 2.21 times the 360,000 scene pixels. Static geometry using the local-light shader accounted for 786,169 samples, about 99%. Blended samples accounted for 2,762, under 0.4%. The specialized shader can still reject individual light calculations. Counting passing samples does not show how often it does that. The replay reproduced all 292 earlier image hashes.

**Timer limitation.** The detailed render run returned zero completed per-pass queries. On Android, [the outer frame timer](../../wfsource/source/gfx/gl/android_gpu_timer.hp) begins an elapsed query before scene rendering. [The lighting timer](../../wfsource/source/gfx/glpipeline/lighting_timers.inc) then attempts another query on the same target. These scopes conflict. The two pacing runs enable only the outer timer. Use them for aggregate GPU costs. The repair schedules the timers on different frames.


**Profiler repair, 24 December.** The [shared schedule](../../wfsource/source/game/render_profile.hp) reserves one render in five for scene, bloom and composite queries. The other four can issue a whole-frame query. Both query rings invalidate pending samples when either observes a GPU timing reset. In a 100-frame desktop GLES test using Mesa llvmpipe, the old code produced GL errors and no pass results. The repair produced zero errors, 19 completed pass triplets and 79 whole-frame results. Each timer still had its final query outstanding.

**Cast1 returned 1,315 complete sets of GPU pass measurements across the 292-second lap**, up from zero. The [retest, J‑66d8c2b753eb](../diagnostics/faery-garden-lap-2026-12-22/repeat-timer-render.json), averaged 22.52 FPS with detailed profiling. Every interval had measurements, including the last two seconds. The only GPU clock reset came before the first result during warm-up. The 57 complete engine windows also returned 5,059 whole-frame measurements. No query ring filled up and no zero durations were reported.

| Moving night lap | Scene | Bloom | Composite | Whole frame on separate frames |
|---|---:|---:|---:|---:|
| 120–125 s | 2,894 | 2,561 | 217 | 3,051 |
| 170–175 s | 2,520 | 2,343 | 218 | 2,825 |
| 215–220 s | 3,142 | 2,832 | 218 | 3,344 |
| 225–230 s | 2,054 | 1,766 | 217 | 2,369 |
| 255–260 s | 2,224 | 1,929 | 218 | 2,549 |

Values are normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The first three columns give medians for the exact interval. The last gives the mean in the nearest engine window on frames without pass probes. **Do not sum the columns.** At 170 seconds even the first two medians together exceed the whole-frame measurement. The bloom query can include waiting for scene work. Use controlled feature switches to estimate what turning an effect off would save.

### How much do the eight cottage lights cost at 170–175 seconds?

**The moving shot averaged 20.00 FPS with the eight porch lights powered and 29.63 FPS with their power gated off.** This comparison ran at the normal **800 × 450** throughout. All six powered passes measured 20.0 FPS. The six unpowered passes ranged from 29.4 to 29.8 FPS.

| Mean of six passes | Porch lights powered | Power gated off |
|---|---:|---:|
| Presented FPS | 20.00 | 29.63 |
| Whole-frame GPU scanlines | 2,856 | 1,865 |
| Main-thread CPU scanlines | 2,035 | 1,962 |
| Director CPU scanlines | 475 | 450 |
| Off CPU in EGL swap, scanlines | 1,020 | 139 |

[Job J‑de1d49870c16](../diagnostics/faery-garden-lap-2026-12-22/spill.json) replayed the moving 165–180 second shot. After two settling loops, each four-loop block ran off, on, on, off. Three blocks gave twelve scored passes. The [diagnostic script](../diagnostics/faery-garden-lap-2026-12-22/prepare.py) multiplies only the final porch-light powers by zero or one. It keeps the live spill switch on and runs the same light ranking and fades every frame. All twelve glowing windows, the primary light, bloom and translucent wings remain enabled.

FPS and main-thread figures cover the middle five seconds. The closest GPU and director windows began at 169.15–169.60 seconds and stayed within their respective loops. Scanlines are normalized to 60 Hz and 1,125 scanlines per refresh. The whole-frame GPU reduction was **991 scanlines (35%)**, versus 73 on the main thread. The powered replay closely reproduced the full lap's 2,840 GPU scanlines. This is a repeated test of one shot in one session. It cannot predict a full-lap gain.

The [level](../../wfsource/source/game/level.cc) omits zero-power secondary lights. The test therefore measures the total effect of the porch lights, including which draws qualify for simpler shading and changes to the image entering bloom. It does not measure the cost of one shader instruction.

### Can shorter light lists keep the same picture?

**Cast1 averaged 22.53 FPS with filtering off and 24.10 FPS with it on.** The slowest five seconds rose from 19.2 to 19.8 FPS. The slowest 15 seconds stayed at 19.93 FPS. The [per-draw selection plan](../plans/2026-12-24-per-draw-light-selection.html) explains how the renderer combines light lists across meshes while preserving their transforms and draw order.

![Moving lap with filtering off and on, showing presented FPS, whole-frame GPU and main-thread CPU](../diagnostics/faery-garden-lap-2026-12-22/fixtures.svg)

| Matched interval | FPS off → on | GPU scanlines off → on | Main-thread CPU scanlines off → on |
|---|---:|---:|---:|
| 120–125 s | 20.0 → 20.0 | 3,042 → 2,606 | 2,267 → 2,265 |
| 170–175 s | 20.0 → 20.0 | 2,829 → 2,455 | 2,025 → 2,028 |
| 215–220 s | 19.6 → 20.0 | 3,347 → 3,047 | 2,353 → 2,318 |
| 225–230 s | 21.4 → 22.8 | 2,367 → 2,226 | 2,780 → 2,743 |
| 255–260 s | 20.2 → 23.2 | 2,549 → 2,288 | 2,414 → 2,413 |

The [off run, J‑dc4dc50f96ce](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-off.json), ran first. The [on run, J‑e5f0cbdf0f0a](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-on.json), reused the installed APK. Both ran the same 292-second night lap at 800 × 450 with 1080p output, specialized vertex lighting and unreachable-light skipping. The nearest engine windows supplied 6,327 and 6,783 GPU samples across the lap, with no clock resets. Mean GPU work fell from 2,388 to 2,171 normalized scanlines at 60 Hz and 1,125 scanlines per refresh. Main-thread CPU averaged 2,324 and 2,288 scanlines.

At 170 seconds the whole-frame GPU cost fell 13% but remained above the 2,250-scanline budget. At 255 seconds the time off CPU in EGL swap fell from 367 to 97 scanlines. The CPU exceeded budget on 99 of 100 complete frames with filtering off and 113 of 113 with it on. At 225 seconds every frame exceeded the CPU budget in both runs. Gaps of at least five refreshes fell from 159 to 125. The longest gap in each run lasted six refreshes.

The [desktop replay](../diagnostics/faery-garden-lap-2026-12-22/fixture-images.json) matched all 292 sampled images and retained the same draw and index counts. On static draws using the local-light program, the [average light count weighted by passing samples](../diagnostics/faery-garden-lap-2026-12-22/fixture-counts.svg) fell from 7.98 to 5.01.

### Both run orders · 24 December

**Keep Filter lights per draw off by default.** The moving lap gained **1.57 FPS** with filtering on in the first pair and **0.85 FPS** in reverse. The 255-second stretch gained nearly three FPS both times. The 170-second shot stayed at 20 FPS in all four runs. Neither order improved the slowest 15 seconds.

![Presented FPS in both orders and whole-frame GPU measurements for the reverse pair](../diagnostics/faery-garden-lap-2026-12-22/fixture-orders.svg)

| Presented FPS, in test order | First · off | Second · on | Third · on | Fourth · off |
|---|---:|---:|---:|---:|
| Entire lap | 22.53 | **24.10** | **23.80** | 22.95 |
| Worst rolling 5 s | 19.2 | 19.8 | 19.8 | 19.8 |
| Worst rolling 15 s | 19.93 | 19.93 | 19.93 | 19.93 |
| 120–125 s | 20.0 | 20.0 | 20.0 | 20.0 |
| 170–175 s | 20.0 | 20.0 | 20.0 | 20.0 |
| 215–220 s | 19.6 | 20.0 | 20.0 | 20.0 |
| 217–222 s | 19.2 | 20.0 | 20.0 | 20.0 |
| 225–230 s | 21.4 | 22.8 | 22.4 | 22.0 |
| 255–260 s | 20.2 | **23.2** | **22.8** | 20.0 |

**Where the dips moved.** The original control's 217-second low did not recur. Both filtered runs reached 19.8 FPS over 134–139 seconds, one fewer presentation than the two controls. The first filtered run also dipped at 97 and 130–133 seconds, the second at 135–138 seconds. The reverse control's minimum occurred in windows starting at 91–94, 124–128 and 173–177 seconds. Comparing the worst window alone would hide the repeatable gain at 255 seconds.

| Presentation gaps | Off first | On second | On first in reverse | Off last |
|---|---:|---:|---:|---:|
| At least five refreshes | 159 | 125 | 141 | 78 |
| Longest gap in refreshes | 6 | 6 | 5 | 6 |
| Longest gap at lap second | 286.16 | 291.71 | 231.76 | 106.98 |

Both second launches had fewer long gaps. This pair of tests cannot attribute that change to filtering. All four launches reported thermal status 0. Each used the same frozen APK, seed 121, 12 lit cottages, three bloom levels, 800 × 450 scene and 1080p output. The scorer verified both launch entries, the live switch, route, easing and presentation timestamps. Video recording ran separately.

**GPU savings reproduced.** At 170 seconds the two comparisons, expressed as off → on, measured 2,829 → 2,455 and 2,829 → 2,443 GPU scanlines. Both filtered runs remained above the 30 FPS budget of 2,250. At 255 seconds the main thread waited less in EGL swap, from 367 → 97 and 444 → 95 scanlines off CPU. CPU work changed from 2,414 → 2,413 and 2,355 → 2,442 scanlines. All 113 complete frames in each filtered window exceeded the CPU budget. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout.

[First off · J‑dc4dc50f96ce](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-off.json) · [First on · J‑e5f0cbdf0f0a](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-on.json) · [Reverse on · J‑471a6250a7f8](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-back-on.json) · [Reverse off · J‑60fc3dfc13e4](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-back-off.json)

### Separate render profiles

The [off profile · J‑9f3ed6472e13](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-off-render.json) and [on profile · J‑1eef7f4cd52f](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-on-render.json) used the same native libraries and level data as the pacing APK. Only the profiling flag changed. Detailed CPU sampling added about 35–36% to sampled render work, so the FPS comparison above uses separate pacing runs.

| Moving shot | Whole GPU off → on | Scene | Bloom | Composite |
|---|---:|---:|---:|---:|
| 120–125 s | 3,081 → 2,596 | 2,874 → 2,231 | 2,541 → 2,006 | 217 → 217 |
| 170–175 s | **2,804 → 2,433** | 2,524 → 2,177 | 2,341 → 2,019 | 218 → 217 |
| 215–220 s | 3,360 → 3,027 | 3,092 → 2,785 | 2,813 → 2,484 | 217 → 217 |
| 225–230 s | 2,371 → 2,239 | 2,063 → 1,903 | 1,769 → 1,620 | 217 → 217 |
| 255–260 s | 2,510 → 2,309 | 2,230 → 1,991 | 1,925 → 1,727 | 268 → 217 |

All table entries are normalized scanlines, off → on, at 60 Hz and 1,125 scanlines per refresh. The whole-frame GPU means use the closest complete engine windows. Pass medians use separate probe frames in each exact five-second interval. The driver can defer scene work until bloom. **Do not sum the columns or attribute the bloom drop to cheaper blur.** The two laps returned 1,315 and 1,374 complete pass triplets plus 5,065 and 5,295 whole-frame results in the complete engine windows. Each launch discarded one clock reset before its first result. No measured window lost GPU timing.

| CPU work, off → on | 225–230 s | 255–260 s |
|---|---:|---:|
| Face selection | 378 → 371 | 314 → 317 |
| Index construction | 146 → 147 | 118 → 124 |
| Index upload | 130 → 122 | 103 → 104 |
| Render state | 221 → 225 | 183 → 196 |
| Draw submission | 602 → 591 | 501 → 521 |
| Director during update | 623 → 646 | 446 → 451 |

At 225 seconds the GPU just reached budget with filtering on. The main thread still exceeded budget on every measured pacing frame in both orders. Director work and draw submission each cost about 600 scanlines there. At 255 seconds filtering saved GPU time while face, index and draw costs stayed similar or increased. Prioritize the moving departure for CPU experiments.

The [desktop live-switch replay](../diagnostics/faery-garden-lap-2026-12-22/check_toggle.sh) alternated the actual runtime property between consecutive views. All 292 matched their corresponding fixed controls for image digest, submitted indices, draws, coverage, uniform updates and light-count distributions. This exercises transitions in one GL context, including restoration of full lists.


### Which surfaces keep the longest light lists?

The **moss-covered banks** are the largest single contributor in every matched window. The [Garden model](../../wflevels/faery_garden/scene.py) puts the stream, its sloping edges and the ground extending far beyond both banks into one mesh. Its water and moss draws share those broad bounds. At 170 seconds, no filtered draw with passing samples needed all eight fixtures. Six-light draws still covered 60.6% of local static samples, and the banks alone accounted for 29.2% of the total.

| Night shot | Longest list with passing samples | Share with that length | Banks alone at that length |
|---|---:|---:|---:|
| 120–125 s | 8 | 33.1% | 15.9% |
| 170–175 s | 6 | 60.6% | 29.2% |
| 215–220 s | 6 | 7.4% | 4.6% |
| 225–230 s | 8 | 68.4% | 38.8% |
| 255–260 s | 7 | 11.6% | 4.7% |

Both percentages use all passing samples from static draws using the local-light program in that window. Overlapping surfaces count separately. At 215 seconds, most of the banks' coverage used five fixtures. The [per-mesh counts](../diagnostics/faery-garden-lap-2026-12-22/fixture-receivers.json) also identify the hills, water, sky and oak. The 25 desktop replay views reproduced their reference images and sample counts. A long list measures potential work. Early shader exits can still avoid individual calculations.

The [riverbank experiment](../plans/2026-12-24-faery-garden-riverbanks.html) below tests whether shorter lists improve the moving route.

### What changed in motion?

[Watch the side-by-side cast1 comparison](../diagnostics/faery-garden-lap-2026-12-22/fixture-motion.mp4) · **Filter off on the left, on on the right.** The clips show the first bench, bridge, cottage approach, second bench and river. [Capture details](../diagnostics/faery-garden-lap-2026-12-22/fixture-motion.json) cover J‑86efc5278a32 and J‑e7dfa85750de.

I saw no persistent loss of porch lighting, missing translucent wing panels or disappearing river reflections in the sampled views. The biggest differences near the bridge coincided with a foreground fairy beating her wings at slightly different times in the two recordings. Both views kept the lit windows and the light on the tree.

The TV recorder captured only **4.76–5.07 frames per second**. Matching the camera cuts reduces the time offset, but individual wing poses can differ. These samples cannot rule out brief flicker. The live toggle test used the desktop property callback. On cast1 the two launches selected different values of the same setting. The FPS conclusions come from the four unrecorded pacing laps.

### Deployment check

Job J‑c9ce4e609b28 verified the [release APK](../diagnostics/faery-garden-lap-2026-12-22/builds.json) on cast1, launched Færy Garden in the ordinary 25-level menu package, and recorded moving textured fairies with an 800 × 450 scene on a 1920 × 1080 surface. The check used normal game time. Another Clocks profile started later on the shared device. This record verifies deployment at the time of the job.

<a id="old-oak"></a>

## Old oak

**Keep the whole oak.** All four cast1 laps reached the same five-second low of **19.8 FPS**. The first split gained 68 frames over 292 seconds. The current split lost 21. Neither improved the worst five seconds, and both produced more gaps lasting at least four refreshes.

![Rolling five-second FPS, GPU cost and main-thread CPU cost over the moving nighttime lap with the whole oak and the branches-first split](../diagnostics/faery-garden-lap-2026-12-22/oak.svg)

| Export order | Full lap FPS, whole → split | Lowest 5 s FPS | Lowest 15 s FPS | Gaps of four or more refreshes |
|---|---:|---:|---:|---:|
| Trunk first | 24.15 → 24.38 | 19.8 → 19.8 | 19.93 → 20.13 | 595 → 737 |
| Branches first · current | 24.13 → 24.06 | 19.8 → 19.8 | 19.93 → 19.93 | 584 → 598 |

Both trials followed the nighttime Cottage Walk from 22:05:16 to 22:10:08 at 800 × 450, presented at 1920 × 1080. We kept the FPS counter visible on cast1, five residents, seed 121, twelve lit cottages, ordinary spill, three bloom levels and whole banks. Both entries enabled **Skip unreachable lights**, **Filter lights per draw** and **Specialize vertex lighting**. Filtering is opt-in.

- **Trunk first.** [Whole, J‑e6a00ec44d5e](../diagnostics/faery-garden-lap-2026-12-22/repeat-oak-first-off.json) ran before [split, J‑2569cc4ed3b2](../diagnostics/faery-garden-lap-2026-12-22/repeat-oak-first-on.json). The split exported trunk and door, roots, then branches. It changed [164 pixels in eight sampled views](../diagnostics/faery-garden-lap-2026-12-22/oak-first-order-pixels.json).
- **Branches first.** The current export reverses the three sections. [Split, J‑7b8e729a5806](../diagnostics/faery-garden-lap-2026-12-22/repeat-oak-on.json) ran before [whole, J‑671d5e160d10](../diagnostics/faery-garden-lap-2026-12-22/repeat-oak-off.json). We excluded an interrupted control after cast1 disconnected. Another Clocks profile ran before the retry, which reinstalled the same frozen APK.

Compare within each pair. Both section order and run order changed between pairs, so these runs cannot isolate the effect of either change alone.

### Where the current split spent time

| Moving interval | FPS, whole → split | GPU scanlines | Main-thread scanlines | Draws per frame |
|---|---:|---:|---:|---:|
| Full lap | 24.13 → 24.06 | 2,149 → 2,176 | 2,292 → 2,295 | 109.6 → 111.3 |
| 120–125 s | 20.0 → 20.0 | 2,548 → 2,859 | 2,286 → 2,264 | 107.5 → 109.6 |
| 170–175 s | 20.0 → 20.0 | 2,419 → 2,418 | 2,021 → 2,033 | 70.1 → 68.2 |
| 215–220 s | 20.0 → 20.0 | 3,014 → 3,086 | 2,314 → 2,334 | 100.3 → 102.4 |
| 225–230 s | 22.8 → 22.8 | 2,203 → 2,196 | 2,753 → 2,766 | 149.9 → 151.5 |
| 255–260 s | 23.2 → 23.8 | 2,274 → 2,253 | 2,434 → 2,454 | 124.8 → 126.9 |

All arrows run from whole to split. Timing uses normalized scanline equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS budget is 2,250 scanlines each for the CPU and GPU. GPU and draw counts use the nearest complete engine windows. There were 6,788 and 6,772 valid GPU samples with no disjoint queries. Timers cover the whole frame.

- **At 140–145 seconds** both layouts delivered 99 frames. Both also reached their lowest 15-second rate at 130–145 seconds.
- **At 120 seconds** GPU cost rose by 311 scanlines. The first export saved 114 there. At 215 seconds GPU cost also changed direction between trials. Neither benefit repeated.
- **At 255 seconds** both splits gained frames, but every measured main-thread frame still exceeded budget in the current pair, 115 of 115 and 118 of 118. The same was true at 225 seconds.
- **Frame spikes** clustered just after the first bench. The longest presentation gap was 6,757 scanlines in both runs, at 106.5 and 108.1 seconds. The 99th percentile was 5,631 in both. Peak main-thread cost was 3,616 scanlines at 106.5 seconds and 3,609 at 109.1 seconds.

### Why smaller bounds did so little

The [whole-oak trace](../diagnostics/faery-garden-lap-2026-12-22/oak-whole-receivers.json) made the oak look promising. It accounted for 21.0% of passing static samples in the local-light shader at 120–125 seconds and 19.2% at 215–220 seconds. The [geometry check](../diagnostics/faery-garden-lap-2026-12-22/oak_bounds.py) puts 843 of 951 triangle boxes beyond the reach of all twelve porch lights. That includes all 468 branch triangles, 155 of 163 trunk and door triangles, and 220 of 320 root triangles.

![Old oak geometry seen from the front with a single bounding box and with separate boxes around the branches, trunk and roots](../diagnostics/faery-garden-lap-2026-12-22/oak-bounds.svg)

The renderer tests a conservative box in camera space for each draw. At 120–125 seconds the branches still carried three or four lights. Splitting also changed the order in which overlapping surfaces reached the depth test. More samples passed, offsetting the shorter lists.

| Moving interval | Passing oak samples, whole → split | Lights per passing oak sample | Estimated light checks per view, all static draws | Change |
|---|---:|---:|---:|---:|
| 120–125 s | 783,576 → 1,282,783 | 6.00 → 3.82 | 4,296,109 → 4,336,195 | +0.9% |
| 170–175 s | 0 → 0 | — | 3,650,374 → 3,650,374 | 0% |
| 215–220 s | 654,841 → 822,459 | 4.19 → 3.45 | 2,439,428 → 2,458,041 | +0.8% |
| 225–230 s | 188,634 → 187,702 | 4.00 → 2.46 | 4,052,067 → 3,993,360 | −1.4% |
| 255–260 s | 495,621 → 509,974 | 5.00 → 2.63 | 3,301,838 → 3,074,273 | −6.9% |

The [split-oak trace](../diagnostics/faery-garden-lap-2026-12-22/oak-receivers.json) totals samples across five desktop views per row. A sample can pass and then be covered. The [work estimate](../diagnostics/faery-garden-lap-2026-12-22/oak-counts.json) multiplies passing samples by the actual light count uploaded per draw. Across all 292 views it fell **2.5%**, from 3,253,345 to 3,171,392 per view. Only the cast1 timers measure GPU cost. The whole-oak counts agree with the earlier whole-bank control in every window.

### Did the picture stay the same?

**Five of 292 views changed.** The whole oak matched the [original filtered lap](../diagnostics/faery-garden-lap-2026-12-22/fixture-images.json). The [split replay](../diagnostics/faery-garden-lap-2026-12-22/oak-images.json) changed [97 output pixels](../diagnostics/faery-garden-lap-2026-12-22/oak-pixels.json) across seconds 26, 35, 110, 254 and 267. The largest difference in one channel was 21 of 255. Both strict image checks failed. These are desktop samples at one-second intervals. They cannot establish what happens between samples or on the TV.

The desktop replay stopped early. After a warm-up tick, the two segments agreed on the camera, RGB, geometry counts and lighting counters for 34 overlapping whole views and 24 split views. We joined the segments within the matching overlap and verified the raw RGB hashes for every changed view. Each scored cast1 lap ran continuously.

Both exports copy the same triangles, texture coordinates and baked lighting. The exporter sorts faces within each model, and rendering groups faces by material. Changing model boundaries can change which of two surfaces at the same depth wins. That fits the small differences and their sensitivity to section order. The [reproduction notes](../diagnostics/faery-garden-lap-2026-12-22/README.md#split-old-oak) include both [build identities](../diagnostics/faery-garden-lap-2026-12-22/builds.json) and the image check.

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

All [292 desktop views](../diagnostics/faery-garden-lap-2026-12-22/six-images.json) matched the original filtered route. At 170–175 seconds the [six-section trace](../diagnostics/faery-garden-lap-2026-12-22/six-receivers.json) averaged 3.86 candidate lights per passing bank sample, down from six. The [estimated number of light checks](../diagnostics/faery-garden-lap-2026-12-22/six-counts.json) across the whole view fell 14.0% in that shot and 15.2% over the lap.

## First riverbank test · twelve sections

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

The [earlier split mesh](../plans/2026-12-24-faery-garden-riverbanks.html) kept the water continuous and divided each bank into six sections, twelve in all. All [292 desktop views](../diagnostics/faery-garden-lap-2026-12-22/bank-images.json) matched the original route pixel for pixel. At 170 seconds the [identified bank draws](../diagnostics/faery-garden-lap-2026-12-22/bank-receivers.json) averaged 3.30 candidate lights per passing sample, down from six. Across the whole scene the [sample-weighted light count](../diagnostics/faery-garden-lap-2026-12-22/bank-counts.json) fell 17.8% in that shot and 22.2% over the lap.

## Night measurement record

- Skip unreachable lights · [off](../diagnostics/faery-garden-lap-2026-12-22/visibility-off.json) · J‑dc1ba665dc33 and [on](../diagnostics/faery-garden-lap-2026-12-22/visibility-on.json) · J‑4a169fd8e2be

- [Night pacing](../diagnostics/faery-garden-lap-2026-12-22/night-pacing.json) · J‑9bc4d2d7ab7f
- [Detailed night rendering](../diagnostics/faery-garden-lap-2026-12-22/night-render.json) · J‑7bccf656fbfc
- Paired night laps · [original order](../diagnostics/faery-garden-lap-2026-12-22/ungrouped.json) and [grouped cottages](../diagnostics/faery-garden-lap-2026-12-22/grouped.json) · J‑e72cb4acd6cb

The normal night profiles use the daylight protocol shifted twelve hours. The paired test uses the frame profiler with a 15-second warm-up and a 600-second recording. The [reproduction guide](../diagnostics/faery-garden-lap-2026-12-22/README.md) describes the six-second gap between the two scored laps and how to verify the images.

## Daylight measurement record

The coordinator warmed up for 15 seconds and captured 355 seconds per run. A diagnostic copy of the level shifted the advancing clock to 10:04:26 on its first update. Scoring begins 50 seconds later. The jobs explicitly requested 800 × 450, matching Auto on cast1. They kept the FPS counter visible and settings hidden with 12 houses, seed 121, three bloom levels, mipmaps, frustum culling and static batching enabled. No experimental material changes were used.

- [Original pacing](../diagnostics/faery-garden-lap-2026-12-22/pacing.json) · J‑ec58ea162486
- [Detailed original rendering](../diagnostics/faery-garden-lap-2026-12-22/render.json) · J‑5b9b93828c5d
- [Revised pacing](../diagnostics/faery-garden-lap-2026-12-22/garden-pacing.json) · J‑c6a5dbc94d90
- [Detailed revised rendering](../diagnostics/faery-garden-lap-2026-12-22/garden-render.json) · J‑a862f5f0395a

The FPS series counts actual presentations over the entire 292 seconds. The main-thread figures use complete frame intervals. Stage and work averages use only complete engine windows inside the lap and weight by frame or sample count. Diagnostic GPU probes are excluded from the render CPU comparison. The [analysis](../diagnostics/faery-garden-lap-2026-12-22/analyze.py) checks launch identity, timestamps, sample continuity, route and render dimensions.
