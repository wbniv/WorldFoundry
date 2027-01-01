"""Separate finite-radius point lights and small, local static mesh bounds."""

from scene import start, Shape, material, toggle, light, pi


def build():
    start(
        eye=(0, -8, 0.92),
        ambient=(0.055, 0.058, 0.11),
        sun=None,
        settings="faerysettings",
        **{"Filter lights per draw": 1, "Static batching": 0},
    )
    tile = material("Tile", (0.77, 0.78, 0.92))
    iron = material("Iron", (0.05, 0.13, 0.19))
    colors = [
        (1, 0.3, 0.1),
        (0.25, 0.8, 1),
        (1, 0.49, 0.11),
        (0.13, 1, 0.5),
        (0.97, 0.21, 0.59),
        (0.28, 0.42, 1),
        (0.41, 1, 0.56),
        (1, 0.45, 0.04),
    ]
    for i, color in enumerate(colors):
        x = (i - 3.5) * 2.6
        light(
            "Lamp" + str(i),
            "Point",
            color,
            (x, -0.93, 0.86),
            **{"Point power": 5.0, "Point range": 2.82},
        )
        glass = material("Glow" + str(i), color, flat=True)
        building = Shape().box(tile, (0, 0, 0.46), (2.46, 0.41, 5.64))
        building.box(iron, (0, -0.25, -0.12), (1.86, 0.25, 3.52))
        for k in (-1, 1):
            building.box(tile, (0.39 * k, -0.41, -0.42), (0.69, 0.21, 2.46))
        building.disc(iron, (0, -0.47, 1.22), 0.88, 0.22, (pi / 2, 0, 0), 24)
        building.ball(glass, (0, -0.92, 0.86), 0.27, 16)
        building.box(tile, (0, -0.62, -2.24), (2.52, 1.96, 0.27))
        building.place("Shop" + str(i), (x, 0, 0))
    return (
        toggle("Filter lights per draw")
        + "714 read-mailbox if wave else 0 then 4.2 * dup INDEXOF_X_POS {Main} write-actor-mailbox INDEXOF_X_POS {MainAim} write-actor-mailbox"
    )
