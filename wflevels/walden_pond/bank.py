"""Near shore of Mirror Cove. Tapered hardwoods, exposed roots and fieldstone."""

from math import cos, sin, tau, sqrt
from random import Random

from mathutils import Vector


def point(x, y, depth):
    # Lay out the tree in the 960 x 540 study, carrying depth through each
    # fork. Fit the near shore between the colour veils and projected ice.
    f = 270 * sqrt(3)
    pitch = 0.63 / 3.35
    h = (270 - y) / f
    d = 1.215 + depth * 0.00175
    return (
        (x - 480) / f * d * sqrt(1 + pitch**2) / (1 + pitch * h),
        d - 3.35,
        0.65 + d * (h - pitch) / (1 + pitch * h),
    )


def trees(Batch, material):
    rng = Random(35109)
    trunks = Batch()
    shade = material("Heartwood", (255, 255, 255), "wet", lit=True)
    light = material("BarkLight", (255, 255, 255), "bark", lit=True)
    ends = []

    def limb(path, sides=6):
        # Each collar lies perpendicular to the local tangent. Wrap the
        # grain around the limb and break up the sunlit side of the bole.
        points = [Vector((x, d, -y)) for x, y, d, r in path]
        last = None
        for i, ((x, y, d, r), centre) in enumerate(zip(path, points)):
            tangent = (
                points[min(len(points) - 1, i + 1)] - points[max(0, i - 1)]
            ).normalized()
            side = Vector((0, 1, 0)).cross(tangent).normalized()
            front = side.cross(tangent)
            ring = []
            for j in range(sides):
                a = tau * (j / sides - 0.5)
                offset = (
                    (front * cos(a) + side * sin(a))
                    * r
                    * (1 + 0.085 * sin(5 * a + i * 0.64))
                )
                u, depth, v = centre + offset
                ring.append(point(u, -v, depth))
            if last:
                for j in range(sides):
                    k = (j + 1) % sides
                    u0, u1 = (i - 1) / len(path), i / len(path)
                    v0, v1 = j / sides, (j + 1) / sides
                    mat = light if 0.55 < (j + 0.5) / sides < 0.85 and r > 1 else shade
                    trunks.face(
                        mat,
                        [last[j], last[k], ring[k], ring[j]],
                        [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                    )
            last = ring

    # Two secondary trunks behind the spreading oak. All three grow from
    # the same sloping bank with an outward flare at the root collar.
    limb(
        [
            (42, 362, 20, 19),
            (37, 336, 19, 12),
            (43, 255, 22, 10),
            (38, 172, 23, 9),
            (49, 120, 20, 8),
            (40, 39, 14, 6),
            (24, -38, 12, 4),
        ],
        10,
    )
    limb(
        [
            (129, 370, 17, 13),
            (126, 353, 17, 9),
            (128, 310, 19, 6),
            (145, 224, 20, 5),
            (140, 182, 16, 4),
            (150, 132, 13, 3),
            (167, 92, 8, 1),
        ],
        9,
    )
    limb(
        [
            (94, 386, 0, 32),
            (93, 368, 0, 23),
            (88, 341, -1, 18),
            (87, 298, 1, 17),
            (96, 241, 1, 15),
            (98, 203, -2, 15),
            (92, 170, -2, 13),
            (95, 141, -1, 12),
            (118, 93, 1, 11),
            (132, 54, 5, 9),
            (167, 17, 7, 7),
            (186, -34, 8, 5),
        ],
        12,
    )
    limb(
        [
            (92, 183, 0, 11),
            (82, 152, 0, 8),
            (75, 89, -2, 7),
            (66, 69, -4, 6),
            (72, 21, -6, 4),
            (56, -34, -9, 3),
        ],
        9,
    )
    limb(
        [
            (114, 101, 2, 9),
            (158, 78, -4, 6),
            (185, 54, -7, 5),
            (242, 29, -4, 4),
            (285, 27, -2, 3),
            (338, 34, 3, 2),
            (387, 20, 4, 0.8),
        ],
        9,
    )
    limb([(95, 142, -1, 7), (120, 132, -5, 5), (157, 104, -6, 3), (208, 99, 0, 1)])
    for sign in (-1, 1):
        for j in range(3):
            dx = sign * rng.uniform(33, 68)
            limb(
                [
                    (92 + sign * 9, 338 + 5 * j, -8, 7),
                    (92 + dx * 0.38, 367, -12 - j * 4, 5),
                    (92 + dx * 0.68, 375 + j * 4, -15 - j * 4, 3),
                    (92 + dx, 384 + j * 4, -20 - j * 4, 0.5),
                ]
            )

    def twig(x, y, d, r, length, angle, order):
        a = angle + rng.uniform(-0.23, 0.23)
        mid = (
            x + length * 0.48 * cos(angle),
            y + length * 0.48 * sin(angle),
            d,
            r * 0.75,
        )
        tip = (
            mid[0] + length * 0.52 * cos(a),
            mid[1] + length * 0.52 * sin(a),
            d + rng.uniform(-6, 6),
        )

        # Clearance around the top of the sapling and both hands. Lift
        # crossing twigs into the canopy before their next fork grows.
        def lift(p):
            u, v, *rest = p
            if u > 167 and v < 255:
                v = min(v, 59 + 0.00135 * (u - 350) ** 2)
            return u, v, *rest

        tip, mid = lift(tip), lift(mid)
        limb([(x, y, d, r), mid, (*tip, r * 0.42)], 4)
        if order == 1:
            ends.append(mid[:3])
        if order:
            for sign in (-1, 1):
                twig(
                    *tip,
                    r * 0.63,
                    length * rng.uniform(0.52, 0.75),
                    a + sign * rng.uniform(0.17, 0.66),
                    order - 1,
                )
        elif tip[1] > -26 and tip[0] < 470:
            ends.append(tip)

    for x, y, d, r, length, angle in [
        (43, 256, 22, 4, 58, -2.06),
        (38, 172, 23, 4, 55, -1.14),
        (49, 120, 20, 3, 65, -2.3),
        (144, 225, 20, 3, 42, -1.56),
        (140, 182, 16, 3, 53, -1.36),
        (157, 104, -6, 2, 36, -0.45),
        (96, 242, 1, 5, 73, -2.03),
        (82, 152, 0, 4, 58, -2.12),
        (75, 89, -2, 4, 48, -0.83),
        (132, 54, 5, 4, 62, -2.67),
        (182, 55, -7, 3, 57, -0.93),
        (242, 29, -4, 3, 54, 0.07),
        (285, 27, -2, 3, 61, -0.53),
        (337, 34, 3, 2, 54, 0.09),
        (387, 20, 4, 2, 41, -0.18),
        (95, 140, -2, 3, 51, -1.62),
        (118, 93, 1, 3, 47, -1.87),
        (158, 78, -4, 2, 47, -1.48),
        (185, 54, -7, 2, 37, -0.45),
        (242, 29, -4, 2, 35, 2.66),
        (43, 256, 22, 3, 50, -1.04),
        (33, 349, 13, 3, 44, -1.12),
        (107, 369, -8, 2, 32, -0.86),
    ]:
        twig(x, y, d, r, length, angle, 3)

    # Faceted, partly submerged boulders. Keep the silhouette low at IX.
    stones = [
        material("Granite" + str(i), c)
        for i, c in enumerate(
            [(42, 40, 38), (69, 63, 52), (91, 82, 67), (117, 100, 74), (145, 124, 91)]
        )
    ]
    for x, y, r, d in [
        (-6, 368, 78, 24),
        (52, 369, 59, 23),
        (102, 376, 47, 23),
        (140, 379, 29, 21),
        (20, 394, 83, -17),
        (80, 397, 58, -12),
        (125, 396, 25, -24),
        (152, 388, 19, -14),
    ]:
        centre = point(x, y - r * 0.11, d - 9)
        edge = []
        for j in range(13):
            a = tau * j / 13
            edge.append(
                point(
                    x + r * cos(a), y - r * 0.36 * sin(a) * rng.uniform(0.74, 1.18), d
                )
            )
        for j in range(13):
            trunks.face(
                stones[rng.randrange(1, 5) if j < 6 else 0],
                [centre, edge[j], edge[(j + 1) % 13]],
            )
    trunks.emit("BankTrees", gate=1084)
    return ends


def foliage(Batch, index, tips, mats):
    # Stable clusters through bud, leaf, copper and snow. Leaf clusters
    # interleave in the same eight staggered groups as the far bank.
    rng = Random(212)
    groups = [Batch() for _ in range(8)]
    for n, (x, y, d) in enumerate(tips):
        group = groups[n % 8]
        for i in range(15):
            a = rng.random() * tau
            length = rng.uniform(2.8, 6.8)
            u, v = x + rng.gauss(0, 10), y + rng.gauss(0, 7)
            depth = d + rng.uniform(-6, 6)
            tone = rng.choices([0, 1, 2], weights=[5, 4, 2])[0]
            if index == 3:
                if i:
                    continue
                u, v, depth = x, y - 1, d - 2
                length, a = 3.5, 0
            if index == 0:
                if i > 7:
                    continue
                length *= 0.6
            if v < 330 and ((u - 355) / 195) ** 2 + ((v - 270) / 202) ** 2 < 1:
                continue
            dx, dy = length * cos(a), length * sin(a)
            group.face(
                mats[tone],
                [
                    point(u - dx, v + dy, depth),
                    point(u + 0.44 * dy, v + 0.44 * dx, depth - 1),
                    point(u + dx, v - dy, depth),
                    point(u - 0.44 * dy, v - 0.44 * dx, depth + 0.6),
                ],
            )
    for j, group in enumerate(groups):
        group.emit(f"Canopy{index}Part{j}", gate=1200 + 8 * index + j)
