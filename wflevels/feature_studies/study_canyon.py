"""Rows of lanterns continue beyond both sides of the moving view."""

import math
from scene import Shape, actor, start, material, toggle


def build():
    start(
        eye=(0, -6, 1.9),
        target=(0, 1, 0.28),
        settings="faerysettings",
        **{"Frustum culling": 1, "Static batching": 0},
    )
    lit = material("Lit", (1, 0.54, 0.14), flat=True)
    red = material("Vermilion", (0.95, 0.12, 0.03))
    iron = material("Iron", (0.12, 0.21, 0.39))
    cord = material("Cord", (0.92, 0.63, 0.19))
    lamp = Shape().ball(red, (0, 0, 0), (0.69, 0.66, 0.88), 12)
    lamp.disc(lit, (0, 0, 0), 0.714, 0.66, n=12)
    for sign in (-1, 1):
        lamp.disc(iron, (0, 0, sign * 0.86), 0.48, 0.2, n=12)
    lamp.disc(cord, (0, 0, -1.24), 0.056, 0.58, n=8)
    lamp.disc(cord, (0, 0, 1.36), 0.027, 1.1, n=6)
    mesh = lamp.mesh("Lantern")
    for i in range(39):
        for j in range(4):
            x = (i - 19) * 1.98
            actor(
                f"Light{i}_{j}",
                "platform",
                (x + j * 0.72, j * 3, 1.17 * math.cos(i * 0.65) + j * 1.2 - 1.16),
                mesh,
            )
    return (
        toggle("Frustum culling")
        + "714 read-mailbox if wave else 0 then 14 * dup INDEXOF_X_POS {Main} write-actor-mailbox INDEXOF_X_POS {MainAim} write-actor-mailbox"
    )
