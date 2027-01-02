"""Soda fizz. Three hoops and a rising sphere share one shadow-casting lamp."""

from math import cos, sin
from scene import Shape, light, material, shot, start, pi


def build():
    start(eye=(0, -0.25, 0), target=(0, 3, 0), sun=None, ambient=(0.055, 0.09, 0.21))
    shot("Side", (9, -5, 3), (0, -1, 0))
    soda = material("Tangerine", (0.98, 0.52, 0.17))
    brass = material("Brass", (1, 0.55, 0.08))
    dark = material("Enamel", (0.03, 0.27, 0.31), flat=True)
    mint = material("Mint", (0.48, 1, 0.86), flat=True)
    cream = material("Cream", (1, 0.91, 0.59), flat=True)
    cherry = material("Cherry", (0.98, 0.075, 0.05), flat=True)
    lime = material("Zest", (0.63, 0.88, 0.08), flat=True)
    front = (pi / 2, 0, 0)
    wall = Shape().box(soda, (0, 3.05, 0), (6.4, 0.1, 3.46))
    # The screen is a vintage soda sign. Its painted fizz stays visible with
    # shadows disabled, so it is easy to see which circles come from the lamp.
    for x in [-3.18, 3.18]:
        wall.box(dark, (x, 3, 0), (0.14, 0.15, 3.6))
    for z in [-1.71, 1.71]:
        wall.box(dark, (0, 3, z), (6.5, 0.15, 0.14))
        wall.box(cream, (0, 2.95, z * 0.94), (6.2, 0.04, 0.035))
    for x, z, r in [
        (-2.72, -0.28, 0.12),
        (-2.29, -0.12, 0.065),
        (-1.18, 0.52, 0.13),
        (-0.83, 1.25, 0.085),
        (-1.02, 1.02, 0.045),
        (0.67, -1.24, 0.095),
        (1.1, -0.79, 0.14),
        (1.31, -0.47, 0.05),
        (2.55, 0.32, 0.12),
        (2.83, 0.68, 0.065),
        (2.63, 1.14, 0.15),
        (-0.61, -1.31, 0.065),
    ]:
        wall.disc(cream, (x, 2.968, z), r, 0.012, front, 24, r * 0.78)
    # Lime wheel and striped straw at opposite corners.
    for r, color, y in [
        (0.68, dark, 2.93),
        (0.62, lime, 2.90),
        (0.54, cream, 2.87),
        (0.49, lime, 2.84),
    ]:
        wall.disc(color, (-2.29, y, 0.84), r, 0.02, front, 48)
    for k in range(4):
        wall.box(cream, (-2.29, 2.81, 0.84), (0.99, 0.02, 0.035), (0, k * pi / 4, 0))
    for i in range(10):
        wall.box(
            cream if i % 2 else cherry,
            (2.13 + 0.17 * i * sin(0.43), 2.91, -1.39 + 0.17 * i * cos(0.43)),
            (0.19, 0.05, 0.171),
            (0, 0.43, 0),
        )
    wall.box(dark, (0, -1, -2.1), (8, 12, 0.12)).place("Theatre")
    light(
        "Lamp",
        "Lamp",
        (1, 0.94, 0.78),
        (0, -6, 0),
        **{
            "Lamp reach": 30.0,
            "Lamp power": 220.0,
            "Lamp size": 0.014,
            "Lamp shadows": 1,
        },
    )
    Shape().ball(mint, (0, 0, 0), 0.17).place("Bulb", (0, -6, 0))
    # A hoop projects at 9/5.2 times its size, the sphere at twice that.
    # The camera sits between the hoops and the screen.
    for i, (x, z, r) in enumerate(
        [(-1.32, -0.88, 0.59), (0, 0, 0.77), (1.32, 0.88, 0.59)]
    ):
        at = (x * 5.2 / 9, -0.8, z * 5.2 / 9)
        outer, inner = r * 5.2 / 9, (r - 0.125) * 5.2 / 9
        Shape().disc(brass, (0, 0, 0), outer, 0.024, hole=inner, n=56).place(
            "Hoop" + str(i), at, front
        )
        light(
            "Ring" + str(i),
            "Blocker",
            (0, 0, 0),
            at,
            **{
                "Blocker shape": "Ring",
                "Blocker radius": outer,
                "Blocker inner radius": inner,
                "Blocker length": 0.024,
            },
        ).rotation_euler = front
    Shape().ball(cherry, (0, 0, 0), 0.072).place("Pearl", (0, -3.4, 0))
    light(
        "Bubble",
        "Blocker",
        (0, 0, 0),
        (0, -3.4, 0),
        **{"Blocker shape": "Sphere", "Blocker radius": 0.072},
    )
    return """
    : rise t .65 - 0 max .12 * .5 + dup floor - .5 - 4.4 * ;
    : aim 730 read-mailbox ;
    714 read-mailbox if aim drive dt * 2 * + -1.7 max 1.7 min
    else rise 1.5 * -1.32 max 1.32 min 2.2 rise abs - 2 * 1 min * then 730 write-mailbox
    aim -.577778 * dup INDEXOF_X_POS {Lamp} write-actor-mailbox
    INDEXOF_X_POS {Bulb} write-actor-mailbox
    rise 7 / dup INDEXOF_Z_POS {Lamp} write-actor-mailbox
    INDEXOF_Z_POS {Bulb} write-actor-mailbox
    rise .360317 * dup INDEXOF_Z_POS {Pearl} write-actor-mailbox
    INDEXOF_Z_POS {Bubble} write-actor-mailbox
    enabled INDEXOF_POINT_SHADOW {Lamp} write-actor-mailbox
    """
