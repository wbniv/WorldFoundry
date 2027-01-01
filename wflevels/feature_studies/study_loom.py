"""A moving, foreshortened textile with a known repeat period."""

import numpy as np
from scene import start, actor, toggle, material, Shape
from fabric import panel


def build():
    start(eye=(0, -6, 2.55), target=(0, 6, 0), ambient=(0.72, 0.8, 0.88), sky=0x192031)
    y, x = np.mgrid[:256, :256]
    weave = ((x // 3 + y // 3) % 2) * 0.43 + 0.55
    bands = (np.abs(x - 128) + np.abs(y - 128)) // 12 % 3
    cloth = (
        np.array([[0.09, 0.52, 0.62], [0.95, 0.68, 0.17], [0.89, 0.22, 0.095]])[bands]
        * weave[:, :, None]
    )
    cloth[:, [8, 9, 246, 247]] = (1, 0.94, 0.79)
    mat = panel("Weave", cloth, 3, 3)
    for i in range(9):
        actor("Loom" + str(i), "platform", (0, 6 * i, 0), mat)
    wood = material("Wood", (0.57, 0.21, 0.09))
    bar = Shape()
    for d in (-1, 1):
        bar.box(wood, (d * 3.18, 22, 0), (0.32, 52, 0.3))
    bar.place("Edge")
    return toggle("Mipmapping") + "wave 1.3 * INDEXOF_X_POS {Main} write-actor-mailbox"
