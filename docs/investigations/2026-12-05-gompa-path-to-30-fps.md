# Cloudgate Gompa: investigation and path to 30 FPS

2026-12-05 · **Status: performance work in progress.** The lower-draw waterfall is the default in the current review build and has been installed on cast1. The level still does not consistently reach 30 FPS. The level changes are uncommitted in the review worktree, `/tmp/wf-gompa-deploy`; they have not yet been integrated into the main checkout.

**2026‑12‑12:** the raw evidence this page linked (profiler logs, timestamps, traces, full-size captures) was not kept. Its key numbers and cropped images are in the [summary report](2026-12-12-gompa-30-fps-and-snow-summary.md); the job IDs below identify the coordinator runs.

## The problem

The target is **at least 30 FPS through the Journey with the normal scene visible**, including its default weather, smoke and other level settings. In a repeatable wide Still view on cast1, five-second engine-frame samples clustered around 19–20 FPS. Earlier Journey captures also showed individual instantaneous readings as low as 11 FPS, but those snapshots are not matched comparisons with the Still view.

![Diagram comparing the 30 FPS frame interval with the observed 20 FPS interval](2026-12-12-gompa-30-fps-and-snow-summary/frame-budget.svg)

The 30 FPS target allows about **2,158 scanline equivalents per frame**; 20 FPS corresponds to about **3,237**. For this report, one scanline equivalent is 1/1,080 of cast1’s measured 59.94 Hz refresh period: approximately 15.45 microseconds, or 64.74 equivalents per millisecond. This is a normalized time unit based on the 1080-scanline output and full refresh period; it is **not** a measurement of physical scanout or blanking scanlines. The same reference unit is used when comparing the separate 720p diagnostic. The difference is a useful indication of the scale of the problem, **not** a measured GPU duration or a CPU task that can simply be removed. CPU, GPU, presentation and waiting can overlap. We have engine frame rates and CPU timings, not a validated GPU-time or presented-frame breakdown. The clustering near 20 FPS could involve GPU pressure, scheduling or missed presentation deadlines; none is established yet.

## Where the measured frame budget goes

The following breaks down two **specific five-second windows** from the same APK and fixed Still camera in J‑f08c346b31d5. They are representative examples, not the fastest or worst windows. The simplified waterfall was switched on between them; animated activity continued, so this is not a perfectly identical scene.

![Measured per-frame CPU sections and the remaining elapsed interval for original and simplified waterfalls](2026-12-12-gompa-30-fps-and-snow-summary/measured-time-breakdown.svg)

| Per engine frame, window mean | Original waterfall | Simplified waterfall | What is measured |
|---|---:|---:|---|
| **Elapsed frame interval** | **18.87 FPS** (3,430 scanlines) | **19.97 FPS** (3,243 scanlines) | Five-second elapsed window divided by frames. |
| Update CPU | 216 scanlines | 173 scanlines | Thread CPU spent in the level-update scope. |
| ↳ Actor update | 73 scanlines | 71 scanlines | A section **inside update**, including actor and physics processing. |
| ↳ Director | 131 scanlines | 91 scanlines | A section **inside update** that runs the level director. |
| ↳ Animation instrumentation | 16 scanlines | 16 scanlines | Instrumented animation operations; nested within other work, **not an extra amount to add**. |
| Render CPU | 1,849 scanlines | 1,442 scanlines | Thread CPU in the instrumented level-render scope. |
| **Measured update + render CPU** | **2,064 scanlines** | **1,615 scanlines** | The profiler's `total`; this is the sum of those two CPU scopes, not complete wall-clock frame time. |
| **Interval minus measured CPU** | **1,366 scanlines** | **1,628 scanlines** | Unattributed difference between elapsed interval and these selected CPU measurements. **This is not measured GPU time.** |
| Mean draw calls | 286.5 | 228.2 | Counts per frame; not a direct timing. |

The profiler uses **thread CPU time** for its sections and a monotonic **elapsed clock** for the frame window. CPU time excludes time when that thread is not running, whereas elapsed time includes it; the profiler also closes its frame sections before the backend's final batch flush at page flip. The unattributed difference can therefore include work outside the measured scopes, scheduling, blocking or pacing, and other effects. GPU execution can overlap CPU activity. We cannot assign the roughly 1,366–1,628-scanline difference to any one cause from these logs. Likewise, the render scope does **not** yet tell us how many scanline equivalents belong to the waterfall, terraces, uploads or individual draw calls. The setting comparisons quantify changes in the whole scene; they do not independently time each component.

These examples come from log lines timestamped `1796488013.375` and `1796488108.799`. Across all clean windows in that comparison, the original's update CPU was **208–216 scanlines** and render CPU **1,705–1,849 scanlines**; the simplified version's update was **173–177 scanlines** and render **1,442–1,571 scanlines**. The individual director and actor timings are nested inside update and must not be stacked a second time. The range comparison is suggestive, not a controlled per-pixel or GPU benchmark.

The next profiling task is to account for the missing time with the available device traces and, separately, break the render scope down by measurable work. The original fixed-view comparison contains only **measured update CPU, measured render CPU, and an unresolved remainder**. A later moving-camera run adds page-flip, final-flush and swap measurements below; it is not a matched fixed-view comparison.

### Follow-up: display cadence and thread scheduling, 2026-12-06

Two additional measurements narrow the investigation. **They are separate runs**, at different points in the scene, and cannot be added or subtracted from the instrumented CPU windows above.

**Presented frames.** In J‑6aff5d872407, the exact default-on release APK was launched directly into Cloudgate Gompa on cast1. After a 15-second warm-up, a 35-second SurfaceFlinger measurement of the app's `ClocksActivity` surface recorded **758 intervals, 21.53 presented FPS**, a **3-refresh median and p95**, **4-refresh p99**, and **5-refresh worst**. The display period was 1,080 scanline equivalents (59.94 Hz). The layer samples had no reported collection holes. Of those intervals, **566 (74.7%) spanned approximately three refreshes**, 135 (17.8%) spanned two, 31 (4.1%) one, 19 (2.5%) four and 7 (0.9%) five. The camera was moving, so this is a Journey observation rather than a matched Still-view result. It confirms the low cadence reached the display; it does not establish why.

**CPU scheduling trace.** In J‑1061beb0699f, Perfetto's existing rendering profile traced the already-running selected Cloudgate screensaver preview; the preceding preview screenshot in J‑2bbd3550bf7a showed Cloudgate. The app's rendering thread appears as `aquarium-player` (TID 31532), and its `eglSwapBuffers` slices contain the Clocks `ScreensaverPreviewActivity` surface name. In the **276 complete intervals between consecutive swap calls** captured for that thread, the mean was **2,245 scanline equivalents**. Scheduler states within those intervals averaged:

| Rendering-thread state | Mean per swap interval | Meaning |
|---|---:|---|
| Running on a CPU | **2,050 scanlines** | The thread was scheduled; this includes whatever user and kernel work ran there. |
| Runnable, not running (`R` + `R+`) | **98 scanlines** | Ready to run but waiting for CPU scheduling. |
| Sleeping (`S`) | **97 scanlines** | The thread was asleep; the trace does not identify every reason. |
| Uninterruptible (`D`) | **<1 scanline** | Only three short occurrences in these intervals. |

The trace contains **277 `eglSwapBuffers` slices**, averaging **158 scanline equivalents elapsed** each (maximum 638); these slices are already within the swap-to-swap intervals and **must not be added** to the scheduler-state totals. The trace strongly suggests that CPU execution on this thread is important in this sample, not just an idle wait. It does **not** identify which functions consumed those 2,050 scanline equivalents, prove the 35-second presented-FPS run had the same breakdown, or measure GPU execution time. The 276 captured swap intervals correspond to about **28.8 swap calls/s**, not a presented-FPS measurement; the different camera, run and tracing overhead matter.

**Trace limits:** Although 40 seconds were requested, the 8,366,796-byte trace reached the coordinator's 8 MiB size budget and its imported bounds span only **10.54 seconds**. The processor reported **35 ftrace setup errors**; the trace did contain scheduler, graphics and SurfaceFlinger frame-timeline events, but not all requested events are proven available. The diagnostic's package-only memory and UI-frame queries returned no process because the preview runs in the separate `:preview` process; those queries are not evidence that the visible preview was absent. The trace collector adds overhead, and no traced/untraced paired comparison has yet quantified it. Raw trace SHA-256: `78a860a52e004c1a39b31a1f206b6b84319b1c0631b649dfff7b44ba6e8de547`.

**Repeat trace:** A second run, J‑817d539121af, requested only six seconds but still reached approximately the same 8 MiB trace limit after the stop client timed out. Its imported bounds span 10.0 seconds. Across 270 complete swap intervals on the same rendering thread, scheduler states averaged **2,085 scanlines running**, **100 scanlines runnable** and **89 scanlines sleeping** per interval. This independently supports substantial CPU execution in the sampled preview, subject to the same trace-size and overhead qualifications; it does not attribute the CPU time to functions. Raw SHA-256 `0c1557b451617c6650f4d0be98131032e2b2f6b8ed824efbf3bf73e6ff8c30e6`.

**Next measurement:** Attribute the running CPU time with a call-stack profiler or additional scoped instrumentation, comparing a matched untraced release and retaining the original build and settings. The current release APK is not profileable, and the coordinator's simpleperf workflow launches its registered activity without the level intent; a usable sampling setup needs a specific compatible diagnostic build and launch workflow. Alternatively, instrument the existing engine profiler around the page-flip and final backend flush, capturing wall and thread CPU time separately, then break down the expensive batch work if needed. Either route must preserve the 64 MB arena and be compared with profiling disabled to quantify overhead. This still will not provide GPU execution time unless the device exposes a suitable GPU timing source. Will authorized scoped engine profiling around page flip, final flush and swap; the first measurements follow below.

### Page-flip profiling: Journey, 2026-12-06

The authorized scoped profiler was built and run on cast1 in J‑48adcd2de192. Cloudgate was launched directly with the simplified waterfall enabled; captured views showed the bridge and village with the FPS counter visible. The attempt to open the settings to select the Still camera did not succeed, so these are **moving Journey measurements**, not a matched comparison with the Still-camera windows above. The test APK enables profiling and has SHA-256 `98a22e4621165c5501d87a367f9fc01c0c1dab1c2bc0b8f4589423c623d9cbdf`. The profiler's overhead has not yet been measured against a matched unprofiled run.

In one five-second window, **100 engine frames produced 19.97 FPS**, equivalent to about **3,242 scanlines per frame**. The following are mean costs per frame in that *same* window:

| Scope | Thread CPU | Elapsed | Interpretation |
|---|---:|---:|---|
| Update | 249 scanlines | Not measured | Level update. |
| Render | 1,553 scanlines | Not measured | Level-render scope; the largest measured CPU scope. |
| Update + render | 1,802 scanlines | Not measured | Existing profiler total; includes update and render above. |
| Page flip | 89 scanlines | 134 scanlines | Inclusive of final flush, swap and other page-flip work. |
| ↳ Final backend flush | 0.3 scanlines | 0.5 scanlines | Nested within page flip; the mean is very small in this window. |
| ↳ Swap | 66 scanlines | 108 scanlines | Nested within page flip; not a GPU execution measurement. |

The neighboring window was also **19.98 FPS** and showed a similarly small final flush: its mean elapsed cost was about **0.4 scanlines**, with page flip about **137 scanlines** and render CPU about **1,604 scanlines**. The flush and swap are already included in page flip; do not add them again. Their small measured means do **not** prove that rendering or the GPU is cheap: work may already have been submitted before the final flush or continue asynchronously. The render scope's CPU work remains the largest identified cost, while substantial frame interval remains unaccounted for. The profiler measures different clocks for elapsed and thread CPU, so the remainder cannot be called GPU time or assigned to a single cause.

Next, repeat this instrumentation in the same fixed view as the earlier waterfall A/B and compare profiling enabled versus disabled. Investigate the expensive render scope with live, independently selectable scene controls, beginning with the terraces and retaining walls in representative views; measure FPS and preserve visual quality. Seek a supported GPU or scheduling measurement for the remaining unexplained interval before claiming a bottleneck. The example window's monotonic boundaries are `406206046661816`–`406211054245235` ns. The coordinator reported successful cleanup.

### Terrace geometry lead and Advent comparison

**Matched presentation follow-up, 2026-12-06.** In J‑f7d1f908e820, the corrected-profiler APK (`7efbad8cb9408987730a846bd0bdf021352882345a8dc0ce66a7c83ec21615ae`) ran on cast1 with the camera still. Terraces were switched on, off, then on in the same run; screenshots confirm each state. The bounded samples below exclude menu interaction and screenshots. They measure frames actually presented by SurfaceFlinger, not the instantaneous overlay or GPU execution time.

| Terraces | Score-relative window | Presented FPS | Refreshes per frame interval |
|---|---:|---:|---|
| On, first | 28–37 s | **19.98** | 179 intervals at 3 refreshes |
| Off | 74–82 s | **25.58** | 46 at 1, 82 at 2, 36 at 3, 40 at 4 refreshes |
| On, restored | 119–128 s | **19.98** | 179 intervals at 3 refreshes |

At 59.94 Hz, three refreshes are approximately **3,240 normalized scanlines**. Removing the terraces increased presented FPS by about **28%** in these samples, but the off cadence was uneven and still below 30 FPS. It also removes the village ground: it is a diagnostic, not a proposed final appearance. The fixed camera does not freeze animation; profiler overhead is not quantified, and these short windows do not establish route-wide performance or explain whether CPU, GPU or presentation is limiting. The on samples' exact three-refresh cadence is an observation, not proof of a deliberate 20 FPS cap. The normal host loop contains no ordinary 20 FPS sleep; its visible 16 ms sleep is in the suspended branch, and a separate 20 ms sleep is guarded by diagnostic frame-step flags.

The SurfaceFlinger capture reported no sampling holes. Input timing calibration uncertainty was approximately 0.21 seconds; the selected windows are separated from the controls and captures by several seconds.

![Terraces on beside terraces off (cropped)](2026-12-12-gompa-30-fps-and-snow-summary/terraces-on-off.png)

The earlier scheduler traces above were collected in a different preview and cannot be assigned to these three windows. The installed build does not support launch-time level overrides through the coordinator, so a matching on/off scheduling trace has not been collected. The next useful experiment is a visually equivalent terrace representation under a live setting, measured on/off/on in the same fixed view, with a matched release comparison and memory checks. The [atlas repeat spikes](2026-12-12-gompa-30-fps-and-snow-summary.md#atlas-texture-repeat) reduced triangle counts but did not establish a meaningful FPS improvement; reducing geometry alone has not yet solved the problem.

**Surface-content diagnostic, preliminary.** In J‑b51cd5e21e9f, the experimental **Optimize terraces** setting switched between the original textured terraces and a colour-atlas control. Both exported meshes contain the same **10,252 triangles at identical coordinates**, including all tile-boundary subdivisions. The exporter's vertex sharing differed slightly (12,472 versus 12,479 vertices), and the material, atlas coordinates and visual appearance also differ; this is not a pure GPU texture-bandwidth test. The control samples an existing colour atlas rather than removing texture sampling entirely.

In the same still view, SurfaceFlinger measured **19.98 FPS** for the original during score seconds 28–37 and **28.25 FPS** for the control during seconds 75–82; a second control window at seconds 90–99 measured **28.23 FPS**. The control screenshot confirms that the ground remains present with different surface content. However, the attempted return to the original instead returned to the level chooser, so this is an **incomplete A/B**, not a confirmed A/B/A. The score's overall FPS must not be used because it includes menus and the chooser. Animation and profiling overhead remain uncontrolled. This result makes surface content, materials and batching worth isolating further; it does not establish a specific GPU or cache cause and the colour control is not a proposed visual fix. Test APK SHA-256 `e766fd4768fbad382b8a643bd9a4b547ba1fda2e28a9272bb75b54bcb717a9d9`.

Two clean profiler windows within those states add context. The original window at score seconds 30.75–35.75 averaged **1,458 scanlines of render CPU**, **260 scanlines of update CPU**, **220 draws** and **35,327 submitted triangles** per frame. The control window at 75.79–80.82 averaged **1,375 scanlines of render CPU**, **263 scanlines of update CPU**, **220 draws** and **35,294 submitted triangles**. These are engine counters, not GPU timings; scene animation is not frozen. Render CPU fell by about **83 scanlines**, while the presented cadence changed from approximately three refreshes toward two. The relatively small measured CPU change alone does not explain that cadence jump, and the result cannot distinguish GPU execution, memory access or presentation scheduling. The comparison does show that a large change in draw count or submitted triangle count is not necessary for the observed difference in these particular windows.

Two attempted repeats did not produce a valid Cloudgate comparison: J‑c089c20da56f selected Minute Machine instead, and direct-launch J‑8e6311b9f4ce left the foreground before producing the planned captures. Their results are excluded. The subsequent repeat below verified each state.

**Verified fixed-view repeat.** Three 30-second cast1 captures, with 20 seconds of warm-up each, repeated original/control/original as separate app launches. Both builds used the same level assets and live control, with the Still camera authored as the initial setting. The two packed level bundles differ by **one byte**, the initial value of **Optimize terraces**. Screenshots confirm the camera and intended surface in each run. The profiler was enabled; animation continues and profiling overhead remains unquantified.

| Surface | Presented FPS, 30 seconds | Five-second FPS windows | Refresh intervals |
|---|---:|---|---|
| Original, J‑11b673e5f727 | **19.98** | 19.98 throughout | 599 of 601 at 3 refreshes |
| Colour-atlas control, J‑db4645a39de6 | **28.94** | 28.56–29.26 | 699 of 870 at 2 refreshes; 68 at 1, 76 at 3, 27 at 4 |
| Original again, J‑d5f98c2d13f1 | **19.98** | 19.98 throughout | 592 of 598 at 3 refreshes |

No sampling holes were reported. FPS windows are computed from presentation timestamps, and the on-screen FPS counter in each screenshot is instantaneous. The control improved average presented FPS by **44.8%** in this view, yet remained below 30 FPS and still had uneven pacing. Since the triangle positions are identical and the same page is used, terrace surface representation is a stronger lead than triangle count alone. The comparison changes sampled atlas area, UVs and material associations together; it does not identify GPU execution time, cache behavior, or the exact renderer operation. These captures do not establish FPS on the moving Journey or with profiling disabled.

![Original terrace textures beside the colour-atlas control (cropped)](2026-12-12-gompa-30-fps-and-snow-summary/terrace-surface-control.png)

Original APK SHA-256 `ee5f68a479cd8cd8bb861cda5825a350aa17cc36ec7da93bc53b51fd56ce9cc1`; control `f83fe7b993768ec4363fbdce8e411d86d0b1fb5cd8571695d4035f91d7df27be`.

**Recommendation toward 30 FPS.** Prioritize a visually faithful terrace-surface experiment before further geometry-only work. Use a live setting to compare the existing stone/earth images with carefully filtered, smaller texture variants packed into the same 4096-square page, while retaining the four-metre world-space repeat, geometry and normal scene. Test stone and earth separately so their costs can be distinguished; check the page packing and 64 MB arena, inspect close and Journey views for blurred or altered stones, and measure original/candidate/original presented FPS and scanline CPU scopes. Smaller textures are a testable hypothesis, not a proven fix: the colour control also changed UVs and material associations. If the texture-size experiment fails, isolate UV locality and material/batch behavior before proposing renderer changes. Keep the successful simplified waterfall and then remeasure the complete Journey; this fixed view alone does not prove the 30 FPS target. Advent's stone fronts use a different mesh arrangement, so repeat any promising surface treatment there with its existing toggle before adopting it.

**Why test mipmapping?** The current Android GL path samples the large atlas with linear minification and no mip chain. Mipmaps provide smaller filtered copies for distant surfaces, potentially improving texture cache behavior and reducing shimmering while retaining detail close to the camera. This is a hypothesis to measure on cast1, not a guaranteed FPS gain. The atlas packs different images next to one another: generating mip levels from the whole page can blend unrelated images across boundaries, so check close and distant seams, flags, text, transparency and animation. A full chain adds roughly one third of the base texture's texels; actual GPU allocation depends on format and driver and is separate from the level's 64 MB engine arena. The live-settings worktree spike must compare on/off/on FPS and memory, preserve dynamic atlas updates, and leave production defaults unchanged. See the [Khronos texture storage guidance](https://wikis.khronos.org/opengl/Texture_Storage) and [Imagination's mipmapping performance guidance](https://docs.imgtec.com/performance-guides/graphics-recommendations/html/topics/using-mipmapping-to-improve-quality-and-performance.html).

**Mipmapping worktree spike, 2026-12-06.** An Android GL-only experimental renderer in `/tmp/wf-gompa-deploy` adds a live **Mipmapping test** setting. It generates a complete mip chain for 4096-square atlas textures on demand and regenerates it after atlas updates, using trilinear minification while enabled. Indexed palette draws retain their base-level lookup; font textures are excluded. The test deliberately generates from the entire atlas and has no tile-aware padding; it is not production-ready. The temporary setting is passed through a level mailbox, which must be replaced with a proper renderer contract before integration. The worktree is gone; its engine changes are kept as a patch on `808a76f07` in [Gompa renderer spikes](2026-12-06-gompa-renderer-spikes/README.md), and the cast1 frames this page read FPS from are in [one contact sheet](../diagnostics/2026-12-05-gompa-input-frames/README.md) (both 2026‑12‑12). Other platforms, context loss, dynamic texture updates, palette changes and alpha-cutout quality require dedicated coverage.

| Fixed Still view | Presented FPS | Five-second windows | Refresh-interval counts |
|---|---:|---:|---|
| Mipmaps off, J‑9d8f518e1bff | **19.98** | 19.98 throughout | 5 at 1, 595 at 3, 5 at 5 |
| Mipmaps on, J‑8acb62618b74 | **29.74** | 29.57–29.87 | 103 at 1, 693 at 2, 95 at 3, 11 at 4 |
| Mipmaps off again, J‑f8903150da58 | **19.97** | 19.91–19.98 | 3 at 1, 598 at 3, 1 at 4, 3 at 5 |

Each run warmed up for 20 seconds and sampled 30 seconds; SurfaceFlinger reported no sampling holes. The two test bundles differ in the initial setting and use the same experimental engine. The enabled log records `GOMPA_MIPMAP_TEST on` and `GOMPA_MIPMAP_GENERATED gl-error=0`. This is a **48.8%** presented-FPS gain in that fixed view, not a verified 30 FPS Journey. The FPS counter in the screenshots is instantaneous, unlike these averages. Profiler overhead is not quantified. A single Android `meminfo` snapshot reported GL mtrack **116,632 KiB off versus 134,996 KiB on** (about **17.9 MiB** more); snapshots are separate runs and do not isolate peak allocation, driver overhead or engine-arena headroom. The level loaded with its configured 64 MB engine arena, which is distinct from this GPU-accounted memory.

![Mipmaps off beside mipmaps on (native-resolution crop)](2026-12-12-gompa-30-fps-and-snow-summary/mipmap-off-on.png)

A separate 100-second Journey probe, J‑3eca90267d13, confirmed mip generation and captured moving views of the bridge, cliffs and village. In selected five-second intervals away from screenshot capture, approximate presented FPS ranged **22.8–30.0**; host/device time alignment and screenshot overhead limit precision. These stills are not a continuous visual or animation review, and there is no matched mipmaps-off Journey run. Thus the 30 FPS target is not met across the route, and seams or temporal artifacts are not ruled out.

APKs: off `d7b1287e5e4918c02d6aaf773e27baffd6167b81edbc41c6253b78c8614b2897`, on `97c8dc3f57c9a39a9442bdf1cfb61edb4a4e21db6d6fa3368055472fe54e732e`, Journey `ff5119779054b7af5043189a7ee8b5b781cc71b27fd1de6b4bac829611c97d4e`.

**Precomputed-mip trial, 2026-12-06.** A newer trial generates independent stone and earth mip chains at build time and loads them as separate pages. In a matched fixed-view test, the off/on/off bundles differed by one setting byte and used identical native libraries. Cast1 presented **19.98 → 26.78 → 19.97 FPS** across three 30-second runs. Their weakest sliding five-second windows were **19.8 → 25.6 → 19.6 FPS**, with no sampling holes. This single sequence is not a Journey result. The corresponding GL mtrack snapshots were **116,624 → 121,076 → 123,416 KiB**; both settings retain the chains, and the upward drift prevents attributing the difference to filtering. A separate original-atlas run measured 19.98 FPS and 113,304 KiB GL mtrack; a separate mipmapped run measured 29.03 FPS and 116,616 KiB. Those runs use different layouts and are not a controlled memory allocation measurement. The corrected IFF reader reached its first view about 20 seconds after level construction in each matched run; an earlier reader took about 45 seconds. [Raw evidence and restoration receipts](../diagnostics/2026-12-06-gompa-production-mip/) include job J‑8f9a0ac28c94. The separate-page format remains provisional and exceeds a nominal 64 MiB texture-texel budget at RGBA8; see the [production plan](../plans/2026-12-06-production-mipmapping.md).

**Texture-size spike, 2026-12-06.** The existing live **Optimize terraces** switch selected either the original 1024 × 1024 dry-stone and earth-grass images or 512 × 512 Lanczos-filtered versions of those same two images. Both variants fit together in the 4096 × 4096 page and loaded on cast1. The original and alternate terrace meshes contain the same 10,252 triangles at the same coordinates, with the same four-metre world repeat. The two diagnostic bundles differ by one byte: the switch's initial value. Atlas placement and image content resolution differ; both stone and earth changed at once. These variants are experimental and do not change the release default.

| Texture images | 30-second presented FPS | Five-second windows | Refresh intervals |
|---|---:|---|---|
| 1024 × 1024, J‑49372be23fa9 | **19.98** | 19.98 throughout | 599 at 3 refreshes |
| 512 × 512, J‑1828565a6e9f | **23.81** | 23.45–24.94 | 140 at 1, 220 at 2, 218 at 3, 134 at 4, 9 at 5 |
| 1024 × 1024 again, J‑1a52e76e2975 | **19.98** | 19.98 throughout | 606 at 3 refreshes |

Each capture used the same fixed view, a 20-second warm-up and the corrected profiler; screenshots establish the selected appearance and the surface collector reported no holes. The smaller images improved average presented FPS by **19.2%** in this view, but pacing was uneven and the result remained below 30 FPS. This is evidence for a texture-size or sampling-locality effect, not proof of the exact cause: animation and profiling overhead vary, and the smaller images occupy other atlas coordinates. The wide view keeps the pattern recognizable but is insufficient to approve quality for the close Journey. Check close shots, isolate stone versus earth, and test further sizes behind live controls before selecting a change; also compare profiling off and remeasure the Journey.

![1024-pixel beside 512-pixel terrace images (native-resolution crop)](2026-12-12-gompa-30-fps-and-snow-summary/terrace-texture-size.png)

Diagnostic APKs: `492359e03fa6461686046ff78ea56b5fbe4a3c24e30a399203eefd83123dcef3` (original) and `92e1374614dafba3db10964dca3d3340b2483b13bcedb666fcda74ce955bfe09` (512).

**Stone and earth isolated, 2026-12-06.** A further diagnostic splits terrace tops and sides into separate meshes with independently live **Smaller terrace earth** and **Smaller terrace stone** controls. Original and smaller versions preserve the same geometry and texture repeat; the split and both alternate images exist in every variant. Each variant's level bundle differs from the baseline only in its initial control value or values. The fixed camera, warm-up and capture duration match the preceding experiment. These are separate launches in the order below, with animation and profiling active.

| Terrace texture changes | Presented FPS | Five-second windows | Job |
|---|---:|---:|---|
| Neither | **19.98** | 19.98 throughout | J‑9dae49344879 |
| Stone only | **19.98** | 19.98 throughout | J‑09eacc094c02 |
| Earth only | **19.98** | 19.98 throughout | J‑25fabdef51be |
| Stone and earth | **26.47** | 25.95–26.84 | J‑59b7860f847f |
| Neither again | **19.98** | 19.98 throughout | J‑501f2834b80e |

All captures reported no presentation-sampling holes. The combined variant had mixed pacing: 60 intervals at one refresh, 523 at two, 158 at three, 55 at four and one at five; baseline intervals were all three refreshes. Neither individual change measurably moved presented FPS in this view, but both together did. The result is consistent with crossing a presentation threshold only after both changes; it does not prove the individual changes have zero cost or identify the GPU or CPU mechanism. The combined result is not directly interchangeable with the earlier 23.81 FPS result because this test splits the meshes and runs at different times. None of the wide captures proves close-up visual quality, the full Journey, or unprofiled performance. No change has been adopted as a release default.


A fixed-view diagnostic in J‑c08d3eee4b70 showed **18.4 FPS** in one captured frame with terraces on and **30.7 FPS** in one captured frame with the setting confirmed off. These are instantaneous readings, not a window-averaged result; turning terraces off removes village ground, so it is not a viable fix. The original profiler accumulated render timings while the settings screen paused updates, making those timing sections invalid after opening the menu. The scoped profiler was corrected and its render-only frame behavior checked; a new device run is needed.

A corrected-profiler on/off/on run, J‑6c9540ac3e36, left terraces on and switched the retaining walls alone. Clean five-second windows showed roughly **19.6–20.0 FPS** before, **18.8–20.0 FPS** with walls off, and **19.1–20.0 FPS** after restoring them. Animation and thermal state can vary; these windows do not establish an FPS improvement from hiding the walls. The corrected render-CPU samples stayed in plausible bounds after the menu.

A source-level estimate identifies a candidate: the nine terrace pieces contain **1,662 original faces**, but clipping their textured faces at four-metre atlas repeat boundaries produces approximately **5,966 fragments and 10,252 triangles**. This is a procedural geometry count, not proof of a particular CPU or GPU bottleneck. Increasing the repeat size alone would change the visible stone scale, which must be preserved. Investigate a visually equivalent approach that reduces subdivisions, with its own live comparison setting and memory checks.

Advent's prior tests found its textured terrace stone fronts unusually expensive, even though the fronts covered little screen; the cause was not established. Advent uses individually tiled quads, whereas Cloudgate clips faceted faces to atlas boundaries, so a shared cause remains a hypothesis. Advent currently defaults its stone texture off because it is less important there; keep that default while testing any shared remedy.

## Evidence so far

All FPS ranges below are derived from frame counts and elapsed time in roughly five-second engine-frame windows, except the explicitly labelled instantaneous readings. Menu-open and transition windows are excluded. The counter on the pictures is an instantaneous reading, not the window average. Animation continues between comparisons, so even a fixed camera does not make every frame identical.

| Comparison | Observation on cast1 | Interpretation and limits |
|---|---|---|
| Full original waterfall versus fewer, wider animated streaks, same APK and Still view, J‑f08c346b31d5 | Original: **18.87–19.58 FPS**, about **284–287 draws**, **1,683–1,877 scanlines render CPU**. Simplified: **19.74–20.00 FPS**, about **225–234 draws**, **1,424–1,554 scanlines render CPU**. | Reduced render work and a modest FPS improvement. Four original and nine simplified windows; animation and actor visibility varied. The foam, brink and spray remain. The simplified version is now the default. |
| Waterfall streak and foam layers on versus off, same APK and Still view, J‑3324ae14ff04 | Full effect: **18.42–19.24 FPS**, about **297–303 draws**. Streaks off: **19.90–20.00 FPS**, about **120–131 draws**. | These layers account for much rendering work. Hiding them removes most of the visible waterfall and is a diagnostic, not the chosen visual fix. |
| Original versus reduced hidden terrace faces, same APK and Still view, J‑f0c1c7ffe204 | Original **18.92–19.97 FPS**; optimized **18.96–19.59 FPS**. | No established FPS win. Animated content and rendered-actor counts varied. The proposed geometry remains selectable and defaults to the original. |
| Scene groups hidden, same APK and Still view, J‑32fdcf1c6ea8 | Whole scene roughly **17–20 FPS**; cliffs/court hidden **19–20**; terraces hidden **21–23**. | Terraces warrant further investigation, but hiding them is not an acceptable final scene. Windows are not matched frame for frame. |
| Smoke and snow, same APK and Still view, J‑64582c182469 | Both on **18.5–19.8 FPS**; smoke off **19.3–19.9**; smoke and snow off **18.7–20.0**. | Neither switch alone established a solution in this view. The last comparison does not isolate snow with smoke on. |
| 720p diagnostic, J‑308aef237ee9 | **20.8–22.7 FPS**, compared with **18.5–19.8 FPS** in an earlier 1080p fixed-view run. | Different runs and moving animation; the image was visibly softer and still missed 30 FPS. This is evidence to investigate pixel cost, not an adopted resolution change or a GPU timing. |
| Earlier full-release Journey, J‑b472d9d9e4c3 | **18.5–23.9 FPS** in windows; render CPU about **1,618–2,136 scanlines**, update about **188–240 scanlines**. | Moving camera and earlier build. Render CPU dominated measured update time, but does not establish GPU time or the presentation bottleneck. |

The original and simplified waterfall captures below were taken in the same fixed view, with the FPS overlay visible. The water and snow are animated, so the two stills are different instants. They establish appearance at this view, not a complete visual or frame-pacing assessment of the whole Journey.

![Original beside simplified waterfall (cropped)](2026-12-12-gompa-30-fps-and-snow-summary/waterfall-original-simplified.png)

The simplified waterfall has three wider streak columns per moving layer instead of seven; it preserves the moving layers, shared foam sheet, brink and spray. The exact default-on release was installed and its setting confirmed on cast1 in J‑22f11b290f3f; Journey captures were taken in J‑2e4b844e3a2b. Those captures are not a complete sustained-FPS pass of the route.

## How we will reach 30 FPS

![Diagram of the controlled performance investigation and verification loop](2026-12-12-gompa-30-fps-and-snow-summary/investigation-flow.svg)

1. **Establish repeatable baselines.** Use the same frozen APK and cast1, full-resolution output, normal defaults and visible FPS. Record several warm five-second windows at the Still view and at repeatable close village, stair and waterfall views. Record the camera position, time of day, weather, house count, settings, APK digest and sample boundaries. Capture the Journey as well, but do not compare windows from different views as if the scene were static.
2. **Isolate one cost at a time.** Use the existing live level controls for smoke, snow, cloud sea, cliffs and court, terraces, retaining walls, waterfall, waterfall streaks and prayer flags. Compare on/off/on in the same running build, with one change at a time, and check the visible result. In particular, measure terraces and retaining walls in the close village views, where the earlier Journey was slow. Record draws, submitted and culled faces, uploads, FPS and CPU scope costs in scanline equivalents where available. Check whether animated scene activity and thermal or power conditions are changing the comparison.
3. **Find the limiting part of a frame.** Examine frame intervals and available device timing and tracing alongside update and render CPU measurements. Determine what existing tools can say about GPU execution, scheduling, display cadence and presentation. Do not infer GPU time by subtracting CPU time from a frame interval: work and waiting can overlap. The roughly 20 FPS clustering and the 720p result are hypotheses to investigate, not proof of a frame-rate cap or a GPU bottleneck. If existing tools cannot answer the question, write down the missing measurement and propose the smallest instrumentation change before requesting permission for any engine edit.
4. **Build and compare targeted candidates.** Keep each independently tested change behind a live level setting, including alternative geometry or effects where practical. Prioritize the largest measured cost: for example, hidden or overdrawn terrace/retaining-wall faces, repeated transparent waterfall passes, or costly animated uploads, but only after isolating them. Preserve the visible stone scale, landscape silhouette, waterfall animation, paths and characters. Compare original/candidate/original and check close and moving views as well as FPS and frame pacing. Verify memory as well as speed: comparison variants consume space even when hidden.
5. **Verify the whole release.** With the chosen improvements enabled and ordinary scene defaults, repeat the fixed views and record a continuous Journey covering the close village and waterfall. Report five-second FPS windows and worst periods rather than a single instantaneous counter. Inspect visual continuity and animation, and compare the same device and resolution with the baseline. The target is sustained 30 FPS through the tested route; if it is not met, report the remaining deficit and continue to the next measured bottleneck. Verify the chosen behavior on the other available devices as well.

Each feature under investigation must have its own **live level setting**, so a comparison does not require swapping builds. Keep user-facing defaults and saved preferences intentional. The separate device-capability/smoke-default plan is parked; do not silently turn effects off to claim the target. Preserve the existing **single 4096 × 4096 permanent texture page** and cast1's **64 MB engine arena**. New level-settings fields and generated schema files are pre-approved; other engine changes require explicit permission.

## Evidence and reproducibility

- Waterfall original/candidate: J‑f08c346b31d5. Instrumented APK SHA-256: `57db8cc21d198b2ecfbe035748dbdf6959149b7c2fd8d53d6efa3c0f5c9bd150`.
- Effects isolation: J‑3612bf02f372. The full-scene baseline from that run was lost from the log buffer; use the separate same-APK streak comparison above for the waterfall baseline.
- Terrace comparison: J‑f0c1c7ffe204.
- Smoke, snow and the 720p diagnostic: [summary report, Snow](2026-12-12-gompa-30-fps-and-snow-summary.md#snow).
- Implementation state and broader visual work: [Cloudgate Gompa review plan](../plans/2026-12-05-gompa-texture-review-and-flags.md).

The device logs record CPU timings and engine frame windows. Some counters accumulated while the settings form was open; discard those windows and any window spanning a transition. Coordinator artifacts and recordings should be retrieved by their job IDs if more detail is needed. These notes describe the measurements actually made, not a claim that the FPS target has passed.
