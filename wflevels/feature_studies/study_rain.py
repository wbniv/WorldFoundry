"""A watercolor branch with ripe persimmons on paper."""

from scene import start, material, Shape
from surface import switch
import bpy


def build():
    start(
        eye=(0, -8.4, 0),
        sky=0xF5E4BC,
        settings="beechsettings",
        Wash=92,
        Granulation=95,
        **{"Paper tooth": 91, "Edge pigment": 88},
    )
    bpy.data.objects["Camera"]["wf_Watercolor"] = True
    bark = material("Bark", (0.23, 0.12, 0.09))
    red = material("Red", (1, 0.16, 0.048))
    orange = material("Orange", (1, 0.34, 0.046))
    green = material("Leaf", (0.34, 0.53, 0.08))
    for mat in [bark, red, orange, green]:
        mat["wf_shader"] = "WCOL"
    stem = Shape().box(bark, (0, 0, 1.46), (16, 0.17, 0.28), (0, 0.19, 0))
    for i, x in enumerate([-4.12, -1.64, 1.05, 3.92]):
        z = 1.46 - x * 0.19
        r = [0.88, 1.17, 1, 0.81][i]
        d = 0.78 if i % 2 else 1.55
        stem.box(bark, (x, 0, z - d / 2), (0.107, 0.106, d + 0.28), (0, -0.09, 0))
        stem.ball(
            orange if i % 2 else red,
            (x, -0.14, z - d - r * 0.82),
            (r, r * 0.94, r * 0.886),
            24,
        )
        for k in [-1, 1]:
            stem.ball(
                green,
                (x + 0.53 * k, -0.58, z - d + 0.1),
                (0.68, 0.15, 0.22),
                12,
                (0, -0.33 * k, 0),
            )
        stem.ball(green, (x + 1.12, 0, z + 0.19), (1, 0.2, 0.44), 12, (0, -0.48, 0))
    stem.place("Harvest")
    return (
        switch("Wash", 92, 0)
        + "wave .032 * INDEXOF_ROTATION_C {Harvest} write-actor-mailbox"
    )
