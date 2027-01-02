"""Ragdoll actors: Jolt's human and a four-part doll. Read by tests/test_ragdoll.py."""

import json
import os
from pathlib import Path

from figure import figure
from scene import Shape, material, start

ROOT = Path(__file__).resolve().parents[3]
POSE = ("X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C", "KEYFRAME")
WATCH = ("Man", "Held", "Doll", "Turned", "Thrown")
SPAWNED = ("First", "Second")          # printed after WATCH
MISSING = -99.0                         # printed for a spawned figure that does not exist
SURFACE = {"Surface Friction": 0.6, "Vertical Elasticity": 0.0}

LIMB = {"twist": [0, 0, -1], "plane": [1, 0, 0], "swing": [0.6, 0.6], "turn": [-0.3, 0.3],
        "friction": 0.5, "motor": [10, 1, 200]}
# A torso, a head and two arms: nothing in the engine may assume the human's 23 parts.
DOLL = {
    "parts": {
        "torso": {"parent": -1, "at": [0, 0, 0], "mass": 6, "touches_not": ["head", "left", "right"],
                  "shapes": [{"box": [0.3, 0.2, 0.4]}]},
        "head": {"parent": 0, "at": [0, 0, 0.45], "mass": 2, "touches_not": ["left", "right"],
                 "shapes": [{"capsule": [0, 0.2, 0.2], "at": [0, 0, 0.65]}], "joint": {**LIMB, "twist": [0, 0, 1]}},
        "left": {"parent": 0, "at": [-0.4, 0, 0.3], "mass": 1, "joint": LIMB,
                 "shapes": [{"capsule": [0.25, 0.08, 0.06], "at": [-0.4, 0, 0], "turn": [0.70710678, 0, 0, 0.70710678]}]},
        "right": {"parent": 0, "at": [0.4, 0, 0.3], "mass": 1, "joint": LIMB,
                  "shapes": [{"capsule": [0.25, 0.08, 0.06], "at": [0.4, 0, 0], "turn": [0.70710678, 0, 0, 0.70710678]}]},
    },
}


def build():
    case = os.environ.get("WF_RAGDOLL_CASE", "")
    human = json.loads((ROOT / "wflevels/feature_studies/human.json").read_text())
    start(eye=(0, -13, 5), target=(0, 0, 0.5))
    if case == "boneless":
        Shape().box(material("Plain", (1, 1, 1)), (0, 0, 0), (1, 1, 1)).place("Crate", Mobility="Ragdoll")
        return ": x ;"
    slate = material("Slate", (0.2, 0.3, 0.4))
    skin, cloth = material("Skin", (0.9, 0.6, 0.45)), material("Cloth", (0.2, 0.5, 0.8))
    red = material("Red", (0.8, 0.2, 0.15))
    Shape().box(slate, (0, 0, -0.5), (60, 40, 1)).place("Floor", **SURFACE)
    Shape().box(slate, (0, 0, 0), (5, 4, 0.2)).place("Ramp", (7, 0, 2), (0, 0.5, 0), **SURFACE)

    def man(bone):
        return skin if any(k in bone for k in ("Head", "Neck", "Wrist", "Arm_sjnt_1")) else cloth

    figure("Man", human, man, (-7, 0, 2.5), sides=6, **SURFACE)
    figure("Held", human, man, (-3.5, 0, 1.5), sides=6, **SURFACE)
    figure("Turned", human, man, (0, 0, 1.2), (1.2, 0.3, 2.0), sides=6, **SURFACE)
    figure("Thrown", human, man, (-7, 9, 1.5), sides=6, **SURFACE)
    figure("Doll", DOLL, lambda bone: red if bone == "torso" else skin, (6.2, 0, 3.5), **SURFACE)
    figure("Extra", human, man, (0, -30, 1.5), sides=6, **SURFACE, **{"Template Object": "True"})
    import bpy
    bpy.data.objects["Level"]["wf_Number Of Temporary Objects"] = 60
    if case == "nopose":
        return ": x ; 9 INDEXOF_KEYFRAME {Man} write-actor-mailbox"

    body = [
        ": . 1 sys ; : emit 0 sys ;",
        ": tick 790 read-mailbox ;",
        "tick 1 + 790 write-mailbox",
        "tick 1 = if 1 INDEXOF_KEYFRAME {Held} write-actor-mailbox",
        "  6 INDEXOF_XSPEED {Thrown} write-actor-mailbox 3 INDEXOF_ZSPEED {Thrown} write-actor-mailbox then",
        "tick 200 = if -1 INDEXOF_KEYFRAME {Held} write-actor-mailbox then",
        # Move a resting figure as one piece, then stand it up.
        "tick 400 = if 12 INDEXOF_Y_POS {Turned} write-actor-mailbox 4 INDEXOF_Z_POS {Turned} write-actor-mailbox then",
        "tick 401 = if 0 INDEXOF_ROTATION_A {Turned} write-actor-mailbox 0 INDEXOF_ROTATION_B {Turned} write-actor-mailbox then",
        # Two from one template. Removing the first leaves the second falling.
        "tick 300 = if 3 -5 3 {Extra} spawn-template 791 write-mailbox 2 INDEXOF_KEYFRAME 791 read-mailbox write-actor-mailbox",
        "  6 -5 6 {Extra} spawn-template 792 write-mailbox then",
        "tick 320 = if 0 INDEXOF_ALIVE 791 read-mailbox write-actor-mailbox 0 791 write-mailbox then",
        # 120 more, one at a time: the world holds fewer than 90 humans, so none may be left behind.
        "tick 450 > tick 5 mod 0 = & if 0 -14 2 {Extra} spawn-template 793 write-mailbox then",
        "tick 450 > tick 5 mod 4 = & 793 read-mailbox 0 > & if 0 INDEXOF_ALIVE 793 read-mailbox write-actor-mailbox 0 793 write-mailbox then",
        "-777 . tick .",
    ]
    for name in WATCH:
        body += [f"INDEXOF_{field} {{{name}}} read-actor-mailbox ." for field in POSE]
    for slot in (791, 792):
        body += [f"{slot} read-mailbox 0 > if INDEXOF_{field} {slot} read-mailbox read-actor-mailbox . else {MISSING:g} . then"
                 for field in POSE]
    return "\n".join(body + ["-778 . 10 emit"])
