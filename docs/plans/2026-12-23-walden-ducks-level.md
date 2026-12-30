# Walden Ducks: a cove, a brood and a day's schedule

**Status: built, in the Clocks pack and shown on cast1, 2026‑12‑23.** Three launches on cast1 presented 29.97, 30.18 and 29.97 fps with the default seven ducklings. Twelve ducklings hold 30 fps there too, whistle included ([measured 2026‑12‑30](#twelve-ducklings-on-cast1)). Builds on the [duck study](2026-12-23-walden-ducks-study.md) and the [duck models](2026-12-23-walden-duck-models.md).

## Context

Will, 2026‑12‑23: "add the ducks and black ducklings. give them schedules and movements. write plan to docs/plans and open in browser. implement. deploy. commit. push."

The [Walden Pond clock](2026-12-22-walden-pond.md) was already implemented in the separate `walden-mirror-cove` worktree. Walden Ducks keeps its own chooser entry for the close-up tour and daily schedules. Both levels can use the same rigged birds.

## Decisions I have made for you

Say so if any of these is wrong. They are cheap to change now and dear later.

| Decision | Why | The other choice |
|---|---|---|
| **A small level of its own, `walden_ducks`.** One cove of the pond. Its duck code is written to be lifted into Walden Pond later. | The Walden level is not built and is another session's work in progress. | Wait for Walden Pond. Nothing could be deployed today. |
| **It ships at the end of the Clocks pack menu.** | The ducks keep the clock's time of day, and Walden Pond is a clock village. Launch by level id already works there. A new app would need a flavor, a Dream service and a coordinator entry before the TV could show it. | Its own screensaver app, like WF Crabs. |
| **It has no dial.** The Mirror Cove arch belongs to Walden Pond. | A second dial would be a second design. | Give the cove a clock face. |
| **Default Time is Fast day, default Season is Summer.** A whole day passes in four minutes. | At your local time and date, 01:40 in December, the true schedule is a frozen pond at night with no ducks. The first look on the TV has to show ducks. Local is one click away. | Default Local, as the other clocks do. |
| **The level is built four times life size.** | The engine's near plane is fixed at 1 m, so a life-size camera under about 0.6 m loses the water at the foot of the frame. At four times, the camera can come to 15 cm of life. It also keeps the 12 cm ducklings clear of the engine's small-triangle assertion. Corrected 2026‑12‑23: I first wrote that life-size ducks would be rejected for their small triangles. The engine check ran them life-size in a Debug build without that assertion. | Life size, with the camera kept high. |

## The cast

| Duck | Model | Count | Where |
|---|---|---|---|
| American black duck, hen | `BlackDuck`, built | 1 | Rushes and north shore |
| Black ducklings | `BlackDuckling`, **new** | 0 to 12, default 7 | In file behind the hen |
| Wood duck, drake and hen | `WoodDuckDrake`, `WoodDuckHen`, built | 1 pair | Under the wooded west bank |
| Common merganser, drake | `MerganserDrake`, built | 1 | Deep water, spring and autumn only |

**The duckling.** 12 cm long, at most 160 triangles, drawn from the poster's duckling outline the way the adults were. Four joints: `body`, `head`, `leg_l`, `leg_r`. That is 12 mailboxes. Its colours are still a guess, as the study says.

**The atlas grows to 1024 × 1024.** The four adults keep the top half. The duckling takes one 512 × 256 cell. The rest stays empty for top-view cells later.

## Movement

The engine's zForth cells and mailboxes are float32, not 16.16 fixed point, so the Forth computes in the same numbers as the Python.

Everything a duck does is a pure function of the clock sample. Nothing is remembered between ticks. A late start, a resume or a clock jump is right at once. This is the clock villages' standing rule.

All lengths and speeds below are life-size. The generator multiplies them by the level's scale.

| Movement | Rule | From |
|---|---|---|
| Cruise | 0.5 m/s along a closed route | Study: the speed free ducks choose |
| Top speed, adults | 0.7 m/s, used only in the dash | Study: the measured ceiling |
| Single file | Duckling *i* is where the hen was `(lead + i × 0.15 m)` of route ago. Lead is 0.35 m. | Study: one wavelength apart. Gompa's caravan does the same. |
| Fanning out | While the hen dabbles, each duckling drifts to its own slot in a loose arc behind her, and back into file as she leaves | Design |
| Straggler | Now and then the last duckling falls 0.6 m behind, then sprints at up to 1.7 m/s with its body raised | Study: duckling hydroplaning |
| Paddle | Legs alternate. Phase comes from distance travelled, not time. The push takes two thirds of the cycle. Adult stride 0.25 m, duckling 0.06 m. | Study for the shape. **The stride lengths are my tuning, not research.** |
| Heading | The route's tangent, by `atan2` | Real maths words, none hand-rolled |
| Dabble | Stop. Neck and head down. Every third stop, tip the body forward | Design |
| Dive, merganser | Pitch forward, sink, travel under water out of sight for about 30 s, surface elsewhere | Thoreau: "about forty pulse-beats" |
| Head | Slow turns of up to 0.04 turns. Neck leans forward with speed | Design |
| Roost | Brood out of sight in the rushes. Others drift asleep with the head turned back | Thoreau's sleeping bufflehead |

### On the hour: the whistle

Thoreau, 30 March 1859: "The locomotive-whistle makes every wild duck start." At minute 0 of every wall-clock hour, for 24 seconds:

```mermaid
sequenceDiagram
    participant C as Wall clock
    participant D as Director
    participant A as Adults
    participant K as Ducklings
    C->>D: minute 0, second 0
    D->>A: heads up, feet still
    D->>K: heads up, close to 0.10 m apart
    Note over A,K: 1.5 s frozen
    D->>A: dash east at 0.7 m/s
    D->>K: skim after the hen at up to 1.7 m/s
    Note over A,K: out for 7 s
    D->>A: ease back toward the route
    D->>K: open out to 0.15 m
    C->>D: second 24
    D->>A: schedule again
```

The dash is an offset added to the scheduled position. It starts and ends at zero, so there is no jump at either end. In Fast day it also fires once per loop, at the fast clock's 16:00.

## Schedule

[![The cove from above with every route, and the day's schedule](2026-12-23-walden-ducks-level/cove.png)](2026-12-23-walden-ducks-level/cove.html)

**By time of day.** This is design. The study found no measured daily timetable for these ducks. Dabbling ducks feeding at dawn and dusk and resting at midday is common knowledge, not a source.

| Local time | Brood | Wood ducks | Merganser |
|---|---|---|---|
| 21:00 to 04:30 | Roost in the rushes | Roost under the bank | Raft asleep |
| 04:30 to 08:30 | Shore feed: the short loop, with dabbling stops | Bank loop | Fishing dives |
| 08:30 to 11:00 | Loaf and preen off the rushes | Bank loop | Rest |
| 11:00 to 15:00 | Rest in the rushes | Rest | Rest |
| 15:00 to 18:00 | The crossing: the long loop, in file | Bank loop | Fishing dives |
| 18:00 to 21:00 | Shore feed | Bank loop | Rest |

**By season.** From the study's Massachusetts dates.

| Season | Dates | Who is on the water |
|---|---|---|
| Spring | 20 March to 14 May | Hen alone, wood duck pair, merganser |
| Summer | 15 May to 15 September | Hen with ducklings, wood duck pair |
| Autumn | 16 September to 30 November | All adults rafted in mid-pond, tacking. Merganser fishing. No ducklings |
| Winter | 1 December to 19 March | Ice. Nobody |

```mermaid
stateDiagram-v2
    [*] --> Roost
    Roost --> Feed: 04.30
    Feed --> Loaf: 08.30
    Loaf --> Rest: 11.00
    Rest --> Crossing: 15.00
    Crossing --> Feed2: 18.00
    Feed2 --> Roost: 21.00
    Feed --> Startled: minute 0
    Crossing --> Startled: minute 0
    Startled --> Feed: after 24 s
    Startled --> Crossing: after 24 s
```

The brood's day. A block change happens with the brood inside the rushes or at a shared point of two routes, so nobody teleports in view.

## Settled while building the timeline

Phase 2 had to make these readings of the rules above. They are in `timeline.py` and its tests.

| Rule | Reading | Why |
|---|---|---|
| Fast day: "a whole day passes in four minutes" | The four minutes are not shared evenly. From 21:00 the six blocks get 7, 51, 15, 7, 99 and 61 seconds. Night and the midday rest pass in 7 seconds each. | At an even rate the crossing would get 30 seconds, and its loop takes 69.5 seconds at 0.5 m/s. |
| The whistle in Fast day | The loop is phased so the fast clock's 16:00 falls on wall-clock minute 0 and every fourth minute after. The two whistles are one. | Two whistles seconds apart would look like a fault. |
| The dash | The schedule stands still during the dash and resumes over its last 2 seconds. Dashes shorten near the east edge. | Dash plus cruise would break the 0.7 m/s ceiling, and nobody may leave the room. |
| Dawn, Day, Dusk, Night | Each is a 240-second loop of one block. Day is the 16:00 crossing. | At noon the brood is hidden in the rushes. |
| Spring | The hen keeps the brood's schedule, alone. | — |
| Autumn | The merganser keeps its own water and schedule. The others raft. | — |
| Heading "by `atan2`" | Precomputed into the route tables. | Nothing to compute at run time. |

**Known limits of the timeline.** Ducklings 10 and 11 pass within 5 cm of each other while fanning out. In Local, the wood ducks jump at the midnights when autumn starts and ends. In Fast day with 12 ducklings, the last few are still swimming 4 seconds into the 7-second hidden blocks.

## Settings

A `waldenduckssettings` object, the pre-approved kind of engine addition. Defaults live in its `.oas` so Reset and launch agree.

| Setting | Default | Choices |
|---|---|---|
| Time of day | Local | Local, Dawn, Day, Dusk, Night |
| Fast day | On | On, Off. Applies while Time of day is Local |
| Season | Summer | Summer, Local, Spring, Autumn, Winter |
| Ducklings | 7 | 0 to 12, live. Hidden ducklings are not posed |
| Camera motion | Journey | Journey, Still, Brood, Wood ducks, Merganser |
| Paddle | On | On, Off. Off skips leg poses, to measure their cost |
| Wakes | On | On, Off |

The names changed on 2026‑12‑23 to meet the Clocks standard: Time became Time of day and Fast day, and View became Camera motion.

## The stage

One room. A cove 24 m by 16 m in life. One flat water face. A north shore with a clump of rushes, the nursery. A wooded bank on the west, where the railway is. Open deep water to the south-east. Faceted, vertex-coloured scenery in the manner of the Crabs shore, with no new scenery textures. The camera stands to the south, low over the water.

Wakes are a translucent V mesh behind each adult at Kelvin's 19.5°, following position and heading as the Lighthouse boats' do. Ducklings get none.

## How it is built

```mermaid
flowchart TD
    A["walden_duck_assets<br/>models, atlas, duckling"] --> G["walden_ducks/generate.py<br/>Blender: cove, 17 actors, camera"]
    T["walden_ducks/timeline.py<br/>routes, schedule, poses in Python"] --> D["walden_ducks/director.py<br/>writes the zForth"]
    T --> V["verify_walden_ducks_forth.py<br/>zForth VM against timeline.py"]
    D --> V
    G --> B["build.sh in the container<br/>levcomp, textile, iffcomp"]
    D --> B
    S["waldenduckssettings.oas<br/>engine settings object"] --> E["engine rebuild"]
    B --> R["desktop engine, headless<br/>frozen wall clock, captures"]
    E --> R
    R --> P["Clocks pack<br/>menu row, About, settings form"]
    P --> K["APK"]
    K --> C["cast1 through the coordinator"]
```

| File | What it holds |
|---|---|
| `wflevels/walden_duck_assets/` | The duckling, the 1024 × 1024 atlas, a triangle-area check |
| `wflevels/walden_ducks/timeline.py` | The single source for routes, blocks, seasons and every pose. Pure Python |
| `wflevels/walden_ducks/director.py` | Generates the Forth from the timeline's numbers. One pose word per rig, not per actor |
| `wflevels/walden_ducks/generate.py`, `cove.py` | The Blender scene and export |
| `wflevels/walden_ducks/build.sh` | Container build through `scripts/level-build.sh` |
| `wfsource/source/oas/waldenduckssettings.oas`, `wfsource/source/game/waldenduckssettings.{cc,hp}` | The settings object |
| `tests/test_walden_ducks_level.py`, `tests/verify_walden_ducks_forth.py` | The guards below |
| Clocks pack files | Menu row, About row, registry row, phone form, loading picture |

The loading picture is a drawing of the brood in file from the poster's art, never an engine capture.

## Phases

| Phase | Work | Tier | Needs |
|---|---|---|---|
| 0 | ~~Engine check of the four models~~ Done 2026‑12‑23: export, colours, headings and captures pass, see the [models plan](2026-12-23-walden-duck-models.md) | T4 | — |
| 1 | ~~Duckling model, bigger atlas, triangle-area check~~ Done 2026‑12‑23: `BlackDuckling`, 151 triangles, four joints; smallest triangle at four times life size is 81 mm²; the pale wedge on the adults' backs is fixed | T3 | — |
| 2 | ~~`timeline.py` and its tests~~ Done 2026‑12‑23: 66 tests | T3 | — |
| 3a | ~~Director Forth and the VM check~~ Done 2026‑12‑23: agrees with `timeline.py` to 0.006 mm, 0.000001 turns of heading and 0.00007 turns of joint over 12,133 samples; 19,645 bytes of dictionary | T4 | — |
| 3b | ~~Cove, export, settings object, engine bindings, desktop run~~ Done 2026‑12‑23: 12 engine tests pass, 192 positions match the timeline, see Phase 3b record below | T4 | — |
| 4 | ~~Clocks pack, APK~~ Done 2026‑12‑23: last row of the menu, standard clock settings, APK `4156984b` | T3 | — |
| 5 | ~~Install and show on cast1, measure~~ Done 2026‑12‑23: three launches at the 30 fps floor, see Phase 5 record | Me | — |

I review and commit each phase. Agents do not commit.

## Out of scope

- A dial, the Mirror Cove arch, the train itself, sound.
- Wood duck and merganser ducklings.
- Ducklings that grow through the summer.
- Top-view textures for the ducks' backs.
- Toes that fold on the return stroke, and opening wings.
- Moving any of this into `wflevels/walden_pond/`.

## Risks

- **Frame rate.** Sixteen posed actors is close to the 18 Crabs runs, and Crabs has no Cast1 figure on record. Desktop Debug managed 9.6 FPS at 15 poses. The floor on Cast1 is 30 FPS. If the level misses it, the first cuts are leg poses on ducklings, then a lower default brood. I will report the number either way.
- **A non-clock in the Clocks pack.** It may read as out of place in rotation. It can be left out of rotation and reached by its menu row.
- **Scale.** Everything is multiplied by one number. A missed multiplication shows as a duck in the wrong place, which the position tests catch.

## Verification

1. `timeline.py` holds the schedule: at each block's midpoint every duck is in the block's activity, in every season.
2. Single file: on the crossing, consecutive ducklings are 0.15 m apart along the route, to 1 cm, for every brood size from 0 to 12.
3. Speeds: no adult exceeds 0.7 m/s and no duckling 1.73 m/s at any sampled second of a day, including the whistle.
4. Continuity: sampled every tenth of a second across a day, no visible duck moves further than its top speed allows.
5. Bounds: every actor, shown or hidden, is inside the room at every sample.
6. The zForth agrees with `timeline.py`: position to 1 cm of life size, heading to 0.005 turns, joints to 0.002 turns, at 200 clock samples across all seasons.
7. Every triangle of every model, at the level's scale, is at least 30 mm².
8. The cooked level runs in the desktop engine in the container at four frozen clocks: 06:00, 12:30, 16:00 and 16:00:05 on the hour. Mailbox watches match the timeline. Captures saved.
9. The Ducklings setting at 0, 7 and 12 shows that many ducklings.
10. The APK installs on cast1 and the installed hash matches the built one.
11. Cast1 shows the level by its id. Three launches. Presented FPS recorded for each.
12. Cast1 is put back as it was found: screensaver selection read before and after.

### Checklist

- [x] **Steps recorded.** Steps 1 to 5 by `tests/test_walden_ducks_level.py` (66 passed), step 6 by `task test-walden-ducks-forth`, steps 7 to 9 by `task test-walden-ducks-engine`, steps 10 to 12 under Phase 5 record. The raw output is in the phase records below.
- [x] **Tests.** Four files in the container: level 66 passed, Forth 1 passed over 12,133 samples, engine 13 passed, shared Time of day 30 passed. I reran each myself. The pack suite ran in a subagent: 2 failed, 512 passed.
- [x] **Regression guard.** n/a — a new level. The test that reads the texture across each duck's back guards the pale wedge found in the engine check.
- [x] **Baseline failures.** `test_rosters_follow_the_manifests` (14 == 12) and the Off/On radio test on `balconysettings.oas` fail on a clean export of HEAD. The Clocks audit still fails for `gnome_cuckoo_village`, and the Levels audit for nine other levels.
- [x] **Generated files fresh.** The level, its pack files and 24 other clocks were rebuilt by `task build-clocks-apk`; the 24 are in their own commit.
- [x] **Real target.** cast1, jobs J‑c01a0d4fa352, J‑22dce077082f and J‑c00d03fa0fa7.
- [x] **Before and after evidence.** n/a for before — a new level. Engine captures in `wflevels/walden_ducks/review/`; device screenshots in the cast1 record.
- [ ] **Shared state restored.** Partly. I changed no setting on cast1, and its screensaver selection was read once, after the first job. I have no reading from before: my first query kept only its last lines. The installed Clocks APK changed to this build and is not restored; the other session reinstalls its own with each job.
- [x] **Docs.** Level README, asset README, this plan, the cast1 record, Taskfile descriptions.
- [x] **TODO.** Moved to Done, with one open item for the twelve-duckling measurement.
- [x] **Commits.** `d3546233f` plan, `679604131` engine check, `5dfadcdeb` timeline, `f860fac8f` duckling, `584a3ce43` Forth, `a39c5b0c7` level, `fbfac4855` pack, `1d0854499` rebuilt clocks, then this record. All pushed to `2026-new-level`.
- [x] **Cleanup.** No worktree. Agents' build output is under ignored `build/` directories. The frozen APK is kept at `~/tmp/walden-ducks/` while the level is under review.

**Not verified:** the other seasons and the pinned times of day on cast1; CPU time a frame with twelve ducklings; cast2, the phone and the web build; the 23 rebuilt clocks one by one (I checked Minute Machine's field numbers, and the pack's desktop check drew all 26). The ducklings' colours and the plumage are still drawn from descriptions, not photographs. Will has not reviewed the decisions table.


## Phase 3b record

2026‑12‑23. The cove, the sixteen ducks, the camera, the settings object and the engine test. Desktop engine only: no APK, no
device, no Clocks pack. How to build and run it, the actor map and the mailbox ranges are in
[the level's README](../../wflevels/walden_ducks/README.md).

```
task test-walden-ducks-engine
```

It builds the level and the dev engine (Debug with ASan) in their containers, runs
[the engine test](../../tests/test_walden_ducks_engine.py) and rewrites the captures. It exited 0.

**Step 7.** Every triangle of every model, at the level's scale, is at least 30 mm². Measured on the exported meshes.

```
smallest triangle of 25 meshes, 50748 triangles: 81.2 mm2 in merganserdrake.iff
```

PASS.

**Step 8.** The cooked level runs in the desktop engine at the four frozen clocks, and mailbox watches match the timeline. Eight
more moments cover the other seasons, Fast day and the held times. The limits are 1 cm of life and 0.005 turns. The same test
compares the camera, lights, sky, wakes and seasonal scenery with their Python references.

```
2026-07-01 06:00:00 {'Time': 1, 'Season': 1}: 16 ducks, 10 drawn; worst position 0.0001 cm of life (duckling6), heading 0.000014 turns (duckling4); dictionary 35537 of 131072 bytes
2026-07-01 12:30:00 {'Time': 1, 'Season': 1}: 16 ducks, 2 drawn; worst position 0.0000 cm of life (wood_drake), heading 0.000008 turns (wood_drake); dictionary 35537 of 131072 bytes
2026-07-01 16:00:00 {'Time': 1, 'Season': 1}: 16 ducks, 10 drawn; worst position 0.0001 cm of life (wood_hen), heading 0.000013 turns (duckling3); dictionary 35537 of 131072 bytes
2026-07-01 16:00:05 {'Time': 1, 'Season': 1}: 16 ducks, 10 drawn; worst position 0.0001 cm of life (wood_hen), heading 0.000000 turns (wood_hen); dictionary 35537 of 131072 bytes
2026-04-20 15:20:40 {'Time': 1, 'Season': 1, 'View': 4}: 16 ducks, 4 drawn; worst position 0.0001 cm of life (wood_drake), heading 0.000013 turns (wood_hen); dictionary 35537 of 131072 bytes
2026-10-20 10:10:10 {'Time': 1, 'Season': 1, 'View': 2}: 16 ducks, 4 drawn; worst position 0.0001 cm of life (wood_drake), heading 0.000014 turns (wood_hen); dictionary 35537 of 131072 bytes
2027-01-10 10:10:10 {'Time': 1, 'Season': 1}: 16 ducks, 0 drawn; worst position 0.0000 cm of life (wood_hen), heading 0.000000 turns (wood_hen); dictionary 35537 of 131072 bytes
2026-07-01 10:01:35 {}: 16 ducks, 10 drawn; worst position 0.0001 cm of life (duckling5), heading 0.000014 turns (duckling6); dictionary 35537 of 131072 bytes
2026-07-01 10:01:58 {'View': 2, 'Ducklings': 12}: 16 ducks, 15 drawn; worst position 0.0001 cm of life (duckling11), heading 0.000014 turns (hen); dictionary 35537 of 131072 bytes
2026-07-01 10:00:48 {'Season': 2}: 16 ducks, 3 drawn; worst position 0.0001 cm of life (merganser), heading 0.000013 turns (hen); dictionary 35537 of 131072 bytes
2026-07-01 10:00:33 {'Time': 4, 'View': 3}: 16 ducks, 10 drawn; worst position 0.0001 cm of life (duckling1), heading 0.000014 turns (duckling2); dictionary 35537 of 131072 bytes
2026-07-01 10:00:33 {'Time': 5, 'View': 1}: 16 ducks, 2 drawn; worst position 0.0000 cm of life (wood_hen), heading 0.000008 turns (wood_drake); dictionary 35537 of 131072 bytes
192 positions matched in 12 runs; worst 0.0001 cm of life (duckling11 at 10:01:58)
```

PASS. Captures: `wflevels/walden_ducks/review/`, 20 PNG files.

```
local-0600.png  2026-07-01T06:00:00 {'Time': 1}  10 ducks drawn  engine log trouble: []
local-1230.png  2026-07-01T12:30:00 {'Time': 1}  2 ducks drawn  engine log trouble: []
local-1600.png  2026-07-01T16:00:00 {'Time': 1}  10 ducks drawn  engine log trouble: []
local-160005.png  2026-07-01T16:00:05 {'Time': 1}  10 ducks drawn  engine log trouble: []
wide-day.png  2026-07-01T10:00:50 {'View': 1}  10 ducks drawn  engine log trouble: []
wide-dusk.png  2026-07-01T10:01:36 {'View': 1}  10 ducks drawn  engine log trouble: []
wide-night.png  2026-07-01T10:02:11 {'View': 1}  2 ducks drawn  engine log trouble: []
wide-dawn.png  2026-07-01T10:02:24 {'View': 1}  10 ducks drawn  engine log trouble: []
brood-crossing.png  2026-07-01T10:00:30 {'View': 2}  10 ducks drawn  engine log trouble: []
brood-twelve.png  2026-07-01T10:00:40 {'View': 2, 'Ducklings': 12}  15 ducks drawn  engine log trouble: []
brood-dabbling.png  2026-07-01T10:01:35 {'View': 2}  10 ducks drawn  engine log trouble: []
hen-tipping-up.png  2026-07-01T10:01:58 {'View': 2}  10 ducks drawn  engine log trouble: []
whistle-dash.png  2026-07-01T10:00:07 {'View': 2}  10 ducks drawn  engine log trouble: []
wood-ducks.png  2026-07-01T10:00:50 {'View': 3}  10 ducks drawn  engine log trouble: []
merganser-spring.png  2026-07-01T10:00:57 {'View': 4, 'Season': 2}  4 ducks drawn  engine log trouble: []
merganser-diving.png  2026-07-01T10:02:22 {'View': 4, 'Season': 2}  4 ducks drawn  engine log trouble: []
wide-spring.png  2026-07-01T10:00:50 {'View': 1, 'Season': 2}  3 ducks drawn  engine log trouble: []
autumn-raft.png  2026-07-01T10:00:50 {'View': 2, 'Season': 3}  3 ducks drawn  engine log trouble: []
wide-autumn.png  2026-07-01T10:00:50 {'View': 1, 'Season': 3}  3 ducks drawn  engine log trouble: []
winter.png  2026-07-01T10:00:50 {'Season': 4}  0 ducks drawn  engine log trouble: []
```

**Step 9.** The Ducklings setting at 0, 7 and 12 shows that many, in the visibility cells and counted as separate birds in the
picture.

```
ducklings asked for: seen in the picture {0: 0, 7: 7, 12: 12}
```

PASS. The whole file, with two whole-day runs (a Local summer day at 1800 times speed, a Fast day in spring):

```
12 passed in 169.13s (0:02:49)
```

**Frame rate, a record and not a gate.** `drive.py rate 3` on this PC in the container, software rendering, while other
sessions were also using the CPU. Paddle makes no difference larger than the spread between runs.

```
Release, 1280x720, llvmpipe, 12 ducklings, Paddle on : 45.1 frames a second over 15.1 s (43.9, 44.6, 46.9)
Release, 1280x720, llvmpipe, 12 ducklings, Paddle off: 43.4 frames a second over 15.0 s (43.9, 42.6, 43.6)
Release, 1280x720, llvmpipe, 12 ducklings, Paddle on : 42.7 frames a second over 15.0 s (40.0, 42.6, 45.5)
Debug with ASan (wf-game-dev), 1280x720, llvmpipe, 12 ducklings, Paddle on : 9.8 frames a second over 15.2 s (12.0, 9.3, 8.2)
Debug with ASan (wf-game-dev), 1280x720, llvmpipe, 12 ducklings, Paddle off: 11.8 frames a second over 15.1 s (11.7, 11.6, 11.9)
Debug with ASan (wf-game-dev), 1280x720, llvmpipe, 12 ducklings, Paddle on : 11.8 frames a second over 15.1 s (11.5, 11.8, 12.3)
```

The Release engine's own profile, Paddle on:

```
frame-profile: director frames=218 mean=1.0177 p50=0.8986 p95=1.3502 max=1.4180 cpu-ms
frame-profile: render frames=218 mean=7.6752 p50=6.9247 p95=10.3676 max=10.9748 cpu-ms
frame-profile: animation frames=218 mean=0.1202 p50=0.1036 p95=0.1715 max=0.1983 cpu-ms
frame-profile: total frames=218 mean=8.7657 p50=7.9123 p95=11.7411 max=12.4624 cpu-ms
```

This says nothing about Cast1's GPU or its CPU.

**Neighbouring tests.** `task test-walden-ducks-forth`: `1 passed in 41.20s`. The level, settings registry, audit and schema tests:

```
FAILED tests/test_global_level_settings.py::test_no_settings_holder_declares_an_on_off_setting_as_off_on_radio_buttons
FAILED tests/test_level_settings_registry.py::test_every_asset_offers_its_holders_fields_with_the_oad_ranges_and_defaults
FAILED tests/test_audit_level_settings.py::test_rosters_follow_the_manifests
3 failed, 259 passed in 261.18s (0:04:21)
```

The three failures are older than this change. The balcony and roster failures also occur on a clean export of `584a3ce43`. The
third compares a Minute Machine phone asset last changed on 2026‑12‑14 with field numbers that `6671e338a` moved by three on
2026‑12‑22. The header generator's oracle (`cargo test --no-fail-fast --manifest-path wftools/oas2oad-rs/Cargo.toml`):

```
test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
test ht_and_objects_match_golden ... ok
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.67s
test prep_eval_arithmetic ... ok
test every_oas_matches_golden_oad ... FAILED
  beechsettings: produced 271442 bytes, golden is 271442 bytes
  levelrendersettings: produced 234167 bytes, golden is 234167 bytes
test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.68s
test steps_written_into_union_bytes_201_to_208 ... ok
test steps_refuse_a_number_field ... ok
test steps_refuse_a_negative_step ... ok
test steps_refuse_a_radio_button_field ... ok
test steps_refuse_a_step_larger_than_the_range ... ok
test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.07s
```

Those two `.oad` files are identical to `584a3ce43`. `waldenduckssettings.oad` and the `objects.*` files reproduce.

### What differs from the plan above

- **Scenery is lit flat colour, not vertex colour.** The exporter takes vertex colours only on unlit materials, and an unlit
  wood would stay bright at night. The three sky domes are the unlit exception.
- **Light and sky** are the clock villages' shared module, as a private copy with later hours: dawn 04:45, dusk 19:00.
- **The pond is one triangle**, so that the engine always draws wakes and glints after it.
- **A follow shot whose bird is away shows the wide view**, so Merganser in summer is a wide shot.

### Left to improve

- The bank's shade on the water has hard triangular edges close up, most visible at 06:00 beside the rushes.
- In the wide view the ducks are small and the lower half of the picture is plain water.
- At 06:00 the brood is still inside the rushes, so its shot shows mostly reeds. At 12:30 it is hidden, as scheduled.
- The settings sheet has an About page, but the level has no About card yet.

## Phase 4 record, 2026‑12‑23

The level is the last row of the Clocks pack (index 25). It stays in the rotation: the pack has no supported way to leave one
level out. The About card has no text field, so its sentences are in its picture.

A first pack skipped the task's rebuild of the other clocks and was withdrawn. Commit `6671e338a` moved every settings field
number by 3, and the clocks' scripts hold those numbers, so 23 committed clocks no longer matched the engine. The task's rebuild
fixes that, and is why 24 existing clocks' built files changed.

`ANDROID_HOME=/home/will/android-sdk-local task build-clocks-apk`

```
BUILD SUCCESSFUL in 13s
54 actionable tasks: 10 executed, 44 up-to-date
verified clocks launcher manifest, adaptive layers and WF badges
verified clocks APK bundle, roster and loading art (55 entries), level bundles stored: android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk
  4662008  1981-01-01 01:01   lib/arm64-v8a/libwf_dream.so
  3705388  1981-01-01 01:01   lib/armeabi-v7a/libwf_dream.so
rc=0
d9ebe1454f539c60165d95ac5da9ad077a9ad0873911e00b7b1fc0fd40939551  /home/will/tmp/walden-ducks/clocks-walden-ducks-d9ebe145.apk
355088347 bytes
```

Desktop, the assembled `clocks-cd.iff` in the dev engine under Xvfb: menu, start by index, held A, then a start of every clock.

```
level-menu: showing 26 entries ("WF Clocks"), cursor on 0
level-menu: cursor on 25 (Walden Ducks)
level-menu: LEVEL_TO_RUN=25 (Walden Ducks)
level-menu: level 25 starts
menu run trouble: []
started by id walden_ducks = index 25
by-id run trouble: []
desk rc=0
26 of 26 drew without trouble
```

The sheet showed Time, Season and Ducklings (Ducks), View, Paddle and Wakes (Cove), Display, and About with its picture.

`python3 scripts/audit-level-settings.py --roster clocks --strict`, then `--roster levels --strict`, then `python3 scripts/clock_rotation.py`

```
walden_ducks               WaldenDucksSettings    yes      yes      yes      yes      yes      yes      yes      MISSING  MISSING  hold A + phone

26 levels audited, 2 without every setting their pack requires
rc=1
53 levels audited, 9 without the global settings, 2 exempt
rc=1
Verified rotation defaults for 26 clocks and their standalone timers
rc=0
```

`scripts/in-linux-container.sh python3 -m pytest -q -rs -p no:cacheprovider` with these files:

```
tests/test_audit_clock_settings.py tests/test_audit_level_settings.py tests/test_clock_about.py tests/test_clock_dependencies.py tests/test_clock_players_anchored.py tests/test_clock_time_of_day.py tests/test_clocks_bundle.py tests/test_clocks_phone_touch.py tests/test_clocks_screensaver_catalog.py tests/test_dream_host_vram.py tests/test_global_level_settings.py tests/test_level_settings_registry.py tests/test_loading_art.py tests/test_rotation_timer.py tests/test_schema_view.py tests/test_screensaver_apk_assets.py tests/test_tv_picker.py tests/test_launcher_parity.py tests/test_dream_process_manifest.py tests/test_incremental_clocks.py tests/test_walden_ducks_level.py tests/test_gnome_cuckoo_village.py
______________________ test_rosters_follow_the_manifests _______________________
E       AssertionError: assert (14 == 12)
E           AssertionError: balconysettings.oas: declare it as a checkbox (see global_settings.inc)
2 failed, 511 passed in 373.49s (0:06:13)
```

Both failures repeat with the same assertions on a clean export of `a39c5b0c7`. `tests/test_walden_ducks_engine.py`, run before the
final pack:

```
12 passed in 222.34s (0:03:42)
```

The shared "Time of day" test skips this level (`WAITING` in `tests/test_clock_time_of_day.py`), and the audit marks it
MISSING, because its own setting is called Time and starts at Fast day. That is a decision still to confirm.

## Phase 4 follow-up record, 2026‑12‑23

The settings now use the Clocks standard's names, so the level passes the Clocks audit and the shared Time of day test without a
skip. This replaces the open question at the end of the record above, and its APK. The director and timeline are unchanged:
`stage.py` maps the new fields onto `wd-in-time` and `wd-in-view`. The 20 review captures came out byte-identical.

`task test-walden-ducks-forth`, then `task test-walden-ducks-engine`

```
1 passed in 42.04s
13 passed in 167.51s (0:02:47)
```

`python3 scripts/audit-level-settings.py --roster clocks --strict`, then `--roster levels --strict`

```
gnome_cuckoo_village       BeechSettings          yes      yes      yes      yes      yes      yes      MISSING  MISSING  yes      hold A + phone
walden_ducks               WaldenDucksSettings    yes      yes      yes      yes      yes      yes      yes      yes      yes      hold A + phone
26 levels audited, 1 without every setting their pack requires
rc=1
walden_ducks                             yes
53 levels audited, 9 without the global settings, 2 exempt
rc=1
```

The pack tests listed above, again; the two failures are the same two:

```
2 failed, 512 passed in 412.37s (0:06:52)
```

`ANDROID_HOME=/home/will/android-sdk-local task build-clocks-apk`

```
BUILD SUCCESSFUL in 1m 22s
verified clocks launcher manifest, adaptive layers and WF badges
verified clocks APK bundle, roster and loading art (55 entries), level bundles stored: android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk
rc=0
4156984ba823c053c16129f9b1d99eb101280d2c3f9cd39c8b2256dea9334d2b  /home/will/tmp/walden-ducks/clocks-walden-ducks-4156984b.apk
355090439 bytes
```

## Phase 5 record

Run by me through the coordinator, 2026‑12‑23. Full record: [walden-ducks-cast1-2026-12-23](../diagnostics/walden-ducks-cast1-2026-12-23/README.md).

10. The APK installs on cast1 and the installed hash matches the built one.

```
$ WF_CC_INTENT='{"extras":{"org.worldfoundry.screensaver.LEVEL":"walden_ducks"}}' task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=/home/will/tmp/walden-ducks/clocks-walden-ducks-4156984b.apk LARGE_APK=355090439 ASYNC=true
Accepted J-c01a0d4fa352: queued; profile — waiting: device busy with J-749722a237d0 · profile · codex:WorldFoundry-wbniv:7d6d273a
$ cat J-c01a0d4fa352/apk-installations.json
[{"input": "4156984ba823c053c16129f9b1d99eb101280d2c3f9cd39c8b2256dea9334d2b.apk", "package": "org.worldfoundry.game.clocks", "before_sha256": "915a683e09be2025e1f08b6e1a521eb20d84e7986c4289f3e8c0a0dca0949491", "action": "install", "reason": "different-hash", "variant": null, "status": "verified", ..., "installed_sha256": "4156984ba823c053c16129f9b1d99eb101280d2c3f9cd39c8b2256dea9334d2b", ...}]
```

**PASS** — installed and verified by hash.

11. Cast1 shows the level by its id. Three launches. Presented FPS recorded for each.

```
J-c01a0d4fa352 fps 29.97 p50 33.37 ms worst 33.37 ms frames 362 | install install different-hash verified before 915a683e after 4156984b | PSS kB 119282
J-22dce077082f fps 30.18 p50 33.37 ms worst 33.37 ms frames 365 | install install different-hash verified before ce450497 after 4156984b | PSS kB 121178
J-c00d03fa0fa7 fps 29.97 p50 33.37 ms worst 33.37 ms frames 368 | install reuse exact-match verified before 4156984b after 4156984b | PSS kB 122055
```

**PASS** — at the floor. Every frame took two refreshes. Each screenshot shows the level. The engine's own timing puts update plus render at about 31 ms of the 33.4 ms budget, with the Forth director at 5.3 to 6.4 ms, so the margin is thin.

12. Cast1 is put back as it was found: screensaver selection read before and after.

```
$ task chromecast:screensaver-list DEVICE=chromecast-test-01      # J-6fcdedd09827, after the first job
  "selected_component": "org.worldfoundry.game.clocks/org.worldfoundry.screensaver.ClocksDreamService",
  "enabled": "1",
  "activate_on_sleep": "1",
  "idle_timeout_ms": 600000,
  "sleep_timeout_ms": -1,
  "stay_on_while_plugged_in": 0,
```

**NOT MET as written.** I changed no setting, and this one reading shows the Clocks pack selected. But there is no reading from before the first job, because my first query was piped through `tail` and kept only its end. The installed APK is this build, not the one found.

## Twelve ducklings on cast1

2026‑12‑30, the installed Clocks pack `466f4a05`, 1080p at 59.94 Hz. Fast day on, Journey camera, Wakes on. The fast day
repeats every four minutes and has one whistle in it, in its first 24 seconds, so a 240-second run covers everything.

| Paddle | Job | Length | Presented | Slowest frame | Frames over 33.4 ms | Whistle |
|---|---|---|---|---|---|---|
| on | J‑b7487b7d8924 | 240 s | 30.53 fps | 50.1 ms | 1 of 7,331 | 29.97 fps, slowest 33.4 ms |
| on | J‑3da62140db9b | 60 s | 30.68 fps | 33.4 ms | 0 | 29.97 fps, slowest 33.4 ms |
| on | J‑361b93ee3424 | 60 s | 30.47 fps | 33.4 ms | 0 | outside the run |
| off | J‑7c7356307ad4 | 240 s | 30.49 fps | 50.0 ms | 2 of 7,316 | 29.97 fps, slowest 33.4 ms |
| off | J‑38471fc39a72 | 60 s | 30.24 fps | 33.4 ms | 0 | outside the run |
| off | J‑0d65f342b60d | 60 s | 30.46 fps | 33.4 ms | 0 | 29.97 fps over the last 15 s of it |

**PASS.** Twelve ducklings hold 30 fps with Paddle on and off, so the director's cost stays as it is. No ten-second
stretch of the loop fell below 30. The screenshot of J‑3da62140db9b shows all twelve in line behind the hen.

CPU time a frame was not measured: this pack does not write the engine's profile lines for the level. Paddle and
Ducklings were put back to on and 7.

## After the capture review

Will asked to see the brood-crossing capture on 2026‑12‑23. Looking at it again, I reported three faults. Two were
faults and are fixed. The third was not one.

| What I reported | What it was | What changed |
|---|---|---|
| The hen's wake is a row of large pale shards | True. The crests grew fatter with distance, and the low Brood camera is close to the near arm. The first crest also touched the hull and read as a leg stub. | `cove.wake()`: the arms start 8 cm further aft, and each crest is longer and thinner than the one before. The arms still lie at 19.5°. |
| The purple wing patch is a flat rectangle | True. The drawing was a plain parallelogram. | `art.py` draws it as a curved sliver with a sheen, feather shafts and a dark bar at each end, under the wing's feather edges. The poster, the textures, the atlas and the level's title pictures are rebuilt from it. |
| Her legs show "as if the water were not there" | **Wrong.** The water is 74 % opaque on purpose, so the paddling shows, and the feet in the capture are tinted by it. | Nothing. |

I also wrote that the far arm of the wake "sits off her track". It does not: both arms meet 17 cm ahead of her middle,
and the low camera flattens the far one.

```
$ task poster-ducks
{'pages': 1, 'page_mm': [420.2, 297.01], 'margin_mm': [10.2, 7.8, 10.9, 7.3], 'sources': 12, 'facts': 19}
$ task walden-ducks            # exit 0; models.json unchanged
$ task walden-ducks-engine
9 passed in 345.70s (0:05:45)
$ task test-walden-ducks-engine
224 positions matched in 14 runs; worst 0.0002 cm of life (duckling3 at 10:00:33)
13 passed in 164.45s (0:02:44)
```

On cast1 (job J‑19b75200601b, one launch, Journey camera):

```
install: different-hash, verified; before ae2f1cfa (another session's build), after ef4de472
fps 32.41, p50 33.37 ms, worst 33.37 ms, 398 frames in 12.28 s
```

The screenshot shows the level with the brood in line. The Journey camera was too far off to judge the wake or the
wing patch on the TV.

**Not verified:** the new wake and wing patch seen close on cast1 (Brood camera); more than one launch of this build.
The review sheet's 256 colours turn the black duck's violet patch blue-grey; the texture itself is violet.
