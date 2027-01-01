"""A short, steerable beam picks mushrooms from three rows."""

from scene import Shape, material, start, light, pi


def build():
    start(eye=(0, -8, 5), target=(0, 1, 0), sun=None, ambient=(0.11, 0.15, 0.24))
    spots = material("Spots", (0.99, 0.92, 0.7))
    moss = material("Moss", (0.15, 0.44, 0.32))
    caps = [
        material("Cap" + str(i), c)
        for i, c in enumerate(
            [(0.99, 0.22, 0.1), (0.88, 0.52, 0.07), (0.48, 0.37, 0.95)]
        )
    ]
    grove = Shape().box(moss, (0, 2, -0.5), (23, 16, 0.3))
    for j in range(3):
        for i in range(-3, 4):
            x = i * 2.05 + 0.42 * (j % 2)
            y = 3 * j - 1.5
            z = (i + j) % 3 * 0.13 + 0.68
            grove.lathe(spots, (x, y, 0), [(0.29, -0.35), (0.19, z)], 10)
            grove.lathe(
                caps[(i + j) % 3],
                (x, y, z),
                [(0.04, -0.1), (0.87, -0.04), (0.7, 0.39), (0.31, 0.59), (0.02, 0.62)],
                16,
            )
            for dx in [-0.43, 0, 0.43]:
                grove.ball(
                    spots, (x + dx, y - 0.47, z + 0.35 if dx else z + 0.53), 0.105, 8
                )
    grove.place("Grove")
    glow = material("Glow", (1, 0.96, 0.56), flat=True)
    Shape().ball(glow, (0, 0, 0), 0.24).place("Bug", (0, -3.6, 1.97))
    light(
        "Beam",
        "Lamp",
        (1, 0.91, 0.65),
        (0, -3.6, 1.97),
        **{
            "Lamp cone": 76.0,
            "Lamp reach": 15.0,
            "Lamp power": 80.0,
            "Lamp shadows": 0,
        },
    ).rotation_euler = (0, 0.21, pi / 2)
    return """
    wave 4.5 * dup INDEXOF_X_POS {Bug} write-actor-mailbox INDEXOF_X_POS {Beam} write-actor-mailbox
    enabled if 76 else 24 then INDEXOF_LAMP_CONE {Beam} write-actor-mailbox
    alternate if 5 else 15 then INDEXOF_POINT_RANGE {Beam} write-actor-mailbox
    """
