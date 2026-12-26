# Jellyfish

Build: `bash wflevels/aquarium_jellyfish/build.sh`.

Run: `bash wflevels/aquarium_jellyfish/run.sh`.

Hold OK for one second during play to open Settings. The Director offers live
Pulse tempo (Slow, Relaxed, Normal, Brisk, Fast), Stroke strength (Gentle,
Normal, Strong), Companions (0–12), and Jellyfish size (Small, Normal, Large).
The default is 5 companions, preserving the original 6 jellyfish. The bounded
Companions slider uses whole numbers. Beyond the original 5, new companions
appear in separated positions across the tank as the count increases.
Every jellyfish retains the full 614-face bell and arms geometry. The extras
combine those two meshes into one actor without dropping polygons.

**Why the slider stops at 12.** Every jellyfish face is see-through, and the
engine queues at most 8,192 see-through triangles a frame. 12 companions and the
original draw 7,982; 13 would draw 8,596. The slider went to 50 until
2026-12-27, and from 13 up a debug build stopped with `translucent triangle count
must be < 8192` while a release build wrote past the queue. A number above 12
saved on a device before then is refused, and the tank uses the default of 5.
`tests/test_jellyfish_settings.py` checks that the most companions still fit.
The level still holds the hidden actors for 50 (`COUNT` in `config.py`).

On Chromecast HD, full-detail builds measured 59.8 fps with 0 companions,
50.2 fps with 5, and 39.2 fps with 12. A later live slider test showed
instantaneous rates of 32.7 fps with 15, 17.0 with 30, and 10.5 with 50, so
higher counts were too slow as well. These were measured in October 2026.
Earlier low-detail measurements of about
58 fps at 5 and 35 fps at 26 are preserved in the diagnostics history.
The size setting changes the visible meshes; the player's collision hull keeps
its original dimensions.

Configuration and exported assets live here; procedural geometry, controls, checks and the isolated five-tank menu preview live in [aquarium_tanks](../aquarium_tanks/README.md).
