# Færy Garden on cast1 · What slows down Cottage Walk?

22 December 2026 · Chromecast HD · [Renderer and resolution history](2026-12-22-faery-garden-performance.html)

**The slowest five daylight seconds rose from 20.0 to 24.8 FPS after reducing the garden.** The [complete Cottage Walk investigation](2026-12-22-faery-garden-lap.html) covers the 292-second route at 800 × 450, including the follow-up with lit cottages.

This earlier investigation began with an 18.40 FPS Auto check. Five-second averages over 35 seconds were 18.6, 19.6, 19.6, 17.8, 18.0, 17.6 and 17.6 FPS. The goal is sustained 30 FPS throughout the moving route with the original scene intact. The Auto check verified the scene size and recorded presentations only.

![Two separate Cottage Walk recordings on cast1. The current 800 × 450 check ranged from 17.6 to 19.6 FPS and the earlier 640 × 360 profile from 22.2 to 28.0 FPS.](../diagnostics/faery-garden-cpu-2026-12-22/walk.svg)

The [Auto check](../diagnostics/faery-garden-gpu-2026-12-22/auto-verification.json) and the [earlier CPU recording](../diagnostics/static-mesh-cast1-2026-12-22/motion.json) followed different portions of the route at different clock times. Neither covered a full lap. Their difference cannot tell us the cost of changing resolution.

**Measure the work that grows as more of the garden enters view.** In the earlier recording, FPS fell even between two sections with nearly equal draw counts. The renderer tested many more faces and uploaded more indices. A cache that needs the camera to stay still would miss the case we need to improve.

## Cottage Walk · the changing cost of a frame

The 75-second recording at 640 × 360 averaged **24.57 FPS**. Of 1,841 complete frames, **1,447 (78.6%)** exceeded the main-thread CPU budget for 30 FPS. The fixed five-second intervals in the chart begin at the first presentation. The table below uses the engine’s own counter windows so each row covers the same interval for FPS, CPU and geometry. Those windows start 3.67 seconds into the recording.

The table gives per-frame averages. Timings use **normalized scanlines** at 60 Hz and 1,125 scanlines per refresh. The 30 FPS budget is **2,250 scanlines**. These are elapsed or thread CPU time equivalents, independent of physical scanout.

| Seconds from first presentation | FPS | Main CPU scanlines | Scene CPU scanlines | Draws | Exact face tests | Index bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3.67–8.68 | 27.56 | 2,245 | 1,377 | 94.0 | 38,413 | 143,378 |
| **33.79–38.79** | **25.80** | 2,432 | 1,644 | **123.1** | 53,672 | 197,633 |
| **48.83–53.88** | **21.99** | 2,823 | 2,003 | **121.6** | 80,030 | 303,496 |
| 68.96–73.99 | 20.86 | 2,958 | 2,225 | 143.5 | 85,839 | 333,121 |

Between the highlighted windows, draw count fell 1.2% while exact face tests rose **49%**, static index traffic rose **54%** and scene CPU rose **22%**. Streamed vertex uploads stayed at 1,524,408 bytes per frame throughout. The data show why draw count alone is a poor predictor. The counters show how much geometry the renderer handled. Separating the costs of testing faces, building indices, transferring data and drawing requires timing each stage during motion.

Across the last seven complete engine windows, **all 789 fully contained frames** exceeded the CPU budget. In the last window the scene alone used 2,225 scanlines, leaving 25 for the rest of the frame. The update needed 575. Even eliminating all waits would leave a gap of about 708 CPU scanlines per frame in that window.

Across the recording, the scene averaged 1,750 CPU scanlines and the update 645. The engine’s update samples attributed 379 to the [director](../../wflevels/faery_garden/director.py) and 239 to actors. The director handles lighting, settings and choreography as well as the camera. Its cost merits a separate measurement, although the update was cheaper in the last window than in the first.

[All 14 engine windows and five-second presentation samples](../diagnostics/faery-garden-cpu-2026-12-22/motion.json) · [Analysis script](../diagnostics/faery-garden-cpu-2026-12-22/motion.py) · J‑8cc1d8903f7d

## Complete moving lap at 800 × 450

The [full-lap follow-up](2026-12-22-faery-garden-lap.html) recorded **25.63 FPS** over 292 seconds for the original six-resident level. The five-second averages ranged from 20.0 to 30.0 FPS. The slowest view came just before the first bench cut. Draw submission and exact face selection cost about the same there. The director became more expensive in the close-up even as FPS recovered.

The [interactive comparison](../diagnostics/faery-garden-lap-2026-12-22/index.html) matches the original and revised gardens to the same advancing clock. In daylight, the five-resident garden averaged 28.61 FPS. Draw submission remained the largest measured render cost. The most expensive view moved to 113–118 seconds. There the director and renderer both contributed to the slowdown. The shorter captures above explain how the original investigation narrowed the question.

## Still control · does lowering resolution help?

At 800 × 450 the two visits delivered **21.64 and 22.09 FPS**. At 320 × 240 they delivered **23.27 and 23.09 FPS**. Reducing the scene pixel count by 79% gained just 1.32 FPS on average. All 987 complete frames exceeded the CPU budget. Holding the camera fixed isolates the resolution change. It cannot establish the speed of Cottage Walk.

| Test order | Scene size | FPS in each successive second | Mean FPS |
| --- | --- | --- | ---: |
| 1 | 800 × 450 | 22 · 23 · 21 · 22 · 22 · 22 · 22 · 20 · 22 · 21 · 21 | 21.64 |
| 2 | 320 × 240 | 23 · 23 · 24 · 24 · 23 · 23 · 23 · 24 · 23 · 24 · 22 | 23.27 |
| 3 | 800 × 450 | 23 · 23 · 22 · 21 · 22 · 22 · 23 · 21 · 21 · 23 · 22 | 22.09 |
| 4 | 320 × 240 | 23 · 23 · 23 · 22 · 23 · 23 · 23 · 23 · 24 · 24 · 23 | 23.09 |

### Still frame budget

![Frame time at both resolutions exceeds the 30 FPS budget even without waits.](../diagnostics/faery-garden-cpu-2026-12-22/budget.svg)

| Mean scanlines per frame | 800 × 450 | 320 × 240 |
| --- | ---: | ---: |
| Elapsed | 3,088 | 2,910 |
| Main-thread CPU | 2,725 | 2,730 |
| ↳ RenderScene CPU | 2,171 | 2,211 |
| ↳ Level update CPU | 394 | 373 |
| ↳ EGL swap CPU | 71 | 67 |
| ↳ Remaining CPU | 89 | 79 |
| Elapsed less main-thread CPU | 363 | 179 |
| Complete frames | 479 | 508 |

At 800 × 450 the main thread spent **475 scanlines more than the entire budget**. Even with all waiting removed, that amount of CPU work would cap output near 24.8 FPS. The elapsed gap to 30 FPS is 838 scanlines. Closing only the CPU gap would still leave no room for stalls.

With fewer pixels, the main thread spent less time waiting or descheduled. In the interval between update and RenderScene, including RenderBegin, elapsed time minus thread CPU dropped from 134 to nine scanlines. The same difference inside EGL swap dropped from 47 to 28. These gaps include scheduling and driver waits. The measurements cannot assign all of them to the GPU.

Scene rendering consumed 79.7% of main-thread CPU at 800 × 450. Within the update, separate five-second samples measured 242 scanlines for actors and 119 for the director. Eliminating the entire update would still leave more CPU work than fits at 30 FPS.

At both sizes the renderer issued **149 draws, including 142 static draws**. It recorded 94,381 submitted faces, 87,695 exact back-face tests, 339,072 static index bytes and seven streamed vertex uploads totaling 1,524,408 bytes per frame. Frustum culling rejected 156 meshes and batching combined 150 additional meshes. The smaller target left all those counts unchanged.

### Still render timings

The detailed Still run presented **20.73 and 20.82 FPS** during the two 800 × 450 visits, and **21.36 FPS** on both 320 × 240 visits. It sampled one detailed CPU frame and one GPU probe in every five. The three remaining frames provided controls. GPU probes are excluded from the table.

| Render CPU in normalized scanlines | 800 × 450 | 320 × 240 |
| --- | ---: | ---: |
| Control frame | 2,174 | 2,242 |
| Detailed frame | 3,100 | 3,101 |
| ↳ GL draw calls | **788** | **777** |
| ↳ Face selection | **606** | **596** |
| ↳ Streamed geometry preparation | 311 | 314 |
| ↳ GL state | 244 | 241 |
| ↳ Static mesh preparation | 237 | 233 |
| ↳ Index construction | 221 | 218 |
| ↳ Index upload | 144 | 156 |
| ↳ Actor, transform and traversal | 344 | 336 |
| ↳ Vertex upload | 62 | 93 |
| ↳ Lighting, bloom and composite | 143 | 137 |

**Draw calls accounted for 25.4% and face selection 19.5%** of detailed render CPU at 800 × 450. The draw timer measures time the main thread spends issuing GL draws. GPU execution is measured separately in the [resolution investigation](2026-12-22-faery-garden-performance.html).

At 800 × 450, 63 detailed frames averaged 42.6% more CPU work than 189 controls. At 320 × 240, 65 detailed frames cost 38.3% more than 193 controls. Entering and leaving each section reads the thread clock. Frequently entered sections can absorb more overhead. Use the exclusive sections to rank experiments. The 788 and 606 scanlines cannot be counted as savings available in a normal frame. The 800 × 450 controls agree closely with the independent pacing measurement of 2,171 scanlines for rendering.

The earlier [live culling and batching trial](../diagnostics/static-mesh-cast1-2026-12-22/engine.json) gives a useful check on the scale of the opportunity. At 640 × 360 with frustum culling on, enabling batching cut draws from 299 to 149 and raised output from 20.27 to 23.00 FPS. Scene CPU fell from 2,587 to 2,172 scanlines with the same geometry. That saving includes the associated state changes and uploads. Individual draw costs vary, so extrapolating a fixed price per draw would be misleading.

## Why a stationary camera gives different results

The [static draw path](../../wfsource/source/gfx/glpipeline/static_mesh.cc) rejects complete offscreen meshes. For visible groups it still evaluates faces, writes the surviving triangle numbers and calls DrawStaticTriangles. The [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) expands the survivors into vertex indices. At each flush it replaces the contents of the shared element buffer and submits a draw. Static vertex storage saves rebuilding vertices, while the visibility list is rebuilt each frame.

In a short desktop trace of Cottage Walk, **none of 801 uploads matched both the index data and the two matrix arrays from the preceding frame**. About half of the bytes repeated. Knowing that after computing visibility gives no safe way to skip that computation as the camera moves.

| Desktop view | Matching index uploads | Matching bytes | Uploads also matching both matrices |
| --- | ---: | ---: | ---: |
| Cottage Walk, clock advancing | 502 / 801 | 52.6% | 0 |
| Still, clock advancing | 2,130 / 2,130 | 100% | 2,130 |
| Still, time frozen | 2,130 / 2,130 | 100% | 2,130 |

The 339,072 repeated index bytes per frame belong to the **Still control**. The observer matched the vertex array and draw occurrence across adjacent frames, then compared SHA-256 digests of the index data and both matrix arrays. The frozen desktop view reproduced cast1’s static draw and byte counts at 800 × 450 with 1920 × 1080 output. The frame 9 image matched the earlier uninstrumented desktop capture byte for byte.

The desktop test used 15 adjacent frame pairs per view, seed 121, a 20 Hz simulation step, startup baking completed and the HUD hidden. Still started at 10:08:33. Cottage Walk started at 10:17:48 with the clock advancing. The sample covers only a short part of the walk and gives no estimate of time saved on the device.

## Still control · which assets split draws?

In Still, 50 of 142 static uploads were at most 384 bytes each. Together they carried only 2.3% of the index traffic. I repeated the frozen desktop trace with one existing setting set to zero per launch. This counts submissions and data volume for diagnosis. All normal level settings and artwork remain in place.

| Still view | Static draws | Index bytes per frame | Adjacent draws sharing a vertex buffer |
| --- | ---: | ---: | ---: |
| Full garden | 142 | 339,072 | 61 |
| Houses off | 83 | 312,696 | 14 |
| Window lights off | 142 | 343,824 | 61 |
| Bank trios off | 133 | 303,570 | 61 |
| Oak clusters off | 136 | 229,578 | 61 |

The 12 houses account for **59 draws but only 7.8% of index bytes** in this comparison. Oak clusters have the opposite pattern, with **six draws and 32.3% of index bytes**. The two groups stress different parts of the renderer.

The [house generator](../../wflevels/faery_garden/scene.py) puts the cap, door, frame and pane details in one mesh, with separate window lights. Eleven of the twelve house meshes used this sequence of five draws.

1. Lit, untextured
2. Lit, textured
3. Lit, untextured
4. Unlit, untextured
5. Lit, untextured

The twelfth house used the last four draws in that sequence. Each change of lighting or texturing breaks the run even when the vertex buffer stays the same. These 59 draws describe the front view. The [generic batching plan](../plans/2026-12-22-static-mesh-prelit-batching.html) starts by measuring eligible draw boundaries on the walk. The [moving comparison](2026-12-22-faery-garden-lap.html) tests a separate export experiment that changes material order in reviewed opaque models. On cast1 the reordered cottages reduced mean render CPU by 4.2%, but the slowest five seconds went from 20.2 to 20.0 FPS. During the night bench shot, 92 of 100 measured frames already fit the main-thread CPU budget. The proposed renderer would preserve the original triangle order and remains untested.

## Reproduction

The two moving recordings used the regular level, live clock, visible FPS and hidden panel after a 15-second warm-up. The 35-second Auto check was J‑94fbf6b0f87c. The 75-second CPU run was J‑8cc1d8903f7d with the previous Auto policy. To reproduce the analysis, pass the latter job’s downloaded evidence folder to `motion.py` and run [chart.py](../diagnostics/faery-garden-cpu-2026-12-22/chart.py) to regenerate both charts.

The two cast1 Still runs used the same native binaries and level archive, with the Still camera fixed at 10:08:33, seed 121, mipmaps, three bloom levels, frustum culling and static batching enabled. FPS was visible and the settings panel hidden. The profiling APKs used the same scene-size list `--scene-size=800x450,320x240` with 15 seconds per size. The nominal output was 1920 × 1080 at 59.94 Hz. Each launch warmed up for 15 seconds and recorded 85 seconds. For each size, the first two fully covered intervals from second 2 to second 13 supply the presentation counts. Main-thread timing includes only complete frames in each interval. Render attribution uses complete five-second windows within seconds 1 through 14. These samples omit transitions.

- [Cast1 measurements and APK digests](../diagnostics/faery-garden-cpu-2026-12-22/summary.json) and [analysis script](../diagnostics/faery-garden-cpu-2026-12-22/analyze.py). Use the frozen profiling builds for J‑b24e7e5abc39 with `--pacing-profile` and J‑40ba49bc416e with `--render-profile`. The profiling instrumentation was separate from the production renderer commit.
- [Desktop trace script](../diagnostics/faery-garden-cpu-2026-12-22/trace.sh), [GL observer](../diagnostics/faery-garden-cpu-2026-12-22/trace.c) and [comparison script](../diagnostics/faery-garden-cpu-2026-12-22/reuse.py). The desktop observer reads GL state synchronously, so its FPS is excluded.
- [Repeated uploads](../diagnostics/faery-garden-cpu-2026-12-22/reuse.json), [setting comparisons](../diagnostics/faery-garden-cpu-2026-12-22/groups.json) and [shader state sequences](../diagnostics/faery-garden-cpu-2026-12-22/states.json). Each pair of digits records lighting and texture use in that order.
