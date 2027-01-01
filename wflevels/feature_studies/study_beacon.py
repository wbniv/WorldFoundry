"""Steer a lighthouse from the actual Turn and Spread fields on the phone."""

from scene import start, Shape, material, setting, light, pi


def build():
    start(
        eye=(0, -9, 4),
        ambient=(0.24, 0.34, 0.57),
        sun=None,
        settings="tourbillonsettings",
        Turn=40,
        Spread=48,
        **{"Editor Label": "Remote lighthouse"},
    )
    gold = material("Glass", (1, 0.86, 0.27), flat=True)
    white = material("White", (0.91, 0.94, 0.88))
    red = material("Red", (0.96, 0.16, 0.08))
    navy = material("Navy", (0.07, 0.33, 0.53))
    harbor = Shape().box(navy, (0, 0, -2.65), (27, 33, 0.22))
    for i in range(5):
        harbor.disc(
            red if i % 2 else white, (0, 0, -2.04 + 0.89 * i), 1.27 - 0.1 * i, 0.92
        )
    harbor.disc(white, (0, 0, 2.13), 1.47, 0.17).disc(gold, (0, 0, 2.69), 0.75, 1.04)
    harbor.lathe(red, (0, 0, 3.24), [(1.44, 0), (0.04, 1)], 24)
    for i in range(-5, 6):
        harbor.lathe(
            white,
            (1.58 * i, 4, 0),
            [(1, -2.48), (0.52, 2 + i * i * 0.075), (0.01, 2.61 + i * i * 0.075)],
            8,
        )
    harbor.place("Tower")
    light(
        "Lamp",
        "Lamp",
        (1, 0.81, 0.46),
        (0, 0, 2.7),
        **{"Lamp power": 180.0, "Lamp reach": 20.0, "Lamp shadows": 0},
    ).rotation_euler = (0, 0.19, pi / 2)
    turn, _ = setting("Turn", 40)
    spread, _ = setting("Spread", 48)
    return f"""
    {turn} 360 / .25 + INDEXOF_ROTATION_C {{Lamp}} write-actor-mailbox
    {spread} dup 100 = if drop 0 then INDEXOF_LAMP_CONE {{Lamp}} write-actor-mailbox
    """
