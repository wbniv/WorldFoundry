# Færy Garden on cast1 · The path to 30 FPS

**The slowest five daylight seconds on cast1 improved from 20.0 to 24.8 FPS** with five residents and fewer decorative flowers. The daylight lap averaged 25.63 FPS before and 28.61 FPS after the reduction at 800 × 450. The [complete Cottage Walk report](2026-12-22-faery-garden-lap.html) also tests the night walk with lit cottages. The [interactive timeline](../diagnostics/faery-garden-lap-2026-12-22/index.html) compares both daylight profiles, including the render costs at each position.

At night, the revised garden fell to **20.2 FPS at the second bench**. Scene and bloom GPU intervals both peaked there. The paired cottage export cut draws by 14.8% but left that shot at 20.2 FPS. See the [day and night GPU chart](../diagnostics/faery-garden-lap-2026-12-22/night-gpu.svg) and the [earlier fixed-camera lighting tests](../diagnostics/faery-garden-2026-12-21/cast1-lighting.md) for the limits of each comparison.

The shorter Auto check at the same resolution averaged **18.40 FPS**. Over 35 seconds, the five-second averages were 18.6, 19.6, 19.6, 17.8, 18.0, 17.6 and 17.6 FPS. The goal is sustained 30 FPS on the moving route with the original scene intact.

![Cottage Walk FPS over time on cast1, with the current Auto check and the earlier CPU recording shown separately.](../diagnostics/faery-garden-cpu-2026-12-22/walk.svg)

The earlier 75-second recording at 640 × 360 averaged 24.57 FPS. An earlier release run averaged 14.78 FPS. These runs covered different sections at different times. Use the fixed-camera comparisons below to isolate the effect of changing a renderer setting.

**What costs the most on the walk?** In the [early CPU analysis](2026-12-22-faery-garden-cpu.html), two sections of the 640 × 360 recording delivered 25.80 and 21.99 FPS at nearly equal draw counts. The slower section required 49% more exact face tests and 54% more index bytes. On the original complete lap, draw submission led on average and face selection caught up in the slowest section. In the reduced garden, submission still led while the slowest stretch moved to the first bench departure. Use Still for repeatable image and resolution checks.

## Implemented renderer · 22 December

**15.45 → 23.00 FPS at the same resolution.** All original and optimized cast1 trials in this comparison rendered the scene at **640 × 360** and presented at **1920 × 1080**. At the time of these runs Auto selected Third for the moving camera. Auto now selects 800 × 450 on both Chromecasts. Switching on both optimizations raised fixed-view FPS by 49% without lowering resolution. All 2,070,608 scene pixels outside the FPS counter matched the previous reference.

| Live settings | First FPS | Repeat FPS | Mean FPS | Draws per frame |
| --- | ---: | ---: | ---: | ---: |
| Both off | 15.27 | 15.64 | 15.45 | 455 |
| Frustum culling | 20.27 | 20.27 | 20.27 | 299 |
| Static batching | 20.09 | 20.00 | 20.05 | 167 |
| Both on | 22.91 | 23.09 | 23.00 | 149 |

Culling removed 156 offscreen meshes before testing their 37,780 faces. Batching saved another 150 draws while preserving each transform and the original order. The earlier prototype changed 105 pixels. The implemented renderer eliminated that discrepancy. The 30 FPS goal remains open, with 87,695 exact face tests still performed per frame in this view.

[Implementation and test conditions](../plans/2026-12-22-static-mesh-culling-and-batching.html) · [Fixed-camera measurements](../diagnostics/static-mesh-cast1-2026-12-22/engine.json) · [Cottage Walk measurements](../diagnostics/static-mesh-cast1-2026-12-22/motion.json) · [Pixel comparisons](../diagnostics/static-mesh-cast1-2026-12-22/pixels.json)

## How much does scene resolution matter?

**Cast1 delivered 23.14 FPS at 640 × 360 and 8.00 FPS at native 1080p** with both mesh optimizations enabled. Switching from Third to Full lowered FPS by 65% while presentation stayed at 1080p. Third delivered 2.89 times the FPS. **Cast2 delivered 8.36 FPS with a 1080p scene and 2.45 FPS at native 4K** on a 4K display. The 4K result was 71% lower.

| Device and setting | Scene | App surface | Off FPS | Cull FPS | Batch FPS | Both FPS | Both visits, FPS |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| [cast1 · Third](../diagnostics/faery-garden-resolution-2026-12-22/cast1-third.json) | 640 × 360 | 1920 × 1080 | 15.45 | 20.09 | 19.95 | 23.14 | 22.91 / 23.36 |
| [cast1 · Full](../diagnostics/faery-garden-resolution-2026-12-22/cast1-full.json) | 1920 × 1080 | 1920 × 1080 | 8.09 | 8.14 | 8.00 | 8.00 | 8.00 / 8.00 |
| [cast2 · Half](../diagnostics/faery-garden-resolution-2026-12-22/cast2-half.json) | 1920 × 1080 | 3840 × 2160 | 8.45 | 8.50 | 8.36 | 8.36 | 8.36 / 8.36 |
| [cast2 · Full](../diagnostics/faery-garden-resolution-2026-12-22/cast2-full.json) | 3840 × 2160 | 3840 × 2160 | 2.45 | 2.45 | 2.45 | 2.45 | 2.45 / 2.45 |

**The effects interact.** At 640 × 360 on cast1, the mesh changes took this repeat from 15.45 to 23.14 FPS. The earlier 49% improvement likewise held resolution fixed. At native 1080p the same draw reduction brought no measurable speedup. You cannot add the gains from the two switches to a separate gain from resolution.

Every run used 455 draws with both switches off, 299 with culling, 167 with batching and 149 with both. At native 4K all four modes presented 27 frames per 11-second visit. Five-second rates over the run ranged from 2.4 to 2.6 FPS. With both switches on, the main thread spent about 22,645 of 27,287 elapsed scanlines in the buffer swap. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. A swap can wait on GPU or presentation work. This measurement cannot identify which pass is most expensive.

### How the resolution trials were run

Each device used one APK with two launches of the same Still scene. The level binaries differed by one byte selecting the initial live Scene resolution setting. All four modes used the same native libraries, 10:08:33, seed 121, mipmaps, three bloom levels, visible FPS and a hidden panel. The scene and app surface sizes above come from runtime logs. The coordinator showed 1080p at 59.94 Hz on cast1 and 4K at 60 Hz on cast2. Half on cast2 still presented a 4K surface.

After 15 seconds of warm-up, each 140-second run cycled mesh modes every 15 seconds. We scored seconds 2 through 13 of the first two complete visits per mode. The linked data includes presentation timestamps, per-second counts and workload counters. [The GL lighting path](../../wfsource/source/gfx/glpipeline/scene_lighting.inc) also changes target allocation and compositing when reducing resolution. These figures measure the whole setting. They apply to the fixed view. No cross-resolution pixel match is implied.

The native trials above predate the Auto change. The GPU pass measurements below cover both devices. At native 4K, cast2 supplied valid presentation counts but no valid per-pass times.

## Intermediate resolutions and GPU costs

![Mean FPS in the fixed Færy Garden comparison at six resolutions. Auto selects 800 × 450 on both Chromecasts.](../diagnostics/faery-garden-gpu-2026-12-22/auto-resolution.svg)

**800 × 450 is now the [shared Auto default](../plans/2026-12-22-chromecast-auto-resolution.html) for Chromecast HD and 4K.** It kept square samples on a 16:9 display and delivered 22.05 FPS on cast1 and 23.18 FPS on cast2. The 640 × 540 grid was within 0.14 FPS on both devices and favors vertical detail. Reducing cast1 from 640 × 360 to 320 × 240 removed two thirds of the scene pixels and gained just 0.41 FPS. Neither device reached 30 FPS in any scored second.

The same 149 draws and 94,381 submitted faces remained at every size. A separate [Still control on cast1](2026-12-22-faery-garden-cpu.html) measured 21.86 FPS at 800 × 450 and 23.18 FPS at 320 × 240. All 987 complete frames exceeded the main-thread CPU budget for 30 FPS. Full, Half and Third still override Auto.

[Compare two scene sizes with a draggable divider](../diagnostics/faery-garden-gpu-2026-12-22/index.html) · [cast1 timings](../diagnostics/faery-garden-gpu-2026-12-22/cast1-cycle.json) · [cast2 timings](../diagnostics/faery-garden-gpu-2026-12-22/cast2-cycle.json)

| Scene | cast1 FPS | First / repeat | cast2 FPS | First / repeat |
| --- | ---: | ---: | ---: | ---: |
| 320 × 240 | **23.27** | 23.27 / 23.27 | **25.86** | 25.91 / 25.82 |
| 640 × 360 | **22.86** | 22.91 / 22.82 | **24.45** | 24.36 / 24.55 |
| 640 × 540 | **22.00** | 22.00 / 22.00 | **23.32** | 23.18 / 23.45 |
| 800 × 450 | **22.05** | 22.00 / 22.09 | **23.18** | 23.27 / 23.09 |
| 960 × 540 | **20.09** | 20.09 / 20.09 | **19.91** | 19.91 / 19.91 |
| 1280 × 720 | **15.59** | 15.64 / 15.55 | **15.18** | 15.18 / 15.18 |

The surface stayed at 1920 × 1080 on cast1 and 3840 × 2160 on cast2. The camera, full-size HUD and screen proportions were unchanged. 320 × 240 and 640 × 540 have different horizontal and vertical sampling densities on a widescreen display. The comparison viewer uses separate 1080p desktop GL captures at frame 9, with the FPS counter hidden. The 640 × 360 image matched the earlier reference PNG byte for byte.

Both devices ran the same APK. Still at 10:08:33, seed 121, the original garden, mipmaps, three bloom levels, culling and batching stayed fixed. FPS was visible and the panel hidden. We warmed up for 15 seconds, recorded 206 seconds, and used seconds 2 through 13 of two complete 15-second visits per size. The build used frame counters without detailed render timers. Each resolution change reallocated the scene targets outside the scored windows. These are fixed-view results.

### GPU pass measurements

**Bloom off raised native 1080p on cast1 from 8.05 to 9.08 FPS and native 4K on cast2 from 2.47 to 2.79 FPS.** Both gains were about 13%. The diagnostic switch changes the picture. Bloom remains on by default.

Each row below is a separate 60-second run after 15 seconds of warm-up. One profiling APK provided all eight tests. Only the initial Scene resolution or Bloom field changes between paired level copies. The detailed profiler periodically samples CPU work and GPU passes and can lower FPS. Use the lighter sweep above for choosing a size. All rows retained 149 draws per frame. FPS ranges use complete five-second windows.

| Evidence | Scene | FPS | 5 s range | Valid probes | Scene scanlines | Bloom scanlines | Composite scanlines |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [cast1](../diagnostics/faery-garden-gpu-2026-12-22/cast1-third.json) | 640 × 360 | 21.45 | 21.0–21.8 | 237 | 1,586 | 896 | 140 |
| [cast1](../diagnostics/faery-garden-gpu-2026-12-22/cast1-half.json) | 960 × 540 | 19.30 | 19.0–19.6 | 213 | 2,421 | 1,756 | 310 |
| [cast1](../diagnostics/faery-garden-gpu-2026-12-22/cast1-full.json) | 1920 × 1080 | 8.05 | 8.0–8.2 | 82 | 7,403 | 6,999 | 38 |
| [cast1](../diagnostics/faery-garden-gpu-2026-12-22/cast1-dark.json) | 1920 × 1080 | 9.08 | 9.0–9.2 | 101 | 7,379 | Off | 6,284 |
| [cast2](../diagnostics/faery-garden-gpu-2026-12-22/cast2-third.json) | 1280 × 720 | 15.05 | 14.8–15.2 | 167 | 3,246 | 2,721 | 562 |
| [cast2](../diagnostics/faery-garden-gpu-2026-12-22/cast2-half.json) | 1920 × 1080 | 8.35 | 8.2–8.4 | 93 | 6,882 | 6,354 | 1,165 |
| [cast2](../diagnostics/faery-garden-gpu-2026-12-22/cast2-full.json) | 3840 × 2160 | 2.47 | 2.4–2.6 | 0 | — | — | — |
| [cast2](../diagnostics/faery-garden-gpu-2026-12-22/cast2-dark.json) | 3840 × 2160 | 2.79 | 2.6–2.8 | 0 | — | Off | — |

GPU columns are median elapsed-query intervals expressed as normalized scanlines at 60 Hz and 1,125 scanlines per refresh. They do not measure physical scanout. Cast2 marked the native 4K queries disjoint in both runs, so the dashes indicate unavailable timings. Presentation counts remain valid.

**Do not sum the timer columns or interpret them as shares of the frame.** At native 1080p on cast1, the reported composite interval rose from 38 to 6,284 scanlines when bloom was disabled. The end-to-end gain was much smaller than the previous bloom interval suggested. Work can carry across query boundaries. The bloom toggle gives a more reliable estimate of the effect on FPS. Isolating the final composite would require a separate controlled rendering variant.

### Repeat a scene size

Pass `--scene-size=640x540` to the modern GL game executable before the level argument. The option enables frame profiling and overrides the lighting buffer size for this launch. Width and height are independent positive integers, capped at the viewport on each axis. Use a comma-separated list of up to 16 pairs to cycle every 15 seconds. For Android diagnostics the same line goes in the test APK’s `assets/wf_args.txt`.

```text
--scene-size=320x240,640x360,640x540,800x450,960x540,1280x720
```

The renderer logs the requested, actual and output sizes. The [analysis script](../diagnostics/faery-garden-gpu-2026-12-22/analyze.py) checks the coordinator records, scene allocations, frame timestamps and counters. The [command-line parser](../../wfsource/source/game/scene_size_profile.hp) leaves the normal player settings and defaults intact.

## Applying this to another level

Levels opt in individually on modern GL. Start with a scene containing many small opaque static meshes, especially one where the camera sees only part of the scene.

1. In the level’s settings holder under `wfsource/source/oas/`, add `@include mesh_rendering.inc` after `@include global_settings.inc` and before the About sheet. See [faerysettings.oas](../../wfsource/source/oas/faerysettings.oas) and [the shared sheet](../../wfsource/source/oas/mesh_rendering.inc). The engine reads the fields from the settings holder. No level-name check or director code is needed.
2. Regenerate the holder schema and header, refresh exported level settings and rebuild the level bundle. For TV, regenerate the settings catalog and package the updated bundle with the new renderer. Verify **Rendering → Frustum culling** and **Rendering → Static batching** appear as live checkboxes. Both default on in the shared sheet.
3. Hold camera, time, seed, resolution and lighting fixed. Measure both off, each alone and both on in one build. Compare the picture outside the FPS overlay. Then repeat the level’s normal camera route from the same starting time, recording the scene and output sizes separately. Compare five-second FPS and missed refreshes at matching viewpoints, including the slowest sections and edge crossings.
4. Check the frame counters. `frustum-meshes` counts whole bakes rejected, `frustum-faces` counts skipped faces and `batched-meshes` counts compatible submissions combined with a previous draw. A low count can be expected for large meshes, mixed transparent content or frequent material changes. Only complete static bakes qualify for culling. Batching needs compatible consecutive draws in shared storage and currently covers meshes of at most 512 triangles. Measure GPU memory as well as FPS because shared pages reserve spare slots.

## Original investigation · before the engine changes

**Cottage Walk averaged 14.78 FPS over 75 seconds.** Five-second averages ranged from 14.0 to 15.8 FPS. Of 1,108 intervals between frames, 810 lasted four display refreshes. None fit within the two refreshes needed for 30 FPS on this display.

**The prototype used precomputed plant groups.** In a fixed view on cast1, skipping 136 offscreen plants raised performance from 15.18 to 19.05 FPS with every scene pixel unchanged. Grouping the remaining static plants raised the result to 22.64 FPS, with a small image difference.

[Explore the FPS traces and zoom into the captures](../diagnostics/faery-garden-performance-2026-12-22/index.html) · [Cottage Walk data](../diagnostics/faery-garden-performance-2026-12-22/walk.json) · [Reproduction guide](../diagnostics/faery-garden-performance-2026-12-22/method.md)

### Why plants matter

The renderer issued **337 of its 455 draw calls** for plants. They accounted for 88,424 of the 132,161 submitted faces. Disabling the six plant families let cast1 exceed 30 FPS with the same lighting, bloom and mipmaps. Removing those plants would change the garden, so the next experiment kept the planting intact and changed how it was drawn.

| Live setting | First FPS | Repeat FPS | Draws per frame |
| --- | ---: | ---: | ---: |
| Full garden | 15.00 | 15.36 | 455 |
| All six plant families off | 32.09 | 32.18 | 118 |
| Plants and residents off | 38.27 | 38.27 | 104 |
| Residents off | 17.45 | 17.64 | 441 |

In a [second run](../diagnostics/faery-garden-performance-2026-12-22/beds.json), the full garden averaged 15.50 FPS. Hiding only the bank trios raised it to 20.00 FPS. Hiding only the oak clusters gave 18.32 FPS, and hiding only the houses gave 17.05 FPS. The [first run](../diagnostics/faery-garden-performance-2026-12-22/groups.json) also identified a separate cost from the six animated residents. Disabling them reduced streamed vertex uploads from 1,524,408 to 456 bytes per frame.

### How much work can we skip?

The [plant trial](../diagnostics/faery-garden-performance-2026-12-22/batch.json) switched between four modes in one launch. The same camera watched the same garden at 10:08:33. Each mode ran twice. The table reports the middle 11 seconds of each 15-second visit.

| Fixed view | First FPS | Repeat FPS | Mean FPS | Draws | Changed pixels |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 15.18 | 15.18 | 15.18 | 455 | — |
| Skip offscreen plants | 18.91 | 19.18 | **19.05** | 319 | 0 |
| Group static plants | 20.55 | 20.45 | **20.50** | 174 | 105 |
| Both | 22.36 | 22.91 | **22.64** | 165 | 105 |

Grouping alone eliminated 281 draws while keeping the submitted face count and index upload volume unchanged. That isolates a substantial cost in processing separate objects and issuing draws. After grouping, skipping offscreen plants removed only nine more draws, but it also eliminated 27,711 face tests per frame.

The experiment precomputed visibility and groups of up to 16 plants for seed 121 and one camera pose. The 24 swaying bellflowers and 12 river bellflowers kept their normal rendering. A moving camera needs to determine visibility at runtime. These measurements cannot predict that additional cost.

### Did the picture change?

![Original fixed view on cast1 with the clock oak, river and bare bridge](../diagnostics/faery-garden-performance-2026-12-22/original.png)

[Original full-resolution capture](../diagnostics/faery-garden-performance-2026-12-22/original.png) · [Zoom into the flower beside the cottage](../diagnostics/faery-garden-performance-2026-12-22/index.html#photos)

Skipping offscreen plants preserved all **2,070,608 compared pixels** outside the FPS counter. In the [combined capture](../diagnostics/faery-garden-performance-2026-12-22/combined.png), 105 pixels changed. All 26 with a difference greater than eight levels in any RGB channel were in a 5 × 6 patch on the flower beside the rightmost cottage. The [pixel comparison](../diagnostics/faery-garden-performance-2026-12-22/pixels.json) traces the difference to grouping. Baking transformed vertices back into fixed point and changing draw order are two possible causes. Screenshots were taken after timing, so the visible FPS counter differs from the measured averages.

Across [298 sampled camera positions](../diagnostics/faery-garden-performance-2026-12-22/route.json) on one Cottage Walk lap, between 77 and 295 of the 301 non-swaying plants lay outside the view. The median was about 232. [Six desktop comparisons](../diagnostics/faery-garden-performance-2026-12-22/route-check.json) at held poses covered the extremes, night views and a bench cutaway. Every pair matched exactly. Continuous motion and other seeds still need device testing.

### Why the offline prototype fell short of 30 FPS

In the original fixed view, the main thread used **94% of elapsed frame time** on CPU work. Scene rendering accounted for 86% of that work. Even eliminating every wait would leave the main thread well over budget.

All timings below are normalized equivalents at **60 Hz and 1,125 scanlines per refresh**. They do not measure physical scanout. The target is **2,250 scanlines per frame**.

| Mode | Elapsed scanlines | Main-thread CPU scanlines | Scene CPU scanlines | Exact face tests |
| --- | ---: | ---: | ---: | ---: |
| Original | 4,451 | 4,174 | 3,602 | 125,475 |
| Skip offscreen | 3,539 | 3,301 | 2,735 | 97,764 |
| Group | 3,301 | 3,044 | 2,473 | 125,475 |
| Both | 2,976 | 2,728 | 2,155 | 97,764 |

The offline trial needed to save **726 elapsed scanlines per frame**, about 24%, including at least 478 on the main thread. Only 188 of 496 presentation intervals fit within two refreshes.

A separate [detailed profile](../diagnostics/faery-garden-performance-2026-12-22/fixed.json) ranked draw calls first at 32% of instrumented render CPU work, followed by face tests at 19% and graphics state changes at 11%. Detailed timers increased render CPU cost by 43%, so the table uses the lighter pacing measurements. GPU work can overlap CPU work. Recheck GPU limits after reducing the CPU load.

In the reference path the [mesh renderer](../../wfsource/source/gfx/glpipeline/rendobj3.cc) sets a transform for each object. The reference [static mesh path](../../wfsource/source/gfx/glpipeline/static_mesh.cc) still tests individual faces on plants completely outside the view. The [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) flushes pending work when the transform changes, builds indices for surviving triangles and uploads them for drawing. The original view streamed 464,112 bytes of static indices per frame. Even the combined trial streamed 370,410.

## Original recommendations and follow-up

1. **Implemented · Cull whole static meshes first.** Cache a conservative bounding box with the static mesh. Use the active projection and object transform to reject meshes wholly outside the camera before testing faces. Keep uncertain bounds, animated geometry and objects crossing the edge visible. Continue simulation and actor updates. Apply this across levels without checking level or object names.
2. **Implemented · Batch compatible visible draws.** Preserve transforms, draw order, lighting, materials, palettes and opacity. Keep deforming geometry and order-sensitive blends separate. Check the flower beside the rightmost cottage before accepting the result.
3. **Measured · Remaining CPU work.** The [moving trace](../diagnostics/faery-garden-cpu-2026-12-22/reuse.json) had zero matches for both indices and matrices in 801 comparisons. The 339,072 identical index bytes per frame occurred in Still. Focus further testing on visible geometry, draw submission and the director while the camera moves.

Give each experiment its own live switch. Compare identical camera routes, times and seeds on cast1. Check the bench, close flowers, night lighting and show transitions for popping. Report five-second FPS across full laps and count intervals that exceed two refreshes. Keep the visual defaults and require a matching picture before shipping.

## Original test conditions

The Chromecast HD ran Android 14 with 1920 × 1080 output at 59.94 Hz. The former Auto setting on Cottage Walk and Third in the controlled trials both produced a 640 × 360 lighting buffer. Mipmaps, three bloom levels, six residents and twelve houses were enabled in the full views. Each run warmed up for 15 seconds. The release measurement covered part of a lap and included its final partial five-second window.

The test used the garden from `dad9ee793`. All four diagnostic levels rebuilt byte for byte. The final cast1 run verified the original Clocks APK by SHA-256. The original trials used diagnostic copies. The implementation and follow-up measurements appear at the top of this report.
