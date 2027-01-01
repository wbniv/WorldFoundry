"""Drop a Jolt character on the sloping faces of a static triangle mesh."""

from scene import Shape, start, material, actor


def build():
    start(eye=(0, -8, 0), ambient=(0.56, 0.59, 0.68))
    gold = material("Gold", (1, 0.66, 0.07))
    teal = material("Enamel", (0.09, 0.7, 0.65))
    dark = material("Steel", (0.16, 0.25, 0.41))
    red = material("Red", (0.94, 0.12, 0.025))
    ramp = Shape()
    for d in (-1, 1):
        ramp.box(teal, (d * 2.18, 0, -0.63), (4.67, 3, 0.24), (0, 0.46 * d, 0))
        ramp.box(dark, (d * 5.37, 0, -3.05), (4.32, 3, 0.24))
        ramp.box(dark, (d * 7.12, 0, -1.88), (0.27, 3, 2.31))
        ramp.lathe(
            gold,
            (d * 5.76, 0, -2.5),
            [(1.21, 0), (0.97, 0.23), (0.73, 1.14), (0.46, 1.48), (0.02, 1.6)],
            32,
        )
    actor("Bells", "statplat", mesh=ramp.mesh("Bells"))
    orb = Shape().ball(red, (0, 0, 0), 0.51).disc(gold, (0, 0, 0), 0.519, 0.18)
    actor(
        "Ball",
        "platform",
        (-1.21, 0, 3.49),
        orb.mesh("Ball"),
        Mobility="Physics",
        Mass=1.0,
        **{
            "Falling Acceleration": 12.0,
            "Vertical Elasticity": 0.45,
            "Moves Between Rooms": "True",
        },
    )
    return """
    action 4096 pressed | if
      enabled if -1.21 else 1.21 then INDEXOF_X_POS {Ball} write-actor-mailbox
      0 INDEXOF_Y_POS {Ball} write-actor-mailbox
      3.49 INDEXOF_Z_POS {Ball} write-actor-mailbox
      0 INDEXOF_XSPEED {Ball} write-actor-mailbox 0 INDEXOF_ZSPEED {Ball} write-actor-mailbox
    then
    """
