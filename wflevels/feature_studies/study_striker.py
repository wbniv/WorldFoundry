"""Twelve lacquered blocks and a striped shot, driven by the gallery's live Jolt study."""

from scene import Shape, actor, start, material, pi


def cube(name, paint, edge, spot):
    # Chamfer the twelve edges so adjacent faces stay distinct after settling.
    mesh = Shape()
    for axis in range(3):
        for sign in (-1, 1):
            faces = []
            for radius, dist in ((0.69, 0.63), (0.63, 0.69)):
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    point = [x * radius, y * sign * radius, sign * dist]
                    faces.append(point[axis:] + point[:axis])
            mesh.add(paint, faces[4:], [(0, 1, 2, 3)])
            if axis == 0:
                mesh.add(
                    edge,
                    faces,
                    [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)],
                )
    # The four vertical bevels meet the end caps.
    for i in range(4):
        mesh.add(
            edge,
            [
                (0.63, 0.69, -0.63),
                (0.69, 0.63, -0.63),
                (0.69, 0.63, 0.63),
                (0.63, 0.69, 0.63),
                (0.63, 0.63, 0.69),
                (0.63, 0.63, -0.69),
            ],
            [(0, 3, 2, 1), (3, 4, 2), (0, 1, 5)],
            rot=(0, 0, i * pi / 2),
        )
    mesh.disc(spot, (0, -0.692, 0), 0.39, 0.006, (pi / 2, 0, 0), 32, 0.32)
    mesh.disc(spot, (0, -0.692, 0), 0.105, 0.006, (pi / 2, 0, 0))
    return mesh.mesh(name)


def build():
    start(
        eye=(0, -6.6, 3.5),
        target=(0, 0, 1.95),
        ambient=(0.53, 0.61, 0.70),
        sky=0x0B1B30,
    )
    cream = material("Ivory", (0.99, 0.88, 0.65))
    edge = material("Rim", (0.08, 0.14, 0.22))
    tiles = [
        cube("Tile" + str(i), material("Glaze" + str(i), color), edge, cream)
        for i, color in enumerate(
            [
                (0.025, 0.52, 0.58),
                (0.96, 0.26, 0.08),
                (0.085, 0.28, 0.66),
                (0.84, 0.52, 0.055),
            ]
        )
    ]
    for i in range(12):
        actor(
            "Block" + str(i),
            "platform",
            ((i % 4 - 1.5) * 1.41, 0, 0.70 + 1.39 * (i // 4)),
            tiles[(i + i // 4) % 4],
        )
    shot = Shape().ball(material("Cherry", (0.96, 0.035, 0.02)), (0, 0, 0), 0.45, 32)
    shot.disc(cream, (0, 0, 0), 0.453, 0.11, (0, 0.43, 0), 32)
    shot.ball(edge, (0.12, -0.41, 0.13), 0.075, 12)
    shot.place("Shot", (0, -1.55, 0.45))
    floor = Shape().box(
        material("Slate", (0.045, 0.085, 0.15)), (0, 0, -0.2), (60, 60, 0.4)
    )
    grid = material("Lines", (0.135, 0.24, 0.34))
    for i in range(-10, 11):
        floor.box(grid, (i * 1.41, 0, 0.002), (0.019, 28, 0.004))
        floor.box(grid, (0, i * 1.41, 0.002), (28, 0.019, 0.004))
    floor.place("Floor")
    # The web host publishes positions and Euler angles in revolutions.
    code = ["799 read-mailbox if"]
    for i in range(13):
        name = "Block" + str(i) if i < 12 else "Shot"
        for j, field in enumerate(
            ("X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C")
        ):
            code.append(
                f"{800 + 6 * i + j} read-mailbox INDEXOF_{field} {{{name}}} write-actor-mailbox"
            )
    return "\n".join(code + ["then"])
