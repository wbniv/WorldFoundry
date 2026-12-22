# Walden Ducks: a cove, a brood and a day's schedule

**Status: plan, 2026‑12‑23. Nothing here is built.** Builds on the [duck study](2026-12-23-walden-ducks-study.md) and the [duck models](2026-12-23-walden-duck-models.md).

## Context

Will, 2026‑12‑23: "add the ducks and black ducklings. give them schedules and movements. write plan to docs/plans and open in browser. implement. deploy. commit. push."

Today the four ducks exist as rigged models, proved in the desktop engine but in no level. There is no duckling model. And the [Walden Pond clock](2026-12-22-walden-pond.md) they were studied for is still a design: `wflevels/walden_pond/` does not exist, and another session has its plan open.

So there is no level to add them to. This plan builds one.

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
| Time | Fast day | Fast day, Local, Dawn, Day, Dusk, Night |
| Season | Summer | Summer, Local, Spring, Autumn, Winter |
| Ducklings | 7 | 0 to 12, live. Hidden ducklings are not posed |
| View | Tour | Tour, Wide, Brood, Wood ducks, Merganser |
| Paddle | On | On, Off. Off skips leg poses, to measure their cost |
| Wakes | On | On, Off |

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
| 3b | Cove, export, settings object, engine bindings, desktop run | T4 | Phases 0 to 3a |
| 4 | Clocks pack, APK | T3 | Phase 3 |
| 5 | Install and show on cast1, measure, restore the TV | Me | Phase 4 |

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

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [ ] **Tests.** Added or updated, then run where the project runs them (its container, its CI). Record the command and the counts.
- [ ] **Regression guard.** A fixed bug gets a test that fails before the fix and passes after.
- [ ] **Baseline failures.** Name any failure that already existed before the change, so nobody takes it for a new one.
- [ ] **Generated files fresh.** Run the generator's `--check` or rebuild from a clean tree. Any drift is recorded and its cause is either explained or filed.
- [ ] **Real target.** The change ran where it ships (device, browser, deployed host), not only in a simulation. Record the job or run IDs.
- [ ] **Before and after evidence.** Anything visible has saved captures from both sides, with their paths.
- [ ] **Shared state restored.** Anything changed for the test (settings, selections, a device's mode, test data) is put back and confirmed by reading it back.
- [ ] **Docs.** Every document that describes the changed behaviour is updated in the same change: HOWTO, README, CLAUDE.md, script headers.
- [ ] **TODO.** The item is moved to Done, or marked `[verify T<n>]`, and links this plan. Related items it settles are updated.
- [ ] **Commits.** Only your own files are staged (`git diff --cached` checked). List the commits and push.
- [ ] **Cleanup.** Worktrees, branches, scratch files and test builds are removed, or kept with a reason.

**Not verified:** filled in as the phases land.
