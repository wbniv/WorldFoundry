"""Jolt's "Ragdolls in a Pile": human figures fall in one column onto a ruined yard.

Settings hold the number of figures and whether their muscles hold the starting pose.
Changing the number starts a new drop. Mailbox 730 counts the figures in the pile,
731 is the camera's angle in turns, 732 the tick of the drop. 800 and up hold the
figures' actor numbers. A page may ask for a number of figures in 736.
"""

import json
import math
from pathlib import Path

import bpy
from figure import figure
from mathutils import Quaternion
from scene import Shape, actor, material, setting, start

HERE = Path(__file__).resolve().parent
SPACING = 0.4  # metres between figures, as in Jolt's own benchmark
OUTFITS = [  # shirt, trousers, skin
    ((0.86, 0.20, 0.13), (0.12, 0.15, 0.24), (0.88, 0.60, 0.44)),
    ((0.98, 0.70, 0.16), (0.30, 0.20, 0.15), (0.50, 0.30, 0.20)),
    ((0.10, 0.56, 0.60), (0.20, 0.22, 0.26), (0.94, 0.72, 0.56)),
    ((0.93, 0.90, 0.82), (0.16, 0.28, 0.52), (0.66, 0.42, 0.29)),
    ((0.47, 0.30, 0.66), (0.36, 0.34, 0.30), (0.36, 0.21, 0.15)),
]


def yard():
    """Terrain2 in three pieces: the ground, the buildings and everything loose."""
    earth = material("Earth", (0.40, 0.34, 0.25), single=True)
    wall = material("Wall", (0.50, 0.47, 0.42), single=True)
    stone = material("Stone", (0.34, 0.36, 0.38), single=True)
    pieces = {"ground": (earth, Shape()), "built": (wall, Shape()), "loose": (stone, Shape())}
    for body in json.loads((HERE / "pile_ground.json").read_text()):
        paint, shape = pieces[body["kind"]]
        shape.add(paint, body["corners"], body["triangles"])
    for name, (_, shape) in pieces.items():
        # Only a statplat collides as its mesh; a platform collides as its box.
        actor("Yard" + name.title(), "statplat", mesh=shape.mesh("Yard" + name.title()), **{"Surface Friction": 0.5, "Vertical Elasticity": 0.0})


def build():
    start(
        eye=(0, -5.5, 2.3),
        target=(0, 0, 0.9),
        ambient=(0.46, 0.52, 0.62),
        sky=0x9DB4C4,
        sun=(1.0, 0.90, 0.74),
        settings="ragdollpilesettings",
        **{"Editor Label": "Ragdoll pile"},
    )
    bpy.data.objects["Level"]["wf_Number Of Temporary Objects"] = 165
    yard()

    human = json.loads((HERE / "human.json").read_text())
    x, y, z, w = human["roots"][0]
    a, b, c = Quaternion((w, x, y, z)).to_euler("XYZ")
    for i, colors in enumerate(OUTFITS):
        shirt, trousers, skin = (
            material(f"{part}{i}", color, single=True)
            for part, color in zip(("Shirt", "Trousers", "Skin"), colors)
        )

        def paint(bone):
            if any(k in bone for k in ("Head", "Neck", "Wrist")):
                return skin
            return trousers if any(k in bone for k in ("hips", "Leg", "Foot")) else shirt

        figure(
            f"Figure{i}", human, paint, (0, 0, 2), sides=6,
            **{"Template Object": "True", "Surface Friction": 0.5, "Vertical Elasticity": 0.0},
        )
    figures, set_figures = setting("Figures", 10)
    hold, set_hold = setting("Hold pose", 1)
    kinds = " ".join(f"dup {i} = if {{Figure{i}}} swap then" for i in range(len(OUTFITS)))
    tau = math.tau
    return f"""
: figures {figures} 1 max 160 min ;
: hold {hold} ;
: falling 730 read-mailbox ;
: slot 800 + ;
: kind {len(OUTFITS)} mod {kinds} drop ;
: body! falling slot read-mailbox write-actor-mailbox ;
: late 732 read-mailbox 60 / ;
: drop-next
    0 0 falling 1 + {SPACING} * .3 + late dup * 4.905 * -
    falling kind spawn-template falling slot write-mailbox
    {a / tau:.6f} INDEXOF_ROTATION_A body! {b / tau:.6f} INDEXOF_ROTATION_B body!
    {c / tau % 1:.6f} falling figures / + dup floor - INDEXOF_ROTATION_C body!
    late -9.81 * INDEXOF_ZSPEED body!
    hold 1 - INDEXOF_KEYFRAME body!
    falling 1 + 730 write-mailbox ;
: clear falling 0 > if falling 0 do 0 INDEXOF_ALIVE i slot read-mailbox write-actor-mailbox loop then
    0 730 write-mailbox 0 732 write-mailbox figures 733 write-mailbox ;
: muscles falling 0 > if falling 0 do hold 1 - INDEXOF_KEYFRAME i slot read-mailbox write-actor-mailbox loop then
    hold 734 write-mailbox ;
: back figures 40 / 5.2 + ;    \ the camera's distance from the pile
: look 731 read-mailbox drive dt * .12 * + dup floor - 731 write-mailbox
    731 read-mailbox sin-rev back * INDEXOF_X_POS {{Main}} write-actor-mailbox
    731 read-mailbox .25 + sin-rev back * negate INDEXOF_Y_POS {{Main}} write-actor-mailbox
    back .42 * INDEXOF_Z_POS {{Main}} write-actor-mailbox ;
736 read-mailbox if 736 read-mailbox {set_figures} 0 736 write-mailbox then
action if 1 hold - {set_hold} then
look
4096 pressed figures 733 read-mailbox - | if clear else
  falling figures < if drop-next then
  732 read-mailbox 1 + 732 write-mailbox then
hold 734 read-mailbox - if muscles then
"""
