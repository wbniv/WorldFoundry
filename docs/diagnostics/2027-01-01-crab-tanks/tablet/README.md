# Crab Tanks on the Lenovo Tab P11 Pro · 1 January 2027

**60.79 FPS over 535 seconds**, with 32,538 presentations and no sampling holes. Both meshes sustained about 61 FPS during the busiest part of the replay. There was no repeatable FPS benefit from simplifying the crabs on this tablet.

The separate [live Homeboard test](live/README.md) measured 60.75 rendered FPS during MP3 decoding and 60.83 FPS at rest.

## FPS over time

Moving camera, mean of two passes per setting. Each column covers five seconds. The replay swept individual bands from 10 to 26 seconds and alternated all eight from 26 to 50 seconds.

| Seconds ending at | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full | 60.9 | 60.7 | 60.8 | 60.9 | 60.8 | 60.8 | 60.8 | 60.8 | 60.8 | 60.9 | 60.8 | 60.9 |
| Light (default) | 60.8 | 60.8 | 60.7 | 60.8 | 60.7 | 60.8 | 60.9 | 60.8 | 60.8 | 60.8 | 60.8 | 59.9 |

| Camera | Full FPS, both passes | Light FPS, both passes | Slowest matched full window | Full → light mean FPS there |
|---|---:|---:|---|---:|
| Moving | 60.80, 60.85 | 60.62, 60.82 | 3–8 s | 60.7 → 60.7 |
| Fixed | 60.83, 60.82 | 60.75, 60.82 | 0–5 s | 60.7 → 60.7 |

We compared five-second windows starting every second, taking the first minimum of the two full-detail passes averaged together. The lowest individual result was **58.8 FPS at 54–59 seconds** during the first moving light pass, as the water settled. The other three moving passes each reached 60.8 FPS there. The lowest fixed result was 60.4 FPS at 47–52 seconds, with 60.6 FPS on the light repeat.

The coordinator reported 60 Hz nominal refresh, while presentation timestamps showed a slightly faster cadence. The largest gap was about 2,230 scanlines. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh. Physical scanout was not measured.

## Verification

Coordinator job J‑6197823d8852 ran the [same replay as the TVs](../reproduce.md) with deterministic sound inputs, excluding live Homeboard decoding. After warm-up each camera ran four 60-second passes in full, light, light, full order. The tablet rendered at 1763 × 1080 with a 587 × 360 lighting buffer and one bloom level. All eight illuminated tanks were visible. The counters confirmed 23,188 triangles at full detail and 11,326 at light detail in both camera modes.

Job J‑7e0bdba737ee restored the normal APK. Both installed SHA-256 hashes matched the [benchmark and release builds](../README.md#evidence). The coordinator restored and verified the original charging and timeout settings.

[![Lenovo replay with all eight tanks](replay.png)](replay.png)

[Pass metrics](metrics.json) · [Profile summary](summary.json) · [Presentation timestamps](presents-ns.json) · [Frame counters](wf.log.txt)

Reproduce the metrics from the repository root with the archived data.

```sh
d=docs/diagnostics/2027-01-01-crab-tanks/tablet
python3 wflevels/crab_tanks/measure.py "$d" | cmp - "$d/metrics.json"
```
