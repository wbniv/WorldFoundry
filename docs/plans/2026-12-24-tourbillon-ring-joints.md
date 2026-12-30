# Connect the Triple-axis Tourbillon's rings

**Status:** built 2026‑12‑24 and checked in the desktop engine and on cast1; and passed by you on the TV. · **Asked:** "i don't think all the rings are connected at their connection points correctly"

## What is wrong

None of the rings is mounted on the one outside it. The numbers are measured on the model that [the generator](../../wflevels/triple_axis_tourbillon/generate.py) builds.

| Part | Today |
|---|---|
| Outer ring | Turns about a **vertical** axis but is held by two **side** posts. Their bearings hold nothing, and the ring passes through the posts every minute. |
| Middle ring | Its turning axis is at right angles to the outer ring, so its pivots are 3.75 units from the nearest point of it. No pins. |
| Inner ring | Its axis does meet the middle ring, but there are only bare bars that overshoot the pivot. |
| Balance | Nothing holds it. It also nods about an axis in its own plane instead of swinging about its centre. |
| Small wheels and three tilted rings | They float round the centre and touch nothing. |

The [original plan](2026-11-24-triple-axis-tourbillon.md) asked for cages on perpendicular axes but never said the parts had to touch. Its checks compared the engine with the model, so a wrong model passed.

**So it does not happen again:** the [level checklist](../howto/screensaver-level-checklist.md#design-and-authoring) now asks every plan with moving parts to say what each is mounted on and to test the mounts from the model alone, asks for a capture beside the concept picture against a written list, and rules out "the engine matches the model" as the only check. The village [plan template](../howto/cuckoo-clock-village/plan-template.md) carries the same two gates.

## Mockup

A schematic you can turn and play, with a **Today** / **Fixed** switch: [joints.html](2026-12-24-tourbillon-ring-joints/joints.html).

[![Fixed: every ring hangs from the one outside it, at 37 seconds](2026-12-24-tourbillon-ring-joints/joints.png)](2026-12-24-tourbillon-ring-joints/joints.html)

[![Today: pivots that join nothing, at 37 seconds](2026-12-24-tourbillon-ring-joints/today.png)](2026-12-24-tourbillon-ring-joints/joints.html)

[![Fixed, at the six-minute alignment](2026-12-24-tourbillon-ring-joints/aligned.png)](2026-12-24-tourbillon-ring-joints/joints.html)

## Design

Each part hangs from the one outside it, by a pin in a bearing at **both** ends of its axis. Each axis lies in both rings it joins, and is at right angles to the axis before it.

```mermaid
flowchart LR
    B["Pedestal<br/>two curved arms"] -->|"side pins, axis X<br/>60 s"| O["Outer ring<br/>radius 3.0"]
    O -->|"top and bottom pins, axis Z<br/>120 s"| M["Middle ring<br/>radius 2.25"]
    M -->|"side pins, axis X<br/>180 s"| I["Inner ring<br/>radius 1.55"]
    I -->|"staff, axis Y<br/>swings every 2 s"| W["Balance wheel<br/>radius 0.95"]
    I -->|"bar behind the balance"| G["Small wheels"]
```

At the six-minute alignment the outer and middle rings face you, the inner ring lies flat and the balance wheel faces you inside it.

### How the director turns them

The engine turns an actor by three angles, applied in a fixed order: roll about X (`a`), then tilt about Y (`b`), then turn about Z (`c`). A ring hung inside another needs the product of both rotations, so the director has to work out the three angles that give that product. It already has the words for this (`asin-rev`, `atan2-rev`), so **no engine change**.

```mermaid
sequenceDiagram
    participant C as Wall clock
    participant D as Director
    participant A as Ring actors
    C->>D: minute and second, with fraction
    D->>D: θ1 = t/60, θ2 = t/120, θ3 = t/180, φ = swing
    D->>A: outer: a = θ1
    D->>D: multiply the rotations down the chain
    D->>A: middle, inner, balance: a, b, c
    D->>A: bead: position on the outer ring
```

With `R = Rz(c)·Ry(b)·Rx(a)`, and angles in revolutions:

| Actor | Rotation it needs |
|---|---|
| Outer ring | `Rx(θ1)` |
| Middle ring | `Rx(θ1)·Rz(θ2)` |
| Inner ring, wheels | `Rx(θ1)·Rz(θ2)·Rx(θ3)` |
| Balance wheel | `Rx(θ1)·Rz(θ2)·Rx(θ3)·Ry(φ)` |

and from a matrix `M`: `a = atan2(M21, M22)`, `b = asin(−M20)`, `c = atan2(M10, M00)`. I checked every 0.02 s over the six minutes that these rebuild the rotation, and that the angles never reach the point where they stop being unique (`|M20|` peaks at 0.96).

## Decisions for you

| I will | Because | If not |
|---|---|---|
| Hang the outer ring from **two curved arms** on side pins, as in the concept picture. | It is what the picture shows, and the supports stay where they are. | Keep its vertical axis and put it on a spindle from below. |
| **Remove the three loose tilted rings.** | They are what reads as unconnected, and they have nowhere to attach. | Keep them as decoration, still loose. |
| Move the small wheels **behind** the balance, on a bar fixed to the inner ring. | They need something to sit on, and in front they hide the balance. | Bar and wheels stay in front. |
| Keep the seconds bead **fixed to the outer ring**, so it circles with it once a minute. | The original plan's words. It reads as moving up and down when seen head‑on. | Run it round the ring's rim instead, facing you. |
| Move the two night lamps to the tops of the arms. | Where they are now, the outer ring would hit them. | None proposed. |

## Files

| File | Change |
|---|---|
| `wflevels/triple_axis_tourbillon/joints.py` (new) | The radii, pivots, clearances and rotation formulas in pure Python, used by the generator and the tests. |
| `wflevels/triple_axis_tourbillon/generate.py` | Arms for posts; pins and bearings; stubs, braces and tilted rings removed; balance, hairspring and wheels remounted; director writes the composed angles. |
| `wflevels/triple_axis_tourbillon/model.py` | The engine check compares against the new rotations. |
| `wflevels/triple_axis_tourbillon/capture_pc.py`, `rollover_pc.py` | Expected poses updated. |
| `wflevels/triple_axis_tourbillon.iff`, `-standalone.iff` | Rebuilt. |
| `tests/test_tourbillon_joints.py` (new) | See Verification. |

No engine code, and no settings change. Phase 1 is `joints.py` with its tests, phase 2 the model and director, phase 3 the pack, cast1 and your look (T3).

**Not in this plan:** how far the clock is from the [concept picture](2026-11-24-triple-axis-tourbillon/concept-mockup.png) otherwise (thin flat rings, a slab base, a dial that stands free, flat shading, and a Night setting so dark the clock reads as a silhouette). Worth a second plan once the joints are right.

## Verification

1. `python3 -m pytest tests/test_tourbillon_joints.py -k joints`: over 360 s, every pin end stays within 0.001 of its bearing, and every axis lies in the planes of both parts it joins.

    ```console
    $ python3 -m pytest tests/test_tourbillon_joints.py -k joints -p no:cacheprovider -q
    15 passed in 300.26s (0:05:00)
    ```

    **PASS.** `-k joints` also matches the file's name, so this runs all 15 tests.

2. `python3 -m pytest tests/test_tourbillon_joints.py -k clearance`: no ring, wheel or bead comes within 0.1 of the arms, pedestal, dial or lamps.

    ```console
    $ python3 -m pytest tests/test_tourbillon_joints.py -k clearance -p no:cacheprovider -q
    2 passed, 13 deselected in 9.83s
    ```

    **PASS**

3. `python3 -m pytest tests/test_tourbillon_joints.py -k one_piece`: each exported mesh is one connected piece (tolerance 0.02).

    ```console
    $ python3 -m pytest tests/test_tourbillon_joints.py -k one_piece -p no:cacheprovider -q
    8 passed, 7 deselected in 291.36s (0:04:51)
    ```

    **PASS**, with a looser tolerance than written: parts up to 0.025 apart count as touching, because the dial's face, marks and backing sit 0.02 apart. One test proves the check sees a gap of 0.05.

4. `python3 -m pytest tests/test_tourbillon_joints.py -k director`: the director, run in the zForth VM, writes the same angles as the Python model (within 0.0005 revolutions) at sampled times.

    ```console
    $ python3 -m pytest tests/test_tourbillon_joints.py -k director -p no:cacheprovider -q
    1 passed, 14 deselected in 21.12s
    ```

    **PASS**

5. Desktop engine captures at 00:00:00, 00:00:15, 00:00:37 and 10:08:22, with the camera still and drifting: every joint is visibly connected.

    ```console
    $ xvfb-run -a python3 wflevels/triple_axis_tourbillon/capture_pc.py <time> <file> '--property=TourbillonSettings.Time of day=2' ['--property=TourbillonSettings.Camera drift=1']
    verified 00:00:00
    verified 00:00:15
    verified 00:00:37
    verified 10:08:22
    verified 00:00:00
    verified 00:00:15
    verified 00:00:37
    verified 10:08:22
    ```

    ![Engine captures, camera still on the left and drifting on the right, at 00:00:00, 00:00:15, 00:00:37 and 10:08:22](2026-12-24-tourbillon-ring-joints/engine-joints.png)

    **PASS.** The engine's angles and bead position matched the model at all eight, and every ring shows its pins. Captured with Time of day on Day so the joints can be seen.

6. The existing checks still pass: `tests/test_triple_axis_tourbillon.py`, `tests/test_tourbillon_sky.py`, `capture_pc.py` and `rollover_pc.py`.

    ```console
    $ python3 -m pytest tests/test_triple_axis_tourbillon.py tests/test_tourbillon_sky.py
    15 passed in 50.95s
    $ python3 -m pytest tests/test_clocks_settings_forth.py
    16 passed in 192.21s (0:03:12)
    $ python3 -m pytest tests/test_clock_time_of_day.py
    31 passed in 79.45s (0:01:19)
    $ xvfb-run -a python3 wflevels/triple_axis_tourbillon/rollover_pc.py
    rollover crossed in 10 samples, at cycle seconds [339.8, 341.7, 344.2, 346.6, 348.6, 350.0, 352.8, 355.6, 358.6, 1.2]
    ```

    **PASS.** The eight `capture_pc.py` runs are under step 5.

7. Three `task chromecast:profile` launches on cast1: the frame rate is no lower than with today's model (17.5 fps with the sky, one launch; 18.4 to 18.9 fps without it).

    ```console
    $ task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=clocks-joints-214a809d.apk LARGE_APK=336149077   (×3)
    J-f0f77ab40a5e installed 214a809d  fps 18.32  p50 50.1 ms
    J-72a93548a9fb installed 214a809d  fps 17.94  p50 50.1 ms
    J-d94abbdd5df5 installed 214a809d  fps 18.06  p50 50.1 ms
    ```

    ![The connected rings on cast1, at Night](2026-12-24-tourbillon-ring-joints/cast1.png)

    **PASS:** 17.9 to 18.3 fps, no lower than the 17.5 with the sky and the old model. All of it is well under the 30 fps floor, as this clock already was without the sky.

8. On the TV: the rings look connected and the clock still reads. That is your call.

    Will, 2026‑12‑24, watching it on cast1: "rings are connected, too".

    **PASS:** your call.

**Changed from the plan:** the two engine checks now wait for the engine's frame messages instead of sleeping, and the rollover check now also fails if any ring jumps as the six minutes wrap.

**Fixed after the first commit:** the starry sky commit (`19845d5bc`) had compiled the tourbillon's settings schema without the class list, which left its default class at 0 instead of 45. The first ring build picked that up. The schema is recompiled, a test now fails on a zero class, and steps 1 to 6 were run again. The rollover check's first version also depended on the frame rate and failed on a loaded machine; it now compares each sample with the model at its own moment, and requires samples on both sides of the six-minute boundary.

**Not verified:** a TV or a phone by eye, and the motion itself (only stills and angles).

### Fixed 2026‑12‑27: the gears

Will, watching the clock: "flickering of gears at base of stand (z-buffer fighting, probably)" and "the inner-most gears plane do not seem to be aligned correctly with gear above".

| Fault | Cause | Fix |
|---|---|---|
| The stand's gears flicker | Three wheels 0.08 thick, stacked 0.08 apart: each top shared a plane with the next underside, and the hub pin's end with the top wheel. | Wheels 0.05 thick with 0.02 of air between them, a pin that stands proud, and no undersides, which the camera never sees. |
| The inner gears are out of line | Seven wheels at seven depths, none centred on the balance's axle. The axle cut through the largest one's rim, and two pairs cut into each other. | One plane: a wheel on the axle and six round it, all with teeth of one size, each turned so its tooth sits in the middle wheel's gap. |
| The inner ring's pins could flicker (found by the new test) | Their flat sides were 0.002 proud of the ring's face. | Slightly thicker pins. |

![The gears before and after, in the desktop engine](2026-12-24-tourbillon-ring-joints/gears-fixed.png)

The small wheels still do not turn against each other; they ride round with the inner ring, as before. Their teeth now have one size, so they could. Since 2026‑12‑31 they do: [the gears move](2026-12-31-tourbillon-moving-gears.md).

```console
$ python3 -m pytest tests/test_tourbillon_joints.py -q
24 passed in 35.43s
$ python3 -m pytest -q (the other tourbillon, metal and form tests)
25 passed in 13.19s
19 passed in 46.14s
```

Nine tests are new: six look for shared planes in each part, one proves that check sees the old stand, and two hold the inner gears in one plane with their teeth meshed. The [level checklist](../howto/screensaver-level-checklist.md#design-and-authoring) now asks for the same check. The full WF Clocks pack with it is `clocks-full-cc0b68ab.apk` (27 clocks). The other 26 were not rebuilt; each runs in the new debug engine and draws its scene. **Not verified:** a Chromecast; cast1 was not accepting a control connection.

### Fixed 2026‑12‑27: the hands ran backwards

The first picture of the new gears on cast2, taken at 11:11, showed about 12:49. Both hands turned the wrong way, and had since the level was first built on 2026‑11‑24. The director negated both angles. The engine check (`capture_pc.py`) expected the same negated angles, so it passed.

![The dial at 15:00 before and after](2026-12-24-tourbillon-ring-joints/hands-fixed.png)

The new test works out where each hand's tip lands as you see it, at five times. It failed on all five before the fix:

```console
$ python3 -m pytest -q tests/test_tourbillon_joints.py -k director      # before
5 failed, 1 passed, 23 deselected in 5.38s
$ python3 -m pytest -q tests/test_tourbillon_joints.py -k director      # after
6 passed, 23 deselected in 4.61s
```

All 27 clocks were photographed at 15:20 (and 20:00). No other dial that could be seen in them is mirrored; Cuckoo Village and Midnight Painters had none in view.

### Checklist

- [x] **Tests.** 15 new and 62 existing tourbillon and clock tests pass.
- [x] **Baseline failures.** None in the tests run.
- [x] **Generated files.** The tourbillon level files; the settings file came out unchanged.
- [x] **Real target.** cast1, three launches. Also installed on cast2 and the Pixel, verified by hash; the tablet was offline.
- [x] **Evidence.** Output under steps 1 to 6 and the engine captures beside this plan.
- [x] **Shared state restored.** No selection or setting was changed.
- [x] **Docs.** This plan and the original plan's note.
- [x] **TODO.** Done.
- [x] **Commits.** Only tourbillon files.
- [ ] **Cleanup.** Scratch builds removed.
