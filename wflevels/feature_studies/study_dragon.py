"""A masked paper dragon with swept horns, folding fins and a pearl."""

from scene import Shape, material, smooth
from surface import metal, studio, switch


def build():
    script = studio(style=2, other=4, eye=(0, -8.7, 1))
    red = metal("Lacquer", (0.87, 0.125, 0.065))
    gold = metal("Fin", (1, 0.64, 0.13))
    eye = material("Ivory", (1, 0.9, 0.66))
    ink = material("Ink", (0.04, 0.055, 0.115))
    face = (
        Shape()
        .ball(red, (0, 0, 0.13), (1.9, 1.25, 1.78), 16)
        .ball(red, (0, -1.14, -0.46), (1.48, 0.9, 0.79), 16)
    )
    for d in (-1, 1):
        face.ball(ink, (d * 0.57, -1.936, -0.27), (0.17, 0.13, 0.107), 10)
        face.ball(eye, (d * 0.94, -0.98, 0.46), (0.51, 0.32, 0.52), 16).ball(
            ink, (d * 0.879, -1.22, 0.47), 0.261, 14
        )
        face.ball(eye, (d * 0.81, -1.42, 0.59), 0.088, 8)
        face.ball(
            gold, (d * 1.05, -1.23, 0.98), (0.88, 0.17, 0.18), 10, (0, -0.33 * d, 0)
        )
        face.lathe(
            gold,
            (d * 0.97, 0, 1.17),
            [(0.36, 0), (0.17, 0.8), (0.033, 2)],
            7,
            (0.28, 0.55 * d, 0),
        )
        for j in range(5):
            z = 1.47 - 0.59 * j
            face.add(
                red if j % 2 else gold,
                [
                    (1.18 * d, 0.4, z + 0.35),
                    (d * (4.65 - 0.27 * j), 0.6, z + 1.01 - 0.29 * j),
                    (1.18 * d, 0.4, z - 1),
                    (2.56 * d, -0.4, z - 0.25),
                ],
                [(0, 1, 3), (1, 2, 3)],
            )
        face.lathe(eye, (d * 0.94, -1.25, -1), [(0.02, -0.7), (0.22, 0.2)], 7)
    smooth(face.place("Mask"))
    smooth(
        Shape()
        .ball(metal("Pearl", (0.31, 0.83, 0.94), 1), (0, 0, 0), 0.84, 32)
        .place("Orb", (0, -0.9, -2.23))
    )
    return (
        script
        + switch("Rings", 2, 1)
        + "wave .058 * INDEXOF_ROTATION_C {Mask} write-actor-mailbox"
    )
