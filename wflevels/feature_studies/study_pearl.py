"""Polished pearl and fluted shell. Compare specular to diffuse shading."""

from math import cos, sin
from scene import material, Shape, smooth
from surface import studio, switch, metal


def build():
    script = studio(eye=(0, -6.1, 1.5))
    bead = metal("Obsidian", (0.115, 0.23, 0.35))
    smooth(Shape().ball(bead, (0, 0, 0), 1.58, 48).place("Pearl", (0, 0, 0.22)))
    shell = Shape()
    nacre = material("Nacre", (0.96, 0.53, 0.39))
    gold = material("Edge", (0.99, 0.79, 0.41))
    for i in range(19):
        a = (i - 9) * 0.17
        x, z = sin(a), cos(a)
        shell.ball(
            nacre, (1.96 * x, 1.25, -1.47 + 1.95 * z), (0.405, 0.23, 2.1), 12, (0, a, 0)
        )
        shell.ball(gold, (3.88 * x, 1.25, -1.47 + 3.88 * z), 0.13, 10)
        shell.ball(
            nacre, (1.6 * x, -0.9 * z, -1.27), (0.38, 1.64, 0.3), 12, (0.1, 0, a)
        )
    shell.place("Shell")
    return script + switch("Highlight strength", 160, 0)
