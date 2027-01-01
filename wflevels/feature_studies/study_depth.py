"""An engine viewport for a host-operated dive console."""

from scene import start, Shape, material, pi, shot


def build():
    start(eye=(0, -8, 1), ambient=(0.41, 0.57, 0.78), sky=0x062D43)
    shot("Side", (4, -7, 2.7), (0, 0, 0))
    yellow = material("Enamel", (1, 0.61, 0.04))
    dark = material("Frame", (0.064, 0.2, 0.33))
    bubble = material("Glass", (0.23, 0.89, 0.87), flat=True)
    rust = material("Hull", (0.49, 0.27, 0.19))
    craft = Shape().ball(yellow, (0, 0, 0), (2, 1.19, 1.2))
    for i in (-1, 0, 1):
        craft.disc(dark, (i * 0.99, -0.88, 0.04), 0.43, 0.51, (pi / 2, 0, 0))
        craft.disc(bubble, (i * 0.99, -1.17, 0.04), 0.302, 0.15, (pi / 2, 0, 0))
    craft.box(yellow, (0, 0, 1.14), (0.99, 0.81, 0.53)).box(
        dark, (0.1, 0, 1.64), (0.16, 0.2, 0.76)
    )
    craft.box(dark, (0.29, 0, 1.97), (0.57, 0.2, 0.18)).box(
        yellow, (-2.03, 0, 0), (0.61, 0.19, 1.37)
    )
    craft.place("Sub")
    wreck = Shape().box(rust, (0, 0, 0), (21, 2, 2))
    for i in range(-5, 6):
        wreck.disc(dark, (1.9 * i, -1.04, 0), 0.51, 0.17, (pi / 2, 0, 0))
        wreck.disc(rust, (1.9 * i, -1.15, 0), 0.5, 0.09, (pi / 2, 0, 0), 24, 0.425)
        wreck.ball(bubble, (i * 1.73, 0, 3 + (i * i) % 7), 0.075)
    wreck.box(rust, (4, 0, 1.4), (7, 1, 2)).box(
        rust, (4, 0, 3.31), (1.3, 1, 2.4)
    ).place("Wreck", (0, 4, -5), (0, -0.13, 0))
    return """
    : depth 730 read-mailbox ;
    4096 held if 0 730 write-mailbox else depth drive dt * 2 * + 0 max 8 min 730 write-mailbox then
    depth 5 - INDEXOF_Z_POS {Wreck} write-actor-mailbox
    wave .19 * INDEXOF_Z_POS {Sub} write-actor-mailbox
    drive .037 * INDEXOF_ROTATION_B {Sub} write-actor-mailbox
    """
