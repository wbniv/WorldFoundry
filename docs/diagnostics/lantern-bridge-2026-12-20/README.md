# Lantern Bridge · 20 December 2026

## Bridge and willow

These desktop captures use matching Journey times before and after [the geometry update](https://github.com/wbniv/WorldFoundry/commit/60a6a05d7). The [level guide](../../../wflevels/lantern_bridge/README.md) includes the capture command. Use the default Journey camera.

| Journey time | Before | After |
|---|---|---|
| 10:03:38 · Stone bridge | [![Stepped deck](bridge/before.png)](bridge/before.png) | [![Curved deck and open rails](bridge/after.png)](bridge/after.png) |
| 10:03:14 · Willow landing | [![Solid hanging bars](willow/before.png)](willow/before.png) | [![Layered leaf sprays](willow/after.png)](willow/after.png) |

All 11 [Lantern Bridge tests](../../../tests/test_lantern_bridge.py) passed, including deck continuity, coplanar faces and packed leaf cutouts. The build measured 0.93 m minimum camera clearance and 17,388 clear near-plane rays. Sampling the underside of the arch at 17 points across the boat’s beam gave 0.88 m minimum headroom with bobbing included.

## Earlier Cast1 quadrant flash

The Android checks below predate the new bridge and willow. They document the presentation fix for the earlier level.

Will reported on 20 December 2026 that the lower-right quarter of the screen appeared to be replaced for one or a few frames. The camera faced the clock tower. No recording of the original event is available. The separate overlap inside the five tower bays has its own geometry regression in [test_lantern_bridge.py](../../tests/test_lantern_bridge.py).

## Presentation fix on Cast1

On 20 December 2026 the coordinator verified installation of the full Clocks APK in J‑3bc1d3c34afe. Its SHA-256 was `5b33544e6afc9125508679ae793b73690f3e7470c0c8e03ef3825a860febde92`. The launch intent selected `lantern_bridge`, the log recorded presentation of generation 1, and the 44.95-second recording showed the camera travelling along the canal toward the bridge and clock tower.

The first full installation ran out of device storage. For a controlled rotation test, J‑a3737e520f76 installed a temporary two-level package with identical native libraries. In J‑d809e54daec5 the screensaver presented four generations in process 7619.

| Device time | Level |
|---|---|
| 10:06:46 | Lantern Bridge |
| 10:07:46 | Minute Machine |
| 10:08:47 | Lantern Bridge |
| 10:09:47 | Minute Machine |

J‑eec5c2c24055 restored the original ten-minute idle timeout. The full installation above followed that test. These checks cover startup, playback and level changes. The cause of the reported flash remains unknown.

## Reproduce the camera view

The [Journey](../../wflevels/lantern_bridge/timeline.py) returns to its front pose four times per quarter-hour. Between 08:15 and 08:30 the first eight seconds are held, followed by four 223-second laps. This puts the front pose at 08:18:51 Bangkok time, near the initial report. The actual incident time is uncertain. The corresponding pass in the next quarter is 08:33:51. Also check the approach over the near bank and the departure toward the bridge.

The first desktop replay sampled 08:18:30, 08:18:40, 08:18:51, 08:19:00 and 08:19:10 with the normal camera path. These isolated frames are useful for identifying the view. Use continuous footage to test a brief replacement.

## Capture and check

Use a coordinator-owned recording with the installed Clocks build and a one-run launcher extra. The general Clocks launch opens the chooser. Confirm the level in the video and the launch log. A level-specific launch does not exercise automatic screensaver rotation.

```sh
mkdir -p build-docker/lantern-repro
echo '{"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"lantern_bridge"}}}' > build-docker/lantern-repro/launch.json
task chromecast:queue
WF_CC_USE_INSTALLED=1 task chromecast:record APP=clocks DEVICE=chromecast-test-01 \
  RECIPE=build-docker/lantern-repro/launch.json DURATION=110 ASYNC=true
# Set JOB to the returned job ID.
task chromecast:watch JOB="$JOB"
task chromecast:evidence JOB="$JOB" OUT="build-docker/lantern-repro/$JOB"
for clip in "build-docker/lantern-repro/$JOB"/capture*.mp4; do
  python3 docs/diagnostics/lantern-bridge-2026-12-20/scan.py "$clip"
done
```

The [scanner](scan.py) uses every decoded frame in order at 160 × 90. For each candidate span of one to five recorded frames it compares the first suspect frame to the frame just before the span and the frame just after it. A pixel counts when both changes exceed the difference between those two reference frames by at least 32 levels in the same RGB channel. Ranking favours changes concentrated in the lower right. Inspect the top candidates at full resolution. The score is a review aid and does not identify the cause.

The recorder can omit or blend frames. A defect after the capture point can also be absent from the video. A clean recording cannot rule out the reported event. If it recurs, retain footage of the physical display where available and compare the same clock time against the device recording.

## Evidence

- Cast1 job J‑a66494e3b1e7 launched Lantern Bridge directly. It recorded 522 frames in 106.65 seconds at 1920 × 1080, about 4.9 recorded frames per second. The strongest candidate, frame 319, affected 9.36% of the lower-right quadrant by the scanner's criterion. Reviewing the sequence showed a house sliding past the camera. The clip ended on the approach to the tower.
- Positive controls used a uniform lower-right replacement on a black background for one through five frames. Each scored 100% in the affected quadrant and zero in the others.
- Cast1 job J‑27520b124a4d recorded the tower approach, frontal view and departure in two segments. The 763 and 397 frames cover 147.04 and 75.86 seconds respectively. The strongest changes correspond to a passing house (first clip, frame 457) and the foreground bridge lantern (second clip, frame 118). The frontal view falls near the segment boundary. The scanner evaluates clips individually and cannot evaluate changes across that break.
- **Open issue.** None of the 1,682 recorded frames across both level runs yielded a confirmed quadrant replacement. These captures sample about five frames per second and do not establish what reached the display at the time of the report. Both jobs completed with verified cleanup. The recordings are for flash diagnosis only. They do not establish that the rebuilt tower geometry was installed.
