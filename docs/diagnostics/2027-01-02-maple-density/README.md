# Japanese maple shoot density on cast1

**The moving pond camera held 30 FPS along the banks at all three densities.** It rose to 36–39 FPS near the tipper and returned to 30. Keeping 75% of the shoots reduced long frames on both laps. It did little for sustained FPS. Keep 100% for the fullest crown and try **Tree → Shoot density → 75%** for fewer spikes.

![FPS across the camera path and the complete 368-second measurement](fps.png)

| Density | Shoots | Matched FPS | Lap means | Lowest paired 5 s | Long frames by lap | 99th percentile in scanlines |
|---|---:|---:|---|---|---|---:|
| 100% | 880 | 30.80 | 30.86 / 30.75 | 29.9 at 2–7 s | 20 / 22 | 3,375 |
| 75% | 660 | 30.76 | 30.80 / 30.71 | 29.9 at 5–10 s | 11 / 13 | 2,250 |
| 50% | 440 | 30.77 | 30.77 / 30.77 | 29.9 at 12–17 s | 10 / 7 | 2,250 |

Both prior slow windows, 10–15 and 37–42 seconds, measured 30.0 FPS at each density. The full run including switches averaged **30.82 FPS** across 11,347 frames, with a five-second low of 29.8 at 7–12 seconds and 91 long frames. Every density peaked at 3,375 scanlines. Scanlines are normalized equivalents from presentation intervals using a 59.94 Hz reference with 1,125 scanlines per refresh. Physical scanout was not measured. A long frame spans at least 2.5 refresh intervals.

## What changes on screen

![Same bank view with 100%, 75% and 50% of the shoots from left to right](crowns.jpg)

These desktop crops use the diagnostic camera at second 10. At 75% the upper contour remains close to the reference. At 50% the background shows through the middle of the crown. The [generator](../../../wflevels/japanese_maple/tree.py) retains the cards furthest out in 120 directions per layer and fills the largest gaps between card centres. Each lower setting uses a subset of the next higher one. The [Blender check](../../../wflevels/japanese_maple/check_garden.py) verifies the mature outer extents of the square cards and the retained vertices across all six poses. This geometric check cannot guarantee identical visible coverage through the cutouts.

[Compare the two trunk shapes and retimed growth stages](../../../wflevels/japanese_maple/README.md#retiming-the-tour). This benchmark covers the mature pond with seed 42. The second specimen and the standalone growth tour were checked on desktop.

## Method and reproduction

Coordinator job **J‑80ab3485d141** verified installation of the frozen diagnostic APK with SHA-256 `0eec261288b8cc5f2ff718b73f19065b7a4e099f0851c29bce1982ad4c1d8c31`. One cast1 session used a three-second warmup and 368 seconds of presentation samples. The diagnostic fixes the clock at 10:08 with running seconds, Slow drift, age 120, 1× growth, autumn, sway, Square cards, all layers, mipmapping, FPS display and the normal garden. Each minute modulo six selects 100%, 75%, 50%, 100%, 50%, 75%. The session can start anywhere in the cycle. The comparison groups complete seconds by camera position and drops two seconds at each end of each lap. Only one session was measured.

Run from the repository root after [building the pond and desktop runtime](../../../wflevels/bamboo_tipper_pond/README.md#build-and-check). The verifier uses the desktop build at `/build/maple-engine` in the container. The analysis runs offline from [archived samples](presents.json.gz).

```sh
d=docs/diagnostics/2027-01-02-maple-density
python3 "$d/analyse.py"
python3 "$d/density.py"
scripts/in-linux-container.sh xvfb-run -a python3 "$d/verify.py"
POND_PROFILE=maple-density bash docs/diagnostics/2026-12-31-pond-sky/pack.sh
```

Register the frozen APK from `build-docker/maple-density/pondfoliage.path` with the [coordinator](../../device-coordinator.md) as `pond-foliage`. Use the same device and measurement window.

```sh
apk=$(cat build-docker/maple-density/pondfoliage.path)
task chromecast:queue
task chromecast:profile DEVICE=chromecast-test-01 APP=pond-foliage APK="$apk" WARMUP=3 DURATION=368 RUNS=1 ASYNC=true
read -r -p 'Coordinator job ID? ' job
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT=build-docker/maple-density-profile
```

Passing the evidence directory to `analyse.py` verifies the receipt and installed hash, then replaces the archived samples and plot.
