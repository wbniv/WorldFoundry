"""Steer a folded mail glider through three hoops in sequence."""

from scene import start, Shape, material, shot, pi


def build():
    start(
        eye=(0, -7, 2.35), target=(0, 6, 0.2), ambient=(0.68, 0.74, 0.91), sky=0x3E8DB0
    )
    shot("Side", (6, -6, 4), (0, 2, 0))
    paper = material("Paper", (1, 0.96, 0.76))
    red = material("AirMail", (0.96, 0.11, 0.05))
    light = material("Gate", (1, 0.73, 0.085), flat=True)
    teal = material("Peak", (0.09, 0.32, 0.37))
    craft = Shape()
    for d in [-1, 1]:
        craft.add(
            paper,
            [(0, 1.91, 0), (0.16 * d, -0.82, -0.11), (d * 1.48, -1.25, 0.26)],
            [(0, 1, 2)],
        )
        craft.add(
            red,
            [(0, 1.91, 0), (0, -0.88, -0.62), (0.16 * d, -0.82, -0.11)],
            [(0, 1, 2)],
        )
        craft.add(
            red,
            [(d * 1.48, -1.25, 0.26), (d * 1.41, -0.94, 0.22), (d * 1.43, -1.15, 0.74)],
            [(0, 1, 2)],
        )
    craft.place("Glider")
    cliffs = Shape()
    for i in range(-6, 7):
        h = (i * i + 3) % 5 - 1
        cliffs.lathe(teal, (i * 4, 20, -4), [(6, -8), (0.09, h + 3)], 7)
        cliffs.lathe(paper, (i * 4, 20, -4), [(1.16, h + 1), (0.07, h + 3.4)], 7)
    cliffs.place("Peaks")
    for i, x in enumerate([-2.72, 2.72, 0]):
        Shape().disc(light, (0, 0, 0), 1.96, 0.31, (pi / 2, 0, 0), 48, 1.73).place(
            "Ring" + str(i), (x, 4 + i * 8, 0)
        )
    # Each hoop waits at the nose until the pilot has lined up.
    return """
    : x 730 read-mailbox ;
    : travel 731 read-mailbox ;
    : advance-to dup travel < if drop else travel dt 3 * + min 731 write-mailbox then ;
    action 4096 held | if 0 730 write-mailbox 0 731 write-mailbox else
      x drive dt * 5 * + -4.8 max 4.8 min 730 write-mailbox
      travel 4 < if x 2.72 + abs .95 < if 4.1 else 2 then advance-to else
      travel 12 < if x 2.72 - abs .95 < if 12.1 else 10 then advance-to else
      travel 20 < if x abs .95 < if 20.1 else 18 then advance-to else
      24 advance-to then then then
    then
    x INDEXOF_X_POS {Glider} write-actor-mailbox
    drive .061 * INDEXOF_ROTATION_B {Glider} write-actor-mailbox
    4 travel - INDEXOF_Y_POS {Ring0} write-actor-mailbox
    12 travel - INDEXOF_Y_POS {Ring1} write-actor-mailbox
    20 travel - INDEXOF_Y_POS {Ring2} write-actor-mailbox
    """
