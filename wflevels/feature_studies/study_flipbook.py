"""A numbered wheel and continuous ribbon for inspecting adjacent recorded frames."""

from math import cos, sin, tau
from scene import start, Shape, material, pi


def build():
    start(eye=(0, -7.2, 0), ambient=(0.71, 0.76, 0.84))
    dark = material("Indigo", (0.055, 0.12, 0.23))
    coral = material("Orange", (1, 0.28, 0.07), flat=True)
    gold = material("Gold", (1, 0.71, 0.16))
    paper = material("Ivory", (0.93, 0.92, 0.81), flat=True)
    blue = material("Turquoise", (0.03, 0.8, 0.72), flat=True)
    wheel = Shape().disc(dark, (0, 0, 0), 3.57, 0.24, (pi / 2, 0, 0), 64)
    wheel.disc(gold, (0, -0.14, 0), 3.57, 0.12, (pi / 2, 0, 0), 64, 3.42)
    segments = [
        (0, 0.315),
        (0.18, 0.16),
        (0.18, -0.16),
        (0, -0.315),
        (-0.18, -0.16),
        (-0.18, 0.16),
        (0, 0),
    ]
    for i, digit in enumerate(
        [
            "abcdef",
            "bc",
            "abged",
            "abgcd",
            "fgbc",
            "afgcd",
            "afgcde",
            "abc",
            "abcdefg",
            "abcdfg",
        ]
    ):
        a = tau * i / 10
        for segment in digit:
            j = ord(segment) - 97
            x, z = segments[j]
            z += 2.79
            size = (0.36, 0.06, 0.067) if j in [0, 3, 6] else (0.066, 0.06, 0.32)
            wheel.box(
                paper,
                (x * cos(a) + z * sin(a), -0.21, z * cos(a) - x * sin(a)),
                size,
                (0, a, 0),
            )
    for i in range(75):
        a = tau * i / 75
        wheel.ball(
            blue if i < 53 else coral,
            (1.83 * sin(a), -0.36, 1.32 * cos(a) + 0.35 * sin(3 * a)),
            0.124,
            8,
        )
    wheel.place("Wheel")
    Shape().add(
        coral, [(-0.44, 0, 3.75), (0, 0, 3.21), (0.44, 0, 3.75)], [(0, 1, 2)]
    ).place("Index", (0, -0.52, 0))
    return "phase -3 * INDEXOF_ROTATION_B {Wheel} write-actor-mailbox"
