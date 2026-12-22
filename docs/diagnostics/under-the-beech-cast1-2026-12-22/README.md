# Under the Beech on Cast1 · 22 December 2026

**[Current native baseline](native/README.md)**

**Historical comparison.** This profile predates the reset correction. Only native 1920 × 1080 counts toward the [30 FPS goal](../../plans/2026-12-22-under-the-beech-performance.md). Auto is a diagnostic control.

**11.88 FPS on the deployed Journey.** In successive five-second windows Cast1 presented **12.4 → 12.0 → 11.8 → 11.6 → 11.8 → 11.6 FPS**. The slow playback persisted after warm-up. The [release screenshot](journey.png) shows 11.6 FPS.

**Keep the 100-house option.** At 100 houses, switching the scene resolution from Full to Auto raised the fixed-view result from **11.45 to 17.23 FPS**. That is a 50% increase, still short of smooth 30 FPS playback. Fix the resolution default first. Then reject offscreen meshes and reduce the work for distant houses that stay onscreen.

## What Cast1 presented

![Per-second presentations and scored windows for both runs](fps.svg)

| Houses | Full, two passes | Full mean FPS | Auto, two passes | Auto mean FPS |
|---:|---:|---:|---:|---:|
| 0 | 12.55 / 12.55 | 12.55 | 35.73 / 35.64 | 35.68 |
| 25 | 11.64 / 11.64 | 11.64 | 28.64 / 28.64 | 28.64 |
| 50 | 11.55 / 11.55 | 11.55 | 23.91 / 23.73 | 23.82 |
| 100 | 11.45 / 11.45 | 11.45 | 17.18 / 17.27 | 17.23 |

The release run used the regular saved settings path. The level authors 96 houses by default. The diagnostic used a fixed wide Tour view, winter daylight, light snowfall, moderate snow accumulation, icicles and three bloom levels. Each 135-second run followed 15 seconds of warm-up. The level changed the effective house count live every 15 seconds. Each cell uses two complete 11-second windows, skipping two seconds on each side of each transition. All three runs had continuous SurfaceFlinger samples. The thermal status snapshot was 0 in each run.

**Full and Auto control Scene resolution.** Full rendered at 1920 × 1080. Auto chose 640 × 360 on Cast1 and upscaled to the same output. The scene buffer has one ninth as many pixels. Auto also enables the reduced-resolution path, which can use compact composition. This comparison measures the combined effect. It cannot isolate the cost of bloom or GPU time. Inspect the [Full](full.png) and [Auto](auto.png) captures for fine detail. They show the same camera at different points in the live sweep.

## Are the draws expensive?

At Full, even zero houses managed only 12.55 FPS. A large resolution-dependent cost masks much of the house cost. At Auto, **25 to 100 houses cost 11.41 FPS**. The renderer issued 300 additional scene draws and tested 31,500 more static faces. Draw submission, material changes, CPU face tests and geometry all change together. Dividing the slowdown by 300 would wrongly assign all of it to draw calls.

| Houses | Render actors | Scene draws | Faces submitted | Triangles drawn, approx. | Auto update | Auto render | Auto total | Full total |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 71 | 67 | 77,276 | 38,305 | 220 | 1,270 | 1,490 | 1,817 |
| 25 | 159 | 183 | 97,048 | 48,558 | 222 | 1,837 | 2,060 | 2,407 |
| 50 | 234 | 283 | 107,548 | 54,135 | 223 | 2,302 | 2,525 | 2,862 |
| 100 | 384 | 483 | 128,548 | 65,290 | 227 | 3,307 | 3,534 | 3,709 |

The last four columns are **normalized scanlines of thread CPU work per frame** at a reference 60 Hz and 1,125 scanlines per refresh. They are not measured physical scanout. Total is update plus render before rounding. A 30 FPS frame spans 2,250 equivalent scanlines. Auto at 100 houses already consumes 3,534 in those CPU sections alone. Even with no further GPU constraint, the measured CPU work needs to fall by at least 36% to fit that budget.

The 445 level objects remain loaded. The [director](../../../wflevels/gnome_cuckoo_village/generate.py) writes site visibility and [window emission](../../../wflevels/gnome_cuckoo_village/performance.py) for all 100 sites. On Auto its cost was 77 to 80 scanlines across the sweep, included in update. Eliminating that entire cost would make little difference. Zero houses also hides the cutaway, so use 25 through 100 for marginal house cost.

## Frustum culling and automatic model detail

**The normal 3D path has no whole-object frustum rejection here.** [Level::RenderScene](../../../wfsource/source/game/level.cc) walks active rooms and checks [visibility mailboxes](../../../wfsource/source/game/actor.cc). [RenderCamera::RenderObject](../../../wfsource/source/gfx/camera.cc) transforms the mesh and passes it to [RenderObject3D](../../../wfsource/source/gfx/glpipeline/rendobj3.cc). [Static mesh back-face rejection](../../../wfsource/source/gfx/glpipeline/static_mesh.cc) still processes individual faces. GPU clipping occurs after submission. The measured 100-house frame had 477 static draws and 121,668 exact static face tests.

**Estimated opportunity.** An [offline bounds test](frustum.py) combined each home's three exported bounds and tested the four side planes at 60° vertical field of view and 16∶9. It keeps intersecting boxes and ignores near and far rejection. At the measured wide view, 51 sites were wholly outside. At four marginal draws per site that suggests **about 204 fewer draws**, leaving roughly 279. The 50-house sweep is a useful proxy for 49 retained sites. That suggests roughly **17 to 24 FPS on Auto** and only **11.45 to 11.55 FPS on Full**. These are estimates. The 50 selected houses occupy different pixels, and an actual culler has overhead.

The [four district paths](frustum.json) sampled once a second had a median 49 sites completely outside. **12 of 960 samples rejected none.** These were seconds 124–135 on the second route (zero-based route 1). The fixed clock shot rejected 74. Those are geometry estimates, not measured runtime visibility. The worst case must still budget all 100. The measured wide shot does not establish the minimum FPS anywhere on Journey.

**No model LOD is active.** The level has separate house, snow and ice meshes, without distance variants. [Mipmapping](../../level-building.md#mipmaps-and-geometry-lod-are-separate) changes texture sampling only. The [compiled geometry](geometry.py) adds 29,600 house triangles, 4,340 cap triangles and 8,400 icicle triangles across the 100 sites before culling.

## Recommended order of work

1. **Align the defaults.** The [generator](../../../wflevels/gnome_cuckoo_village/generate.py) forces Full. The [Android settings asset](../../../android/screensaver/src/clocks/assets/gnome-cuckoo-village-settings.json) advertises Auto. [LevelSettings.set](../../../android/screensaver/src/main/java/org/worldfoundry/screensaver/LevelSettings.java) removes a saved override when the advertised default is selected. That can leave Full active. Author Auto and verify reset, relaunch and actual buffer size. Check Half as a quality compromise. Also reconcile the authored bloom intensity and radius of 45 and 34 with the advertised 65 and 65.
2. **Cull at render submission.** Test conservative render bounds against the active camera projection before mesh submission and face processing. Keep ticks, scripts, collision and lights unchanged. Start with rigid meshes. Keep unknown bounds visible and handle animated bounds, shadows, reflections and each camera separately. Preserve render-time side effects such as [emitter updates](../../../wfsource/source/renderassets/rendacto.cc). Exempt sky and screen overlays. Use an independent live switch and count rejected objects, faces and draws.
3. **Make LOD transparent to gameplay.** Generate or author simplified meshes offline. Let the renderer choose using projected screen size and hysteresis while keeping one actor, one collision shape and the same animation state. Preserve bright windows and roof silhouettes. Drop distant icicles first, simplify far snow caps and combine compatible material runs. Keep clock hands, lettering and the featured cutaway at readable detail. Use full detail for assets without variants.
4. **Separate draw and face costs experimentally.** Compare a material-batched version with identical triangles against a reduced-face version with identical draw groups. Hold camera and house count constant. Preserve the slider by batching small groups with a partial group at the boundary. Keep independently switched windows and winter decorations correct. Avoid one village-wide mesh that defeats culling.
5. **Gate the worst case.** Compare switches individually, then together, on Cast1 with FPS shown. Repeat the wide shot, a route pose rejecting zero houses, a close clock shot, the cutaway, and a night procession with heavy snow. Include a moving pass to catch popping. Report the slowest five-second window as well as the mean. Use 30 FPS as a proposed target. Engine changes require separate approval.

[Reproduction and timing](method.md) · [Release data](base.json) · [Full counters](full.csv) · [Auto counters](auto.csv) · [Full timestamps](full.json) · [Auto timestamps](auto.json)

Cast1 coordinator jobs were J‑4ce6f2d38a09 for Journey, J‑22399203d4d7 for Full and J‑64d4e39ae991 for Auto. The two diagnostic entries used one temporary APK with the original release code. Restoration job J‑a1a32513ae22 verified that Cast1 was back on the original release with the same SHA-256.
