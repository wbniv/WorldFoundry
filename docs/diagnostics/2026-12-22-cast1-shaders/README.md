# Cast1 · Grounded teapots and Sea Stars

**Static teapots held 29.97 FPS through Flat → Phong → Flat → Cel → Flat** in two complete launches. Both shaded modes stayed within the frame rate of the adjacent Flat controls. There was no measured increase in CPU or GPU time at this distance. This view cannot establish uncapped throughput or the cost of a close-up.

## Grounded teapots

Cast1 rendered a 1920 × 1080 viewport in both complete runs.

![Cast1 at the fixed Day viewpoint with the front row on the ground](grounded.png)

The [diagnostic Director](teapots.py) uses the eight front-row actors on the grid at y = 10, with the two rear rows hidden. The level keeps its Day lighting, fixed spawn camera and FPS overlay. Every 50 seconds the Director applies the next material to those same actors through the level's existing shader switch. The first, middle and last measurements are Flat controls. The earlier [Phong benchmark](../../plans/2026-12-22-phong.html#cast1) used a different framing and layout.

### Static meshes

| Window | Engine FPS | Median | P05 | Presented FPS | CPU scanlines | GPU scanlines | GPU coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Flat | 29.97 | 29.98 | 29.95 | 29.97 | 492.6 | 195.8 | 98.67% |
| 2 Phong | 29.97 | 29.97 | 29.94 | 29.97 | 486.0 | 186.8 | 98.67% |
| 3 Flat | 29.97 | 29.97 | 29.93 | 29.97 | 490.9 | 196.0 | 98.67% |
| 4 Cel | 29.97 | 29.97 | 29.91 | 29.97 | 483.3 | 186.6 | 98.67% |
| 5 Flat | 29.97 | 29.97 | 29.95 | 29.97 | 488.3 | 196.3 | 98.67% |

Against the mean of its two surrounding Flat controls, Phong used 1.17% less main-thread CPU time and 4.63% less GPU elapsed time. Cel used 1.29% less CPU time and 4.84% less GPU elapsed time. The GPU spans are close to each other. An effect on this small part of the image cannot be extrapolated to a full screen of shaded pixels.

[Static intervals](static.csv) cover 9,007 frames, with 8,887 valid GPU samples. Each frame submitted 18 draws, 17 of them static, and 19,168 triangles. The normal-based draw counter read eight for Phong and Cel and zero for Flat. SurfaceFlinger covered 53 of 60 scored intervals completely. Its full session averages were 29.95 and 29.95 FPS. Process PSS snapshots were 122,415 and 120,908 KiB, including 44,868 and 46,700 KiB of GL mtrack respectively.

The coordinator returned complete runs 1 and 2 from J‑9d727e4814b9. It reached the job deadline during run 3. The incomplete launch is excluded. Each subsequent profile has its own deadline.

### Streamed meshes

The launch-only static mesh flag is the only renderer setting that differs between the teapot packages. The packed level and runtime libraries match. All three [streamed launches](streaming.csv) held the draw count at 18 with 19,168 triangles and zero static draws.

| Window | Engine FPS | Median | P05 | Presented FPS | CPU scanlines | GPU scanlines | GPU coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Flat | 28.82 | 28.77 | 27.93 | 28.77 | 1842.5 | 344.1 | 98.62% |
| 2 Phong | 28.54 | 28.54 | 27.72 | 28.54 | 1943.8 | 340.2 | 98.60% |
| 3 Flat | 28.80 | 28.75 | 28.46 | 28.80 | 1845.1 | 343.8 | 98.62% |
| 4 Cel | 28.73 | 28.77 | 28.10 | 28.73 | 1938.5 | 335.8 | 98.61% |
| 5 Flat | 28.87 | 28.93 | 28.05 | 28.89 | 1843.8 | 344.8 | 98.62% |

12,802 valid GPU samples in 12,982 frames (98.61%)
78 of 90 intervals with presentation coverage

Compared with their neighbouring Flat controls, Phong reduced FPS by 0.96% and Cel by 0.38%. Their main-thread CPU costs rose by 5.42% and 5.10% respectively. Measured GPU spans fell by 1.10% and 2.47%. Use static meshes where possible to avoid the higher streaming CPU cost.

Coordinator jobs J‑89b18bd12961, J‑7dd2b2c0cb1c and J‑3b91772282eb finished after the service restart and Cast1 pairing renewal.

## Sea Stars

The [earlier Aquarium run](../../plans/2026-12-22-underwater-lighting.html) measured 19.76 FPS with the authored settings. It had no clear control and used a different build, so it cannot quantify either effect.

The [diagnostic export](sea_stars.py) fixes Seed at 7, uses the wide camera at (0, −8.5, 4.1) looking towards (0, 0, 2.35), and holds the animal clocks after a fixed startup. It keeps the resident counts at two chocolate-chip, three Fromia, two sand-sifting, one brittle and one cushion star. The rocks use Flat. The caustic pattern continues to animate. Water uses Balanced, 100% absorption, strength 0.22 and cell size 5.

The live Water diagnostics switches isolate the effects within the same running shader. Clear disables fog, absorption and caustics. Fog enables only ordinary linear fog. Absorb enables only colour absorption. Web enables only projected caustics. Both combines absorption and caustics. Keeping fog off during those trials prevents a change in the fog path from masking the cost of absorption.

The [input sequence](controls.py) starts on Clear, switches Fog on and off, then tests Clear → Absorb → Both → Absorb → Clear → Web → Both → Web → Clear. A short press failed to open settings in the first control check. No underwater score is attributed to that attempt. The corrected sequence holds OK, changes the checkbox and commits with Back. The engine must confirm every effective state before scoring.

## Measurement and reproduction

The Android release runtime was built from `shaders` at `f2e880605`. See [package, disc and library hashes](builds.json). Cast1 is the Chromecast HD, `chromecast-test-01`. All diagnostic packages temporarily use the standalone Baseline app ID, `org.worldfoundry.wf_game.baseline`. The Aquarium bundle and authored levels are unchanged.

- Each scored window contains six consecutive complete engine intervals of approximately five seconds. Drop the interval containing loading or the transition and the next two intervals for warmup. Check the viewport, geometry, mode and time continuity. Water also checks the device input timeline for overlap.
- Engine FPS divides frames by total elapsed time. Median and P05 summarize the individual five-second FPS values. P05 uses nearest rank. Presented FPS uses only intervals fully covered by a gap-free SurfaceFlinger trace. A full-session average includes setup and transitions.
- CPU and GPU columns are normalized scanlines per frame at **60 Hz and 1,125 scanlines per frame**. These are time equivalents. Physical scanout was not measured. Main-thread CPU time excludes waits. The GPU timer covers render begin through flush, including possible idle gaps. The two overlap and cannot be added. GPU time uses valid samples only.
- Memory comes from one snapshot per launch. The runtime reports new no-palette programs, without a complete live program count. The first two static launches each created one such program on startup and none in the scored windows.

Run from the shader worktree with the [Baseline export and development signing key](../../../wflevels/baseline/README.md#cpu-and-gpu-profiling-on-cast1) present. Save the regular signed Baseline package before testing. The three diagnostics use the same reviewed native runtime.

```sh
d=docs/diagnostics/2026-12-22-cast1-shaders
runtime=android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk
(cd android && ./gradlew --offline :app:assembleCondoRelease)
python3 wflevels/baseline/build.py --package-only --runtime "$runtime"
python3 "$d/teapots.py" --runtime "$runtime"
python3 "$d/sea_stars.py" "$runtime"
(cd /tmp && python3 "$OLDPWD/$d/controls.py")
task chromecast:queue
```

Set `apk` to the frozen package for the chosen path. Run one launch per job and use separate evidence directories. Repeat the comparison three times per path. The coordinator owns the complete session.

```sh
# Static or streamed teapots
task chromecast:profile DEVICE=chromecast-test-01 APP=baseline APK="$apk" WARMUP=9 DURATION=248 RUNS=1 ASYNC=true
# Sea Stars
task chromecast:profile DEVICE=chromecast-test-01 APP=baseline APK="$apk" WARMUP=12 DURATION=600 RUNS=1 RECIPE=/tmp/celbench-matrix.json PANEL=require-hidden ASYNC=true
# Collect each job
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$out"
# Use the complete run directories from the corresponding jobs
python3 "$d/measure.py" "$d/static.csv" "$static1" "$static2" "$static3"
python3 "$d/measure.py" "$d/streaming.csv" "$stream1" "$stream2" "$stream3"
python3 "$d/measure.py" --water "$d/water.csv" "$water1" "$water2" "$water3"
python3 "$d/results.py" "$d"/*.csv
# Restore the saved normal package once all diagnostics have ended
task chromecast:submit WORKFLOW=install DEVICE=chromecast-test-01 APP=baseline APK="$normal"
```

## Coordinator interruption

A [storage failure](coordinator.md) disrupted monitoring. Check the original jobs before any retry or restore. Their last known assignments are below.

| Purpose | Coordinator job |
|---|---|
| Third static launch | J‑77704e7f38eb replaces interrupted J‑7ac173d7a477 |
| Streamed launches | J‑89b18bd12961, J‑7dd2b2c0cb1c, J‑3b91772282eb |
| Settings check | J‑302995ebd36e |
| Sea Stars comparison | J‑233f94820099 |
