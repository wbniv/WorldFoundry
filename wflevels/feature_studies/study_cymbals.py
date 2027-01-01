"""Matched cymbals under a moving point lamp. One has a circular brush grain."""

from scene import Shape, smooth
from surface import studio, switch, metal


def build():
    script = studio(style=6, other=5, eye=(0, -7, 3))
    for i, x in enumerate([-2.84, 2.84]):
        mat = metal("Bronze" + str(i), (0.92, 0.56, 0.16), i)
        cymbal = Shape().lathe(
            mat,
            (0, 0, 0),
            [
                (0.09, 0.55),
                (0.25, 0.52),
                (0.52, 0.21),
                (1, 0.11),
                (2.36, 0),
                (2.52, -0.085),
                (2.50, -0.12),
                (1, -0.02),
                (0.09, 0.38),
            ],
            64,
        )
        for r in [1.1, 1.15, 1.91, 1.97, 2.33]:
            z = 0.19 - 0.08 * r
            cymbal.lathe(
                mat, (0, 0, 0), [(r - 0.01, z), (r, z + 0.026), (r + 0.01, z)], 64
            )
        cymbal.faces = [tuple(reversed(face)) for face in cymbal.faces]
        smooth(cymbal.place("Bell" + str(i), (x, 0, 0), (1, 0, 0)), grain=True)
        script += (
            f"wave .08 * .16 + INDEXOF_ROTATION_A {{Bell{i}}} write-actor-mailbox\n"
        )
    return script + switch("Rings", 6, 5)
