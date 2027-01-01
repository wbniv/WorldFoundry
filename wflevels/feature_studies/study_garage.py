"""A lacquered fender beneath an adjustable linear light."""

from scene import Shape, material, smooth, pi
from surface import studio, metal
import bpy


def build():
    studio(eye=(0, -7.9, 1.45), **{"Highlight size": 20})
    bpy.data.objects["Lamp"].rotation_euler[2] = pi / 2
    red = metal("Candy", (0.89, 0.045, 0.024))
    trim = metal("Chrome", (0.65, 0.86, 0.93))
    rubber = material("Rubber", (0.04, 0.05, 0.08))
    bulb = material("LampGlass", (1, 0.89, 0.52), flat=True)
    smooth(Shape().ball(red, (0, 0, 0), (5, 2.3, 1.52), 48).place("Hood", (0, 1.1, 0)))
    pair = Shape()
    for sign in (-1, 1):
        x = sign * 3.62
        smooth(
            Shape()
            .ball(red, (0, 0, 0), (1.32, 2.24, 1.64), 32)
            .place("Arch" + str(sign + 1), (x, 0.45, -0.36))
        )
        pair.disc(trim, (x, -1.72, -0.05), 0.67, 0.36, (pi / 2, 0, 0)).disc(
            bulb, (x, -1.93, -0.05), 0.55, 0.1, (pi / 2, 0, 0)
        )
        pair.disc(rubber, (x, 0.4, -1.6), 1.1, 1.1, (0, pi / 2, 0))
    pair.box(rubber, (0, -1.24, -0.76), (5.05, 0.22, 1.1))
    for i in range(-10, 11):
        pair.box(trim, (i * 0.235, -1.39, -0.76), (0.091, 0.1, 1.1))
    pair.box(trim, (0, -1.49, -1.42), (9.3, 0.31, 0.21)).box(
        rubber, (0, 0, -2.73), (20, 22, 0.13)
    ).place("Grille")
    return "wave 2 * INDEXOF_X_POS {Lamp} write-actor-mailbox enabled 7 * INDEXOF_LAMP_LENGTH {Lamp} write-actor-mailbox"
