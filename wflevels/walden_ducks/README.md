# Walden Ducks

A pond cove with a black duck hen and her file of ducklings, a pair of wood ducks and a common merganser. They keep a
day's schedule: feed, loaf, preen, sleep, and a hurried crossing on the hour. The design and the reasons are in
[the plan](../../docs/plans/2026-12-23-walden-ducks-level.md); the models are in
[walden_duck_assets](../walden_duck_assets/).

Everything is authored in metres of life and multiplied by 4 (`timeline.SCALE`), ducks and scenery alike.

## Build and run

| Command | What it does |
|---|---|
| `task build-walden-ducks` | Cooks the level in the Blender container to `build/walden-ducks-level/walden_ducks-standalone.iff` |
| `task walden-ducks-level` | Builds it, then opens it on this desktop. Hold the space bar for the settings |
| `task test-walden-ducks-engine` | Builds the level and the dev engine, runs [the engine test](../../tests/test_walden_ducks_engine.py) headless, rewrites `review/*.png` |
| `task test-walden-ducks-forth` | Compares the zForth director with `timeline.py` without the engine |

The engine must know the `WaldenDucksSettings` type and its fields, so rebuild the engine when the type changes.
`build/walden-ducks/` belongs to the models' own review level (`task walden-ducks-engine`), which has the same level name.

`WF_WALL_CLOCK=2026-07-01T16:00:05+00:00@0` freezes the clock, and `"--property=WaldenDucksSettings.Camera motion=2"` starts with a
setting changed.

## In the Clocks pack

The level is the last row of [clocks-menu.manifest](../clocks-menu.manifest), id `walden_ducks`. It is a study of the
Walden Pond clock's cast and has no dial. The pack has no way to keep one level out of the rotation, so it takes its turn.

| Part | Where |
|---|---|
| Packed level | `wflevels/walden_ducks-standalone.iff`, written by `build.sh`, which also copies it to `build/walden-ducks-level/` |
| Loading picture and About picture | `art/loading.png`, `art/about.png`, drawn by `pictures.py` from the poster's [art.py](../../docs/reference/duck-poster/art.py) |
| About card | `about.py`. The card has no text field, so its sentences are in the picture |
| Phone and TV settings | `walden-ducks-settings.json` in the Clocks assets, made by the build from the cooked level |

`bash scripts/clocks-levels.sh update walden_ducks` rebuilds this level and the bundle. `task build-clocks-apk` builds the
pack, and first rebuilds every clock whose inputs changed. Do not skip that step: the clocks' scripts hold settings field
numbers, which move when a shared `.oas` file gains a field.

## Files

| File | Holds |
|---|---|
| `timeline.py` | The schedule, routes and poses as a pure function of the clock. The reference for everything else |
| `director.py` | Writes the same thing as zForth |
| `stage.py` | The rest of the level's Forth: engine bindings, camera, wakes, sky, lights, seasons. Its `camera()` is the Python reference |
| `cove.py` | The geometry of the cove, the water and the wake |
| `generate.py` | The Blender scene and the export. Writes `actor-map.json` beside the level |
| `drive.py` | Runs the cooked level headless: `captures [name ...]` and `rate [windows]` |
| `review/` | The captures, 1280 × 720 |

## Settings

Declared in [waldenduckssettings.oas](../../wfsource/source/oas/waldenduckssettings.oas).

| Setting | Choices | Default |
|---|---|---|
| Time of day | Local, Dawn, Day, Dusk, Night. The Clocks standard's field; Dawn to Night hold that part of the day | Local |
| Fast day | Off, On. While Time of day is Local, runs 24 hours in 4 minutes; Off keeps the real time | On |
| Season | Summer, Local, Spring, Autumn, Winter | Summer |
| Ducklings | 0 to 12 | 7 |
| Camera motion | Journey (visits everyone in turn), Still (the wide view), Brood, Wood ducks, Merganser | Journey |
| Paddle | Off, On | On |
| Wakes | Off, On | On |

A follow shot whose bird is away (the merganser in summer, everyone in winter) shows the wide view.

## Actors

The engine index is the actor's place in the level. `generate.py` checks that the ducks and the wakes are unbroken runs.

| Index | Actor |
|---|---|
| 1–6 | Level, Room, Director, Player, Camera, LookAt |
| 7–11 | cs_wide, Ambient, Sun, Background, WaldenDucksSettings |
| 12–16 | Land, Snow, Boulders, Trunks, FarShore |
| 17–23 | LeavesSpring, LeavesSummer, LeavesAutumn, Rushes, RushesDry, Pads, Ice |
| 24–27 | Pond, Shade, Glints0, Glints1 |
| 28–30 | SkyNight, SkyDay, SkyWarm |
| 31–34 | Wake0 to Wake3: hen, wood duck drake, wood duck hen, merganser |
| 35 | Hen |
| 36–47 | Duckling0 to Duckling11, one shared mesh |
| 48–50 | WoodDrake, WoodHen, Merganser |

## Mailboxes

| Range | Use |
|---|---|
| 1000–1149 | The director: poses, beat, settings. See `director.py` |
| 1150–1165 | Whether each duck is drawn, in `timeline.ACTORS` order |
| 1166–1169 | Whether each adult's wake is drawn |
| 1170–1172 | Night, day and warm sky domes |
| 1173–1179 | The season's scenery |
| 1180–1182 | Second of the day shown, daylight, warmth |
| 1190–1199 | Scratch |
| 1200–1215 | Each adult's x, y, heading and drawn, for the follow shots |
| 1220–1237 | The camera's two shots and the mix of them; 1232 is the eye, 1235 the aim |
| 1240 | Poses `deform-block` has refused. 0 is right |
| 1241 | Dictionary bytes in use, of 131072 |
| 1242 | Ticks run, up to 1000 |

## Things to know before changing it

- **The pond is one triangle** whose middle is far to the north. The engine draws see-through faces farthest middle first,
  so wakes, glints and shade always land on top of the water. Cutting the water into pieces breaks that.
- **Scenery is lit flat colour, one material a colour.** The exporter takes vertex colours only on unlit materials, and an
  unlit wood would not get dark at night. The sky domes are the unlit exception.
- **Winter has its own ground.** Snow and ice replace the land and the open water together.
- **Light and sky are the clock villages'** [day_night.py](../../docs/howto/cuckoo-clock-village/day-night-and-sky/day_night.py),
  loaded as a private copy with later hours: dawn 04:45, dusk 19:00, 90 minutes each.
- **The camera is written in one step** from cells 1232 to 1237. It never looks straight down, which the engine asserts on.

## On cast1

Three launches on 2026‑12‑23 presented 29.97, 30.18 and 29.97 fps with the default seven ducklings, every frame two refreshes. Update plus render took about 31 ms of main-thread CPU a frame, of which the Forth director took 5.3 to 6.4 ms. Twelve ducklings hold the same 30 fps, over a full four-minute loop with the whistle (2026‑12‑30). See the [cast1 record](../../docs/diagnostics/walden-ducks-cast1-2026-12-23/README.md).
