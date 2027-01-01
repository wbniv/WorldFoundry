# Reproduce the Crab Tanks comparison

Build the normal APK with `task build-crabtanks-apk` first. That exports the Blender assets, materializes both sets of rigs and checks the packaged level. Keep that APK for cleanup. The following commands use this checkout's Android signing tools and a copy of the exported level.

```sh
set -e
out=build/ctperf
base=android/screensaver/build/outputs/apk/crabtanks/release/screensaver-crabtanks-release.apk
scripts/in-linux-container.sh python3 wflevels/crab_tanks/replay.py
python3 scripts/swap-apk-assets.py --apk "$base" \
  --file assets/cd.iff="$out/replay/cd.iff" \
  --file assets/wf_args.txt="$out/replay/wf_args.txt" \
  --out "$out/replay.apk"
sha256sum "$base" "$out/replay.apk"
```

The [replay generator](../../../wflevels/crab_tanks/replay.py) turns on FPS, replaces the live inputs with a deterministic sequence and uses the same detail selector that the normal Director reads from **Tanks → Full crab detail**. It leaves the original bundle untouched. The two APKs share the same native libraries. A profiling APK always replays the test, so keep it out of regular installations.

Use the coordinator's devices and queue checks. Register the exact frozen profiling APK temporarily for `crab-tanks`, then request one 535-second profile per device. Use `DEVICE=tablet-lenovo-tab-p11-pro-19a57145` for the Lenovo with the same duration and run count as Cast2. Keep a separate evidence directory for each job. Use coordinator install-only jobs to return test devices to the normal build afterwards.

```sh
task chromecast:devices
task chromecast:queue
task -d ../chromecast-coordinator chromecast:app:register APP=crab-tanks REPLACE=true \
  ACTIVITY=org.worldfoundry.screensaver.ChoirActivity APK="$PWD/$out/replay.apk"
task chromecast:profile APP=crab-tanks DEVICE=chromecast-test-01 \
  APK="$PWD/$out/replay.apk" RUNS=1 DURATION=535 ASYNC=true
```

Substitute the job identifier reported by the coordinator.

```sh
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$out/$job"
python3 wflevels/crab_tanks/measure.py "$out/$job/run-1" > "$out/$job/metrics.json"
```

## Timeline

The first 50 seconds of level time allow Android to launch and the coordinator to start collecting presentations. Each camera uses the original, lighter, lighter and original meshes in sequence. This order puts the two versions equally far from the center of the run. The camera drifts during the first four passes and holds the normal front view during the last four.

| Seconds in each pass | Input |
|---|---|
| 0–10 | All bands quiet |
| 10–26 | Two seconds per solo band from bass to treble |
| 26–50 | Alternate adjacent bands between 35% and 100% every quarter second |
| 50–60 | Release to silence |

The [analysis script](../../../wflevels/crab_tanks/measure.py) uses each device's first frame profile window as the level clock origin. It counts SurfaceView presentations in half-open intervals. Each pass has twelve consecutive five-second bins, plus rolling five-second windows beginning at each whole second. The slowest repeatable window minimizes the average across the two full-detail passes. Compare the lighter passes at that same offset. The longest gap is measured separately for every pass. Triangle and vertex upload counts use medians of complete profiling windows away from transitions. A missing interval, incomplete trace or failure to alternate the geometry counts invalidates the comparison.

For Cast1, the first run lost its rendering surface about 60 seconds after launch. Use this [timed input recipe](cast1-recipe.json) in place of the `RUNS` and `DURATION` arguments. It adds brief directional taps outside the scene controls and takes two screenshots. The same taps are repeated during both detail settings. The camera and bands follow the Director.

```sh
task chromecast:profile APP=crab-tanks DEVICE=chromecast-test-01 \
  APK="$PWD/$out/replay.apk" ASYNC=true \
  RECIPE="$PWD/docs/diagnostics/2027-01-01-crab-tanks/cast1-recipe.json"
```

To recheck the published numbers without a device, pass the archived `cast1`, `cast2` or `tablet` folder to the same analysis script. Each folder contains the original presentation timestamps, coordinator summary, extracted frame counters and the resulting per-pass measurements.
