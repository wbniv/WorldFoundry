"""Use the standard Clocks time selector to light a miniature ferry crossing."""

from scene import start, material, Shape, setting, pi


def build():
    start(
        eye=(0, -8, 2.5),
        settings="midnightpainterssettings",
        **{"Time of day": 3},
        sky=0x182848,
    )
    sea = material("Water", (0.075, 0.43, 0.66))
    paint = material("Paint", (0.99, 0.32, 0.11))
    white = material("Ivory", (0.96, 0.87, 0.65))
    blue = material("Blue", (0.08, 0.16, 0.28))
    gold = material("Glow", (1, 0.64, 0.14), flat=True)
    dock = Shape().box(sea, (0, 0, -1.3), (80, 38, 0.2))
    lights = Shape()
    for i in range(-9, 10):
        h = 2.1 + (i * i * 77 % 13) * 0.27
        x = i * 1.72
        dock.box(blue, (x, 8, h / 2 - 1.1), (1.63, 1.6, h))
        for j in range(int(h * 1.5)):
            lights.box(gold, (x, 7.15, -0.59 + j * 0.55), (0.79, 0.1, 0.22))
    dock.place("Shore")
    lights.place("Windows")
    boat = Shape().box(paint, (0, 0, -0.82), (4.9, 1.66, 0.69))
    boat.box(white, (0, 0, -0.36), (5.2, 1.75, 0.22)).box(
        white, (0, 0, 0.21), (3.9, 1.45, 0.99)
    )
    boat.box(paint, (0, 0, 0.82), (4.28, 1.68, 0.24)).disc(
        blue, (-0.99, 0, 1.17), 0.41, 0.68
    )
    for i in range(-3, 4):
        boat.box(blue, (i * 0.516, -0.738, 0.25), (0.37, 0.1, 0.43))
    boat.place("Ferry")
    Shape().disc(gold, (0, 0, 0), 1.63, 0.04, (pi / 2, 0, 0), 48).place(
        "Sun", (5, 6, 3)
    )
    read, write = setting("Time of day", 0)
    return f"""
    : hour {read} ;
    action if hour 1 + dup 4 > if drop 1 then {write} then
    2048 pressed if 0 {write} then
    4096 pressed if 3 {write} then
    hour 0 = if INDEXOF_WALL_HOUR read-mailbox 24 / .25 - sin-rev else
    hour 4 = if -1 else hour 2 = if 1 else .14 then then then
    dup 5 * 2.65 + INDEXOF_Z_POS {{Sun}} write-actor-mailbox
    dup .28 > if -18 else 0 then INDEXOF_Z_POS {{Windows}} write-actor-mailbox
    .5 * .5 + dup 3048 {{Key}} write-actor-mailbox
    dup dup * 3049 {{Key}} write-actor-mailbox dup dup * * 3050 {{Key}} write-actor-mailbox
    wave 3.5 * INDEXOF_X_POS {{Ferry}} write-actor-mailbox
    hour 1 = if -5 else 5 then INDEXOF_X_POS {{Sun}} write-actor-mailbox
    """
