# Walden Pond · Cast1 flock profile

[Full flock capture](full.png) · [FPS by second](fps.csv) · [Presents and summaries](measurements.json)

![One-second FPS for each flock size on Cast1](fps.svg)

## What the TV displayed

With **four adults and twelve ducklings**, Cast1 delivered **29.95 and 29.94 FPS**. Both runs held at least 29 FPS in every measured second. Their slowest five seconds averaged 29.8 FPS. Across 3,622 frame intervals, seven took an extra refresh. The first two were at 27.49 and 29.65 seconds. The second run had five at 14.45, 16.47, 31.30, 43.53 and 54.07 seconds. There was no repeatable full-flock stall.

| Run | Start (UTC+7) | Mean FPS | Median second | Lowest second | Slowest 5 s | Late frames | Peak scanlines | Swap PSS (MiB) | Job |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 4 + 12 · 1 | 10:37:33 | 29.95 | 30 | 29 | 29.8 (0–5 s) | 2 | 3,375 | 0.7 | J‑661663f4ab10 |
| 4 + 7 · 1 | 10:42:39 | 29.02 | 29 | 26 | 27.8 (17–22 s) | 146 | 5,625 | 36.1 | J‑721de547e487 |
| Off · 1 | 11:00:27 | 29.95 | 30 | 29 | 29.8 (0–5 s) | 2 | 3,375 | 0.5 | J‑eea4bb3f5e92 |
| Off · 2 | 11:02:27 | 29.97 | 30 | 29 | 29.8 (0–5 s) | 0 | 2,250 | 0.5 | J‑5724233b30f6 |
| 4 + 7 · 2 | 11:04:41 | 29.89 | 30 | 29 | 29.6 (12–17 s) | 14 | 4,500 | 1.0 | J‑c819b41e0d16 |
| 4 + 12 · 2 | 11:06:51 | 29.94 | 30 | 29 | 29.8 (0–5 s) | 5 | 3,375 | 0.5 | J‑7d20a5373ac2 |

**Keep the twelve-duckling option.** The average difference between full and off across the two passes was about 0.02 FPS. A near-steady two-refresh cadence can hide additional CPU and GPU work, so these measurements do not establish spare capacity. They cover calm open water with Low reflections. Higher reflection quality, storms and hourly cues would require separate runs.

The first default-brood run slowed to 27.8 FPS from 17–22 seconds and had the only large swap reading. Its process reported 36.1 MiB of proportional swapped memory compared with at most 1.0 MiB in the other five samples. The second default run averaged 29.89 FPS. The swap reading is a single snapshot and cannot establish why that run slowed. Android reported thermal status zero in all six samples. The first ducks-off measurement started at 11:00:27, after the hourly cues finished.

Times in the table identify the first window in a tie. Pass 1 ran full, default, off. Pass 2 reversed that order. Other coordinated sessions used Cast1 between some launches. The level IDs and installed diagnostic hash matched in all six jobs.

## Matched settings

Mirror Cove in WF Clocks, revision `209012a7b`, on the Chromecast HD at 1920 × 1080. The test uses the full-screen surface with the FPS counter on and the settings panel hidden. Pan + zoom runs at 80% amount and 100% speed. Summer, Dusk and Calm hold the lighting and open water steady. Bank trees, the loon, paddle animation, wakes, ripples and mipmapping stay enabled. Reflection quality stays at the shipping Low setting. The device clock advances normally. Each fresh launch restarts the drift and swimming routes. The coordinator warm-up clock starts independently of the first game tick, so equal measurement seconds need not be frame-aligned.

[Preparation](prepare.py) copies the cooked level source into scratch space and packs three entries into one diagnostic APK. The release Java code, native libraries and startup flags stay unchanged. These entries use the normal settings fields with different launch defaults. Unique IDs keep them independent of saved preferences. In the standalone level binaries the only changed byte between the two flock sizes is the duckling count. The empty scene also clears the Ducks switch. Actors and their assets stay loaded when hidden.

## Measurement

Each launch uses a 15-second warm-up followed by 60 seconds of SurfaceFlinger presentation timestamps. [Analysis](analyze.py) divides the number of frame intervals by their observed span for the full-run average. The chart starts at the first timestamp and counts new presentations in each complete second, up to 60. Five-second minima use sliding windows in one-second steps. An empty cell at the end of the CSV indicates a partial second. Sample gaps, wrong launch IDs, different APK hashes or an unverified installation invalidate the comparison.

A 59.94 Hz display showing a new frame every other refresh delivers 29.97 FPS. A one-second bin can contain 29 frames even at a perfectly steady cadence. The late-frame count measures gaps longer than two refreshes, allowing half a refresh for timestamp noise. At 1,125 scanlines per 59.94 Hz refresh, a normal frame spans 2,250 scanlines and a three-refresh interval spans 3,375 scanlines. These are normalized equivalents. SurfaceFlinger measures presentation timestamps, not physical scanout.

## Reproduction

Start with the complete Clocks release APK and a built Walden Pond level. Use a new scratch folder. Keep the original APK for restoration. From the repository root, with `RELEASE` pointing to that file, run the following commands.

```sh
report=docs/diagnostics/walden-pond-flock-2026-12-24
d=$(mktemp -d)
python3 "$report/prepare.py" "$d" "$RELEASE"
task chromecast:queue
name=full1
task chromecast:profile DEVICE=chromecast-test-01 APP=clocks \
  RECIPE="$d/${name%?}.json" APK="$d/profile.apk" LARGE_APK="$(stat -c %s "$d/profile.apk")" \
  ASYNC=true RUNS=1 WARMUP=15 DURATION=60 TRACE=idle PANEL=require-hidden
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$d/$name"
```

Set `job` to each returned ID before watching and fetching the evidence. Repeat in the order `full1 normal1 empty1 empty2 normal2 full2`. Restore the original release even if a profile fails.

```sh
task chromecast:submit DEVICE=chromecast-test-01 APP=clocks WORKFLOW=install \
  APK="$RELEASE" LARGE_APK="$(stat -c %s "$RELEASE")" ASYNC=true
# Set restore to the installation job ID.
task chromecast:watch JOB="$restore"
task chromecast:evidence JOB="$restore" OUT="$d/restore"
```

Run the analysis from the repository root after downloading the six evidence folders.

```sh
python3 "$report/analyze.py" "$d/full1" "$d/normal1" "$d/empty1" "$d/empty2" "$d/normal2" "$d/full2"
```

The diagnostic APK had SHA-256 `43fa0d1983970b6fd37a131a15eee85f991d0bfac415d801bac8a11cb3f1c9d2`.
Coordinator job J‑55d55c68d980 restored the regular 27-clock release on Cast1 and verified its installed SHA-256 as `70bdb3e22568a0997f506f1add77723141963d8cc178962dde2da3f466c73f49`.
