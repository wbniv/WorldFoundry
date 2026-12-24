# Færy Garden · Cottage Walk by day and night on cast1

22–24 December 2026 · Chromecast HD · 800 × 450 scene · 1920 × 1080 output

**24 December update.** The [dedicated interpolated-lighting shader](../diagnostics/faery-garden-lap-2026-12-22/interpolated.svg) brought the second bench bottleneck from **15.0 to 20.0 FPS** on cast1. The slowest five seconds anywhere on the route improved from 15.0 to **19.8 FPS**, and the full lap rose from 21.81 to **22.78 FPS**. Færy Garden now enables **Rendering → Specialize vertex lighting** by default.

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

### Deployment check

Job J‑c9ce4e609b28 verified the [release APK](../diagnostics/faery-garden-lap-2026-12-22/builds.json) on cast1, launched Færy Garden in the ordinary 25-level menu package, and recorded moving textured fairies with an 800 × 450 scene on a 1920 × 1080 surface. The check used normal game time. Another Clocks profile started later on the shared device. This record verifies deployment at the time of the job.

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
