"""The December 31 studio stack. See stack/stack.cpp for matching colliders."""

import bmesh
import bpy
from scene import Shape, actor, start, material


def cube(name, paint):
    mesh = bpy.data.meshes.new(name)
    mesh.materials.append(paint)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.87)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.075, segments=4)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def build():
    start(
        eye=(0, -5.6, 3.0),
        target=(-0.82, 0, 1.32),
        ambient=(0.56, 0.64, 0.78),
        sky=0x0B1B30,
    )
    tiles = [
        cube(name, material(name, color))
        for name, color in [
            ("Ivory", (0.98, 0.84, 0.68)),
            ("Jade", (0.035, 0.65, 0.58)),
            ("Brass", (0.97, 0.43, 0.105)),
        ]
    ]
    for i in range(9):
        actor(
            "Block" + str(i),
            "platform",
            ((i % 3) * 0.88 - 0.6, 0, 0.443 + 0.884 * (i // 3)),
            tiles[(i + i // 3) % 3],
        )
    shot = Shape().ball(material("Cherry", (0.96, 0.055, 0.025)), (0, 0, 0), 0.73, 40)
    # A small enamel marking makes rotation visible as the ball rolls away.
    shot.disc(
        material("Glint", (1, 0.84, 0.68), flat=True),
        (-0.26, -0.53, 0.43),
        0.085,
        0.01,
        (0.89, -0.36, 0),
    )
    shot.place("Shot", (-4.6, 0, 0.74))
    floor = Shape().box(
        material("Slate", (0.045, 0.085, 0.15)), (0, 0, -0.2), (60, 60, 0.4)
    )
    # Concentric bands of light around the impact area on the studio floor.
    for i in range(32):
        strength = (1 - i / 32) ** 2
        wash = material(
            "Pool" + str(i),
            (0.045 + 0.075 * strength, 0.085 + 0.19 * strength, 0.15 + 0.23 * strength),
        )
        floor.disc(
            wash, (0, 0, 0.002), (i + 1) * 0.26, 0.002, n=40, hole=max(0.001, i * 0.26)
        )
    light = material("Glow", (0.53, 1, 1), flat=True)
    halo = material("Halo", (0.055, 0.31, 0.40), flat=True)
    for x in (-4.6, -3.25, -1.9):
        floor.disc(halo, (x, 0, 0.009), 0.53, 0.005, n=48, hole=0.41)
        floor.disc(light, (x, 0, 0.015), 0.49, 0.005, n=48, hole=0.45)
    floor.place("Floor")
    code = ["799 read-mailbox if"]
    for i in range(10):
        name = "Block" + str(i) if i < 9 else "Shot"
        for j, field in enumerate(
            ("X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C")
        ):
            code.append(
                f"{800 + 6 * i + j} read-mailbox INDEXOF_{field} {{{name}}} write-actor-mailbox"
            )
    return "\n".join(code + ["then"])
