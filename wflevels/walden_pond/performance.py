"""Seasonal scenery and the silent hourly signal for the fixed Mirror Cove lens."""

from math import cos, sin, tau
from random import Random
import atmosphere


def build(Batch, material, projected, hub, inset):
    rng = Random(1846)

    def oval(b, m, x, y, z, w, h, angle=0):
        pts = []
        for i in range(12):
            u, v = w * cos(tau * i / 12), h * sin(tau * i / 12)
            pts.append(
                (
                    x + u * cos(angle) - v * sin(angle),
                    y,
                    z + u * sin(angle) + v * cos(angle),
                )
            )
        b.face(m, pts)

    # Branches over the near bank. Reuse identical woody structure and
    # bud locations while swapping leaf density, colour and snow cover.
    bark = material("Twig", (46, 35, 32))
    snow = material("Snow", (233, 234, 231))
    branch = Batch()
    tips = []

    def twig(x, z, length, angle, depth):
        u, v = length * cos(angle), length * sin(angle)
        r = 0.035 * length
        end = x + u, z + v
        oval(branch, bark, x + u / 2, -1.55, z + v / 2, length * 0.54, r, angle)
        if depth <= 3:
            tips.append((x + u * 0.53, z + v * 0.53))
        if depth:
            for sign in (-1, 1):
                twig(
                    *end,
                    length * rng.uniform(0.59, 0.78),
                    angle + sign * rng.uniform(0.22, 0.68),
                    depth - 1,
                )
        else:
            tips.append(end)

    twig(-2.31, 1.12, 0.46, 0.19, 5)
    twig(2.18, 1.14, 0.38, 2.83, 5)
    branch.emit("Boughs")
    for index, palette in enumerate(
        [
            [(109, 132, 61), (185, 184, 95), (243, 222, 193)],
            [(37, 57, 38), (69, 89, 43), (121, 127, 49)],
            [(131, 44, 20), (191, 80, 27), (239, 156, 56)],
            [(165, 181, 195), (200, 211, 221), (229, 235, 238)],
        ]
    ):
        # Interleave stable groups across both branches and the distant bank.
        groups = [Batch() for _ in range(8)]
        mats = [material(f"Season{index}Tone{i}", c) for i, c in enumerate(palette)]
        for tip, (x, z) in enumerate(tips):
            foliage = groups[tip % 8]
            if index == 3:
                oval(foliage, snow, x, -1.56, z + 0.008, 0.023, 0.006)
                continue
            for i in range(4 if index == 0 else 9):
                r = rng.uniform(0.012, 0.031) * (0.65 if index == 0 else 1)
                a = rng.random() * tau
                dist = rng.uniform(0.002, 0.055)
                oval(
                    foliage,
                    rng.choice(mats),
                    x + dist * cos(a),
                    -1.56 - 0.001 * i,
                    z + dist * sin(a),
                    r,
                    0.52 * r,
                    a,
                )
        # Broken masses of deciduous woodland flank the rail clearing.
        haze = [
            material(
                f"Stand{index}Tone{i}",
                tuple(
                    int(0.37 * v + 0.63 * base) for v, base in zip(rgb, (51, 55, 63))
                ),
            )
            for i, rgb in enumerate(palette)
        ]
        for i in range(270):
            foliage = groups[i % 8]
            x = rng.uniform(-23, 23)
            if 4.3 < x < 14.9:
                continue
            y = 18 + 0.004 * i
            z = rng.uniform(0.25, 0.84) + 0.17 * cos(x * 2)
            if index == 3:
                oval(foliage, rng.choice(mats), x, y, 0.15, 0.46, 0.11)
            else:
                oval(foliage, haze[i % 2], x, y, z * 0.48, 0.41, z * 0.55)
                oval(foliage, rng.choice(haze), x, y - 0.05, z * 0.88, 0.22, 0.16)
        for j, foliage in enumerate(groups):
            foliage.emit(f"Grove{index}Part{j}", gate=1100 + index * 8 + j)
    # Red-gold leaves drift on the water outside the hand sweep.
    leaves = Batch()
    copper = material("Drift", (231, 133, 46))
    for i in range(24):
        x = rng.uniform(0.22, 1.38)
        y = rng.uniform(-2.23, -0.54)
        r = rng.uniform(0.012, 0.038)
        leaves.face(
            copper,
            [
                (x - r, y, 0.009),
                (x, y - r, 0.009),
                (x + r, y, 0.009),
                (x, y + r, 0.009),
            ],
        )
    leaves.emit("Leaves", gate=772)
    # Frost on the sapling and a submerged string of bubbles under the
    # lower marks. Keep both halves on the original calibrated axes.
    frost = Batch()
    edge = material("BubbleEdge", (43, 68, 87))
    for i in range(160):
        a = tau * (i + 0.5) / 320
        r = rng.uniform(0.008, 0.026)
        oval(frost, snow, 1.236 * cos(a), 0, 1.236 * sin(a), 0.017, r, a + tau / 4)
        x, z = 1.2 * cos(a), -1.2 * sin(a)
        oval(frost, edge, x, 0, z, r + 0.009, r + 0.009)
        oval(frost, snow, x, -0.008, z, r, r)
    frost.points = [tuple(0.282 * v for v in point) for point in frost.points]
    frost.emit("IceDial", projected(hub, 0.282), gate=778)

    # Side-on loon. The eye and bill share the pitch pivot with the chest.
    loon = Batch()
    black = material("Diver", (21, 25, 31))
    pearl = material("Collar", (241, 222, 185))
    oval(loon, black, 0.05, 0, 0.019, 0.154, 0.065)
    oval(loon, pearl, 0.04, -0.008, 0.006, 0.144, 0.035)
    oval(loon, black, -0.074, -0.011, 0.083, 0.039, 0.084, 0.25)
    oval(loon, pearl, -0.085, -0.015, 0.105, 0.037, 0.012, 0.24)
    oval(loon, black, -0.097, -0.021, 0.151, 0.054, 0.047)
    loon.face(
        black, [(-0.218, -0.022, 0.153), (-0.13, -0.022, 0.134), (-0.13, -0.022, 0.165)]
    )
    oval(loon, material("Garnet", (236, 96, 46)), -0.117, -0.025, 0.157, 0.007, 0.007)
    for i in range(9):
        oval(loon, pearl, 0.008 + 0.018 * i, -0.017, 0.057 - 0.002 * i, 0.005, 0.004)
    loon.emit("Diver", (0, -0.20, 0), gate=780)
    for label, gate in [("Wake", 781), ("Count", 782)]:
        ring = Batch()
        # Two concentric highlights share the fading material in slot zero.
        mat = material(label + "Rim", (255, 233, 165))
        mat["wf_opacity"] = 0.78
        for r, w in [(1, 0.011), (0.944, 0.004)]:
            for i in range(120):

                def point(n, d):
                    a = tau * n / 120
                    return (d * cos(a), d * sin(a), 0)

                ring.face(
                    mat,
                    [
                        point(i, r - w),
                        point(i, r + w),
                        point(i + 1, r + w),
                        point(i + 1, r - w),
                    ],
                )
        # Keep counted light in front of all shelves at maximum radius.
        # Scale both its centre and offsets along the original rays.
        at = (0.84, -0.2, 0.012)
        if label == "Count":
            at = projected((hub.x, 0, 0.012), 0.20)
            ring.points = [tuple(0.20 * x for x in pt) for pt in ring.points]
        ring.emit(label, at, gate=gate)
    flash = Batch()
    glow = material("GoldFlash", (255, 252, 219))
    for i in range(12):
        w = 0.048 if i % 3 == 0 else 0.036
        inset(
            flash,
            glow,
            i * tau / 12,
            0,
            [(-w, 1.2), (0, 1.066), (w, 1.2), (0, 1.334)],
            0.26,
        )
        inset(
            flash,
            glow,
            i * tau / 12,
            0,
            [(-0.093, 1.2), (0, 1.185), (0.093, 1.2), (0, 1.215)],
            0.26,
        )
    flash.emit("Glints", projected(hub, 0.26), gate=783)


def words(ids, fields, units):
    # March-based Gregorian calendar shared with Under the Beech. Scratch
    # mailbox 777 stores the day within a 400-year era. March 1 is day 0.
    return f"""
: show-gate swap if 1 else 0 then swap write-mailbox ;
: local-day
    INDEXOF_WALL_DAY read-mailbox 730425 + dup 146097 / floor 146097 * - dup 777 write-mailbox
    dup 1460 / floor - 777 read-mailbox 36524 / floor + 777 read-mailbox 146096 / floor - 365 / floor
    dup 1 + dup 4 / dup floor = if
        dup 100 / dup floor = over 400 = 0 = & if 28 else 29 then
    else 28 then 787 write-mailbox drop
    dup 365 * over 4 / floor + swap 100 / floor - 777 read-mailbox swap -
    ;
{atmosphere.words(ids, fields)}
: year-turn
    month-at 790 write-mailbox
    month 3 / floor 1 +
    dup 1 = 770 show-gate dup 2 = 771 show-gate dup 3 = 772 show-gate 4 = 773 show-gate
    surface sky-weather canopy
    772 read-mailbox if
        INDEXOF_TIME read-mailbox .046 * sin-rev {units * 0.16} * INDEXOF_X_POS {ids["Leaves"]} write-actor-mailbox
    then ;
: show-t 784 read-mailbox ;
: count-hour INDEXOF_WALL_HOUR read-mailbox dup 12 / floor 12 * - dup 0 = if drop 12 then ;
: ring-size
    785 write-mailbox dup INDEXOF_X_SCALE 785 read-mailbox write-actor-mailbox
    INDEXOF_Y_SCALE 785 read-mailbox write-actor-mailbox ;
: dive-pose
    {ids["Diver"]} turn
    {units} * INDEXOF_Z_POS {ids["Diver"]} write-actor-mailbox
    {units} * INDEXOF_X_POS {ids["Diver"]} write-actor-mailbox ;
: swim
    show-t .85 < if
        .94 show-t 0 min .92 * - show-t 0 max .23 * -
        show-t 0 max dup * -.68 * show-t 0 max -.26 * dive-pose
    else
        -2.33 show-t 18 - 0 max .13 * -
        show-t 18 - 0 min .51 * show-t 18 - 0 min -.12 * dive-pose
    then ;
: hour-show
    0 780 write-mailbox 0 781 write-mailbox 0 782 write-mailbox 0 783 write-mailbox
    {fields["Parade"]} setting if
        INDEXOF_WALL_MINUTE read-mailbox dup 59 = if
            drop INDEXOF_WALL_SECOND read-mailbox 60 -
        else 0 = if INDEXOF_WALL_SECOND read-mailbox else 60 then then 784 write-mailbox
        ice .01 < {fields["Loon dive"]} setting * if
            show-t -2 >= show-t .85 < & show-t 17.4 >= show-t 24 < & | 780 show-gate
            780 read-mailbox if swim then
            show-t .24 >= show-t 1.38 < & 781 show-gate
            781 read-mailbox if
                show-t .31 * {ids["Wake"]} ring-size
                1.38 show-t - .52 * INDEXOF_MATERIAL_OPACITY {ids["Wake"]} write-actor-mailbox
            then
        then
        show-t 1 >= if
            show-t 1 - .00005 + dup 1.4 / floor dup count-hour < if
                1.4 * -
                dup 1.35 < {fields["Hourly waves"]} setting & 782 show-gate
                dup 1 >= over 1.20 < & {fields["Marker flashes"]} setting & 783 show-gate
                782 read-mailbox if
                    dup 1.2 * .02 max {ids["Count"]} ring-size
                    1.35 swap - 3 * .8 min INDEXOF_MATERIAL_OPACITY {ids["Count"]} write-actor-mailbox
                else drop then
            else drop drop then
        then
    then ;
"""
