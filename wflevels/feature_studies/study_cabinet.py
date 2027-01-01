"""A brass clockwork ammonite whose specimen label travels in the ABUT chunk."""

from math import cos, sin
from scene import start, Shape, material, pi


def build():
    start(
        eye=(0, -7.8, 1),
        settings="corollagaugesettings",
        **{"Editor Label": "Cabinet of wonders"},
    )
    enamel = material("Blue", (0.04, 0.48, 0.63))
    pearl = material("White", (0.97, 0.9, 0.73))
    gold = material("Copper", (0.96, 0.51, 0.16))
    ebony = material("Walnut", (0.25, 0.09, 0.05))
    shell = Shape()
    for i in range(49):
        a = 0.254 * i + 0.28
        r = 0.265 + 0.00091 * i * i
        shell.ball(
            [pearl, enamel, gold, enamel][i % 4],
            (r * cos(a), 0, r * sin(a)),
            (0.42 * r, 0.36 * r, 0.188 * r),
            14,
            (0, -a, 0),
        )
    shell.disc(gold, (0, 0, 0), 0.41, 1.51, (pi / 2, 0, 0))
    for i in range(12):
        a = pi * i / 6
        shell.box(
            gold, (0.5 * cos(a), -0.6, 0.5 * sin(a)), (0.31, 0.21, 0.125), (0, -a, 0)
        )
    shell.place("Ammonite", (0, 0, 0.43))
    base = Shape().box(ebony, (0, 0, -2.51), (7.1, 2.1, 0.67))
    base.box(gold, (0, -1.08, -2.46), (3, 0.09, 0.38))
    for x in [-1, 1]:
        base.disc(gold, (x, 0, -1.64), 0.066, 1.24)
    base.place("Stand")
    return "wave .118 * INDEXOF_ROTATION_C {Ammonite} write-actor-mailbox"
