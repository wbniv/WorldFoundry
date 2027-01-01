"""Four separated solids cast the shadow of a single ringed planet."""

from scene import Shape, light, material, shot, start, pi


def build():
    start(eye=(0, -0.25, 0), target=(0, 3, 0), sun=None, ambient=(0.055, 0.08, 0.16))
    shot("Side", (10, -5, 3), (0, -1, 0))
    gold = material("Sunlit", (0.96, 0.73, 0.34))
    brass = material("Brass", (0.97, 0.49, 0.12))
    dark = material("Slate", (0.12, 0.21, 0.36))
    mint = material("Mint", (0.21, 0.94, 0.87), flat=True)
    wall = Shape().box(gold, (0, 3.05, 0), (6.4, 0.1, 3.46))
    for x in [-3.25, 3.25]:
        wall.box(brass, (x, 3, 0), (0.09, 0.15, 3.6))
    for z in [-1.78, 1.78]:
        wall.box(brass, (0, 3, z), (6.6, 0.15, 0.1))
    wall.box(dark, (0, -1, -2.1), (8, 12, 0.12)).place("Theatre")
    light(
        "Lamp",
        "Lamp",
        (1, 0.91, 0.69),
        (0, -6, 0),
        **{
            "Lamp reach": 30.0,
            "Lamp power": 230.0,
            "Lamp size": 0.025,
            "Lamp shadows": 1,
        },
    )
    Shape().ball(mint, (0, 0, 0), 0.17).place("Bulb", (0, -6, 0))
    for name, at, r, inner, length, rotation in [
        ("Ring", (-0.02, -2.94, 0.05), 0.69, 0.56, 0.025, (0.29, -0.37, 0)),
        ("Sphere", (0, -1.21, 0), 0.417, 0, 0, (0, 0, 0)),
        ("Disc", (1.73, 1, 0.72), 0.18, 0, 0.025, (pi / 2, 0, 0)),
        ("Capsule", (-1.41, -0.42, -0.81), 0.064, 0, 0.28, (0, 1.19, 0)),
    ]:
        body = Shape()
        if name in ("Capsule", "Sphere"):
            for z in set([-length / 2, length / 2]):
                body.ball(brass, (0, 0, z), r)
        if length:
            body.disc(brass, (0, 0, 0), r, length, hole=inner or 0.001, n=48)
        body.place(name, at, rotation)
        light(
            name + "Shade",
            "Blocker",
            (0, 0, 0),
            at,
            **{
                "Blocker shape": name,
                "Blocker radius": r,
                "Blocker inner radius": inner,
                "Blocker length": length,
            },
        ).rotation_euler = rotation
    return """
    714 read-mailbox if wave else t 1 - 0 max .1 * sin-rev then 1.35 *
    dup INDEXOF_X_POS {Lamp} write-actor-mailbox
    INDEXOF_X_POS {Bulb} write-actor-mailbox
    enabled INDEXOF_POINT_SHADOW {Lamp} write-actor-mailbox
    """
