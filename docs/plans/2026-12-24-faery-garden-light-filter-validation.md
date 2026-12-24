# Færy Garden · Should light filtering default to on?

24 December 2026 · Cast1 · Cottage Walk at night · Validation results and protocol

## Both run orders · 24 December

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

## Separate render profiles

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

[Implementation and batch diagram](2026-12-24-per-draw-light-selection.html) · [Full investigation](../investigations/2026-12-22-faery-garden-lap.html)

## How to repeat the reverse pair

Use the same frozen WF Clocks APK on Chromecast HD. The first pair was **off → on**. Run **on → off** with separate launches. Keeping both orders lets us see whether the second launch tends to perform better regardless of setting. The earlier reverse test covered **Skip unreachable lights**, a different control.

| Hold constant | Value |
|---|---|
| Route and clock | Cottage Walk, start at 22:04:26, score 22:05:16–22:10:08 |
| Scene and output | 800 × 450 rendered, 1920 × 1080 presented |
| Garden | Seed 121, five residents, textured translucent wings, twelve lit cottages |
| Rendering | Frustum culling, static batching, Skip unreachable lights and Specialize vertex lighting on |
| Lighting | Cottage spill on, three bloom levels, normal moving lantern |
| Capture | FPS visible, panel hidden, 15-second warm-up, 355-second capture per launch |
| Only change | Rendering → Filter lights per draw · `fg_on` first, `fg_off` second |

Check the [recorded build](../diagnostics/faery-garden-lap-2026-12-22/builds.json) before submitting. The original pacing APK has SHA-256 `82a470c325560deab88c03feddf2da9148cea9424542ef2d7be9b250865c8510`. If the exact APK is unavailable, freeze one replacement and repeat both orders on that build. Keep its results separate.

Use the [coordinator profile loop](../diagnostics/faery-garden-lap-2026-12-22/README.md#skip-unreachable-lights) with the fixture APK and the order `on off`. Check the queue and reservations first. Follow each job to completion and verify its receipt. Record actual execution order, device health, thermal status and job IDs. Keep video recording out of the timed runs.

### Preserve the first pair

Download each job into a fresh directory under `$RUN`, using `fixtures-on/run-pacing` and `fixtures-off/run-pacing`. The scorer writes beside its own script. Run this from the repository root with `RUN` set to the new evidence directory. The scratch copy keeps the original scores intact.

```sh
D=docs/diagnostics/faery-garden-lap-2026-12-22
SCORE="${RUN:?Set RUN to the reverse pair directory}/scores"
mkdir -p "$SCORE"
cp "$D/analyze.py" "$D/builds.json" "$SCORE/"
PYTHONPATH="$PWD/wflevels/faery_garden" python3 "$SCORE/analyze.py" "$RUN" \
  --repeat fixtures-on fixtures-off > "$SCORE/score.log"
```

Verify the APK, launch entries, live switch, route markers, resolution and uninterrupted presentation timestamps. Repeat invalid captures. Archive the verified scores with distinct reverse-order filenames. Report each pair separately before combining results. If the gain follows launch order or changes sign, repeat the disputed stretch before drawing a conclusion.

## Detailed profiling protocol

Make a separate diagnostic copy with `--render-profile` in place of `--pacing-profile`. Verify that the native library, level bundle and other arguments match. Capture both settings on the same route. Use the pacing runs for presented FPS. Keep detailed captures separate because the instrumentation itself adds work.

- **170–175 and 215–220 seconds** · Compare whole-frame GPU samples with scene, bloom and composite probes. Check that both timer paths return valid samples throughout. The [repaired profiler](../diagnostics/faery-garden-lap-2026-12-22/README.md#android-gpu-timer-verification) samples them on different frames. GPU work can cross pass boundaries, so never add the pass medians.
- **225–230 and 255–260 seconds** · Compare face selection, index construction, uploads, draw submission and director work. Record draw counts and frames over budget. At 255 seconds the first pair reduced time off CPU in the display swap from 367 to 97 scanlines while CPU work barely changed.
- **Entire route** · Plot rolling five-second FPS and both processors over time. Report the worst five and 15 seconds, all newly slow stretches, long gaps and their locations. Match by route time even when the frame counts differ.

All timing figures use normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. At 30 FPS each processor has a budget of 2,250 scanlines. CPU and GPU execution overlap.

## Which surfaces keep the longest light lists?

The **moss-covered banks** are the largest single contributor in every matched window. The [Garden model](../../wflevels/faery_garden/scene.py) puts the stream, its sloping edges and the ground extending far beyond both banks into one mesh. Its water and moss draws share those broad bounds. At 170 seconds, no filtered draw with passing samples needed all eight fixtures. Six-light draws still covered 60.6% of local static samples, and the banks alone accounted for 29.2% of the total.

| Night shot | Longest list with passing samples | Share with that length | Banks alone at that length |
|---|---:|---:|---:|
| 120–125 s | 8 | 33.1% | 15.9% |
| 170–175 s | 6 | 60.6% | 29.2% |
| 215–220 s | 6 | 7.4% | 4.6% |
| 225–230 s | 8 | 68.4% | 38.8% |
| 255–260 s | 7 | 11.6% | 4.7% |

Both percentages use all passing samples from static draws using the local-light program in that window. Overlapping surfaces count separately. At 215 seconds, most of the banks' coverage used five fixtures. The [per-mesh counts](../diagnostics/faery-garden-lap-2026-12-22/fixture-receivers.json) also identify the hills, water, sky and oak. The 25 desktop replay views reproduced their reference images and sample counts. A long list measures potential work. Early shader exits can still avoid individual calculations.

**Next experiment.** Compare smaller sections of the banks with the original mesh behind a live level setting. Keep positions, borders, UVs and water unchanged. Require lower GPU cost at 170 seconds and check for extra CPU work at 225 and 255 seconds. No terrain changes were made in this test.

## What changed in motion?

[Watch the side-by-side cast1 comparison](../diagnostics/faery-garden-lap-2026-12-22/fixture-motion.mp4) · **Filter off on the left, on on the right.** The clips show the first bench, bridge, cottage approach, second bench and river. [Capture details](../diagnostics/faery-garden-lap-2026-12-22/fixture-motion.json) cover J‑86efc5278a32 and J‑e7dfa85750de.

I saw no persistent loss of porch lighting, missing translucent wing panels or disappearing river reflections in the sampled views. The biggest differences near the bridge coincided with a foreground fairy beating her wings at slightly different times in the two recordings. Both views kept the lit windows and the light on the tree.

The TV recorder captured only **4.76–5.07 frames per second**. Matching the camera cuts reduces the time offset, but individual wing poses can differ. These samples cannot rule out brief flicker. The live toggle test used the desktop property callback. On cast1 the two launches selected different values of the same setting. The FPS conclusions come from the four unrecorded pacing laps.

## Decision criteria

| Evidence | Decision |
|---|---|
| Both orders improve the GPU-heavy shot and the worst moving stretches, CPU-heavy shots hold up, and motion checks pass | Recommend enabling the Færy Garden setting. Verify first launch and reset after changing the schema default. |
| The average improves while the GPU-heavy shot remains at 20 FPS | Keep the filter optional. Identify the large surfaces that still receive seven or eight lights before considering mesh changes. |
| CPU costs increase, the result depends on order or a visual defect appears | Keep the default off. Reproduce the affected shot and isolate the cause. |

The default remains off because neither the 170-second shot nor the slowest 15 seconds improved. For other levels, [expose the switch independently](../level-building.md#enable-per-draw-light-selection) and test their own worst moving stretches.
