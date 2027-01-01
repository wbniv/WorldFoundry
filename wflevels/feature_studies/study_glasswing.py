"""Layers of colored glass above an inlaid tile."""

from scene import material, Shape, start, pi


def build():
    start(eye=(0, -8.6, 0), ambient=(0.8, 0.81, 0.89))
    ivory = material("Ivory", (0.88, 0.83, 0.69))
    navy = material("Navy", (0.075, 0.14, 0.23))
    copper = material("Copper", (0.95, 0.52, 0.085))
    wall = Shape()
    for j in range(-5, 6):
        for i in range(-10, 11):
            wall.box(
                ivory if (i + j) % 2 else navy,
                (i * 0.88, 1.6, j * 0.88),
                (0.838, 0.1, 0.838),
            )
    wall.place("Tile")
    body = Shape().ball(copper, (0, -0.42, 0), (0.34, 0.31, 2.38))
    for sign in (-1, 1):
        body.disc(copper, (sign * 0.45, -0.44, 2.44), 0.04, 1.86, (0, 0.55 * sign, 0))
        body.ball(copper, (sign * 0.94, -0.44, 3.28), 0.125)
    body.place("Body")
    code = []
    for i, d in enumerate((-1, 1)):
        mat = material("Glass" + str(i), [(0.01, 0.85, 0.8), (0.94, 0.23, 0.11)][i])
        mat["wf_opacity"] = 1.0
        wing = Shape().disc(mat, (0, 0, 0), 1, 0.034, (pi / 2, 0, 0), 36)
        for z, r, angle in [(1.19, 1.38, 0.52), (-1.27, 1.03, -0.51)]:
            wing.ball(mat, (d * 2.11, 0, z), (2.66, 0.078, r), 16, (0, -angle * d, 0))
        wing.place(f"Wing{i}", (0, -i * 0.21, 0))
        code += [
            f"wave .135 * .013 + {d} * INDEXOF_ROTATION_B {{Wing{i}}} write-actor-mailbox",
            f"enabled if .57 else 1 then INDEXOF_MATERIAL_OPACITY {{Wing{i}}} write-actor-mailbox",
        ]
    return "\n".join(code)
