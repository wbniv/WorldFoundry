# Advent night-sky review captures

## 2026‑12‑16: the finished sky

Desktop engine captures (Xvfb, Mesa software rendering) of the rebuilt normal levels, made by `scripts/check-advent-24-buildings.py --night-sky` in the container. The [plan](../../plans/2026-12-13-advent-night-sky.md#verification) has the results.

![Day, 17:59, 18:00, midnight, crescent, full and near-new](2026-12-16/contact.png)

| File | What |
| --- | --- |
| [contact.png](2026-12-16/contact.png) | Day, 17:59, 18:00, midnight, crescent, full and near-new |
| [clock.png](2026-12-16/clock.png) | Follow the clock at the plan's twelve times |
| [phases.png](2026-12-16/phases.png) | Nine phases, the moon enlarged twice |
| [views.png](2026-12-16/views.png) | The ends of the orbit, the Dream's tour and a door |
| [settings.png](2026-12-16/settings.png) | Dusk, Day, Night, and each sky setting off |
| [live.png](2026-12-16/live.png) | One run, each setting switched off and on from Level Settings |
| [twinkle.png](2026-12-16/twinkle.png) | Six frames over 5 s, twinkle on at the left and off at the right |
| [1800-1080p.png](2026-12-16/1800-1080p.png) | 18:00 at 1920 × 1080 |

## 2026‑12‑13: the first review build

These are real desktop engine captures from an isolated app-mode review build, rendered under Xvfb with Mesa software rendering. The camera was Still, Time of day was Follow the clock, and Stars, Stars twinkle, Moon and Moon glow were on. The clock was set to local 23:00 on the dates below. Snowfall is also on, so many white flecks are snow rather than stars. The FPS overlay is the desktop software renderer and is not a Chromecast performance result.

| 24 December 2026: near full | 12 December 2026: waxing crescent |
| --- | --- |
| ![Full moon above the Advent calendar](full.png) | ![Crescent moon above the Advent calendar](crescent.png) |

The captures show the full-geometry moon and the revised eight-band glow. They predate the later 06:00/18:00 visibility-rule change.

The following screenshots use the later Dream-mode review build, with the same sky settings and a Still camera, on 24 November 2026. The centre card is shown because it is outside December. The full moon is visible at 05:59 and 18:00 and hidden at 06:00 and 17:59. It is fairly faint against the blue-hour sky; snow makes the stars harder to distinguish.

| 05:59 | 06:00 | 17:59 | 18:00 |
| --- | --- | --- | --- |
| ![05:59, moon visible](0559.png) | ![06:00, moon hidden](0600.png) | ![17:59, moon hidden](1759.png) | ![18:00, moon visible](1800.png) |

These images do not validate device performance, every camera angle or visual quality at the other lunar phases.

The night veil originally followed the requested shot, not the camera's eased position, making a dark box visible during movement. It now follows the Camera actor. The [desktop fly-in and fly-out contact sheet](veil-transition-contact.jpg) shows samples through both transitions. A 60-second Chromecast recording J‑9b794df69f6a completed with the updated veil, but stayed mostly in the wide shot. Scripted app profile J‑f6ba6dcd0f24 completed and delivered both button presses, but its two captured frames also show the wide view. Neither device run establishes that the close-up transition is clean on the device.

On cast1, the initial review profile J‑3c82f59a4aae, check J‑766034e7bb8d and recording J‑8114f0d903ed all ended with `target-left-foreground` before app logs were collected. An unchanged old-level control, J‑888f3426a603, launched and produced frames, but failed its subsequent resume check after the Activity left the background; the test Activity deliberately finishes on pause. Reduced-triangle diagnostic J‑53240eec9756 also left the foreground; it used a different build with mip assets and does not isolate triangle count by itself. Full-detail J‑0c2d8c093719, low-triangle J‑75a4a8368468 and low-triangle/no-mip J‑5a79e118a7bf used newer Clocks native libraries substituted into an older Java wrapper and also left the foreground. That wrapper combination was not a valid control: unchanged-level J‑5e9d5c90715a also left the foreground with it. These failures establish no cause and supply no valid FPS comparison.

The matched Java/native review APK was then rebuilt from current sources: full-detail scripted startup J‑fa68ac8a7187 and lower-triangle, no-mip startup profile J‑3216af09696a both left the foreground before supervision. These were startup diagnostics, not the required same-build feature A/B/A comparisons. The original desktop review captures predate the latest LOD and mip changes.

The matching current-wrapper, old-level control J‑3cb1fab131fe completed: 41.8 FPS over the first five seconds and 48.0 FPS over the next five, counted from presented-frame timestamps (44.88 FPS across the 10-second report). It used the old level's default Dusk and camera motion; it is a startup control, not a fixed-camera comparison with the review build.

Current-source control J‑a8ef3b98fb84 omitted all new sky actors and their director while retaining the new settings and LOD, with mipmaps disabled; it also left the foreground. A second control, J‑c29e53cf2734, retains the same per-building visibility mailboxes but replaces the LOD director with a simple master-detail assignment; it also left the foreground. Dusk control J‑0eb7b2953be9 likewise exited. These controls use the matching current Java/native app.

Those review builds had a packaging mismatch: the single room's texture atlas was merged into a permanent page about 2048 pixels wide, while the test APK configured a 1024-pixel permanent page. Advent's release bundle leaves the permanent-page limit at its larger engine default. A diagnostic build retaining the atlas on a 2048 × 1664 room page completed profile J‑c816c6398f16 at 31.58 FPS over the ten-second measurement window. The test packer was also corrected to match the release bundle's permanent-page configuration; that build completed J‑5ae18f335b59 at 32.17 FPS over ten seconds. Both used a still camera, Follow the clock, all sky features enabled and the same review assets; these were startup checks, not same-build feature comparisons. Their success supports the texture-page mismatch as the reason for the earlier startup failures. They predate the later candle-mode implementation.

## Rebuilding the startup controls

The `diagnostic`, `control` and `nolod` levels were never committed. On 2026‑12‑31 all three were rebuilt from `fdf4f0e97`: 72 files in each matched the originals byte for byte. The level text differed only in two edits made before that commit, the Night choice for Candles and the veil following the Camera actor. The Blender scenes were opened and compared too: every object, mesh, material and image entry matched, and only the Candles setting and the Director script differed, from the same two edits.

1. Check out `fdf4f0e97` in a worktree, and build the level tools (`wf_level_build_tools` in `scripts/level-build.sh`) and `wftools/wf_attr_edit`'s `catalog` in the Blender container.
2. Run [make_control_generators.py](make_control_generators.py) there. It writes `control_generator.py` and `nolod_generator.py` to `build-docker/advent-night-sky/`.
3. Run each generator with `blender --background --python-exit-code 1 --python GENERATOR -- --mode=dream` and `ADVENT_SKY_DIAGNOSTIC=1`. Use the level's own generator for `diagnostic`. Set `ADVENT_TIME_OF_DAY=1` for `diagnostic` and `control`, and `0` for `nolod`.
4. Copy the screensaver level's `-standalone.iff.txt` with the name changed, write `PAGEX=2048`, `PAGEY=2048`, `PERMPAGEX=1024` and `PERMPAGEY=1024` to `textile.flags`, then run `wftools/wf_blender/build_level_binary.sh` on the level.
