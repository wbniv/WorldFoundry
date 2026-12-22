# Under the Beech · Where a frame goes on Cast1

**11.59 FPS at the start, 11.49 FPS on repeat, 30 FPS target.** Turning off bloom raised the mean to 13.25 FPS. Turning off light range checks dropped it to 9.74 FPS. Keep those checks enabled. Neither test changes the scene resolution.

[Explore the interactive breakdown and all 38 settings](../diagnostics/under-the-beech-cast1-2026-12-22/native/frame.html) · [Recorded five-second windows](../diagnostics/under-the-beech-cast1-2026-12-22/native/switches.json)

![Cast1 reference view with 100 homes and light snowfall](2026-12-22-under-the-beech/reference.png)

## One change per foreground launch

Cast1 ran the same release code at 1920 × 1080 for both scene and output. The camera stayed wide with winter at noon, 100 active house sites, moderate snow accumulation and three bloom levels. Each variant changed one byte in the reference level. We warmed up for 15 seconds, then counted SurfaceView presentations for one minute. Every run had continuous samples and a thermal status snapshot of 0.

| Changed setting | Mean FPS | Slowest 5 s | FPS change | Scene draws | Render CPU scanlines |
|---|---:|---:|---:|---:|---:|
| Reference | 11.59 | 11.4 | — | 483 | 3,428 |
| Bloom off | 13.25 | 13.0 | +1.66 | 483 | 3,258 |
| One bloom level | 12.09 | 11.8 | +0.50 | 483 | 3,415 |
| Snowfall off | 11.42 | 11.4 | −0.17 | 477 | 3,386 |
| Icicles off | 11.64 | 11.6 | +0.05 | 383 | 3,055 |
| Mipmapping off, original art | 11.44 | 11.4 | −0.15 | 483 | 3,460 |
| Light range checks off | 9.74 | 9.6 | −1.85 | 483 | 3,614 |
| Reference again | 11.49 | 11.4 | −0.10 | 483 | 3,487 |

The small differences are inconclusive. Each variant ran once between the references. The [reproduction procedure](../diagnostics/under-the-beech-cast1-2026-12-22/method.md) explains the separate launches and how to inspect the evidence.

## Inside the CPU budget

The earlier [house sweep](../diagnostics/under-the-beech-cast1-2026-12-22/native/README.md) measured 11.50 FPS at 100 houses. Rendering accounted for **93.6% of measured main-thread CPU work**, or 3,478 scanlines. Actor updates and physics used 141, the director used 83 and the remaining update work used 15. All timings are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS allowance is 2,250 scanlines.

Removing icicles saved 100 draws and 8,400 submitted faces together. Render CPU fell by about 374 scanlines while FPS stayed close to the reference. Removing snowfall saved six draws and 8,976 submitted faces. Neither result establishes the cost of a single draw or the full winter budget.

The render timer combines traversal, face tests, index preparation, state changes, uploads, submission and lighting resolve. GPU execution can overlap CPU work. Subtracting CPU time from the presentation interval cannot isolate GPU time. The next profiler change should separate those CPU sections, check instrumentation overhead and measure GPU passes independently where available.

## Why bloom and lighting behave differently

Bloom off skips three filters. The final composite still covers 2,073,600 pixels. At three levels the [GL shader](../../wfsource/source/gfx/glpipeline/scene_lighting.inc) issues about 11 million texture lookups per frame across blur and composition, compared with about 2.1 million with bloom off. Actual memory traffic depends on filtering and caching.

The light range setting skips shading work for distant pixels. It operates independently of the parked offscreen mesh rejection proposal. Even hiding every house gained just 1.05 FPS in the earlier wide view.

## Do real mipmaps improve frame rate?

**Cast1 averaged 9.98 FPS with mipmapping and 9.91 FPS without it on the same textures.** The original solid-colour scene reached 11.515 FPS. The mipmapped version was about 13% slower than the original. Keep the original appearance as the default while investigating the extra draws.

[Compare full-resolution Cast1 screenshots and FPS over time](../diagnostics/under-the-beech-cast1-2026-12-22/native/frame.html#textures) · [Raw results](../diagnostics/under-the-beech-cast1-2026-12-22/native/mips.json)

| Launch order | Mean FPS | Slowest 5 s | Scene draws | Render CPU scanlines |
|---|---:|---:|---:|---:|
| Original solid colours | 11.515 | 11.4 | 483 | 3,461 |
| Textures, mipmapping off | 9.951 | 9.8 | 878 | 4,995 |
| Textures, mipmapping on | 10.009 | 9.8 | 878 | 5,034 |
| Textures, mipmapping on again | 9.954 | 9.6 | 878 | 5,098 |
| Textures, mipmapping off again | 9.868 | 9.2 | 878 | 5,141 |

The original Mipmapping switch defaults to on. Both original texture directories contained zero entries. For this second experiment the [Blender generator](../../wflevels/gnome_cuckoo_village/generate.py) created six opaque 256 × 256 maps covering bark, distant trunks, cottage timber, doors, ground snow and roof frost. The two textured binaries contain the same four atlas sizes. Only the filtering byte changes. We repeated the comparison in reverse order with the same camera, lighting, warmup and measurement interval.

![First mip level of the permanent texture atlas, showing snow, near and distant bark, roof frost, timber and green door boards](2026-12-22-under-the-beech/atlas.mip1.png)

[1024 × 1024 base atlas](2026-12-22-under-the-beech/atlas.png) · [512](2026-12-22-under-the-beech/atlas.mip1.png) · [256](2026-12-22-under-the-beech/atlas.mip2.png) · [128](2026-12-22-under-the-beech/atlas.mip3.png)

Every run rendered 384 actors and submitted 128,548 faces. Static draws rose from 477 to 872. All six other scene draws remained. The [static renderer](../../wfsource/source/gfx/glpipeline/static_mesh.cc) groups consecutive faces by material. The [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) flushes pending work when a material changes its texture or mip eligibility. The 100 homes mix textured door and timber sections with solid and emissive parts. This explains why texture placement can add draws even with filtering off. The measurements do not isolate the cost of each extra draw.

**Next experiment.** Group opaque cottage surfaces together on a shared texture, keeping luminous windows separate. Compare the new draw count, render CPU and FPS against this trial before changing the release. Preserve geometry for that test. A later test could replace small modeled details with texture detail to measure savings from fewer faces.

## Tree density

Forest life affects animal motion and breath. Tree selects a camera. Neither sets tree count. A future live tree-count control should keep the central clock tree, preserve deterministic locations, and gate trunks, winter branches and summer foliage together. Measure at zero, quarter, half and full density with the same 100 houses and camera.

[Performance plan and spring flower budget](../plans/2026-12-22-under-the-beech-performance.md)
