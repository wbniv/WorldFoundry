# Walden Pond train effects on Cast1

**Stack smoke cost 7.88 FPS during the crossing.** Across the four combinations of reflection and steam, enabling smoke reduced the crossing rate by 7.80–7.93 FPS. With the train reflection and cylinder steam still enabled, disabling smoke raised the crossing from 20.75 to 28.60 FPS. The worst five seconds rose from 20.0–20.2 to 28.0 FPS.

![Presented FPS by second in the 20-second crossing cycle](crossing.svg)

## Marginal cost of each setting

| Setting | Mean FPS lost over the run | Mean FPS lost in seconds 3–8 | Range during seconds 3–8 |
|---|---:|---:|---:|
| Train reflection | 0.04 | 0.01 | −0.20 to +0.20 |
| Smoke | 4.33 | 7.88 | +7.80 to +7.93 |
| Steam | 0.32 | 0.41 | +0.18 to +0.67 |

Each [matched comparison](effects.csv) subtracts FPS with the setting on from FPS with it off, keeping the other two settings fixed. The means give equal weight to all four pairs. The full-train reference averages its two runs. Negative values mean the enabled case ran slightly faster. The reflection result changes sign between pairs and shows no consistent gain from hiding the reflection. The ranges describe the observed differences across settings. Only the full train was repeated.

**Keep reflection and steam. Optimize the stack plume first.** The [railway director](../../../wflevels/walden_pond/railway.py) places 30 smoke puffs and five steam jets with four overlapping textured quads each. Switching off smoke skips its movement, scaling, opacity updates and drawing. Switching off the Low train reflection hides seven mirrored objects while the script still updates their transforms. These results measure the switches as implemented. They do not isolate CPU animation from GPU work or establish the cost of Medium through Ultra live reflections.

A useful next experiment would retain animation updates while hiding the 30 smoke objects, then compare the original plume against fewer puffs at matching opacity and coverage. Even the no-train control averaged 29.48 FPS in rain, slightly below the 29.97 FPS target.

## Measurements

Cast1, Chromecast HD, 24 December 2026. All runs used a 1920 × 1080 viewport, Low reflection quality, rain, summer dusk, four adults and twelve ducklings. Pan and zoom ran at authored defaults with FPS visible and the settings panel hidden. Each coordinator foreground profile had 15 seconds of warm-up and 60 seconds of measurement. Every run reported thermal status zero at collection and passed the timestamp continuity checks.

The train used its normal hourly motion at the built-in 20-second replay interval, giving three cycles per run. No measurement included the separate hourly parade. Use the full-run numbers to compare this stress test. Normal playback has one train per hour. The busy and exit columns use the same windows as the [reflection sweep](../walden-ceiling-2026-12-24/README.md), aligned to coordinator wall time modulo 20. Clock offsets can shift phase boundaries slightly. The worst five-second interval is relative to the first measured presentation. Peak gaps use normalized scanlines at 59.94 Hz and 1,125 scanlines per refresh. They describe presentation intervals, independent of physical scanout.

| Run | Full FPS | Busy FPS 3–8 s | Exit FPS 12–17 s | Worst 5 s FPS | Lowest second | Peak scanlines | Job |
|---|---:|---:|---:|---:|---:|---:|---|
| Full train 1 | 24.57 | 20.77 | 29.27 | 20.2 (15–20 s) | 19 | 4,500 | J‑79d15825fba8 |
| No reflection 1 | 24.52 | 20.60 | 29.13 | 19.8 (0–5 s) | 19 | 4,500 | J‑cadebabc1254 |
| No smoke 1 | 28.74 | 28.60 | 28.93 | 28.0 (45–50 s) | 27 | 5,625 | J‑1e3ed7205df8 |
| No steam 1 | 24.75 | 20.93 | 29.50 | 20.2 (5–10 s) | 20 | 4,500 | J‑03ea32c1ca0d |
| Bare train 1 | 29.22 | 29.07 | 29.40 | 28.6 (16–21 s) | 27 | 5,625 | J‑506b5bd3fc12 |
| Reflection only 1 | 29.12 | 28.87 | 29.20 | 28.6 (43–48 s) | 28 | 4,500 | J‑d88df4b6bb6b |
| Smoke only 1 | 24.76 | 21.13 | 29.43 | 20.4 (6–11 s) | 20 | 5,625 | J‑d5bbaad4e05d |
| Steam only 1 | 28.78 | 28.40 | 28.87 | 27.4 (0–5 s) | 26 | 5,625 | J‑1f00253455a8 |
| No train 1 | 29.48 | 29.53 | 29.73 | 28.8 (0–5 s) | 28 | 4,500 | J‑491feb8c8ad5 |
| Full train 2 | 24.47 | 20.73 | 29.07 | 20.0 (12–17 s) | 20 | 5,625 | J‑6b770b05ae50 |

## Reproduction

[Preparation](prepare.py) cooks all eight combinations plus a no-train control from Walden at `209012a7b`. Each single-toggle control differs by one byte. The script reconstructs all nine cooked entries from the full train and the four settings offsets, then checks the release native libraries and launch arguments. The full train matched the previous sweep byte for byte. The installed diagnostic APK had SHA-256 `9bf887c808246b1053d383d43421b512789eec5e5964833835b8d3891f6ffabb` throughout.

Use the [coordinator commands from the previous sweep](../walden-ceiling-2026-12-24/README.md#method-and-reproduction) with `report=docs/diagnostics/walden-train-2026-12-24` and an empty scratch directory. Run `all`, `nomirror`, `nosmoke`, `nosteam`, `bare`, `mirror`, `smoke`, `steam`, `off` as run 1, then repeat `all` as run 2. Restore the release APK afterward.

[Analysis](analyze.py) produces the [per-second traces](fps.csv), [aligned crossings](crossing.csv), [four contrasts per switch](effects.csv) and [timestamps, spikes, APK hashes and job IDs](measurements.json). The chart averages repeated runs at each second of the train cycle. Tabulated phase averages use every complete second in each window. Full-run FPS uses all observed intervals.

Coordinator job J‑7d266b9d4445 restored and verified the original Clocks APK with SHA-256 `70bdb3e22568a0997f506f1add77723141963d8cc178962dde2da3f466c73f49`.
