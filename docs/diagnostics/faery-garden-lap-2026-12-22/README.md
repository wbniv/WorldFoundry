# Complete Cottage Walk lap · cast1

[Full report](../../investigations/2026-12-22-faery-garden-lap.md) · [Interactive timeline](index.html) · [Original pacing](pacing.json) · [Revised pacing](garden-pacing.json) · [Original render detail](render.json) · [Revised render detail](garden-render.json) · [Night pacing](night-pacing.json) · [Night GPU timings](night-gpu.svg) · [Night render detail](night-render.json) · [Original order](ungrouped.json) · [Grouped](grouped.json)

## Test inputs

The measured interval runs from **10:05:16 to 10:10:08** on the level clock. [The director](../../../wflevels/faery_garden/director.py) holds the front view for 24 seconds on the hour. [The route settings](../../../wflevels/faery_garden/layout.py) then divide the remaining 876 seconds into three equal laps. The second lap starts 316 seconds into the hour and lasts 292 seconds. It includes the normal bench cutaways at 10:06:46–10:06:58 and 10:08:46–10:08:58.

[prepare.py](prepare.py) copies the exported garden to a scratch directory. It shifts the advancing clock to 10:04:26 at the first director update, giving the level 50 seconds to settle before scoring. It logs the time, route phase, eased phase and camera position once a second. The shifted clock and logging are included in director CPU time. Both daylight profile types keep Cottage Walk, the twelve houses, seed 121, natural spacing, animated activities, lighting, mipmaps, three bloom levels, frustum culling and static batching. There are no experimental material changes.

| Setting | Original | Revised |
|---|---:|---:|
| Residents | 6 | 5 |
| Hour blooms | 48 | 24 |
| Bank trios | 144 | 72 |
| Water lilies | 18 | 9 |
| Oak clusters | 91 | 0 |
| Bellflowers | 24 | 24 |
| River bellflowers | 12 | 12 |

The two original profiling APKs use the garden at `cf0fa1483`. Only the profiling flag in `assets/wf_args.txt` differs between their application payloads. The two revised profiles use the reduced garden with the same profiling flags and native binaries as their original counterparts. [Build identities](builds.json) record APK, asset and library hashes and arguments. The two equal entries in `--scene-size=800x450,800x450` give a log marker every 15 seconds without changing the target. The 1920 × 1080 output, HUD and projection stay intact. The profiling flags require the diagnostic build used in the [previous CPU investigation](../../investigations/2026-12-22-faery-garden-cpu.md).

## Capture with the coordinator

From the repository root, use a scratch folder for `WORK` and the matching profiling-enabled WF Clocks APK for `BASE`. The command below creates diagnostic copies only. Build the level with `bash wflevels/faery_garden/build.sh` from the revision being tested. Use `MODE=render` and then `MODE=pacing` on the original. Repeat both modes with a separate scratch folder on the revision with five residents. Follow each returned job through completion and fetch the evidence under the corresponding name. For an exact replay of the analysis, use the saved job IDs below.

```sh
D=docs/diagnostics/faery-garden-lap-2026-12-22
python3 "$D/prepare.py" "$WORK" "$BASE"
printf '%s\n' '{"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"fg_lap"}}}' > "$WORK/recipe.json"
task chromecast:queue
MODE=render
APK="$WORK/$MODE.apk"
task chromecast:profile DEVICE=chromecast-test-01 APP=clocks RECIPE="$WORK/recipe.json" \
  APK="$APK" LARGE_APK="$(stat -c %s "$APK")" ASYNC=true RUNS=1 WARMUP=15 \
  DURATION=355 TRACE=idle PANEL=require-hidden
```

The coordinator allows 15 seconds of warm-up before a 355-second recording. The camera clock establishes the scored interval inside that recording. The two timers start at different points during launch. Keep the FPS counter visible and the settings panel hidden. Restore the original APK through the coordinator after the last run. Job J‑a44243e8edf3 verified that the original WF Clocks APK was restored after the first three profiles. Its SHA-256 matched the first installation receipt.

## Night walk and cottage materials

Use `--night` for separate twelve-house pacing and render runs at **22:05:16–22:10:08**. They use the same starting minute, path and bench cuts as the morning walk. The director logs hour and lit window count with each camera position. The reduced morning and night references both predate the daylight shortcut. Use the saved receipts to reproduce those exact measurements. Rebuilding from the current director includes the cleanup.

Use `--night --materials` to create the separate comparison APK. The [material experiment](materials_probe.py) works in scratch directories only. It adds a live **Experiment → Group cottages** field in a copy of the settings schema. Original and Grouped force either version. Compare advances the garden clock from 22:04:46, begins scoring after 30 seconds and switches after 325 seconds. It rewinds the clock 298 seconds at the switch. The scored intervals are 30–322 and 328–620 seconds after the first tick. Each has the same 292 seconds of game time. The six-second gap leaves three seconds on either side of the switch. The frame profile records CPU section means and work counters without per-frame pacing output or detailed draw timers.

The scratch level places an alternative model beside each original in the actor list with the same world transform. Only one version can render at a time. Both use the existing house, window and light decisions. Each frame executes the same visibility logic. The extra hidden actors and different profiling mode mean the paired trial has its own control. Use that control to measure grouping. Use the unmodified night pacing run for the cost of normal gameplay.

The copy changes the order of opaque faces in sixteen reviewed static meshes, twelve active by default. It groups textured faces by texture, then lit solid colors and then prelit solid colors. It preserves the relative order within each group, validates the complete set of triangles and material assignments with multiplicity, and leaves the vertices, materials and transforms alone. A mesh with unsupported chunks or flags fails the experiment. The procedure cannot establish that equal-depth surfaces would keep their original appearance on every mesh or GPU.

```sh
python3 "$D/prepare.py" "$WORK/night" "$BASE" --night
python3 "$D/prepare.py" "$WORK/pair" "$BASE" --night --materials
```

Use the coordinator command above with the same recipe and warm-up. Select `$WORK/night/pacing.apk` and then `$WORK/night/render.apk` with `DURATION=355` for the night reference. Select `$WORK/pair/frame.apk` and `DURATION=600` for the paired comparison. Keep each APK frozen until its job completes.

## Skip unreachable lights

Use a fresh `WORK` directory and the profiling base APK. The test uses one APK with two entries that differ only in the initial value of the live **Rendering → Skip unreachable lights** setting. The [native build](build_visibility.sh) replaces the ARMv7 library for cast1 with a Release build with runtime diagnostics. Other ABIs retain the base APK's libraries. Use this package only on cast1.

```sh
python3 "$D/prepare.py" "$WORK/pair" "$BASE" --night --visibility
bash "$D/build_visibility.sh" "$WORK"
bash "$D/check_visibility.sh" "$WORK/pair" engine/wf_game "$WORK/images"
task chromecast:queue
APK="$WORK/pacing.apk"
for mode in off on; do
  mkdir -p "$WORK/$mode"
  printf '{"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"fg_%s"}}}\n' "$mode" > "$WORK/$mode/recipe.json"
  task chromecast:profile DEVICE=chromecast-test-01 APP=clocks RECIPE="$WORK/$mode/recipe.json" \
    APK="$APK" LARGE_APK="$(stat -c %s "$APK")" ASYNC=true RUNS=1 WARMUP=15 \
    DURATION=355 TRACE=idle PANEL=require-hidden
done
```

Follow each job and save its evidence under `$WORK/off/run-pacing` and `$WORK/on/run-pacing`. Restore the previous Clocks APK after the pair. For a new build, record its hashes under `visibility-pacing` in a working copy of [builds.json](builds.json) before scoring. To replay the original pair use the recorded hashes and receipts.

```sh
task chromecast:evidence JOB=J-dc1ba665dc33 OUT="$WORK/off/run-pacing"
task chromecast:evidence JOB=J-4a169fd8e2be OUT="$WORK/on/run-pacing"
python3 "$D/analyze.py" "$WORK" --visibility
```

The scorer checks the selected level, APK identity, resolution, camera, hour, twelve lit cottages and the value read from the setting each second. Both laps use 22:05:16–22:10:08. Compare these two runs directly because the engine changed since the earlier night tests.

The [desktop check](check_visibility.sh) advances the clock one second per frame with the FPS counter hidden. It hashes each full 1920 × 1080 RGB output before desktop scaling and cross-checks a captured PNG per mode. The GL probe tracks programs compiled with `WF_SKIP_LOCAL` and counts indexed triangle draws and indices using them. [Per-view counts and image comparisons](visibility-images.json) measure coverage by geometry. Pixel coverage and GPU cost can differ.

## Dedicated interpolated lighting on 24 December

Use the same procedure as [Skip unreachable lights](#skip-unreachable-lights) with the commands below replacing its preparation, native build and desktop comparison. Leave light skipping enabled in both entries. The diagnostic level records **Specialize vertex lighting** once per second. Use a desktop engine built from the same sources.

```sh
python3 "$D/prepare.py" "$WORK/pair" "$BASE" --night --interpolated
bash "$D/build_visibility.sh" "$WORK"
INTERPOLATED=1 bash "$D/check_visibility.sh" "$WORK/pair" engine/wf_game "$WORK/images"
```

Run the profile loop in the order `on off`. For this comparison the desktop trace counts draws linked with `WF_INTERPOLATED` in the existing `skip_draws` and `skip_indices` fields, independently of local lighting. The [image record](interpolated-images.json) contains one sample per route second.

To score the original cast1 evidence, use the following commands. For another APK update the `interpolated` digest in a working copy of [builds.json](builds.json) and substitute the corresponding job IDs.

```sh
task chromecast:evidence JOB=J-5ae26ee3ab19 OUT="$WORK/shader-on/run-pacing"
task chromecast:evidence JOB=J-3eadd99075c3 OUT="$WORK/shader-off/run-pacing"
python3 "$D/analyze.py" "$WORK" --repeat shader-on shader-off
python3 "$D/chart.py"
```

## Replays and wing opacity on 23 December

These jobs target cast1 and replace `org.worldfoundry.game.clocks` temporarily. Use the original APKs for the reverse pair and earlier control. The [build record](builds.json) identifies each frozen APK, its level bundle and its two native libraries. Cast1 uses ARMv7. The diagnostic APKs keep the base ARM64 library, so use them only on cast1.

- `reverse-on` and `reverse-off` use `visibility-pacing` in reverse order with the original intent extras. `old` uses `night-pacing` with `fg_lap`.
- `cross` and `cross-render` use the original night pacing and render APKs with just the ARMv7 library replaced by the one in `visibility-pacing`. The signing step also regenerates package signatures. `retry-render` repeats the exact render APK. `pre` substitutes a Release ARMv7 library built from the unmodified source at `d1d00857a` with the same CMake arguments as [build_visibility.sh](build_visibility.sh).
- The wing comparison uses the textured garden from `fb38df6c6`. Run [prepare.py](prepare.py) with `--night --wings` and the frozen `visibility-pacing` base APK. The [scratch switch](wing_probe.py) places the wing membrane first in the material table because mailbox 3051 controls slot zero. Both slots reference the same texture. It swaps the face assignments and opacity values together, leaving 48 membrane triangles per resident. The director writes the selected opacity when the live setting changes. The logged value is the selected setting. The mailbox itself is write-only.
- Launch `fg_on`, `fg_off`, `fg_off`, `fg_on` in that order for `glass`, `solid`, `solid2`, `glass2`. The switch selects 56% or 100% opacity. Light skipping is off throughout. Repeat with `--skip` on the revised default for `lit-solid` and `lit-glass` in that order. The comparison entries stay identical within each APK except for the initial live setting. The separate `fg_demo` recording entry loops seconds 404–420 of the morning hour to catch the bench even when recording starts late. The original wing APK used a continuous demo starting at 396. Only the recording entry changed between `wings` and `close`.
- `combined` uses `--night --visibility` on the textured level with the original material order. Launch `fg_on`. The optional fourth argument to `check_visibility.sh` selects a separate desktop result file, [combined-images.json](combined-images.json).

For the library substitutions use the following command with the corresponding base, stripped library and destination.

```sh
python3 scripts/swap-apk-assets.py --apk "$BASE" --file "lib/armeabi-v7a/libwf_dream.so=$ARM" --out "$APK"
```

Use the same 15-second warm-up, 355-second measurement and 292-second scoring interval as above. Retrieve each profile under `$WORK/<tag>/run-pacing`, using `run-render` for the two detailed render runs. Each [scored JSON](analyze.py) includes the coordinator job ID. Use the recorded hashes to replay the evidence. For a new build record its own hashes first.

```sh
python3 "$D/analyze.py" "$WORK" --repeat
python3 "$D/chart.py"
```

## Verify the export on desktop GL

Run the following checks from the repository root using the same scratch models as the paired device test. The checker uses the desktop GL engine, a C compiler, Mesa, OpenSSL and Pillow. The diagnostic clock advances one garden second per rendered frame. The checker exercises Compare in one process and verifies the switch from second 610 in Original to 313 in Grouped. The comparison omits the FPS overlay only for pixel checks. Keep FPS on for all performance runs.

```sh
ENGINE="$PWD/engine/wf_game"
bash "$D/check_images.sh" "$WORK/pair" "$ENGINE" "$WORK/day12" 10 12
bash "$D/check_images.sh" "$WORK/pair" "$ENGINE" "$WORK/night12" 22 12
bash "$D/check_images.sh" "$WORK/pair" "$ENGINE" "$WORK/night16" 22 16
```

The [GL observer](frame_digest.c) counts indexed triangle draws and indices. It reads the full 1920 × 1080 RGB capture framebuffer before the desktop window scales it. Reading from the window itself could include invalid rows on a smaller desktop. The [checker](check_images.py) verifies a frame against the engine’s PNG, checks the camera and visible windows, compares all 292 image hashes and requires equal submitted index counts. Each evidence file records the aggregate digests, any changed seconds and the per-view counts. These one-second samples establish image and work comparisons on desktop. Only the device recordings measure FPS.

[Day · 12 houses](image-check-10-12.json) · [Night · 12 houses](image-check-22-12.json) · [Night · 16 houses](image-check-22-16.json)

## Rebuild the figures from device evidence

```sh
D=docs/diagnostics/faery-garden-lap-2026-12-22
task chromecast:evidence JOB=J-5b9b93828c5d OUT="$WORK/run-render"
task chromecast:evidence JOB=J-ec58ea162486 OUT="$WORK/run-pacing"
task chromecast:evidence JOB=J-c6a5dbc94d90 OUT="$WORK/revised/run-pacing"
task chromecast:evidence JOB=J-a862f5f0395a OUT="$WORK/revised/run-render"
task chromecast:evidence JOB=J-9bc4d2d7ab7f OUT="$WORK/night/run-pacing"
task chromecast:evidence JOB=J-e72cb4acd6cb OUT="$WORK/pair/run-frame"
task chromecast:evidence JOB=J-7bccf656fbfc OUT="$WORK/night/run-render"
python3 "$D/analyze.py" "$WORK"
python3 "$D/analyze.py" "$WORK/revised" --garden
python3 "$D/analyze.py" "$WORK/night" --night
python3 "$D/analyze.py" "$WORK/pair" --materials
python3 "$D/chart.py"
```

[analyze.py](analyze.py) checks the installation receipt, launch intent, display and scene sizes, presentation timestamps and sampling continuity. It matches the director’s once-per-second eye positions to the [authored spline or bench shot](../../../wflevels/faery_garden/timeline.py). In the pacing run it estimates the start from the median offset between route timestamps and the corresponding frame starts. In the render and paired runs it bounds the clock offset using the director samples surrounding each engine window boundary. Each JSON gives the estimated monotonic start and the timing bracket. The raw job artifacts remain with the coordinator. The replay script checks the recorded APK hashes. For fresh trials, record the new build identities before analysis.

Presentation rates use the whole lap. The chart uses five-second windows beginning at each whole second from 0 through 287. The JSON also includes a non-overlapping five-second series with a final two-second sample. `slowest` lists every minimum for one, five and fifteen seconds. The 99th percentile uses the nearest rank. A presentation gap begins at the earlier presentation. CPU peaks and presentation gaps can occur on different frames. Refresh counts use consecutive presentations within the lap at the measured refresh rate. The engine emits independent windows roughly every five seconds. Only complete windows inside the lap contribute to CPU section and workload means. We weight by frame or sample count. A small portion of the route at either end can therefore appear in the FPS series without contributing to these means.

- **Pacing** measures main-thread CPU from one frame start to the next. The scene and update are components of that total. The director scope covers its prediction and update inside the level update. For scene, update and EGL swap, the off-CPU fields subtract thread CPU from elapsed time between the corresponding markers. These intervals include scheduling and any driver waits.
- **Render** rotates between one detailed CPU sample, one GPU probe and three control frames every five renders. Exclusive CPU timers cover the detailed frames only. Nested state changes, uploads and draw calls are charged to their own sections. The index construction timer includes submission bookkeeping outside those nested sections. GPU probes are excluded from the control and detailed means. The control frames share the same instrumented launch. Valid GPU elapsed queries are grouped by frame start and reported as medians in fixed five-second intervals. The driver can defer work across query boundaries, so avoid adding the intervals or interpreting them as shares of the frame.
- **Timing** uses 60 Hz and 1,125 scanlines per refresh. These are normalized equivalents of measured CPU or elapsed time, independent of physical scanout. A 30 FPS frame allows 2,250 scanlines.

## Desktop geometry checks

[Opening view, original](original.png) · [Opening view, revised](revised.png) · [Work counts](desktop.json)

The two screenshots are from the desktop GL engine using software rendering. Ignore their startup FPS counters for the cast1 comparison. For each check, hold Cottage Walk at 10:05:16 or 10:06:42 with seed 121, capture frame 9 and use the final `frame-count` window. The counts are deterministic for a frozen view. These checks establish how much geometry each change removes at two positions.

| Data key | Residents | Hour blooms | Bank trios | Water lilies | Oak clusters |
|---|---:|---:|---:|---:|---:|
| baseline | Original six | 48 | 144 | 18 | 91 |
| originalplants | Revised five | 48 | 144 | 18 | 91 |
| canopy | Revised five | 48 | 144 | 18 | 0 |
| bare | Revised five | 24 | 72 | 9 | 0 |

The last three rows use the revised build and live planting fields. Select them in the settings panel or set the same properties on launch, for example `'--property=FaerySettings.Oak clusters=91'`. Lowering Residents to five on the old export hides the lantern keeper, so the first row needs the original six-resident export. The revised export omits the berry carrier and keeps the lantern keeper in slot five. The two device pacing runs therefore measure the combined change.

```sh
LEVEL="$PWD/wflevels/faery_garden-standalone.iff"
ENGINE="$PWD/engine/wf_game"
cd wfsource/source/game
WF_WALL_CLOCK=2026-12-22T10:05:16@0 SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 \
  LP_NUM_THREADS=3 WF_REST_PORT=0 "$ENGINE" "-L$LEVEL" -width=1920 -height=1080 -rate20 \
  --static-mesh-bake-budget=0 --vram-width=4096 --vram-height=2048 \
  --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=2048 --vram-perm-height=2048 \
  --scene-size=800x450,800x450 --frame-step-smoke=22 --capture-frame=9=/tmp/garden.png
```
