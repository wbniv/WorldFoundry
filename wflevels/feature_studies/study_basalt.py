"""A directional light falls in parallel on carved basalt heads."""

from scene import start, material, Shape, actor


def build():
    start(eye=(0, -7, 0.7), ambient=(0.18, 0.27, 0.33), sun=(1, 0.78, 0.55))
    stone = material("Basalt", (0.63, 0.69, 0.74))
    inner = material("Inset", (0.049, 0.12, 0.18))
    gold = material("Brass", (1, 0.61, 0.17))
    head = Shape().lathe(
        stone, (0, 0, 0), [(1.35, -2.6), (1.85, 1.45), (1.38, 2.53), (0.04, 2.83)], 8
    )
    for d in (-1, 1):
        head.box(stone, (0.82 * d, -1.5, 0.87), (1.66, 0.85, 0.68), (0, -0.14 * d, 0))
        head.ball(inner, (0.76 * d, -1.56, 0.27), (0.52, 0.26, 0.39), 8)
        head.ball(gold, (0.76 * d, -1.79, 0.27), 0.185, 8)
        head.disc(gold, (1.78 * d, 0, -0.46), 0.54, 0.22, (1.57, 0, 0), 14, 0.36)
    head.box(stone, (0, -1.73, -0.086), (0.56, 1.09, 1.63), (0.13, 0, 0))
    head.box(inner, (0, -1.49, -1.55), (1.66, 0.48, 0.13))
    head.box(gold, (0, -1.29, 1.78), (2.41, 0.22, 0.24))
    mesh = head.mesh("Carving")
    for i, x in enumerate([-6.4, 0, 6.4]):
        actor("Idol" + str(i), "platform", (x, 3 if x else -0.6, 0), mesh)
    return (
        "wave .255 * .25 + INDEXOF_ROTATION_C {Key} write-actor-mailbox\n"
        + "\n".join(
            f"enabled {v} * {3048 + i} {{Key}} write-actor-mailbox"
            for i, v in enumerate([1, 0.78, 0.55])
        )
    )
