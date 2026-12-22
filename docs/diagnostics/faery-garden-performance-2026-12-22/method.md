# Reproducing the cast1 measurements

The garden comes from `dad9ee793`, including the bare bridge and 12 river bellflowers. These diagnostics use existing local profiler builds, with no edits to the engine or the shipped garden. The frozen Still level in the render test is byte-identical to the full planting control from the river comparison (`4d7a4094109908ad26096692e17ba196dd3d900a4871cafa48b5a6ee3db04bed`).

## Device and settings

Chromecast HD, `chromecast-test-01`, Android 14, armeabi-v7a, 1920 × 1080 at 59.94 Hz. FPS counter on, panel hidden, no input during timing. Every profile uses one 15-second warm-up. The ordinary Clocks APK uses Cottage Walk, live time and Auto. For comparisons the camera stays at Still and the garden clock at 10:08:33. Third gives the same 640 × 360 lighting buffer on this device. Mipmapping, baked light, reflection, window lights, lantern light and shadow, compact composite, cottage spill and distant light culling stay enabled. Bloom stays at three levels, intensity 65, radius 65, threshold 15, softness 50. Exposure and emission stay at 100.

Seed 121, Natural gap, default palettes. Baseline has six residents, flight, daily activities, water, foliage, fireflies and twelve houses. The six plant counts are 48 hour blooms, 24 bellflowers, 144 bank trios, 18 water lilies, 91 oak clusters and 12 river bellflowers. The separate counting flowers on the clock stay on.

| Data | Coordinator job | Capture seconds | Mode |
| --- | --- | ---: | --- |
| [fixed.json](fixed.json) | J‑3d3cb947def5 | 45 | Detailed render sampling |
| [groups.json](groups.json) | J‑9d887440a2a5 | 135 | All, plants off, plants and residents off, residents off |
| [beds.json](beds.json) | J‑c0e405c9308c | 135 | All, bank trios off, oak clusters off, houses off |
| [batch.json](batch.json) | J‑481cd73922c9 | 215 | Individual, offscreen skipped, grouped, both |
| [walk.json](walk.json) | J‑57b42867ede0 | 75 | Ordinary Clocks APK, no internal profiler |

Every JSON record includes the installed APK hash, presentation timestamps and complete five-second FPS windows. The coordinator measures the Clocks SurfaceView. The analysis requires successful job and package verification, monotonic presentations and no reported sampling holes. An overall FPS across live switches includes transitions and different workloads. Compare the labelled visits instead.

## Sampling

[prepare.py](prepare.py) works on scratch copies of the exported level. For groups and beds it gates the existing live setting values using the device second modulo 60, with 15 seconds per mode. The held garden clock is independent. [batch.py](batch.py) adds a scratch-only live **Plant path** setting with four individual modes and a repeating cycle, the default. The production defaults stay unchanged.

[analyze.py](analyze.py) takes the first frame after each logged switch as the start of that visit. FPS counts presentations in seconds (2, 13] of each visit. CPU and wall time use complete start-to-start frames inside that interval. Pacing captures the monotonic clock and main-thread CPU clock at nine boundaries from update through swap and flip. The next start accounts for work between frames. Counts use complete five-second engine windows inside seconds 1–14, excluding first-use static bakes. The batch timing cutoff is 136 seconds. [Screenshot requests](captures.json) start at 140 seconds.

Timing figures in the reports are normalized equivalents at **60 Hz and 1,125 scanlines per refresh**. They do not measure physical scanout. Presentation cadence uses the measured 59.94 Hz. A 30 FPS frame has a budget of 2,250 normalized scanlines.

## Visibility and pixel checks

The planting VM supplies the placements, rotations and colours for the exported seed. The 24 swaying bellflowers and 12 river bellflowers keep their original paths. The other 301 plants retain their actors and updates throughout the experiment. For the fixed view, a plant is skipped only if all transformed vertices lie beyond the same side of the camera frustum, with a margin of 0.5 in the unnormalized plane test. There is no near, far or occlusion rejection. The groups contain up to 16 plants, partitioned by visibility. Eleven groups are inside or intersect the view, nine are outside. Only the trial duplicates these meshes. It is unsuitable for arbitrary camera positions, live planting changes and seeds.

[pixels.py](pixels.py) maps host capture start and end times to the presentation clock using the measurement anchor. It selects the capture furthest from a switch in each mode, requiring more than one second of clearance through the end of extraction. The chosen captures all have at least three seconds of clearance. RGB bytes are compared across the entire frame except the FPS rectangle, x in [1778, 1866) and y in [1016, 1050). The original and combined PNGs are unmodified device captures.

[route.py](route.py) uses world-axis-aligned bounding boxes around the same plants, sampled against the authored Cottage Walk spline once per second. [verify_route.py](verify_route.py) applies those masks at six held poses in the desktop runtime. Each pair uses the same scratch level with the live setting off and on. It checks that the skip branch ran, verifies the lighting buffer, then compares all RGB values at frame 44 with the FPS counter hidden. These are visual checks only. The bench case at 10:16:51 uses the separate handoff camera.

## Repeat from the repository root

Use the matching exported level with its generated meshes, the level tools, a C++ compiler, Python, NumPy and Pillow. The local level builder must honor `WF_OAD_DIR` for the batch schema. The APK inputs must already contain the profiling code. The combined SHA-256 of native armeabi-v7a libraries in archive order was `b6b198b2513aeb9a3174143d1a48c78b0e619d891b931a2d0e5ccbe62b162d8d` for render and release, and `de930d3811c6eb3a4d1f4f47b1660b1d1504c0b941f0842e172fcedee597c3b8` for pacing. These builds included local profiler work outside the garden revision. A clean checkout of that revision alone cannot recreate the profilers.

```sh
out=docs/diagnostics/faery-garden-performance-2026-12-22
d=$(mktemp -d)
python3 "$out/prepare.py" "$d" fixed groups beds batch
python3 "$out/route.py"
bash "$out/pack.sh" "$d" render "$RENDER_APK" fixed
bash "$out/pack.sh" "$d" pacing "$PACING_APK" groups beds fixed
cp "$d/pacing.apk" "$d/sweep.apk"
bash "$out/pack.sh" "$d" pacing "$PACING_APK" batch
cp "$d/pacing.apk" "$d/batch.apk"
```

Use `render.apk` for fixed, `sweep.apk` for groups and beds, `batch.apk` for batch, then the original full Clocks APK for the normal walk. Use the durations in the table. Only the batch recipe includes captures. For example, for groups use

```sh
apk="$d/sweep.apk"
echo '{"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"fg_groups"}}}' > "$d/groups.json"
task chromecast:queue
task chromecast:profile DEVICE=chromecast-test-01 APP=clocks RECIPE="$d/groups.json" \
    APK="$apk" LARGE_APK="$(stat -c %s "$apk")" ASYNC=true RUNS=1 WARMUP=15 \
    DURATION=135 TRACE=idle PANEL=require-hidden
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$d/run-groups"
python3 "$out/analyze.py" "$d/run-groups"
```

Set `job` to the returned ASCII ID before watching. The other level IDs are `fg_fixed`, `fg_beds`, `fg_batch` and `faery_garden`. To reanalyze existing evidence download each job to `run-fixed`, `run-groups`, `run-beds`, `run-batch` and `run-walk` under the scratch directory.

```sh
python3 "$out/analyze.py" "$d"/run-{fixed,groups,beds,batch,walk}
python3 "$out/pixels.py" "$d/run-batch"
python3 "$out/report.py"
```

For the desktop comparisons run `python3 "$out/verify_route.py" "$d/route"` with a Linux build of `engine/wf_game` and offscreen SDL software rendering available.

## Rebuild check

A clean scratch rebuild with the saved scripts reproduced all four standalone levels byte for byte. The batch APK’s level bundle, manifest and runtime arguments also matched the tested payload.

| Level | SHA-256 of standalone IFF |
| --- | --- |
| fixed | `4d7a4094109908ad26096692e17ba196dd3d900a4871cafa48b5a6ee3db04bed` |
| groups | `d1f5dc3550cb5efd1d11978f3b335d5a1f5f42330a725c7ea5e36820b2780cbb` |
| beds | `43a2866b578b20353b5c2c31b54037f7968a53350a6f7c91bd787c8ddabd84f9` |
| batch | `2675e68d6a42a914459d810a7ce0c7041fc36b92fedf1d773c98cf3f1de0386f` |
