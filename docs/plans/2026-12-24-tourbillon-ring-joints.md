# Connect the Triple-axis Tourbillon's rings

**Status:** planned 2026‑12‑24; not started. · **Asked:** "i don't think all the rings are connected at their connection points correctly"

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

2. `python3 -m pytest tests/test_tourbillon_joints.py -k clearance`: no ring, wheel or bead comes within 0.1 of the arms, pedestal, dial or lamps.

3. `python3 -m pytest tests/test_tourbillon_joints.py -k one_piece`: each exported mesh is one connected piece (tolerance 0.02).

4. `python3 -m pytest tests/test_tourbillon_joints.py -k director`: the director, run in the zForth VM, writes the same angles as the Python model (within 0.0005 revolutions) at sampled times.

5. Desktop engine captures at 00:00:00, 00:00:15, 00:00:37 and 10:08:22, with the camera still and drifting: every joint is visibly connected.

6. The existing checks still pass: `tests/test_triple_axis_tourbillon.py`, `tests/test_tourbillon_sky.py`, `capture_pc.py` and `rollover_pc.py`.

7. Three `task chromecast:profile` launches on cast1: the frame rate is no lower than with today's model (17.5 fps with the sky, one launch; 18.4 to 18.9 fps without it).

8. On the TV: the rings look connected and the clock still reads. That is your call.

### Checklist

- [ ] **Tests.** New and existing tourbillon tests.
- [ ] **Baseline failures.** Recorded.
- [ ] **Generated files.** Level files rebuilt; only the tourbillon's committed.
- [ ] **Real target.** cast1, three launches.
- [ ] **Evidence.** Raw output under each step, captures beside this plan.
- [ ] **Shared state restored.** Devices keep their selections and settings.
- [ ] **Docs.** This plan, the original plan's note.
- [ ] **TODO.** Marker updated.
- [ ] **Commits.** Only my files.
- [ ] **Cleanup.** Scratch builds removed.
