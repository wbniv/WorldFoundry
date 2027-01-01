# Crab Tanks · Android performance · 1 January 2027

**Cast1 rose from 26.14 to 29.96 FPS with the camera moving.** The slowest matched five seconds averaged 25.8 FPS at full detail and 29.9 FPS with the lighter meshes. Cast2 held about 30 FPS at either setting and showed fewer long gaps with the lighter meshes. We kept the lighter version as the default.

[Walk through Homeboard Preview on both TVs](verification/picker.md) · [Compare Blender with the native renderer](verification/README.md)

## FPS over time

Cast1 moving camera, two runs averaged at each setting. Each column covers five seconds. The strongest test alternated all eight bands from second 26 to second 50.

| Seconds ending at | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full | 26.5 | 26.2 | 26.2 | 25.9 | 26.2 | 26.3 | 26.1 | 26.0 | 25.8 | 26.1 | 26.1 | 26.3 |
| Light | 29.9 | 29.9 | 29.9 | 30.0 | 30.0 | 30.0 | 30.0 | 30.0 | 29.9 | 29.9 | 30.0 | 30.0 |

| TV and camera | Full FPS, both runs | Light FPS, both runs | Slowest matched five seconds | Full → light FPS there |
|---|---:|---:|---|---:|
| Cast1 moving | 26.05, 26.23 | 29.95, 29.97 | 40–45 s | 25.8 → 29.9 |
| Cast1 fixed | 26.17, 26.17 | 29.97, 29.97 | 22–27 s | 25.9 → 30.0 |
| Cast2 moving | 30.03, 30.00 | 30.05, 30.07 | Tied, first at 0–5 s | 30.0 → 30.0 |
| Cast2 fixed | 30.03, 30.05 | 30.07, 30.05 | Tied, first at 0–5 s | 30.0 → 30.0 |

On Cast1, 29.97 FPS is one frame every two refreshes at 59.94 Hz. The lighter meshes stayed at or above 29.8 FPS across all measured five-second windows. The slowest matched interval minimizes the mean of the two full-detail runs. The exact low point moved between runs, so the evidence does not single out a particular sound or camera angle as the cause.

### Frame spikes

The largest gap between presentations on Cast1 fell from about 5,625 to 4,500 scanlines in both camera modes. Both of those largest light-mode gaps were within the first 0.2 seconds of switching meshes. The second consecutive light pass peaked at 2,250 scanlines. On Cast2 the largest gap fell from 4,500 to 2,250 scanlines in both modes. These are normalized equivalents at 1,125 scanlines per refresh, using 59.94 Hz for Cast1 and 60 Hz for Cast2. We measured presentation timestamps, not physical scanout.

## What changed

The [level](../../../wflevels/crab_tanks/README.md) now uses simpler rounded surfaces and four-sided limb segments at the normal viewing distance. Both versions have identical joint positions, claw controls, waterline offsets and animation frequency. The Director selects and deforms one set each frame. **Tanks → Full crab detail** brings back the original models live. The Crabs and Crab Choir levels keep their original models.

| Full detail | Default detail |
|---|---|
| ![Original meshes](full-detail.png) | ![Lighter tank meshes](mix.png) |

The claws and tiny highlights look more angular in close-up. Keeping both sets in the APK adds about 390 KiB to the level bundle. The active scene dropped from 23,188 to 11,326 triangles and from 4,663,512 to 1,958,976 uploaded bytes per frame, measured as the median of complete profiling windows. All eight lit bases, the moving water, bubbles, mipmapping and single-level bloom stayed enabled. The rising pulse and reflection stayed off at their normal defaults.

## Evidence

| Cast1 · J‑18afd39cc59f | Cast2 · J‑3a1be431f553 |
|---|---|
| ![Cast1 replay](cast1/replay.png) | ![Cast2 replay](cast2/replay.png) |
| [Per-pass data](cast1/metrics.json) · [Presentation times](cast1/presents-ns.json) · [Counters](cast1/wf.log.txt) | [Per-pass data](cast2/metrics.json) · [Presentation times](cast2/presents-ns.json) · [Counters](cast2/wf.log.txt) |

The coordinator captured 535 seconds per device with no sampling holes. Each [replay](reproduce.md) contains eight 60-second passes after warm-up. We used deterministic inputs to compare identical movements. This measures the scene independently of Homeboard decoding. The table uses the first profile window as the time origin. The geometry transitions line up within a fraction of a second, so an isolated gap at a boundary can include the previous setting.

The initial Cast1 profile J‑478cfe4a847c averaged 26.02 FPS. We excluded two interrupted attempts from the matched results. Cast1 returned to Homeboard in J‑8c65dc48fb8d and a video app took focus on Cast2 in J‑388b04251952. The successful Cast1 run used the same timed directional taps across both settings to prevent idle activation.

The measurement APK had SHA-256 `51e7a04bde9f061735e315314f80fee9a03292b0e9344c645a6dc6c98fcc8f39`. The normal APK had SHA-256 `f61ea3d15e4f33e957ad4948cdbae8a23a8d4ae84df7fb9cc2095f584017dbf4`. Only the level bundle, profiling arguments and signature differ.

[Pixel 8 Pro benchmark](pixel/README.md) · 119.95 rendered FPS across eight passes. Display sampling had gaps, so the report checks observed intervals separately.

[Lenovo Tab P11 Pro benchmark](tablet/README.md) · 60.79 FPS over 535 seconds with the same replay.

## Verified Android installations

On 1 January 2027, all four installation receipts matched the normal APK SHA-256 above. The Lenovo reconnected through the coordinator in J‑0465478796e7. Its optimized release superseded the older queued build.

| Device | Install job | Result |
|---|---|---|
| Cast1 | J‑a536b9520c0a | Verified |
| Cast2 | J‑e2dc969eec21 | Verified |
| Pixel 8 Pro | J‑3c841c9d36b2 | Verified |
| Lenovo Tab P11 Pro | J‑95349172a249 | Verified |

[![Physical Lenovo in landscape with all eight crabs at rest](lenovo.png)](lenovo.png)

The physical tablet check J‑ab0c53c15879 reused the verified APK. At 2560 × 1600, all eight rims, crabs, waterlines and illuminated bases fit between the system controls. The right edge handle and bottom gesture bar stay outside the tanks. The renderer used a 1763 × 1080 surface after the height cap took effect. This was a quiet standalone layout check. The coordinator restored and read back the tablet’s previous charging and screen timeout settings.
