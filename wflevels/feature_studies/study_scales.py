"""The same small opaque mesh repeated along the contours of a mosaic fish."""

from math import sqrt
from scene import Shape, actor, start, material, pi, toggle


def build():
    start(
        eye=(0, -7.2, 0),
        settings="faerysettings",
        **{"Static batching": 1, "Frustum culling": 1},
    )
    colors = [
        (0.04, 0.29, 0.49),
        (0.06, 0.73, 0.73),
        (0.36, 0.95, 0.83),
        (0.98, 0.62, 0.14),
        (1, 0.33, 0.14),
    ]
    tiles = []
    for i, rgb in enumerate(colors):
        glaze = material("Glaze" + str(i), rgb)
        tiles.append(
            [
                Shape()
                .lathe(
                    glaze,
                    (0, 0, 0),
                    [(0.21, 0), (0.19, 0.07), (0.001, 0.085 + j * 0.003)],
                    6,
                    (pi / 2, 0, 0),
                )
                .mesh(f"Tile{i}_{j}")
                for j in range(12)
            ]
        )
    placements = []
    for row in range(-8, 9):
        z = 0.31 * row
        width = 4.29 * sqrt(1 - (z / 2.6) ** 2)
        for col in range(-16, 16):
            x = 0.37 * (col + 0.5 * (row % 2))
            tail = -5.9 < x < -3.3 and abs(z) < 0.88 * (-3.3 - x)
            if abs(x - 0.65) > width and not tail:
                continue
            stripe = round(col + 0.064 * row * row) % 8
            value = 3 if stripe == 0 or row == 0 else (row + 9) // 6
            if tail or x > 3.1:
                value = 4 if row % 4 else 3
            placements.append((value, x, z))
    # Opaque tiles are disjoint. Group compatible materials in submission order.
    for n, (value, x, z) in enumerate(sorted(placements)):
        actor("Scale" + str(n), "platform", (x, 0, z), tiles[value][n % 12])
    ink = material("Ink", (0.01, 0.04, 0.085))
    gold = material("Gold", (1, 0.86, 0.4))
    pearl = material("Glint", (0.98, 1, 1), flat=True)
    eye = (
        Shape().ball(gold, (3.28, -0.2, 0.6), 0.51).ball(ink, (3.28, -0.36, 0.6), 0.402)
    )
    eye.ball(pearl, (3.39, -0.73, 0.72), 0.102)
    for x, z, r in [(5.2, 0.4, 0.18), (5.66, 0.98, 0.26), (5.1, 1.72, 0.115)]:
        eye.disc(pearl, (x, 0, z), r, 0.03, (pi / 2, 0, 0), 24, r - 0.043)
    eye.place("Detail")
    return (
        toggle("Static batching")
        + "714 read-mailbox if wave else 0 then 1.1 * INDEXOF_X_POS {Main} write-actor-mailbox"
    )
