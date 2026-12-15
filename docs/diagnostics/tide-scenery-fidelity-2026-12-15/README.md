# Tide Harbour far-shore fidelity, 2026‑12‑15

Plan: [bring the far shore up to the concept artwork](../../plans/2026-12-15-tide-harbour-scenery-fidelity.md). Every picture is the real Debug engine with software GL in the Linux container,
camera drift Off and the clock frozen at a Bangkok time, so the frame-rate counters in them say nothing about a Chromecast.

| Before | After | Concept |
|---|---|---|
| <img src="../tide-skyline-2026-12-15/mahanakhon/20261122T095930-1280x720.png" width="300"> | <img src="day.png" width="300"> | <img src="../../plans/2026-11-21-tide-harbour-clock/mahanakhon-concept.png" width="300"> |

- [Day, 1080p](day-1080p.png), [day, 21:9](day-21x9.png), [dusk](dusk.png), [night](night.png), [night, 21:9](night-21x9.png)
- [Board off](board-off.png), [Temples Off](temples-off.png), [Skyline Off](skyline-off.png)

## Engine against the model

`scripts/check-tide-harbour.py`'s comparison at 2026‑11‑21 10:08, 2026‑11‑21 18:12 and 2026‑11‑22 01:30, every posed actor except the krathongs, then every value of Temples, Skyline, Moon and
River panel: **PASS**, worst position 0.353 mm, worst rotation 0.008°.

The stock `--compare` fails on the 70 krathongs by day (`krathong_N` z is 191.019 mm off at 10:08). The unmodified level (`a1919ddd4`) fails the same way by the same amount, so it predates this change.
