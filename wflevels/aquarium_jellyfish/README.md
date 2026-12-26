# Jellyfish

Build: `bash wflevels/aquarium_jellyfish/build.sh`.

Run: `bash wflevels/aquarium_jellyfish/run.sh`.

Hold OK for one second during play to open Settings. The Director offers live
Pulse tempo (Slow, Relaxed, Normal, Brisk, Fast), Stroke strength (Gentle,
Normal, Strong), Companions (0–50), and Jellyfish size (Small, Normal, Large).
The default is 5 companions, preserving the original 6 jellyfish. The bounded
Companions slider uses whole numbers. Beyond the original 5, new companions
appear in separated positions across the tank as the count increases.
Every jellyfish retains the full 341-face bell and arms geometry. The extras
combine those two meshes into one actor without dropping polygons.
On Chromecast HD, full-detail builds measured 59.8 fps with 0 companions,
50.2 fps with 5, and 39.2 fps with 12. A later live slider test reached 15,
30, and 50 companions without leaving the app; screenshots showed instantaneous
rates of 32.7, 17.0, and 10.5 fps respectively. Earlier profile jobs starting
at 15, 26, and 50 reported that the app left the foreground.
**Known fault, found 2026-12-26 and not fixed: above 12 companions the tank can
crash.** The engine queues at most 8,192 see-through triangles a frame, and on
the desktop 13 companions overflow it. A debug build stops with `translucent
triangle count must be < 8192`; a release build writes past the queue, so it may
crash or carry on. That fits both device results above, but was not confirmed
on a Chromecast. See [TODO](../../TODO.md).
Earlier low-detail measurements of about
58 fps at 5 and 35 fps at 26 are preserved in the diagnostics history.
The size setting changes the visible meshes; the player's collision hull keeps
its original dimensions.

Configuration and exported assets live here; procedural geometry, controls, checks and the isolated five-tank menu preview live in [aquarium_tanks](../aquarium_tanks/README.md).
