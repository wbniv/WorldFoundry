"""A carousel with a real roster of individually modeled attractions."""

from math import cos, sin, tau
from scene import start, Shape, material


def build():
    start(eye=(0, -9, 1.3), ambient=(0.65, 0.69, 0.77), settings="corollagaugesettings")
    red = material("Red", (0.98, 0.15, 0.13))
    gold = material("Gold", (1, 0.71, 0.08))
    white = material("Ivory", (0.97, 0.89, 0.69))
    mint = material("Mint", (0.025, 0.72, 0.65))
    dais = (
        Shape()
        .disc(red, (0, 0, -2.45), 4.4, 0.41, n=48)
        .disc(gold, (0, 0, -2.16), 4.36, 0.23, n=48)
    )
    dais.disc(mint, (0, 0, 0), 0.76, 5)
    script = ["phase INDEXOF_ROTATION_C {Carousel} write-actor-mailbox"]
    for i in range(16):
        a = tau * i / 16
        b = a + tau / 16
        x, y = 4.48 * cos(a), 4.48 * sin(a)
        dais.add(
            red if i % 2 else white,
            [(x, y, 2.23), (4.48 * cos(b), 4.48 * sin(b), 2.23), (0, 0, 4.38)],
            [(0, 1, 2)],
        )
        dais.ball(gold, (x, y, 2.22), 0.17, 10)
        dais.disc(gold, (x * 0.78, y * 0.78, 0), 0.055, 4.63, n=10)
        duck = Shape().ball(mint if i % 2 else white, (0, 0, 0), (0.51, 0.82, 0.48), 18)
        duck.ball(gold, (0, 0.46, 0.51), 0.37, 14).ball(
            red, (0, 0.8, 0.44), (0.26, 0.33, 0.123), 12
        )
        for d in (-1, 1):
            duck.ball(red, (d * 0.42, 0, 0), (0.17, 0.57, 0.27), 12)
        duck.place(f"Duck{i}", (x * 0.78, y * 0.78, 0))
        script.append(
            f"phase {i / 16:.5f} + dup cos-rev 3.494 * INDEXOF_X_POS {{Duck{i}}} write-actor-mailbox dup sin-rev 3.494 * INDEXOF_Y_POS {{Duck{i}}} write-actor-mailbox dup 3 * sin-rev .48 * INDEXOF_Z_POS {{Duck{i}}} write-actor-mailbox INDEXOF_ROTATION_C {{Duck{i}}} write-actor-mailbox"
        )
    dais.place("Carousel")
    return "\n".join(script)
