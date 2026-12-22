# Gnome benchmark

[Open the illustrated study](../../docs/investigations/2026-12-22-gnome-benchmark.html) for the camera, actor list, OAD changes, zForth and measurements. The level builds entirely under `build-docker/`. It leaves the normal Clocks rotation and the original Beech assets alone.

## Desktop GL

Use the normal Blender, OAD, level conversion and desktop GL toolchain. Run from the repository root.

```bash
task beech-bench:build
task beech-bench:run
task beech-bench:verify
```

For a fixed count, append `--property=BeechSettings.Gnomes=100` to the player command. Use `--property=BeechSettings.Floor=0` and `--property=BeechSettings.Sky=0` to hide the other meshes.

The interactive level starts with Floor and Sky on and Gnomes at one. Use the live menu to switch visibility. All 4,000 gnomes are ordinary platform actors. Their mesh, camera and environment stay fixed. The grid deliberately extends outside the camera. Test how many actors the renderer submits using the counters. A large jump to 4,000 can make the frame rate too low for comfortable interaction.

| Build arguments | Output directory in build-docker | Resident actors | Control |
|---|---|---:|---|
| None | beech-bench | 4,014 | Live slider from 0 through 4,000 |
| `--cycle` | beech-bench-cycle | 15 | One worker, four baseline stages |
| `--cycle --crowd` | beech-bench-idle | 4,014 | Same four stages, 3,999 extra idle workers |
| `--sweep` | beech-bench-sweep | 4,014 | Desktop verification at 0, 1, 2, 100, 4,000 and 3 |

For the timed baseline use `task beech-bench:build -- --cycle` and for idle load add `--crowd`. Launch the matching standalone file with the same flags as the run task. The baseline caps visible workers at one during measurement. Keep Gnomes at one and Floor and Sky on. The director masks visibility in the first 45 seconds of every wall minute. At second 0 the scene is empty. Seconds 15, 30 and 45 add the ground, worker and sky in that order. It prints BL, the second and the active mask. Keep the FPS overlay on. The two local lights, Sun, ambient light, camera and post-processing stay active throughout.

The verify task freezes the wall second for each fresh launch and checks the submitted faces, draws, level population and vertex storage. The count includes the overlay. Recheck the vertex expectations after changing the compact vertex format. Reuse existing logs with `python3 wflevels/beech_bench/verify.py --logs-only`. The `static_model_sharing` CTest covers independent edits and model lifetime.

## Chromecast runs

For each timed directory use the [Android build and coordinator workflow](../../docs/diagnostics/under-the-beech-cast1-2026-12-22/method.md) with that directory's manifest and assets and its generated `bench.json` recipe. Freeze the matching APK as `profile.apk` before submission. Confirm both viewport and lighting target at 1920 × 1080. Record 135 seconds after 15 seconds of warmup, scoring the middle 11 seconds of each complete visit. Keep each job's evidence in `cast1/bench` or `cast2/bench` in the corresponding directory. Restore the previous release via the coordinator and verify its installed hash.

```bash
report=docs/diagnostics/under-the-beech-cast1-2026-12-22
python3 "$report/bench.py" build-docker/beech-bench-cycle
python3 "$report/bench.py" build-docker/beech-bench-idle
```

The study snapshot uses the original timed export and its compiled descriptors alongside the interactive script. To regenerate after collecting both device baselines, run `python3 wflevels/beech_bench/study.py`. Its rendered inputs are desktop captures at wall seconds 05, 20, 35 and 50 with `--capture-frame=10=PATH`. The stress rendering uses second 45 and frame 3 from the sweep.
