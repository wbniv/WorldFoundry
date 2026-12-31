# Pond garden checks

[Compare captures and FPS over time](index.html) · [Implementation plan](../../plans/2026-12-31-pond-skydome.md) · [Live settings](../../../wflevels/bamboo_tipper_pond/README.md)

The desktop checks used the standalone level with normal settings and a fixed clock. The two camera contact sheets sample the authored Slow path every three seconds at 16:9 and 4:3. A separate sweep above the garden checks the panorama join and poles. Only the diagnostic camera rises high enough to see the underside or footprint of the garden. The clock checks cover the actual minute transition as well as the three frozen frames.

The Original view in the gallery uses the original row, sun marker and flat backdrop. In the **FPS** comparison the flat backdrop and brass marker use five groups of three to isolate sky and marker cost. The first pass compared the original bamboo row to clusters. The second pass tested a staggered single layer of shrubs. In this diagnostic copy only, the live Bamboo row switch hides the shrubs while retaining the same 15 clustered stalks. The production level always uses the switch for the original bamboo row.

## Cast1 results

[Compare FPS over time](index.html). The normal five groups of three averaged **29.03 FPS** on the matched sections. The two passes measured 29.00 and 29.05 FPS. At 11–16 seconds the camera approaches the maple and the default drops to 25.3 FPS. Reducing the overlapping cutout shrubs to one staggered row recovered 5.4 FPS in that window. The flat backdrop with the same stone lantern averaged 29.21 FPS and reached 26.2 FPS there.

| Garden version | FPS | FPS at 11–16 s | Spikes across both matched windows | Worst interval in scanlines |
|---|---:|---:|---:|---:|
| Original shrub layers | 25.32 | 19.9 | 1,067 | 4,500 |
| Staggered shrubs | 29.03 | 25.3 | 341 | 5,625 |
| No shrubs | 29.52 | 27.0 | 267 | 4,500 |
| Staggered shrubs and 48 stalks | 24.79 | 19.9 | 1,196 | 5,625 |

Both complete 368-second runs, including the density stress test and switches, averaged 28.50 and 28.56 FPS. Their slowest five seconds began at 68 and 29 seconds with 20.0 and 19.8 FPS respectively. Peak intervals were 5,625 and 6,750 scanlines. A spike spans at least 2.5 refresh intervals. Scanlines are normalized equivalents at 59.94 Hz and 1,125 scanlines per refresh. The measurements come from presentation timestamps.

The coordinator verified the first profile in J‑9d59f8b34c7f and the revised one in J‑16ceaaf18882. Comparisons within a profile use live settings. The two shrub layouts used separate builds. The flat and brass reference rose by 0.17 FPS between them.

The [regular build capture](cast1.jpg) comes from J‑3fc3fc913c86. The coordinator verified the installed APK hash against the frozen artifact. Android logged startup at 19:24:07 local time. The capture started at 19:24:26 Bangkok time with the koi near minute 24 and the hour hand outside the tipper view. Only the diagnostic APK holds the reading at 18:13.

## Reproduce

Build the standalone level and desktop runtime as described in the level README. The replay reads the settings catalogue and generates a separate diagnostic copy under `build-docker/pond-sky`. It fixes the hour and minute, repeats the same tipper, camera and breeze phases every minute, and changes only the five garden controls. The regular APK has no automatic switching.

```sh
d=docs/diagnostics/2026-12-31-pond-sky
python3 "$d/profile_pond.py"
scripts/in-linux-container.sh xvfb-run -a python3 "$d/verify.py"
bash "$d/pack.sh"
```

Use the [coordinator](../../device-coordinator.md) to register the frozen diagnostic APK as `pond-foliage`. Submit two complete runs, then follow the returned job and retrieve its evidence. The separate regular launch check uses the APK in `pondmaple.path` under the `pond-maple` alias.

```sh
apk=$(cat build-docker/pond-sky/pondfoliage.path)
task chromecast:queue
task chromecast:profile DEVICE=chromecast-test-01 APP=pond-foliage APK="$apk" WARMUP=3 DURATION=368 RUNS=2 ASYNC=true
read -r -p 'Profile job ID? ' job
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT=build-docker/pond-sky-profile
python3 "$d/analyse.py" build-docker/pond-sky-profile
```

The importer checks the installation hash, device layer, timing coverage and sampling gaps before replacing the archive. Run `python3 docs/diagnostics/2026-12-31-pond-sky/analyse.py` without arguments to regenerate the plots offline from the recorded intervals.
