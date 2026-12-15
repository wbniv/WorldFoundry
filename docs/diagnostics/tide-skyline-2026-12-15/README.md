# Tide Harbour temples and skyline, 2026-12-15

**Superseded the same day:** the far shore was rebuilt to match the concept artwork. See [the newer record](../tide-scenery-fidelity-2026-12-15/README.md); this page describes the first pass.

The subsequent update adds a stylized King Power Mahanakhon, with its pixelated cutout, to the skyline and updates the About concept artwork. See the [day](mahanakhon/20261122T095930-1280x720.png) and [night](mahanakhon/20261121T213000-1280x720.png) desktop renders. The cast1 profile below predates this addition.

The implemented scene uses low-poly geometry in the existing renderer; the AI-generated concept in the plan is an art direction, not a screenshot or a promise of equivalent detail. The new `Temples` and `Skyline` live settings default On independently. The original temple remains part of the bank when the new temples are Off.

Desktop captures use the real Debug renderer with camera drift Off, frozen Bangkok time and software GL. Frame-rate counters here are not Chromecast measurements.

- [Day, board on the left, 16:9](final/20261122T095930-1280x720.png)
- [Night, board on the right, 16:9](final/20261121T213000-1280x720.png)
- [Day, board on the left, 21:9](final/20261122T095930-1680x720.png)
- [Night, board on the right, 21:9](final/20261121T213000-1680x720.png)
- [Day, board off, 16:9](panel-off/20261122T095930-1280x720.png)

A geometry test samples the entire day's board travel and camera drift at 4:3, 16:9 and 21:9 and checks that the visible horizontal extent intersects both new scenery layers at least five metres inside their bounds. This does not establish coverage for arbitrary aspect ratios or replace visual inspection of the full motion.

Cast1 profile J‑2fb748a59038 was submitted using APK SHA-256 `50de627796061ac1d999bd4c6a87ab12217eb24020289181f034023359a3d9a5`, with 10 seconds warmup and one 60-second window. The completed daytime run measured **50.02 presented FPS over 60 seconds**, with no sampling holes; 19.83% of refreshes were missed at 59.94 Hz. The [summary](cast1/summary.json) and [device screenshot](cast1/screenshot.png) are retained. This is one default-scene window, not a controlled comparison: camera and settings were not independently held fixed and measured in on/off windows. Controlled comparisons of the two live settings remain open.
