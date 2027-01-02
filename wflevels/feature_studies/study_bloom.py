"""Read and update the standard live tulip palette in a kinetic sculpture."""

from scene import Shape, material, start, setting, pi
import math


def build():
    start(
        eye=(0, -7.48, 0),
        settings="corollagaugesettings",
        **{"Editor Label": "Kinetic bloom"},
    )
    colors = [
        (0.96, 0.08, 0.03),
        (0.99, 0.21, 0.44),
        (0.97, 0.47, 0.17),
        (1, 0.74, 0.07),
        (0.53, 0.25, 0.94),
        (0.93, 0.92, 0.81),
    ]
    get, put = setting("Palette", 0)
    lines = [
        f": palette {get} ;",
        # A one-based request leaves zero available for keyboard control.
        f"730 read-mailbox dup if 1 - {put} 0 730 write-mailbox else drop then",
        f"action if palette 1 + dup 5 > if drop 0 then {put} then",
        f"4096 pressed if 0 {put} then",
        "palette 731 write-mailbox",
    ]
    for i, c in enumerate(colors):
        paint = material("Petal" + str(i), c)
        flower = Shape()
        for k in range(14):
            a = k * math.tau / 14
            flower.ball(
                paint,
                (2.14 * math.sin(a), 0, 2.14 * math.cos(a)),
                (0.51, 0.267, 1.52),
                12,
                (0, a + 0.165, 0),
            )
        flower.place("Bloom" + str(i), (-1.85, 0, 0))
        lines += [
            f"palette {i} = if 0 else -22 then INDEXOF_Z_POS {{Bloom{i}}} write-actor-mailbox",
            f"phase alternate if negate then INDEXOF_ROTATION_B {{Bloom{i}}} write-actor-mailbox",
        ]
    gold = material("Gold", (0.97, 0.68, 0.145))
    ink = material("Ink", (0.15, 0.045, 0.012))
    center = Shape().disc(gold, (0, -0.26, 0), 1.125, 0.47, (pi / 2, 0, 0))
    for k in range(81):
        r = 0.111 * math.sqrt(k)
        center.ball(
            ink, (r * math.sin(k * 2.4), -0.51, r * math.cos(k * 2.4)), 0.078, 8
        )
    center.place("Seeds", (-1.85, 0, 0))
    return "\n".join(lines)
