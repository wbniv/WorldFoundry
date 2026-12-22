# Færy Garden on cast1 · 22 December 2026

[Explore the FPS traces and compare captures](index.html) · [Settings, windows and reproduction](method.md)

**Cottage Walk averaged 14.78 FPS over 75 seconds** in the [ordinary Clocks build](walk.json). Complete five-second windows after warm-up ran at 14.0, 14.8, 14.4, 14.8, 15.0, 15.8, 14.6, 15.0, 14.8, 14.6, 14.2, 15.4, 15.0 and 14.8 FPS. The average includes the final partial window. The installed APK matched the original release at the end of this test.

**The main thread spends most of the frame preparing and issuing draws.** In the held front view, skipping 136 plants completely outside the camera raised 15.18 FPS to **19.05 FPS** with matching scene pixels. Grouping the remaining static plants brought it to **22.64 FPS** with a small pixel difference. The 30 FPS goal remains open. The trials leave the production garden and engine unchanged.

## What the camera sees

| Fixed view, same running build | First FPS | Repeat FPS | Mean FPS | Draws per frame | Submitted faces | Changed scene pixels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 15.18 | 15.18 | 15.18 | 455 | 132,161 | — |
| Skip offscreen plants | 18.91 | 19.18 | 19.05 | 319 | 104,450 | 0 |
| Group static plants | 20.55 | 20.45 | 20.50 | 174 | 132,161 | 105 |
| Both | 22.36 | 22.91 | 22.64 | 165 | 104,450 | 105 |

[Plant trial](batch.json) · [Original frame](original.png) · [Combined frame](combined.png) · [RGB comparison](pixels.json)

The masks and groups were computed offline for a single pose and seed. They establish the cost of drawing different sets of meshes. Runtime visibility testing and assembling groups would have costs of their own. Grouping alone kept the same triangle and upload counts while removing 281 draw calls. Its speedup isolates the cost of separate objects and draw submission. The changes overlap, so their gains do not add.

The screenshot comparison covers 2,070,608 pixels outside the FPS counter. The only 26 pixels differing by more than eight levels in any RGB channel are in a 5 × 6 patch at the flower by the rightmost cottage. The largest difference is 104 levels. Both grouped renders match each other exactly. The scratch grouping bakes coordinates back into fixed point and changes submission order. Both are potential sources of differences. Keep the original transforms and order for production work.

## Where the frame goes

The main thread consumed **94%** of the baseline frame. Scene rendering took **86%** of its CPU work. Eliminating waits alone cannot reach 30 FPS. For timing, all figures below are normalized to 60 Hz and 1,125 scanlines per refresh, independent of physical scanout.

| Plant trial | Elapsed scanlines | Main-thread CPU scanlines | Scene CPU scanlines | Exact face tests | Static index bytes per frame |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 4,451 | 4,174 | 3,602 | 125,475 | 464,112 |
| Skip offscreen | 3,539 | 3,301 | 2,735 | 97,764 | 370,410 |
| Group | 3,301 | 3,044 | 2,473 | 125,475 | 464,112 |
| Both | 2,976 | 2,728 | 2,155 | 97,764 | 370,410 |

A 30 FPS frame has **2,250 scanlines**. The combined trial still needs to save about **726 elapsed scanlines** per frame, including at least 478 on the main thread. Only 188 of 496 presentation intervals in its measured windows lasted two refreshes or less. The target includes smooth cadence.

The [detailed render profile](fixed.json) averaged 14.24 FPS over 45 seconds. The extra timers raised render CPU work from 3,592 scanlines on 344 control frames to 5,124 on 114 instrumented frames. Use this profile to rank costs. For absolute CPU work use the lighter pacing trials above.

- Draw calls accounted for 32% of instrumented render CPU time. The baseline issued 448 static draws and seven streamed draws.
- Face tests took 19%, graphics state 11%, index uploads 7%, static mesh setup 7% and index construction 6%.
- The 115 GPU probes had median elapsed intervals of 1,636 scanlines for scene rendering, 908 for bloom and 140 for compositing. These query intervals may include stalls and overlap other work. They cannot predict the benefit of disabling an effect. Recheck GPU limits after reducing CPU submission work.

[Level rendering](../../../wfsource/source/game/level.cc) walks actors enabled by the room and visibility gates. The [mesh renderer](../../../wfsource/source/gfx/glpipeline/rendobj3.cc) sets a model-view matrix for each object. [RenderStatic](../../../wfsource/source/gfx/glpipeline/static_mesh.cc) tests individual faces even for these offscreen plants. In the [GL backend](../../../wfsource/source/gfx/glpipeline/backend_modern.cc), setting a new model-view flushes pending work. DrawStaticTriangles expands surviving triangle IDs into indices. Flush streams those indices and issues a draw. Static vertices already live on the GPU.

## Which objects account for the cost

These live switches remove visible content solely to measure its cost. All comparisons use the middle 11 seconds of each 15-second visit. The two sweeps have their own controls.

| Sweep | Setting | First FPS | Repeat FPS | Draws | Submitted faces |
| --- | --- | ---: | ---: | ---: | ---: |
| [Groups](groups.json) | All on | 15.00 | 15.36 | 455 | 132,161 |
| Groups | Six plant families off | 32.09 | 32.18 | 118 | 43,737 |
| Groups | Plants and residents off | 38.27 | 38.27 | 104 | 36,451 |
| Groups | Residents off | 17.45 | 17.64 | 441 | 124,875 |
| [Beds](beds.json) | All on | 15.45 | 15.55 | 455 | 132,161 |
| Beds | Bank trios off | 20.00 | 20.00 | 311 | 97,889 |
| Beds | Oak clusters off | 18.18 | 18.45 | 364 | 105,771 |
| Beds | Houses off | 17.00 | 17.09 | 396 | 123,431 |

The 337 plants account for 74% of draw calls and 67% of submitted faces. Removing the six residents drops streamed vertex uploads from 1,524,408 to 456 bytes per frame. Removing plants leaves those vertex uploads unchanged. The residents are a separate, smaller cost. Removing flowers or residents would sacrifice the intended picture.

## Does this extend to Cottage Walk?

A [geometry estimate](route.json) sampled one non-hour lap once per second for 298 samples, without the bench cutaway. Of 301 non-swaying plants, 77–295 lay completely outside the side planes, with a median of 231.5. The median excluded face count was 52,015. These counts describe geometric opportunity. They do not measure moving-camera FPS.

[Six held desktop checks](route-check.json) include both extremes, night views and a separate bench cutaway. Skipping offscreen plants changed **zero pixels** in each 1920 × 1080 pair. Continuous motion, other seeds, screen edges and other levels still require validation on the device.

## Recommended engine work, pending approval

1. **Reject whole static meshes outside the camera.** Cache a conservative local bounding box with each static bake, invalidate it with the bake, and test it using the actual projection and object transform before face tests. Retain objects crossing a plane, objects with uncertain bounds and dynamic geometry. Keep simulation, visibility mailboxes and actor updates running. Count rejected objects and faces. This works across levels without checking names.
2. **Batch compatible visible objects.** Preserve individual transforms, palette, material, opacity, lighting and order. Split on incompatible state and leave deforming objects and order-sensitive blends alone. Keep the existing exact face test. Measure whether reducing draw calls and index uploads pays for preparing each batch.
3. **Profile the remaining gap.** Count index rebuilding and GPU time again. Test reusing exact survivor indices when geometry and model-view are unchanged. Expect this to help held views most. Check the resident deformation and vertex streaming path separately if it is still a significant cost.

Give each trial an independent live switch. Compare original, culling, batching and both under identical motion and settings. Check day, night, close flowers, bench, show transitions and multiple seeds for missing pixels or popping. Report five-second FPS and refresh-interval distributions through complete laps. Keep the original paths and visual defaults until both image and performance tests pass.
