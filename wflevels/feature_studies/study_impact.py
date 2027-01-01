"""One short pendulum cycle with progressively falling dominoes."""

from scene import Shape, start, material, pi


def build():
    start(eye=(0, -7.8, 1), ambient=(0.51, 0.64, 0.74))
    dark = material("Rail", (0.09, 0.18, 0.31))
    gold = material("Brass", (1, 0.62, 0.13))
    red = material("Red", (0.99, 0.18, 0.08))
    pale = material("Ivory", (0.78, 0.95, 0.91))
    Shape().box(dark, (0, 0, -2.43), (15, 2.8, 0.45)).disc(
        gold, (-3, 0, 2.65), 0.39, 0.7, (pi / 2, 0, 0)
    ).place("Rail")
    Shape().disc(pale, (0, 0, -2.01), 0.046, 4).ball(gold, (0, 0, -4), 0.84).place(
        "Pendulum", (-3, 0, 2.65)
    )
    code = [
        ": cycle t 5 / dup floor - 5 * ;",
        "cycle 1.06 - .15 * sin-rev -.17 * INDEXOF_ROTATION_B {Pendulum} write-actor-mailbox",
    ]
    for i in range(9):
        x = -2.05 + i * 1.026
        tile = Shape().box(red if i % 2 else pale, (0, 0, 1.13), (0.34, 0.88, 2.25))
        tile.disc(dark, (0, -0.46, 1.79), 0.084, 0.07, (pi / 2, 0, 0), 10)
        tile.place("Domino" + str(i), (x, 0, -2.19))
        code.append(
            f"cycle {1.06 + i * 0.153:.3f} - 0 max 3 * 1 min .19 * INDEXOF_ROTATION_B {{Domino{i}}} write-actor-mailbox"
        )
    return "\n".join(code)
