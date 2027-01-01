"""A small carousel of empty egg cups populated by actual template spawns."""

from scene import Shape, material, start


def build():
    start(eye=(0, -7, 2), ambient=(0.58, 0.61, 0.72))
    cups = Shape()
    ivory = material("Porcelain", (0.86, 0.92, 0.98))
    gold = material("Metal", (0.99, 0.58, 0.05))
    ink = material("Pupil", (0.018, 0.069, 0.083))
    for x in [-4.65, -1.55, 1.55, 4.65]:
        cups.lathe(
            ivory,
            (x, 0, -1),
            [
                (0.86, -1.01),
                (0.21, -0.75),
                (0.23, -0.36),
                (0.97, 0.068),
                (1.21, 0.68),
                (1.095, 0.68),
                (0.62, 0.123),
            ],
            32,
        )
        cups.disc(gold, (x, 0, -0.31), 1.25, 0.074, hole=1.09)
    cups.place("Cups")
    for i, tint in enumerate([(0.035, 0.71, 0.83), (0.99, 0.29, 0.082)]):
        paint = material("Paint" + str(i), tint)
        chick = Shape().ball(paint, (0, 0, 0.42), (1.12, 1, 1.32))
        for d in (-1, 1):
            chick.ball(ink, (d * 0.4, -0.9, 0.81), 0.157, 14)
            chick.ball(ivory, (d * 0.38, -1.03, 0.88), 0.046, 8)
            chick.ball(
                gold, (d * 1.025, 0, 0.22), (0.24, 0.56, 0.63), 16, (0, 0.32 * d, 0)
            )
        chick.lathe(gold, (0, -1.05, 0.38), [(0.29, 0), (0.01, 0.48)], 8, (1.57, 0, 0))
        chick.disc(gold, (0, 0, 1.89), 0.063, 0.51)
        chick.ball(gold, (0, 0, 2.18), 0.215)
        chick.place(f"Chick{i}", (0, -80, 0), **{"Template Object": "True"})
    script = [
        ": count-hatched 730 read-mailbox ;",
        "action count-hatched 0 = | count-hatched 4 < & if",
        "count-hatched 3.1 * 4.65 - 0 0 alternate if {Chick1} else {Chick0} then spawn-template",
        "count-hatched 731 + write-mailbox count-hatched 1 + 730 write-mailbox then",
    ]
    for i in range(4):
        script += [
            f"count-hatched {i} > if t .7 * {i * 0.27:.3f} + sin-rev .16 * .21 + INDEXOF_Z_POS {731 + i} read-mailbox write-actor-mailbox then"
        ]
    return "\n".join(script)
