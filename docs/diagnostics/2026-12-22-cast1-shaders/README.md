# Cast1 · Grounded teapots and Sea Stars

**Static teapots held 29.96–29.97 FPS through Flat → Phong → Flat → Cel → Flat** across three complete launches. Both shaded modes stayed within the frame rate of the adjacent Flat controls. There was no measured increase in CPU or GPU time at this distance. This view cannot establish uncapped throughput or the cost of a close-up.

## Grounded teapots

Cast1 rendered a 1920 × 1080 viewport in all three complete runs.

![Cast1 at the fixed Day viewpoint with the front row on the ground](grounded.png)

The [diagnostic Director](teapots.py) uses the eight front-row actors on the grid at y = 10, with the two rear rows hidden. The level keeps its Day lighting, fixed spawn camera and FPS overlay. Every 50 seconds the Director applies the next material to those same actors through the level's existing shader switch. The first, middle and last measurements are Flat controls. The earlier [Phong benchmark](../../plans/2026-12-22-phong.html#cast1-original) used a different framing and layout.

### Static meshes

| Window | Engine FPS | Median | P05 | Presented FPS | CPU scanlines | GPU scanlines | GPU coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Flat | 29.97 | 29.97 | 29.91 | 29.98 | 489.5 | 195.9 | 98.67% |
| 2 Phong | 29.97 | 29.97 | 29.94 | 29.97 | 487.7 | 186.7 | 98.67% |
| 3 Flat | 29.97 | 29.97 | 29.93 | 29.97 | 492.2 | 195.9 | 98.67% |
| 4 Cel | 29.96 | 29.97 | 29.85 | 29.96 | 483.4 | 186.4 | 98.67% |
| 5 Flat | 29.97 | 29.97 | 29.95 | 29.97 | 487.8 | 196.1 | 98.67% |

13,331 valid GPU samples in 13,511 frames (98.67%)
79 of 90 intervals with presentation coverage

Against the mean of its two surrounding Flat controls, Phong used 0.64% less main-thread CPU time and 4.69% less GPU elapsed time. Cel used 1.35% less CPU time and 4.88% less GPU elapsed time. The measurements show no penalty at this coverage. The small differences between the two normal-based modes do not establish a faster shader.

[Static intervals](static.csv) show 18 draws, 17 of them static, and 19,168 triangles per frame. The normal-based draw counter read eight for Phong and Cel and zero for Flat. SurfaceFlinger’s full session averages were all 29.95 FPS. Process PSS snapshots were 122,415, 120,908 and 106,590 KiB, including 44,868, 46,700 and 41,892 KiB of GL mtrack respectively.

The coordinator returned complete runs 1 and 2 from J‑9d727e4814b9. It reached the job deadline during run 3. The incomplete launch is excluded. The third complete launch came from J‑83849304ac76.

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

**Clear → Fog → Absorption → Both → Caustics averaged 21.06 → 21.23 → 20.42 → 19.70 → 20.45 FPS.** At the wide view, enabling both water effects cost 1.36 FPS relative to Clear. The [90 complete intervals](water.csv) cover three launches per condition.

| Condition | Engine FPS | Median | P05 | Presented FPS | CPU scanlines | GPU scanlines | GPU coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Clear | 21.06 | 21.09 | 20.69 | 21.07 | 2855.4 | 353.8 | 98.11% |
| 2 Fog | 21.23 | 21.29 | 20.70 | 21.37 | 2844.8 | 351.7 | 98.12% |
| 3 Absorption | 20.42 | 20.44 | 20.15 | 20.44 | 2879.8 | 381.8 | 98.05% |
| 4 Both | 19.70 | 19.71 | 19.42 | 19.71 | 2882.8 | 380.6 | 97.98% |
| 5 Caustics | 20.45 | 20.46 | 20.25 | 20.49 | 2862.6 | 364.8 | 98.05% |

9,117 valid GPU samples in 9,297 frames (98.06%)
58 of 90 intervals with presentation coverage

| Relative to Clear | FPS | Main-thread CPU time | GPU elapsed time |
|---|---:|---:|---:|
| Linear fog | +0.85% | −0.37% | −0.58% |
| Absorption | −3.00% | +0.85% | +7.92% |
| Both | −6.45% | +0.96% | +7.57% |
| Caustics | −2.86% | +0.25% | +3.11% |

Removing only caustics recovered 0.72 FPS. Removing only absorption recovered 0.75 FPS. Neither change approached 30 FPS. Even Clear spends more main-thread CPU time per frame than a 30 FPS budget of 2,250 normalized scanlines. Investigate CPU cost before cutting the water effects for speed. Absorption and Both had similar GPU spans. Differences under one percent, including Fog’s apparent gain, are too small to rank reliably from these grouped launches.

Each launch rendered at 1920 × 1080 with 15 draws, five static. PSS ranged from 96,700 to 108,914 KiB and GL mtrack from 30,092 to 39,044 KiB. The fixed view measures the incremental effect of the water switches at this coverage. It leaves close-up views, moving cameras and the Fine preset unmeasured.

The [earlier Aquarium run](../../plans/2026-12-22-underwater-lighting.html) measured 19.76 FPS with the authored settings. It had no clear control and used a different build, so it cannot quantify either effect.

The [diagnostic export](sea_stars.py) fixes Seed at 7, uses the wide camera at (0, −8.5, 4.1) looking towards (0, 0, 2.35), and holds the animal clocks after a fixed startup. It keeps the resident counts at two chocolate-chip, three Fromia, two sand-sifting, one brittle and one cushion star. The rocks use Flat. The caustic pattern continues to animate. Water uses Balanced, 100% absorption, strength 0.22 and cell size 5.

The live Water diagnostics switches isolate the effects within the same running shader. Clear disables fog, absorption and caustics. Fog enables only ordinary linear fog. Absorb enables only colour absorption. Web enables only projected caustics. Both combines absorption and caustics. Keeping fog off during those trials prevents a change in the fog path from masking the cost of absorption.

Each condition uses three separate launches. Each package sets only its diagnostic water switches before launch. All five share the same Android runtime, camera, scene and seed. A [remote-control trial](controls.py) had an early OK release and the app exited on Back. Exclude those attempts entirely. Fixed launches avoid settings navigation but allow drift between conditions. The sequence is Clear → Fog → Absorb → Both → Web.

## Measurement and reproduction

The measurements predate merge `5e07c7ca9` and its additional static sharing, batching and lighting changes. The frozen Android release runtime was built from `shaders` at `f2e880605`. See [package, disc and library hashes](builds.json). Cast1 is the Chromecast HD, `chromecast-test-01`. All diagnostic packages temporarily use the standalone Baseline app ID, `org.worldfoundry.wf_game.baseline`. The Aquarium bundle and authored levels are unchanged.

- Each scored window contains six consecutive complete engine intervals of approximately five seconds. Drop the interval containing loading or the transition and the next two intervals for warmup. Check the viewport, geometry, mode and time continuity. For fixed water trials take the final six complete intervals per launch. Require 14 actors, 54,292 input faces and exact agreement between submitted, culled and rendered counts within rounding. Deformers remain active and slightly change backface rejection.
- Engine FPS divides frames by total elapsed time. Median and P05 summarize the individual five-second FPS values. P05 uses nearest rank. Presented FPS uses only intervals fully covered by a gap-free SurfaceFlinger trace. A full-session average includes setup and transitions.
- CPU and GPU columns are normalized scanlines per frame at **60 Hz and 1,125 scanlines per frame**. These are time equivalents. Physical scanout was not measured. Main-thread CPU time excludes waits. The GPU timer covers render begin through flush, including possible idle gaps. The two overlap and cannot be added. GPU time uses valid samples only.
- Memory comes from one snapshot per launch. The runtime reports new no-palette programs, without a complete live program count. The first two static launches each created one such program on startup and none in the scored windows.

Run from the repository root with the [Baseline export and development signing key](../../../wflevels/baseline/README.md#cpu-and-gpu-profiling-on-cast1) present. Save the regular signed Baseline package before testing. The diagnostics use the same reviewed native runtime.

```sh
d=docs/diagnostics/2026-12-22-cast1-shaders
runtime=android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk
(cd android && ./gradlew --offline :app:assembleCondoRelease)
python3 wflevels/baseline/build.py --package-only --runtime "$runtime"
python3 "$d/teapots.py" --runtime "$runtime"
for mode in clear fog absorb both web; do
    python3 "$d/sea_stars.py" "$runtime" "$mode"
done
task chromecast:queue
```

Set `apk` to the frozen package for the chosen path. Use one job per teapot launch and three launches per water job. Use a separate evidence directory per job. The coordinator owns the complete session.

```sh
# Static or streamed teapots
task chromecast:profile DEVICE=chromecast-test-01 APP=baseline APK="$apk" WARMUP=9 DURATION=248 RUNS=1 ASYNC=true
# Sea Stars
task chromecast:profile DEVICE=chromecast-test-01 APP=baseline APK="$apk" WARMUP=12 DURATION=48 RUNS=3 ASYNC=true
# Collect each job
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$out"
# Use the complete run directories from the corresponding jobs
python3 "$d/measure.py" "$d/static.csv" "$static1" "$static2" "$static3"
python3 "$d/measure.py" "$d/streaming.csv" "$stream1" "$stream2" "$stream3"
python3 "$d/measure.py" --fixed "$d/water.csv" "$out_root"/{clear,fog,absorb,both,web}/run-{1,2,3}
python3 "$d/results.py" "$d"/*.csv
# Restore the saved normal package once all diagnostics have ended
task chromecast:submit WORKFLOW=install DEVICE=chromecast-test-01 APP=baseline APK="$normal"
```

## Coordinator jobs

A [storage failure](coordinator.md) interrupted the first series. When the coordinator resumed, another transport failure interrupted J‑77704e7f38eb. Exclude both interrupted launches and all interactive water attempts. The fixed-setting jobs below require no remote input.

| Water condition | Coordinator job |
|---|---|
| Clear | J‑a0fe7bc8fcdd |
| Fog | J‑00ba712697d4 |
| Absorption | J‑1fb8acbc88b7 |
| Both | J‑5507a1808257 |
| Caustics | J‑e425f2be207c |

Coordinator J‑c8a3c8c366c4 completed the regular Baseline reinstall on 23 December. The installation receipt matches the saved APK digest beginning `d3b083ef93378674`.
