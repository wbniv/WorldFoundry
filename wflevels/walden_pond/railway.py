"""A distant wood-burning train for Mirror Cove's fixed sunset lens.

The coordinate origin for the train is the stack centre at rail height.
Distances are compressed scene metres. The same wall sample drives the
train, the valve gear, the plume and the inverted silhouettes.
"""

from math import cos, sin, tau
import random

RAIL_Y = 36.0
RAIL_Z = 0.65
DRIVER_R = 0.52
DRIVERS = (-3.73, -2.27)
SPEED = 2.6
START = 8.45
# Name, origin relative to the stack. Separate gates let the ends disappear
# under real trees without ever drawing a train behind the wing hands.
CARS = (("Engine", 0.0), ("Tender", -6.63), ("CoachA", -11.04), ("CoachB", -16.39))
PUFFS = 30
JETS = 5

# Each group has a visibility mailbox. Share evenly spaced puffs between
# neighbouring quality settings. The second mesh set uses two atlas contours.
PLUME_GROUPS = {
    704: ("Smoke", range(0, PUFFS, 3)),
    706: ("Smoke", [i for i in range(PUFFS) if i % 3]),
    707: ("Wisp", range(0, 10, 2)),
    708: ("Wisp", range(1, 10, 2)),
}
PLUME_GATES = {
    label + str(i): gate for gate, (label, group) in PLUME_GROUPS.items() for i in group
}


def in_clearing(slope):
    """Horizontal sightline, measured as x / distance from the fixed eye."""
    return 0.17 < slope < 0.78


def build(Batch, material, eye, projected):
    rng = random.Random(1856)
    soot = material("Iron", (36, 37, 43))
    black = material("Coal", (27, 29, 36))
    red = material("Oxide", (103, 53, 39))
    copper = material("Boiler", (112, 83, 61))
    brass = material("Brass", (207, 144, 76))
    rim = material("Steel", (134, 124, 113))
    glass = material("Lamplight", (251, 195, 115))
    timber = material("Carriage", (135, 76, 42))
    rail = material("Rail", (142, 103, 77))
    stone = material("Causeway", (68, 65, 66))
    # Inverted train fits between the near and middle shore copies.
    mirror_scale = 4.18 / (RAIL_Y - eye.y)
    lake = material("TrainShadow", (43, 47, 54))
    glimmer = material("WindowGlimmer", (179, 128, 85))

    def slab(b, mat, x0, x1, z0, z1, y):
        b.face(mat, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])

    def box(b, mat, x0, x1, z0, z1, y0, y1):
        slab(b, mat, x0, x1, z0, z1, y0)
        b.face(mat, [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)])
        for x, a, c in [(x0, y1, y0), (x1, y0, y1)]:
            b.face(mat, [(x, a, z0), (x, c, z0), (x, c, z1), (x, a, z1)])
        for z, a, c in [(z1, y0, y1), (z0, y1, y0)]:
            b.face(mat, [(x0, a, z), (x1, a, z), (x1, c, z), (x0, c, z)])

    def barrel(b, mat, sections, along_x=False):
        def ring(pos, r, a):
            if along_x:
                return pos, r * cos(a), 1.46 + r * sin(a)
            return r * cos(a), r * sin(a), pos

        for (lo, r), (hi, s) in zip(sections, sections[1:]):
            for j in range(12):
                a, c = tau * j / 12, tau * (j + 1) / 12
                b.face(
                    mat,
                    [ring(lo, r, a), ring(lo, r, c), ring(hi, s, c), ring(hi, s, a)],
                )
        for (pos, r), direction in [(sections[0], -1), (sections[-1], 1)]:
            b.face(mat, [ring(pos, r, direction * tau * j / 12) for j in range(12)])

    def disc(b, mat, x, z, r, y):
        b.face(
            mat,
            [
                (x + cos(tau * i / 20) * r, y, z + sin(tau * i / 20) * r)
                for i in range(20)
            ],
        )

    def pulley(b, x, r):
        # Small running wheels are solid at this distance.
        disc(b, black, x, r, r, -0.51)
        disc(b, rim, x, r, r * 0.64, -0.55)
        disc(b, soot, x, r, r * 0.38, -0.59)

    def case(b, x0, x1, n):
        box(b, timber, x0, x1, 0.73, 1.94, -0.47, 0.47)
        box(b, soot, x0 - 0.10, x1 + 0.10, 1.94, 2.10, -0.55, 0.55)
        box(b, copper, x0 + 0.23, x1 - 0.23, 2.10, 2.20, -0.35, 0.35)
        for i in range(n):
            step = (x1 - x0) / n
            x = x0 + step * i
            slab(
                b,
                glass if i % 4 != 2 else copper,
                x + 0.07,
                x + step - 0.07,
                1.19,
                1.76,
                -0.51,
            )
        slab(b, brass, x0, x1, 0.93, 1.02, -0.52)

    def engine(b):
        box(b, red, -4.64, 0.67, 0.66, 0.91, -0.44, 0.44)
        barrel(b, soot, [(-3.43, 0.47), (0.45, 0.47)], True)
        for x in (-3.12, -2.12, -1.12, -0.55, 0.20):
            barrel(b, copper, [(x, 0.505), (x + 0.08, 0.505)], True)
        # Bell-shaped spark arrester and steam dome.
        barrel(
            b,
            black,
            [(1.88, 0.16), (2.26, 0.16), (2.67, 0.42), (2.79, 0.39), (2.91, 0.22)],
        )
        barrel(b, brass, [(2.68, 0.44), (2.75, 0.44)])
        box(b, brass, -2.13, -1.67, 1.92, 2.21, -0.22, 0.22)
        box(b, copper, -2.06, -1.74, 2.21, 2.31, -0.16, 0.16)
        box(b, red, -4.58, -3.36, 0.96, 2.26, -0.48, 0.48)
        box(b, black, -4.8, -3.23, 2.26, 2.40, -0.59, 0.59)
        slab(b, glass, -4.38, -3.99, 1.56, 2.10, -0.52)
        slab(b, glass, -3.90, -3.56, 1.56, 2.10, -0.52)
        box(b, soot, 0.46, 0.67, 1.38, 1.76, -0.2, 0.2)
        box(b, glass, 0.67, 0.77, 1.45, 1.71, -0.17, 0.17)
        b.face(red, [(0.52, -0.43, 0.12), (1.21, -0.43, 0.12), (0.52, -0.43, 0.72)])
        box(b, copper, -1.51, -0.93, 0.39, 0.79, -0.59, -0.47)
        for x in (-0.58, 0.17):
            pulley(b, x, 0.34)

    def tender(b):
        box(b, red, -1.63, 1.63, 0.65, 1.47, -0.46, 0.46)
        slab(b, brass, -1.62, 1.62, 1.32, 1.40, -0.51)
        for i in range(11):
            x = -1.50 + i * 0.26
            slab(b, soot, x, x + 0.25, 1.47, 1.66 + 0.24 * rng.random(), -0.33)
        for x in (-1.16, -0.45, 0.45, 1.16):
            pulley(b, x, 0.34)

    def coach(b):
        case(b, -2.43, 2.43, 9)
        for x in (-1.98, -1.23, 1.23, 1.98):
            pulley(b, x, 0.34)

    def emit_pair(b, name, car, x, z=0):
        b.emit(name, (START + x, RAIL_Y, RAIL_Z + z), gate=730 + car)
        # Reuse the actual profile with a muted palette and inverted winding.
        image = Batch()
        for tri, mat in zip(b.faces, b.slots, strict=True):
            pts = [b.points[i] for i in reversed(tri)]
            image.face(
                glimmer if mat == glass else lake,
                [
                    (u * mirror_scale, v * mirror_scale, -w * mirror_scale)
                    for u, v, w in pts
                ],
            )
        image.emit(
            name + "Lake",
            projected((START + x, RAIL_Y, -RAIL_Z - z), mirror_scale),
            gate=740 + car,
        )

    bed = Batch()
    slab(bed, stone, 5, 32, 0, RAIL_Z - 0.09, RAIL_Y)
    slab(bed, rail, 5, 32, RAIL_Z - 0.09, RAIL_Z, RAIL_Y)
    for i in range(52):
        x = 5.3 + 0.51 * i
        slab(bed, soot, x, x + 0.14, RAIL_Z - 0.14, RAIL_Z - 0.06, RAIL_Y - 0.08)
    bed.emit("Causeway")
    # Near-bank copses conceal the offstage ends. Keep the centre of the pond
    # clear for the clock. Their images sit in front of the reflected train.
    trees, shadows = Batch(), Batch()
    colours = [(46, 57, 58), (51, 61, 60), (54, 63, 61), (59, 67, 65)]
    pines = [material("Fir" + str(i), c) for i, c in enumerate(colours)]
    shade = [
        material("FirLake" + str(i), tuple(int(0.6 * v + 22) for v in c))
        for i, c in enumerate(colours)
    ]

    def grove_poly(tone, points, y):
        trees.face(pines[tone], [(x, y, z) for x, z in points])
        shadows.face(
            shade[tone],
            [
                projected((x, y, -z), (3.62 + (y - 21.5) * 0.17) / (y - eye.y))
                for x, z in reversed(points)
            ],
        )

    # Two uneven spurs. A low continuous ridge hides the offstage carriage
    # gates, with ragged clumps of firs breaking up the skyline above it.
    for left, right, start, end in [
        (-0.09, 0.274, 0.055, 0.20),
        (0.655, 1.12, 0.725, 1.12),
    ]:

        def height(u):
            f = min(
                1,
                (u - left) / (start - left),
                (right - u) / (right - end) if right > end else 1,
            )
            return (
                0.12
                + 2.27 * f * f * (3 - 2 * f)
                + 0.12 * sin(53 * u)
                + 0.11 * cos(92 * u)
            )

        steps = 64
        for i in range(steps):
            u = left + (right - left) * i / steps
            v = left + (right - left) * (i + 1) / steps
            y = 21.5
            x, xx = u * (y - eye.y), v * (y - eye.y)
            grove_poly(2, [(x, 0), (xx, 0), (xx, height(v)), (x, height(u))], y)
            for layer in range(2):
                d = y - layer * 0.86 - rng.uniform(0.02, 0.8)
                cx = (u + rng.uniform(-0.004, 0.004)) * (d - eye.y)
                base = max(0.01, (height(u) - 0.26) * (0.34 if layer else 0.94))
                high = rng.uniform(0.29, 1.35) * (0.86 + 0.35 * cos(63 * u + layer))
                wide = rng.uniform(0.095, 0.19) * high
                tone = rng.choice([0, 1, 2] if layer else [1, 2, 3])
                for j in range(4):
                    z = base + high * 0.19 * j
                    w = wide * (1 - j * 0.19)
                    grove_poly(
                        tone,
                        [(cx - w, z), (cx + w, z), (cx, z + high * 0.46)],
                        d - 0.002 * j,
                    )
    trees.emit("RailPines")
    shadows.emit("RailPinesLake", gate=700)

    for i, ((name, x), builder) in enumerate(
        zip(CARS, (engine, tender, coach, coach), strict=True)
    ):
        b = Batch()
        builder(b)
        if i:
            half = 1.63 if i == 1 else 2.43
            box(b, black, -half, half, 0.56, 0.69, -0.48, 0.48)
            box(b, soot, half, half + 0.55, 0.61, 0.72, -0.10, 0.1)
        emit_pair(b, name, i, x)

    for i, x in enumerate(DRIVERS):
        wheel = Batch()
        disc(wheel, black, 0, 0, DRIVER_R, -0.61)
        disc(wheel, red, 0, 0, 0.438, -0.65)
        for n in range(8):
            a = tau * n / 8
            wheel.face(
                rim,
                [
                    (u * cos(a) - v * sin(a), -0.69, u * sin(a) + v * cos(a))
                    for u, v in [(0, -0.027), (0.43, -0.027), (0.43, 0.027), (0, 0.027)]
                ],
            )
        disc(wheel, soot, 0, 0, 0.13, -0.73)
        disc(wheel, brass, 0, 0.30, 0.075, -0.77)
        emit_pair(wheel, "Driver" + str(i), 0, x, DRIVER_R)
    rod = Batch()
    slab(rod, brass, DRIVERS[0], DRIVERS[1], -0.045, 0.045, -0.81)
    emit_pair(rod, "CouplingRod", 0, 0, DRIVER_R)

    # One lit slot per puff so the material opacity mailbox fades its
    # density contours together. The fixed eye only needs face-on cards.
    vapour = material("Vapour", (255, 255, 255), "vapour", lit=True)
    vapour["wf_opacity"] = 0.45
    vapour["wf_alpha_cutout"] = True
    vapour["wf_double_sided"] = True
    for label, count, layers, z in [
        ("Smoke", PUFFS, range(4), 2.91),
        ("Jet", JETS, range(4), 0.47),
        ("Wisp", 10, (0, 2), 2.91),
    ]:
        for i in range(count):
            p = Batch()
            w = rng.uniform(0.47, 0.62) if label != "Jet" else 0.35
            h = rng.uniform(0.32, 0.42) if label != "Jet" else 0.31
            # Lean the two-contour cards along the plume so their edges
            # overlap as they leave the stack, even with wider spacing.
            lean = 0.72 * h if label == "Wisp" else 0
            for layer in layers:
                y = -0.006 * layer
                u, v = (layer % 2) * 0.5, (layer // 2) * 0.5
                a, b = (u, u + 0.5) if i % 2 else (u + 0.5, u)
                p.face(
                    vapour,
                    [
                        (-w + lean, y, 0.18 - h),
                        (w + lean, y, 0.18 - h),
                        (w - lean, y, 0.18 + h),
                        (-w - lean, y, 0.18 + h),
                    ],
                    [(a, v + 0.5), (b, v + 0.5), (b, v), (a, v)],
                )
            p.emit(
                label + str(i),
                (START, RAIL_Y - (0.85 if label == "Jet" else 0), RAIL_Z + z),
                705 if label == "Jet" else PLUME_GATES[label + str(i)],
            )
    return mirror_scale


def director(ids, fields, mirror_scale, units, eye_z):
    """Derive each pass from wall time, so late entry never queues a crossing."""
    # The gates for each carriage sit behind the two wooded spurs.
    enter, leave = 7 * units, 34 * units
    # Per-frame plume controls in the director's scratch mailboxes.
    # 716 = opacity multiplier, 717/720 = width/height multipliers,
    # 718 = selected detail, 719 = visibility independent of animation.
    rod_image_z = eye_z - (eye_z + RAIL_Z + DRIVER_R) * mirror_scale
    lines = [
        f"""
: rail-time
    INDEXOF_WALL_SECOND read-mailbox
    {fields["Crossing"]} setting 2 = if dup 20 / floor 20 * - dup 18 >= if 20 - then
    else
        dup 58 >= if 60 - then
        {fields["Crossing"]} setting 0 = if
            INDEXOF_WALL_MINUTE read-mailbox over 0 < if 59 else 0 then =
            if else drop 30 then
        then
    then ;
: rail-t 710 read-mailbox ;
: stack-x 711 read-mailbox ;
: revolutions 712 read-mailbox ;
: rail-x INDEXOF_X_POS swap write-actor-mailbox ;
: rail-z INDEXOF_Z_POS swap write-actor-mailbox ;
: gate swap if 1 else 0 then swap write-mailbox ;
: puff-age 713 read-mailbox ;
: puff-phase dup floor - 713 write-mailbox ;
: puff-alpha INDEXOF_MATERIAL_OPACITY swap write-actor-mailbox ;
: puff-scale
    714 write-mailbox dup INDEXOF_X_SCALE 714 read-mailbox write-actor-mailbox
    INDEXOF_Z_SCALE 714 read-mailbox write-actor-mailbox ;

: stack-wisp
    swap rail-t 4 / + puff-phase
    puff-age dup 718 read-mailbox 3 = if .38 * .62 + else .73 * .27 + then * 713 write-mailbox
    stack-x puff-age {units * 4 * (SPEED + 0.36):.6f} * - over rail-x
    puff-age 2 * puff-age dup * - 7.5 *
    puff-age 2.2 * rail-t .29 * - sin-rev puff-age * 1.3 * +
    {units * (RAIL_Z + 2.91) - 0.09:.6f} + over rail-z
    puff-age 5.8 * 1.24 + dup 717 read-mailbox * 714 write-mailbox
    720 read-mailbox * over INDEXOF_Z_SCALE swap write-actor-mailbox
    714 read-mailbox over INDEXOF_X_SCALE swap write-actor-mailbox
    1 puff-age - dup * .30 * 716 read-mailbox * .90 min
    rail-t 2 + 1 min 0 max *
    8.0 rail-t - puff-age 4 * + 1 min 0 max * swap puff-alpha ;
: steam-jet
    swap revolutions 2 * + puff-phase
    stack-x {units * 1.1} - puff-age {units * 2} * - over rail-x
    puff-age {units * 0.6} * {units * (RAIL_Z + 0.4)} + over rail-z
    puff-age 1.65 * .47 + over puff-scale
    revolutions 2 * puff-age - cos-rev .33 * .42 +
    1 puff-age - * swap puff-alpha ;

cove-tick
rail-time 710 write-mailbox
0 704 write-mailbox 0 706 write-mailbox 0 707 write-mailbox 0 708 write-mailbox
rail-t 16 < {fields["Train"]} setting & {fields["Parade"]} setting & if
    rail-t {SPEED * units} * {START * units} + 711 write-mailbox
    rail-t {SPEED / (tau * DRIVER_R):.8f} * 712 write-mailbox
    {fields["Train reflection"]} setting 700 read-mailbox * 715 write-mailbox
"""
    ]
    for i, (_, x) in enumerate(CARS):
        lines.append(f"""    stack-x {x * units} + dup {enter} > swap {leave} < & {730 + i} gate
    {730 + i} read-mailbox 715 read-mailbox * {740 + i} write-mailbox""")

    def place(name, x):
        lines.append(
            f"    {x} dup {ids[name]} rail-x {mirror_scale:.8f} * {ids[name + 'Lake']} rail-x"
        )

    for name, x in CARS:
        place(name, f"stack-x {x * units} +")
    for i, x in enumerate(DRIVERS):
        name = "Driver" + str(i)
        place(name, f"stack-x {x * units} +")
        lines.append(
            f"    revolutions dup {ids[name]} turn -1 * {ids[name + 'Lake']} turn"
        )
    place("CouplingRod", f"stack-x revolutions sin-rev {units * 0.30} * +")
    lines += [
        f"""    revolutions cos-rev {units * 0.30} * dup {units * (RAIL_Z + DRIVER_R)} + {ids["CouplingRod"]} rail-z
    {-mirror_scale:.8f} * {units * rod_image_z:.8f} + {ids["CouplingRodLake"]} rail-z
    {fields["Smoke"]} setting rail-t 12 < & if
        {fields["Smoke detail"]} setting 718 write-mailbox
        {fields["Draw smoke"]} setting 719 write-mailbox
        718 read-mailbox 0 = if 3.6 1.45 1.6 else
        718 read-mailbox 1 = if 2.95 1.16 1.12 else
        718 read-mailbox 2 = if 2.1 1.22 1 else 1 1 1 then then then
        720 write-mailbox 717 write-mailbox 716 write-mailbox"""
    ]
    # Run the exact same animation with drawing disabled for profiling.
    conditions = {704: "2 >=", 706: "3 =", 707: "1 <=", 708: "1 ="}
    for gate, (label, group) in PLUME_GROUPS.items():
        count = PUFFS if label == "Smoke" else 10
        lines.append(
            f"        718 read-mailbox {conditions[gate]} if 719 read-mailbox {gate} write-mailbox"
        )
        for i in group:
            lines.append(
                f"            {i / count:.6f} {ids[label + str(i)]} stack-wisp"
            )
        lines.append("        then")
    lines.append(f"""    then
    {fields["Steam"]} setting 730 read-mailbox * 705 write-mailbox
    705 read-mailbox if""")
    for i in range(JETS):
        lines.append(f"        {i / JETS:.6f} {ids['Jet' + str(i)]} steam-jet")
    lines.append("    then")
    lines.append("else")
    for gate in (705, 730, 731, 732, 733, 740, 741, 742, 743):
        lines.append(f"    0 {gate} write-mailbox")
    lines.append("then")
    return "\n".join(lines)
