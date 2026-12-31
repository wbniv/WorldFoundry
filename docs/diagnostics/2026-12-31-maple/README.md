# Japanese maple on cast1

**The pond with a mature maple held about 30 FPS through most of each lap.** The tipper approach rose to about 40 FPS twice. On the standalone growth tour, the Garden mesh reached 30 FPS at the start and finish and about 20 FPS during the canopy pass. The original mesh stayed near 9 FPS.

[Compare the FPS traces and wipe between the two texture settings](index.html). All FPS measurements below come from cast1. The still images in the comparison are desktop captures taken after the camera settled. Their local counters are independent of the charts.

## Moving camera with the ordinary level scripts

| Run | Mean FPS | Lowest 5 s FPS | Worst frame in scanlines | Camera and window | Coordinator |
|---|---:|---:|---:|---|---|
| Original maple | 9.16 | 9.0 | 9,000 | Growth tour, 145 s | J‑a892ac58fd5e |
| Garden maple | 25.61 | 19.8 | 3,375 | Growth tour, 145 s | J‑38e146af0ca1 |
| Pond and Garden maple | 31.78 | 29.8 | 3,375 | Slow drift, 135 s | J‑6861e9c6458c |

These runs preceded the addition of mip images. The Show framerate and Mipmapping settings were on. Both maple runs started from age zero at 1× with seed 42, autumn, wood, leaves, sprays, wind, grid, rulers and player visible. During seconds 30–90 of sampling the original averaged 9.10 FPS and Garden averaged 19.98 FPS. These are elapsed sample windows. They cannot establish identical camera positions because the level caps each simulation step. The pond used its own normal clock path and started at age 120 with the tipper, water, ripples, lantern and koi active. The two scenes have different workloads.

The original animated 55,370 vertices in 34 actors even when new growth was still collapsed. Garden uses 7,001 vertices and four actors. It samples the same trunk, keeps all eight roots and reduces each fine twig to a tapered face. It replaces the outer pairs of polygonal blades with textured shoots, preserving the six poses and the stem sockets. The [geometry test](../../../wflevels/japanese_maple/check_garden.py) checks the attachment points at every age. The smaller mesh loses detail in close-ups. Full is available in the standalone study under View → Tree detail. The pond only packs Garden.

## Mipmapping during matched passes

| Moving view | Off FPS | On FPS | Lowest matched 5 s, off / on | Worst frame in scanlines, off / on | Full 248 s FPS | Coordinator |
|---|---:|---:|---:|---:|---:|---|
| Pond | 32.14 | 32.13 | 29.9 / 29.9 | 3,375 / 3,375 | 31.92 | J‑6830a80f4df2 |
| Maple growth tour | 25.80 | 25.90 | 19.8 / 20.0 | 3,375 / 3,375 | 25.85 | J‑789e5a8a12bd |

Leave **Display → Mipmapping** on for the smoother distant moss and grid. The measured differences are too small to establish a speed advantage. It has no direct effect on the leaf cutouts. The [modern renderer](../../../wfsource/source/gfx/glpipeline/backend_modern.cc) excludes alpha cutouts from mip filtering. The original levels had no mip chains. The updated levels include the same seven opaque pond textures and one grid texture used in the comparison. Their packed mip images match the test assets byte for byte.

- Each test switched the same running build through the live Mipmapping property once per lap. The [replay](replay.py) checks the value and hides the tree on a mismatch. Both settings were also read back in the desktop engine. The clock hands repeat the 10:08 minute. The maple repeats the 120-second 1× tour. The breeze follows the same four-second cycle at every camera position.
- The Chromecast HD used the native release renderer with a three-second warmup and no video recording. The measurement uses presentation timestamps from SurfaceFlinger. Frame costs are normalized equivalents using 59.94 Hz and 1,125 scanlines per refresh. They do not measure physical scanout.
- [Measurement code](measure.py) groups arrivals by second using the coordinator's wall-time anchor. It uses 240 whole seconds of each 248-second sample. It omits two seconds on each side of every lap boundary to limit clock alignment and camera settling effects. The full-run means include the transitions. No sampling holes were reported.
- Pond results average two laps per state by camera position. The lowest individual five seconds were 29.8 FPS in both states. During seconds 10–15 the paired means were 30.0 off and 29.9 on. During seconds 37–42 they were 29.9 and 30.0. The growth tour has one lap per state. At ages 50–55 it measured 20.2 off and 20.0 on. At ages 76–81 it measured 19.8 off and 20.0 on. More repetitions would be necessary to distinguish small changes.

## Reproduce

Build the [maple](../../../wflevels/japanese_maple/) and [pond](../../../wflevels/bamboo_tipper_pond/) first. Run from the repository root. The following commands generate separate diagnostic assets and release APKs without replacing the clock bundle. The two package names end in `.pondfilter` and `.maplefilter`. They use a generated test director and must stay out of the normal level roster.

```sh
study=docs/diagnostics/2026-12-31-maple
python3 "$study/replay.py"
scripts/in-linux-container.sh xvfb-run -a python3 "$study/capture.py"
bash "$study/pack.sh"
```

Use the [coordinator](../../device-coordinator.md) for each device session. The diagnostic app names were `pond-filter` and `maple-filter`. Both used `DEVICE=chromecast-test-01 WARMUP=3 DURATION=248 RUNS=1`. To regenerate the charts from these jobs, use `task chromecast:evidence` for each job in [measure.py](measure.py) with output under `build-docker/maple-profile-<key>`, then run `python3 "$study/measure.py"`. The four offline screenshots are copies of the frames in `build-docker/maple-filter/`.
