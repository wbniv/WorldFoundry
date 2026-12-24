# Walden Pond on Cast1 with sixteen ducks

**Low reached 29.92 FPS in calm weather, 29.55 in rain and 24.46–24.64 with the train crossing repeatedly in rain.** No setting sustained the 29.97 FPS target throughout a crossing. High was the highest live reflection quality to stay near 20 FPS throughout. Medium had the most consistent pacing.

![One-second FPS traces for each reflection and weather combination](fps.svg)

| Reflection | Reflection target | Calm FPS | Rain FPS | Rain + train FPS | Slowest 5 s with train |
|---|---|---:|---:|---:|---:|
| Low | Authored copies | 29.92 | 29.55 | 24.46 / 24.64 | 20.0 / 19.8 |
| Medium | 480 × 270 | 19.98 | 19.98 | 19.98 | 19.8 |
| High | 960 × 540 | 19.98 | 19.98 | 19.97 | 19.8 |
| Ultra | 1920 × 1080 | 18.84 | 18.60 | 17.56 | 16.6 |

## What repeats during the crossing

Both Low runs slowed in the same part of the crossing even though the first measurement started about nine seconds into a pass and the second started about three seconds in. The table aligns [whole seconds across passes](crossing.csv) using the coordinator wall clock modulo 20. Small differences between the device and host clocks limit alignment precision.

| Run | Seconds 3–8 of the train cycle | Seconds 12–17 |
|---|---:|---:|
| Low, first | 20.93 FPS | 28.87 FPS |
| Low, repeat | 20.47 FPS | 29.40 FPS |
| Medium | 20.00 FPS | 20.00 FPS |
| High | 20.00 FPS | 19.93 FPS |
| Ultra | 16.80 FPS | 18.33 FPS |

[![Cast1 at High showing the reflected train, smoke, rain, four adults and twelve ducklings](train.png)](train.png)

Keep Low for a 30 FPS target. The [follow-up measurements](../walden-train-2026-12-24/README.md) isolated the train effects at this quality. Across paired comparisons the original plume cost 7.88 FPS during the crossing, cylinder steam cost 0.41 FPS and hiding the train reflection gave no consistent improvement. See the [smoke detail plan](../../plans/2026-12-24-walden-smoke.md).

The first live pass costs 9.94 displayed FPS in calm conditions. Medium and High both present at three refreshes per frame under most conditions, so reducing the reflection pixel count alone from High to Medium recovered no measurable calm FPS. The display cadence can hide differences in actual GPU time. Ultra produced 408 gaps longer than three refreshes during the train run, including five seven-refresh gaps.

## Every measurement

The target is two refreshes per presentation. Late counts gaps longer than 2.5 refreshes. The next column counts gaps longer than three refreshes after rounding to the nearest refresh. Peak gaps use normalized scanlines at 59.94 Hz and 1,125 scanlines per refresh. They describe presentation intervals rather than physical scanout. The target is 2,250 scanlines.

| Condition | Quality and run | FPS | Slowest 5 s after warm-up | Lowest second | Late / intervals | Over 3 refreshes | Peak scanlines | Coordinator |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Calm | Low 1 | 29.92 | 29.8 (0–5 s) | 29 | 7 / 1801 | 1 | 4,500 | J‑cbd230930dae |
| Calm | Medium 1 | 19.98 | 19.8 (0–5 s) | 19 | 1203 / 1203 | 0 | 3,375 | J‑cc1fc54f6fee |
| Calm | High 1 | 19.98 | 19.8 (0–5 s) | 19 | 1203 / 1203 | 0 | 3,375 | J‑546b6f341db2 |
| Calm | Ultra 1 | 18.84 | 18.4 (37–42 s) | 17 | 881 / 1133 | 251 | 6,750 | J‑fcd5ddda3792 |
| Rain | Low 1 | 29.55 | 29.0 (0–5 s) | 28 | 74 / 1781 | 18 | 4,500 | J‑63e80032ab8d |
| Rain | Medium 1 | 19.98 | 19.8 (0–5 s) | 19 | 1207 / 1207 | 0 | 3,375 | J‑ef6786863b8e |
| Rain | High 1 | 19.98 | 19.8 (0–5 s) | 19 | 1206 / 1207 | 1 | 5,625 | J‑7d71aa4865ac |
| Rain | Ultra 1 | 18.60 | 18.2 (33–38 s) | 17 | 824 / 1116 | 292 | 6,750 | J‑0c6bf495420a |
| Rain + train | Low 1 | 24.46 | 20.0 (12–17 s) | 19 | 675 / 1473 | 49 | 4,500 | J‑3c230f9a2599 |
| Rain + train | Low 2 | 24.64 | 19.8 (0–5 s) | 19 | 654 / 1488 | 35 | 4,500 | J‑3cf54c6a281e |
| Rain + train | Medium 1 | 19.98 | 19.8 (0–5 s) | 19 | 1201 / 1201 | 0 | 3,375 | J‑624bb111b3af |
| Rain + train | High 1 | 19.97 | 19.8 (0–5 s) | 19 | 1198 / 1198 | 1 | 4,500 | J‑8cdb7c6c91de |
| Rain + train | Ultra 1 | 17.56 | 16.6 (41–46 s) | 16 | 667 / 1058 | 408 | 7,875 | J‑0650d3cea636 |

## Method and reproduction

Measured 24 December 2026 on Chromecast HD at a verified 1920 × 1080 surface and viewport throughout. Four adults, twelve ducklings, summer dusk, pan and zoom at the authored defaults, FPS overlay on, settings panel hidden. Each visible foreground launch had 15 seconds of warm-up followed by 60 seconds of SurfaceFlinger sampling. All thirteen runs had uninterrupted presentation samples and reported thermal status zero at collection.

The first two sweeps disabled Train. The last used the [railway director's](../../../wflevels/walden_pond/railway.py) Every 20 seconds setting to sample three cycles of the hourly crossing at normal speed, including steam, smoke and reflections. This stresses the crossing much more frequently than an ordinary hour. The separate on-the-hour loon dive, counted waves and flashes did not coincide with the measurement windows. Clock hands and entry phase varied with wall time. Camera settings stayed fixed across runs.

[Preparation](prepare.py) cooks twelve temporary entries from the Walden level at `209012a7b` and verifies unchanged native libraries and launch arguments. [Analysis](analyze.py) checks installation, selected entry, foreground launch, surface, reflection target and timing integrity using the [flock study](../walden-pond-flock-2026-12-24/analyze.py). It writes [presentation timestamps and interval counts](measurements.json), [whole-second FPS](fps.csv) and the chart. Full-run FPS uses the complete observed timestamp span. Whole-second plots omit any partial final second.

Run the following from the repository root with the full release APK in `BASE` and an empty scratch directory in `D`. Use one coordinator job at a time. Change `name` to the mode and quality in lowercase, using calm, rain or rail. Use run 2 for the repeated rail Low case.

```sh
report=docs/diagnostics/walden-ceiling-2026-12-24
python3 "$report/prepare.py" "$D" "$BASE"
name=calmlow
run=1
task chromecast:queue
task chromecast:profile DEVICE=chromecast-test-01 APP=clocks RECIPE="$D/$name.json" \
  APK="$D/profile.apk" LARGE_APK="$(stat -c %s "$D/profile.apk")" ASYNC=true \
  RUNS=1 WARMUP=15 DURATION=60 TRACE=idle PANEL=require-hidden
task chromecast:watch JOB="$JOB"
task chromecast:evidence JOB="$JOB" OUT="$D/$name$run"
# After collecting the sweep
python3 "$report/analyze.py" "$D"
task chromecast:submit DEVICE=chromecast-test-01 APP=clocks WORKFLOW=install \
  APK="$BASE" LARGE_APK="$(stat -c %s "$BASE")"
```

### Package verification

The diagnostic APK had SHA-256 `9f0e94a13e7a8950d63485f260cff5414c3e957a36f74fb893d93ac709f03f06`. After the sweep the coordinator restored the original full Clocks APK and verified SHA-256 `70bdb3e22568a0997f506f1add77723141963d8cc178962dde2da3f466c73f49` in job J‑bff2c74e18db.
