# Advent 24 Buildings level

Plan: [docs/plans/2026-12-01-advent-24-buildings.md](../../docs/plans/2026-12-01-advent-24-buildings.md). This is the first Advent calendar style built as a World Foundry level. **Phase 0, the grey box, is done:** three terraces, 24 box buildings at the agreed footprints, hinged numbered plaques, niches, placeholder surprises, the camera rig and the director. Phase 1 has a first pass of roof details and surprise shapes, but the buildings and scenery are not finished or visually accepted; Phase 2 adds texture maps.

There are two levels, both made by one generator: `advent_24_buildings` is the app, driven by the remote, and `advent_24_buildings_screensaver` is the Dream, which plays itself (`../advent_24_buildings_screensaver/build.sh`).

## Files

| File | What |
|---|---|
| `layout.py` | The set's numbers: terraces, footprints, plaque hinges, the camera rig, timings and mailbox cells |
| `timeline.py` | The reference model: civil date from `WALL_DAY`, the December gate, the Dream cycle as a pure function of the clock, the app state machine, and the framing check. `--selftest` |
| `forth.py` | Generates the zForth director (`--mode` app or dream) that mirrors `timeline.py` |
| `blender_create_advent_24_buildings.py` | Blender, run in the container: the grey-box scene with shading baked into vertex colours. Writes the `.lev` and `actor-map.json`; `task blend -- advent_24_buildings` opens the scene in Blender |
| `find_inspect_shots.py`, `inspect_shots.py` | Inspect houses: the search for a clear camera place for every view of every house, and its result. **Run it again when a house changes shape** (the command is at its top) |
| `night_sky.py` | The places and shapes of the stars, the moon and its halo, without Blender, so the tests can check them against the camera |
| `copper.py` | Day 17’s roof: the seams and weathering of its copper, painted into one texture |
| `rooftops.py` | The painted tops of days 5, 9 and 23 (snowy flags, the lighthouse’s red cap) and day 14’s glazed tiles, in two textures |
| `lit_glass.py` | Which pixels of a painted front are lit windows |
| `smoke.py` | The chimney smoke: its puffs' path, size and opacity (the reference for the director's words) and their shared mesh |
| `../../scripts/advent-star-chart.py` | Draws the twinkle of a high and a low star, before and now |
| `build.sh` | Blender, then `build_level_binary.sh`. Writes `wflevels/advent_24_buildings{,-standalone}.iff` |
| `device_test_apk.sh` | Builds a throwaway device APK: the lava lamp spike APK with this level as `cd.iff`, its package renamed to `org.worldfoundry.adventspk` |
| `../../tests/verify_advent_24_buildings_forth.py` | Runs both directors in the real zForth VM and compares them with `timeline.py` frame by frame |
| `../../scripts/check-advent-24-buildings.py` | Runs the desktop engine in the container: dated captures, a scripted remote over the bridge, the night sky (`--night-sky`, `--night-sky-live`) and the settings form (`--settings-pages`) |
| `../../scripts/advent-sky-fps.py` | Writes the Chromecast recipe that measures each sky setting (`--set sky`) or the star settings (`--set stars`) in one run, and works out the costs |

## Checks

```sh
python3 wflevels/advent_24_buildings/timeline.py --selftest
bash wflevels/advent_24_buildings/build.sh && bash wflevels/advent_24_buildings_screensaver/build.sh
scripts/in-linux-container.sh bash -c 'cd /src && python3 tests/verify_advent_24_buildings_forth.py'
scripts/in-linux-container.sh bash -c 'cd /src && timeout 1400 xvfb-run -a -s "-screen 0 1920x1080x24" python3 scripts/check-advent-24-buildings.py --capture-set --app'
```

## Things to know

- **The settings are in six pages** (Scene, Night sky, Lights, Camera, Surfaces, Display), in the order of [adventsettings.oas](../../wfsource/source/oas/adventsettings.oas). The remote reaches the list of pages with Up on a page's first row. `check-advent-24-buildings.py --settings-pages` takes a picture of each page.
- **Inspect houses** (Camera page, off by default) is the way to check the houses: OK flies to a house and stays; Left and Right change house, Up and Down change view, holding turns and zooms. `check-advent-24-buildings.py --inspect` takes the picture of all 120 views by the same presses.
- **Select acts on release.** Holding OK for 1 s opens the engine's Level Settings form, so a door opens only when a press shorter than 0.75 s (`T_SETTINGS_HOLD`) is released. The margin matters: the form stops the level one frame before the level has counted the full second.
- **Device input only reaches a level in menu mode.** The TV remote gets to a level only when the app was started in menu mode, from the launcher and chooser (`dream_host.cc`, `menuMode`). The single-level test APK therefore shows the Dream only; test remote input with the Advent package (flavour `advent`, `task build-advent-apk`, since 2026‑12‑03).
- **Texture budget.** A single-room level cooks its textures into the perm page (Advent's is 2048 × 1920). The app's `wf_args.txt`, written by `scripts/advent-levels.sh`, sets only 2048² room slots and must not cap the perm page (`tests/test_advent_vram_args.py`).
- **Keep off the engine's HUD mailboxes.** On the desktop the engine reads 70 to 72, 420, 590 and 591 for its arcade HUD; a level that writes 420 shows GAME OVER.
- **The houses are not square boxes.** `fronts.Soft` gives each one its bevelled corners, its walls that lean in by at most 1 % and its ridge sag, seeded by door, within the limits at the top of [`fronts.py`](fronts.py). The body, the painting, the frames and the side walls all take their outline from it, so change it there and nowhere else.
- **Side walls** ([`sides.py`](sides.py)) reuse the front's own painting, unlit and lit, and belong to Building detail. `sides.shown` says which sides the orbit passes; only those get frames.
- **Frame colours** are `FRAMES` in the generator, sampled from each house's own painted windows; `fronts.NO_FRAME` names the painted glass that gets no frame (doorways and a lamp).
- **Triangles.** At most 38 000, asserted by the generator: a level of 41 200 ran on Android and one of 43 700 ran out of memory. The level is at 37 928 since 2026‑12‑17, so an addition has to take something away.
- **Brown side walls.** A timber house’s sides take their own front’s boards (`sides.PLANKS`) or, when the front shows none, the wood texture dyed in its beams’ colour (`sides.TINTS`).
- **A door hangs on its painted ring.** `test_advent_house_fixes.py` finds the ring in the art itself and allows 0.1 m.
- **A new shared texture** needs its name in both `textile.flags` for mipmaps. A name there that no mesh uses stops the packer, and `build_level_binary.sh` sends its message to `/dev/null`.
