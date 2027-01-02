"""One actor per rigid-body rule, and a script that prints each pose. Read by tests/test_rigid_bodies.py."""

import os

from scene import Shape, actor, material, start

RIGID = {"Mobility": "Rigid box", "Mass": 1.0, "Surface Friction": 0.5, "Vertical Elasticity": 0.0}
POSE = ("X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C")
# Name -> the actors whose poses are printed, in this order, each frame.
WATCH = ("Centred", "Based", "Bouncy", "Smooth", "Rough", "Hit", "Ball", "Rider",
         "Lift", "Tilted", "Roller", "Moved", "OnStatic")


def cube(name, at, centre=(0, 0, 0), size=(1, 1, 1), rot=(0, 0, 0), **fields):
    paint = material(name, (0.9, 0.5, 0.2))
    return Shape().box(paint, centre, size).place(name, at, rot, **{**RIGID, **fields})


def broken(case):
    """Bad level data: the engine or the exporter must stop and name the reason."""
    if case == "massless":
        cube("Crate", (0, 0, 2), Mass=0.0)
        return ": x ;"
    import bpy
    bpy.data.objects["Level"]["wf_Number Of Temporary Objects"] = 1100
    cube("Crate", (0, -40, 0), size=(0.1, 0.1, 0.1), **{"Template Object": "True"})
    return """
: tick 790 read-mailbox ;
tick 1 + 790 write-mailbox
60 0 do i 30 - .4 * tick 20 mod 10 - .4 * tick .2 * 10 + {Crate} spawn-template drop loop
"""


def build():
    start(eye=(0, -30, 14), target=(0, 0, 0))
    if os.environ.get("WF_RIGID_CASE"):
        return broken(os.environ["WF_RIGID_CASE"])
    slate = material("Slate", (0.2, 0.3, 0.4))
    still = {"Surface Friction": 0.5}
    Shape().box(slate, (0, 0, -0.5), (100, 50, 1)).place("Floor", **still)
    cube("Centred", (-20, 0, 3))
    cube("Based", (-17, 0, 3), centre=(0, 0, 0.5))         # origin in its bottom face
    cube("Bouncy", (-14, 0, 4.5), **{"Mobility": "Rigid ball", "Vertical Elasticity": 0.8})
    cube("Smooth", (-20, 8, 0.5), **{"Surface Friction": 0.1})
    cube("Rough", (-20, 11, 0.5), **{"Surface Friction": 0.9})
    cube("Hit", (0, 8, 0.5))
    cube("Ball", (-6, 8.4, 0.5), **{"Mobility": "Rigid ball", "Mass": 4.0})
    Shape().box(slate, (0, 0, 0), (3, 3, 0.2)).place("Lift", (5, 0, 1), **{"Surface Friction": 0.9})
    cube("Rider", (5, 0, 1.6), **{"Surface Friction": 0.9})
    cube("Tilted", (-10, 0, 2), rot=(0.5, 0, 0))
    Shape().box(slate, (0, 0, 0), (6, 3, 0.2)).place("Ramp", (13, 0, 2), (0, 0.4, 0), **still)
    cube("Roller", (11.5, 0, 3.6), **{"Mobility": "Rigid ball"})
    cube("Moved", (24, -8, 0.5))
    block = Shape().box(slate, (0, 0, 0), (4, 4, 1)).mesh("Block")
    actor("Block", "statplat", (20, 8, 1), block)          # top at z = 1.5
    cube("OnStatic", (20, 8, 4))
    cube("Crate", (0, -40, 0), **{"Template Object": "True"})

    body = [
        ": . 1 sys ; : emit 0 sys ;",                       # print to the engine log
        ": tick 790 read-mailbox ;",
        "tick 1 + 790 write-mailbox",
        # A shove through the speed mailboxes, once.
        "tick 2 = if 4 INDEXOF_XSPEED {Smooth} write-actor-mailbox",
        "  4 INDEXOF_XSPEED {Rough} write-actor-mailbox",
        "  12 INDEXOF_XSPEED {Ball} write-actor-mailbox then",
        # The lift climbs 2 m, waits for its rider to settle and travels 3 m to the right.
        "tick 60 > tick 181 < & if tick 60 - 60 / 1 + INDEXOF_Z_POS {Lift} write-actor-mailbox then",
        "tick 240 > tick 421 < & if tick 240 - 60 / 5 + INDEXOF_X_POS {Lift} write-actor-mailbox then",
        # Lift a resting, probably sleeping, box through the position mailboxes.
        "tick 300 = if 27 INDEXOF_X_POS {Moved} write-actor-mailbox",
        "  5 INDEXOF_Z_POS {Moved} write-actor-mailbox then",
        # Each crate lives for 20 frames. Ten overlap-free generations reuse the slot.
        "tick 20 mod 1 = if 30 0 6 {Crate} spawn-template 791 write-mailbox then",
        "tick 20 mod 19 = if INDEXOF_Z_POS 791 read-mailbox read-actor-mailbox -999 . .",
        "  0 INDEXOF_ALIVE 791 read-mailbox write-actor-mailbox then",
        "-777 . tick .",
    ]
    for name in WATCH:
        body += [f"INDEXOF_{field} {{{name}}} read-actor-mailbox ." for field in POSE]
    return "\n".join(body + ["-778 . 10 emit"])
