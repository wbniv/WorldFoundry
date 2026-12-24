# Parts that turn inside turning parts

How to make one part turn on another that is itself turning: gimbals, cages, a wheel on an arm. The engine has no parent and child. Each actor takes three angles, so the director has to work out the angles that give the whole chain's rotation. The worked example is the [Triple-axis Tourbillon](../../wflevels/triple_axis_tourbillon/README.md): three rings and a balance, each hung on the one outside it ([plan](../plans/2026-12-24-tourbillon-ring-joints.md)).

## The standard

| Rule | Why |
|---|---|
| **Every part hangs on the one outside it, by a pin in a bearing at both ends of its axis.** | Parts that only share a centre look loose, and are. |
| **A joint's axis lies in both parts it joins,** and across the axis before it. | Otherwise the pivots are nowhere near the outer part. The tourbillon's first build had a ring's pivots 3.75 units from the ring that should have held them. |
| **Test what the model claims, not only that the engine matches the model.** | A wrong model passes every engine-against-model check. |

## The maths

The engine builds an actor's rotation as `Rz(c) · Ry(b) · Rx(a)` from its angles `a`, `b`, `c` (mailboxes `ROTATION_A`, `ROTATION_B`, `ROTATION_C`, in revolutions). A part hung inside another needs the product of the rotations down the chain:

| Tourbillon part | Rotation |
|---|---|
| Outer ring | `Rx(θ1)` |
| Middle ring | `Rx(θ1) · Rz(θ2)` |
| Inner ring | `Rx(θ1) · Rz(θ2) · Rx(θ3)` |
| Balance | `Rx(θ1) · Rz(θ2) · Rx(θ3) · Ry(φ)` |

From a product `M`, the angles are `a = atan2(M21, M22)`, `b = asin(−M20)`, `c = atan2(M10, M00)`. They stop being unique when `|M20|` reaches 1, so check over the whole cycle that it never does (the tourbillon peaks at 0.96).

## The recipe

1. **Write the chain in Python first.** [`joints.py`](../../wflevels/triple_axis_tourbillon/joints.py) has `rx`, `ry`, `rz`, `mul`, `euler()` and `pose(t, second)`, plus the table `JOINTS`: child, parent, axis, bearing radius.

2. **Multiply the matrices out by hand for the director.** Keep the sine and cosine of each angle in scratch mailboxes once a frame (`sincos-rev`), then each angle is a few multiplies and one `atan2-rev` or `asin-rev` ([math words](../forth-math-words.md)). See `tb-trig` and the words after it in [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py).

3. **Put anything that rides on a part through the same sines and cosines.** The seconds bead is fixed to the outer ring, so its position comes from `tb-si1` and `tb-co1`, not from a second clock.

4. **Test the joints** ([`tests/test_tourbillon_joints.py`](../../tests/test_tourbillon_joints.py)):
    - each bearing stays on its pin for the whole cycle, using the angles the engine will get;
    - nothing that moves comes near anything that is fixed, and each ring clears the one outside it;
    - each mesh is one connected piece;
    - the director, run in the zForth VM, writes the model's angles.

5. **Check the engine** with [`capture_pc.py`](../../wflevels/triple_axis_tourbillon/capture_pc.py) (the angles at a set time) and [`rollover_pc.py`](../../wflevels/triple_axis_tourbillon/rollover_pc.py) (no jump as the cycle wraps).

## Pitfalls

- **A check that assumes a frame rate fails on a busy machine.** The first rollover check compared neighbouring samples and failed when frames were far apart. It now matches each sample to the model at that sample's own moment, and needs samples on both sides of the boundary.
- **Wait for the engine's frame messages, never for a fixed time.** Both checks wait for `perf` messages.
- **A settings schema compiled without the class list loses its class.** `oas2oad` needs `--objects-lc=objects.lc`, or the settings object's `MovementClass` defaults to 0 and the next level build saves that. The joints test file has a test for it.
