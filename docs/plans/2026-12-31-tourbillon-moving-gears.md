# Tourbillon: the gears move

**Status:** Done, 2026‑12‑31. The new pack `71c9ec02` is on cast1 at 30 fps. · **Asked:** "we want those gears to move, too!!!", and a darker Night: "probably. i suppose so"

## Context

Seven small gears stand behind the [Triple-axis Tourbillon](../../wflevels/triple_axis_tourbillon/README.md)'s balance wheel, the wheel at the centre that swings back and forth. They had two faults, both found by Will on 2026‑12‑31:

- **They never turned.** Their teeth have meshed since 2026‑12‑27, but they only rode round with the innermost ring.
- **They stood too far away.** An earlier layout put each gear at its own depth and needed the room. When they moved into one plane, that plane stayed in the middle of the old space.

Separately, the clock stopped getting darker at Night when [One lamp became its default](2026-12-25-tourbillon-runtime-lighting.md#phase-6-the-mix-ships): only the sky and the room light dimmed.

## The gears move in

![The stack seen edge-on, before and now](2026-12-31-tourbillon-moving-gears/gap.svg)

The gap falls from 0.41 to 0.12 units; the balance wheel's radius is 0.95. What limits it is the ruby at the balance wheel's centre, which reaches 0.09 back.

![The engine's pictures: before, now, and a second later](2026-12-31-tourbillon-moving-gears/gears.png)

## The gears turn

The middle gear is now fixed to the balance wheel and swings with it. The six round it sit on their own axles and rock the other way, each by its own number of teeth.

![The gear train from the front, with the turn of each gear](2026-12-31-tourbillon-moving-gears/train.svg)

What carries what:

```mermaid
flowchart TD
    P["Pedestal arms"] -->|"60 s a turn"| O["Outer ring"]
    O -->|"120 s"| M["Middle ring"]
    M -->|"180 s"| I["Innermost ring"]
    I -->|"swings 25° each way, every 2 s"| W["Balance wheel<br/>+ middle gear, 24 teeth"]
    I -->|"fixed"| B["Bar and arms"]
    B -->|"six axles"| G["Six outer gears<br/>20, 16 and 14 teeth"]
    W -.->|"teeth: the other way"| G
```

Each outer gear is an actor of its own, because each needs its own angle. The level's script works out both its place and its angle on every frame:

```mermaid
flowchart TD
    T["Wall clock's second"] --> R["Turns of the three rings"]
    T --> S["Swing of the balance wheel"]
    R --> Q["Innermost ring's rotation"]
    S --> A["Balance wheel and middle gear:<br/>that rotation, then the swing"]
    Q --> A
    S -->|"times -24 / its teeth"| K["Each outer gear's angle:<br/>that rotation, then its own turn"]
    Q --> K
    Q --> X["Each outer gear's place:<br/>its axle, carried round by the ring"]
```

![Face-on, at the two ends of a swing](2026-12-31-tourbillon-moving-gears/face.png)

## The lamps dim at Night

A new row on the Lighting sheet, **Night lamps**, sets how much of the lamps is left at Night. It opens at 45%. At 100% the clock is as bright as it was; As painted keeps the night it always had.

![How strong the lamps are through the day](2026-12-31-tourbillon-moving-gears/night.svg)

![Day, Night before, and Night now](2026-12-31-tourbillon-moving-gears/night.png)

Follow the day, one of the Movement choices, had a night of its own at the same 45%. It now uses this row, so the two do not dim the lamp twice.

## Critical files

| File | What changed |
|---|---|
| [`joints.py`](../../wflevels/triple_axis_tourbillon/joints.py) | The new distances, the middle gear on the balance wheel, the six gears as parts, their ratios and places |
| [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py) | Six more actors, last so no older one's number changes, and the script words that turn and place them |
| [`lighting.py`](../../wflevels/triple_axis_tourbillon/lighting.py), [`tourbillonsettings.oas`](../../wfsource/source/oas/tourbillonsettings.oas) | Night lamps |
| [`diagrams.py`](2026-12-31-tourbillon-moving-gears/diagrams.py) | Draws this page's three diagrams from the clock's own measurements |

## Out of scope

The three large gears on the pedestal stay still. They lie on one axle and mesh with nothing.

## Verification

```mermaid
flowchart LR
    D["Desktop checks<br/>steps 1 to 5"] --> P["New Clocks pack"]
    P --> S["Small pack first,<br/>cast1 is short of room"]
    S --> C["Three timed launches<br/>step 6"]
    C -->|"30 fps or close"| K["Pack stays on<br/>step 7"]
    C -->|"slower"| B["Old pack back;<br/>make the gears cheaper"]
```

1. **The teeth mesh at every moment of the swing:** in the pictures themselves, no two gears overlap at twelve points of a tooth's turn, and nothing collides or shares a plane (`tests/test_tourbillon_joints.py`).
    ```
    $ python3 -m pytest -q tests/test_tourbillon_joints.py
    36 passed in 72.40s (0:01:12)
    ```

    **PASS.**

2. **The script writes what the model says:** each gear's angle and place, at nine times of day, in the engine's own script VM (same file).
    ```
    (the same run: test_director_writes_the_model_angles)
    ```

    **PASS.**

3. **Night lamps:** every lamp at 45% at Night, whole by Day, Dawn and Dusk; As painted untouched (`tests/test_tourbillon_lamps.py`).
    ```
    $ python3 -m pytest -q tests/test_tourbillon_lamps.py tests/test_tourbillon_sky.py tests/test_tourbillon_textures.py tests/test_triple_axis_tourbillon.py tests/test_standing_form.py tests/test_taskfile_includes.py
    30 passed in 79.33s (0:01:19)
    ```

    **PASS.**

4. **The engine draws it:** `capture_pc.py` compares the running level's actors with the model.
    ```
    $ capture_pc.py 10:08:22; capture_pc.py 12:00:00; capture_pc.py 10:07:19.5
    verified 10:08:22 {(6, 3011): 4.0128, (6, 3010): 0.0, (6, 30
    verified 12:00:00 {(6, 3011): 3.3, (6, 3010): 0.0, (6, 3009)
    verified 10:07:19.5 {(6, 3011): 3.994869, (6, 3010): 0.0, (6
    ```

    **PASS.**

5. **Every Lighting row still changes the picture**, Night lamps included (`settings_pc.py lighting`).
    ```
    $ python3 settings_pc.py lighting
    PASS: all 45 change the picture
    ```

    **PASS.**

6. **cast1, from the full Clocks pack:** three launches, mean and slowest 20 seconds, 30 fps or close to it.
    ```
    triple_axis_tourbillon J-6f653bb55547 71c9ec02 mean 30.0 slowest20 29.95 at 26 | [30.0, 30.0, 30.4, 29.9, 30.0, 30.0]
    triple_axis_tourbillon J-d80e586dc5bf 71c9ec02 mean 30.0 slowest20 29.95 at 14 | [30.0, 30.0, 30.0, 29.9, 30.0, 30.0]
    triple_axis_tourbillon J-b71cd514fcac 71c9ec02 mean 30.0 slowest20 29.95 at 14 | [30.0, 30.0, 30.0, 29.9, 30.0, 30.0]
    ```

    **PASS.**

7. **After installing:** the installed hash matches the new pack, and all other saved settings are as before.
    ```
    422 423
    DIFF {'triple-axis-tourbillon.night-lamps': (None, ['"45"', '"45"'])}
    ```

    **PASS.**


### Checklist

- [x] **Tests.** Steps 1 to 5; the `task md` include has a test that fails on the old line.
- [x] **Baseline failures.** Two in `test_clock_dependencies.py`, for Iceland and Mirror Cove files this partial checkout leaves out.
- [x] **Generated files.** The level, its schema and the phone settings are rebuilt.
- [x] **Real target.** Three launches on cast1 from the full pack.
- [x] **Evidence.** Under each step; the pictures are above.
- [x] **Shared state restored.** cast1 keeps the new pack; Clocks on Random, changing every minute, after 1 minute idle, as before.
- [x] **Docs.** Level README and the ring joints plan.
- [x] **TODO.** In Done.
- [x] **Commits.** `1feff4f71`, `b09b1a971`, and the one that records steps 6 and 7.
- [x] **Cleanup.** Worktree, branch and scratch builds removed.

**Not verified:** the gears on the web and on Apple Metal; whether their small teeth shimmer on the TV itself; cast1’s frame rate with ring shadows or three lamps on; how Night looks to Will.
