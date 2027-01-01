"""A miniature cable railway behind eight independently drifting snow layers."""

import random
from scene import start, Shape, material


def build():
    start(eye=(0, -10, 0), ambient=(0.56, 0.64, 0.79), sky=0x122E52)
    snow = material("Snow", (0.95, 0.98, 1), flat=True)
    scarlet = material("Scarlet", (0.99, 0.085, 0.05))
    steel = material("Steel", (0.08, 0.19, 0.26))
    rock = material("Pine", (0.018, 0.24, 0.215))
    gold = material("Light", (1, 0.72, 0.22), flat=True)
    hill = Shape().box(steel, (0, 1, 2), (30, 0.1, 0.083), (0, -0.25, 0))
    rng = random.Random(711)
    for i in range(-10, 11):
        z = rng.uniform(-6, -3.5)
        hill.lathe(rock, (i * 1.16, 3, z), [(1.86, -3), (0.86, 1.9), (0.037, 4)], 9)
        hill.lathe(snow, (i * 1.16, 3, z), [(0.81, 2.22), (0.016, 4.34)], 9)
    hill.place("Woods")
    car = (
        Shape()
        .box(scarlet, (0, 0, 0), (3.54, 1.79, 2.4))
        .box(snow, (0, 0, 1.21), (3.79, 1.9, 0.18))
    )
    car.box(steel, (0, 0, 1.66), (0.17, 0.27, 0.92)).box(
        steel, (0, 0, -1.21), (3.32, 1.63, 0.16)
    )
    for x in [-1.08, 0, 1.08]:
        car.box(gold, (x, -0.91, 0.24), (0.88, 0.1, 1.34))
    car.place("Tram", (0, 1, 0))
    lines = [
        "wave 4 * dup INDEXOF_X_POS {Tram} write-actor-mailbox .255 * INDEXOF_Z_POS {Tram} write-actor-mailbox"
    ]
    for i in range(8):
        layer = Shape()
        for j in range(70):
            x, z = rng.uniform(-9.5, 9.5), rng.uniform(-5.8, 5.8)
            r = 0.024 + i * 0.004
            # Duplicate the next span so a wrap never leaves an empty strip.
            for dz in (0, 11.6):
                layer.add(
                    snow,
                    [
                        (x - r, 0, z + dz),
                        (x, 0, z + r + dz),
                        (x + r, 0, z + dz),
                        (x, 0, z - r + dz),
                    ],
                    [(0, 1, 2, 3)],
                )
        layer.place(f"Snow{i}", (0, -0.32 - i * 0.44, 0))
        lines.extend(
            [
                f"t {i * 0.12 + 0.65:.3f} * 11.6 / dup floor - -11.6 * INDEXOF_Z_POS {{Snow{i}}} write-actor-mailbox",
                f"phase {i * 0.111:.3f} + sin-rev .49 * wave enabled if 1.4 else -1.4 then * + INDEXOF_X_POS {{Snow{i}}} write-actor-mailbox",
                f"alternate {int(i != 4)} * if -22 else {-0.32 - i * 0.44:.3f} then INDEXOF_Y_POS {{Snow{i}}} write-actor-mailbox",
            ]
        )
    return "\n".join(lines)
