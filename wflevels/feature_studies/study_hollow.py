"""Matching Blender and runtime ambient channels on a sleeping ceramic fox."""

from scene import start, Shape, material, smooth
import bpy


def build():
    fill = (0.38, 0.52, 0.72)
    start(eye=(0, -7, 3), target=(0, 0, 0.6), ambient=fill, sun=(1, 0.73, 0.46))
    world = bpy.data.worlds.new("Porcelain studio")
    world.color = fill
    bpy.context.scene.world = world
    clay = material("Clay", (0.95, 0.58, 0.33))
    cream = material("Cream", (1, 0.91, 0.74))
    ink = material("Ink", (0.08, 0.054, 0.12))
    fox = Shape().ball(clay, (0.55, 0.39, 0.42), (2.96, 2.31, 1.56), 32)
    fox.ball(clay, (-1.57, -0.61, 0.99), (1.69, 1.29, 1.34), 24)
    for d in (-1, 1):
        ear = (-1.57 + d * 0.99, -0.47, 1.48)
        fox.lathe(
            clay, ear, [(0.66, 0), (0.47, 0.94), (0.055, 1.73)], 8, (0, 0.22 * d, 0)
        )
        fox.ball(
            ink,
            (ear[0] + d * 0.24, -0.91, 2.37),
            (0.29, 0.13, 0.6),
            12,
            (0, 0.22 * d, 0),
        )
        fox.ball(cream, (-1.57 + d * 0.52, -1.57, 0.68), (0.88, 0.51, 0.53), 16)
        fox.ball(
            ink,
            (-1.57 + d * 0.72, -1.785, 1.24),
            (0.304, 0.099, 0.067),
            12,
            (0, 0.24 * d, 0),
        )
    fox.ball(ink, (-1.57, -2.12, 0.79), (0.22, 0.16, 0.134), 12)
    fox.ball(clay, (1, -1.62, 0.04), (2.63, 0.83, 0.84), 24, (0, -0.1, 0))
    fox.ball(cream, (-0.75, -1.71, -0.11), (0.92, 0.77, 0.72), 18)
    smooth(fox.place("Fox"))
    Shape().disc(ink, (0, 0, -1.21), 4, 0.32, n=48).place("Base")
    return "\n".join(
        [
            f"enabled {c} * {3048 + i} {{Fill}} write-actor-mailbox"
            for i, c in enumerate(fill)
        ]
        + ["wave .075 * INDEXOF_ROTATION_C {Fox} write-actor-mailbox"]
    )
