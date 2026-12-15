# Tide Harbour far-shore fidelity, 2026‑12‑15

Plan: [bring the far shore up to the concept artwork](../../plans/2026-12-15-tide-harbour-scenery-fidelity.md). Every picture is the real Debug engine with software GL in the Linux container,
camera drift Off and the clock frozen at a Bangkok time, so the frame-rate counters in them say nothing about a Chromecast.

| Before | After | Concept |
|---|---|---|
| <img src="../tide-skyline-2026-12-15/mahanakhon/20261122T095930-1280x720.png" width="300"> | <img src="day.png" width="300"> | <img src="../../plans/2026-11-21-tide-harbour-clock/mahanakhon-concept.png" width="300"> |

- [Day, 1080p](day-1080p.png), [day, 21:9](day-21x9.png), [dusk](dusk.png), [night](night.png), [night, 21:9](night-21x9.png)
- [Board off](board-off.png), [Temples Off](temples-off.png), [Skyline Off](skyline-off.png)

## Frame rate on cast1

<img src="cast1/day.png" width="430"> <img src="cast1/night.png" width="430">

Chromecast HD, Release, Clocks pack, default settings, 10 s warm-up and 30 s windows (the first two old-build day windows are 60 s), a fresh launch each time, no sampling holes.
Old is the first pass, APK `50de6277`; new is APK `164dfeb1`. Night is the Night preview setting. Each number is one launch, and the summaries are in [cast1/](cast1/).

| Scene | Old far shore, FPS | New far shore, FPS | Old median | New median |
|---|---|---|---|---|
| Day | 55.8, 40.4, 54.5, 40.5 | 40.8, 45.4, 44.0, 43.7 | 47.5 | 43.9 |
| Night | 45.6, 49.7, 48.4 | 39.7, 41.4, 46.0 | 48.4 | 41.4 |
| Festival night, 30 krathongs (the default) | 40.7 | 34.1 | 40.7 | 34.1 |
| Festival night, 70 krathongs (the most the setting allows) | 28.7, 28.5 | 26.0, 25.9 | 28.6 | 25.9 |

- The same old build ran at a steady 56 FPS on one launch and a steady 40 on the next, at the same temperature, so single windows cannot compare builds. The cause is not known.
- By day the two builds overlap. At night the new far shore costs about 7 FPS.
- 70 krathongs held 31 FPS on 2026‑11‑26. The old far shore already ran below 30 there before this change; the new one takes about 3 FPS more.

## Engine against the model

`task check-tide-harbour`: **PASS**, 116 comparisons over eight times and every value of every setting, worst position 0.353 mm ([log](engine-check.txt)).

It failed before this change too, on the 70 krathongs: the model keeps them hidden and the director leaves a hidden one where it was authored, so the check compared positions that mean nothing
(191.019 mm at 10:08, the same on `a1919ddd4`). It now compares only the ones shown, and still checks that they are hidden.
