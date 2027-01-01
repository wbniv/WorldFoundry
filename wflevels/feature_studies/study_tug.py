"""Push the little tug into the striped berth. Release immediately cuts thrust."""

from scene import Shape, start, material, pi


def build():
    start(eye=(0, -6, 11), ambient=(0.69, 0.78, 0.85))
    water = material("Water", (0.035, 0.45, 0.56))
    wood = material("Dock", (0.52, 0.29, 0.12))
    cream = material("White", (0.99, 0.94, 0.76))
    dark = material("Navy", (0.029, 0.12, 0.21))
    red = material("Red", (0.92, 0.13, 0.045))
    board = Shape().box(water, (0, 0, -0.53), (60, 42, 0.6))
    for d in (-1, 1):
        for i in range(8):
            board.box(wood, (d * 9, i * 1.16 - 2, 0.02), (5.2, 1.1, 0.57))
        for i in range(6):
            board.box(
                cream if i % 2 else red,
                (4.2 + d * 1.8, i * 0.8 + 0.7, 0.4),
                (0.41, 0.78, 0.72),
            )
    board.box(wood, (4.2, 5.63, 0.1), (4.39, 0.51, 0.86)).place("Harbor")
    tug = Shape().ball(dark, (0, 0, 0.13), (1.075, 1.9, 0.6), 20)
    tug.box(red, (0, 0, 0.61), (1.76, 2.08, 0.62)).box(
        cream, (0, 0.43, 1.14), (1.34, 1.18, 0.78)
    )
    tug.box(dark, (0, 0.43, 1.31), (1.36, 1.21, 0.24)).box(
        red, (0, 0.43, 1.64), (1.56, 1.4, 0.115)
    )
    tug.disc(dark, (0, -0.61, 1.4), 0.27, 1.13).disc(cream, (0, -0.61, 1.92), 0.3, 0.2)
    for d in (-1, 1):
        tug.disc(cream, (d, 0, 0.6), 0.43, 0.16, (0, pi / 2, 0), 16, 0.2)
    tug.place("Tug", (-3, -3, 0))
    return """
    : tx 730 read-mailbox ;
    : ty 731 read-mailbox ;
    action if 0 730 write-mailbox 0 731 write-mailbox else
      tx drive dt * 4 * + -2.5 max 8.3 min 730 write-mailbox
      ty 2048 held 4096 held - dt * 4 * + -1 max 6.2 min 731 write-mailbox
    then
    tx 3 - INDEXOF_X_POS {Tug} write-actor-mailbox
    ty 3 - INDEXOF_Y_POS {Tug} write-actor-mailbox
    drive -.09 * INDEXOF_ROTATION_C {Tug} write-actor-mailbox
    """
