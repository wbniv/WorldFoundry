"""Build a World Foundry level from the release page's character studio."""

import math
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "spawn_study"
sys.path[:0] = [str(ROOT / "wftools"), str(ROOT / "wflevels" / NAME)]
import wf_blender  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()

from characters import CAST, GLOW, PLACES, Figure, actor, pedestal, stage  # noqa: E402

actor("Level", "levelobj")
actor("Room", "room", bounds=(-40, -45, -12, 40, 70, 30))
direct = actor("Director", "director")
actor("Player", "player", (0, 6, 2), **{"Visibility Mailbox": 0})
eye = (0.255, -6.35, 2.74)
actor(
    "Camera",
    "camera",
    eye,
    **{
        "Mobility": "Camera",
        "Moves Between Rooms": "True",
        "FoggingStartDistance": 60.0,
        "FoggingCompleteDistance": 90.0,
    },
)
actor("LookAt", "target", (0.11, 0, 1.42))
actor(
    "cs_wide",
    "camshot",
    eye,
    **{
        "Follow": "LookAt",
        "Target": "LookAt",
        "Track Object": "LookAt",
        "Rotation": "Fixed",
        "Position X": "Absolute",
        "Position Y": "Absolute",
        "Position Z": "Absolute",
        "Hither": 0.1,
        "Yon": 100.0,
        "FOV": 60.0,
        "Pan Time In Seconds": 0.0,
    },
)
actor(
    "Ambient", "light", lightType="Ambient", lightRed=1.0, lightGreen=1.0, lightBlue=1.0
)
actor("Backdrop", "matte", **{"Matte Type": "Color", "Background Color": 0x13181C})
stage().export("StudioFloor")
platform = pedestal().export("Plinth", (PLACES[0], 0, 0))
for i, x in enumerate(PLACES):
    obj = (
        platform
        if i == 0
        else actor("Plinth" + str(i), "platform", (x, 0, 0), platform.data)
    )
    # A foreshortened pedestal seen from the side looks skewed. Orient and
    # size its two horizontal axes so its projected rim stays level.
    depth = 0.76
    k = (x - 0.255) * depth / 6.35
    a, b, c = 1 + k * k, k * depth, depth * depth
    delta = math.hypot(a - c, 2 * b)
    obj.scale = (math.sqrt((a + c + delta) / 2), math.sqrt((a + c - delta) / 2), 1)
    obj.rotation_euler.z = math.atan2(2 * b, a - c) / 2
    obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = "plinth.iff"
    obj["wf_baked_vertex_color"] = "shade"
actor("Settings", "levelsettings", **{"Show framerate": 0})
# Template actors live outside the room. The director places them on first update.
for name, make in CAST.items():
    make().export(name, (0, -80, 0), True)
# One reusable glowing badge on each plinth.
badge = Figure()
badge.ball(GLOW, 0, -0.758, 0.22, 0.096, 0.096, 0.059)
badge.export("Beacon", (0, -80, 0), True)
# A second stage beside the wide shot keeps the camera path clear of the cast.
portrait = actor("Turntable", "platform", (10, 0, -5), platform.data)
portrait["wf_Mesh Name"] = portrait["wf_original_mesh_name"] = "plinth.iff"
portrait["wf_baked_vertex_color"] = "shade"
target = actor("Aim", "target", (10, 0, 1.45))
camera = bpy.data.objects["cs_wide"].copy()
camera.name = "Portrait"
bpy.context.scene.collection.objects.link(camera)
camera.location = (10, -3.08, 2.03)
for field in ("Follow", "Target", "Track Object"):
    camera["wf_" + field] = target.name
ids = {o.name: i for i, o in enumerate(bpy.context.scene.objects, 1)}
forth = [
    ": tapped dup INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox & swap 731 read-mailbox & 0 = if else drop 0 then ;",
    ": view 730 read-mailbox ;",
    f"1 tapped 8192 tapped + if view 1 + dup {len(CAST)} > if drop 0 then 730 write-mailbox then",
    f"16384 tapped if view 1 - dup 0 < if drop {len(CAST)} then 730 write-mailbox then",
    "4096 tapped if 0 730 write-mailbox then",
    "INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox 731 write-mailbox",
    f"view if {ids['Portrait']} else {ids['cs_wide']} then INDEXOF_CAMSHOT write-mailbox",
    # A 12-second dolly arc. Pull back at both ends to keep the outer plinths in frame.
    "view 0 = if",
    "  735 read-mailbox INDEXOF_DELTA_TIME read-mailbox .1 min 12 / + dup floor - dup 735 write-mailbox",
    f"  sin-rev dup 1.65 * {eye[0]} + INDEXOF_X_POS {ids['cs_wide']} write-actor-mailbox",
    f"  dup dup * .85 * {eye[1]} swap - INDEXOF_Y_POS {ids['cs_wide']} write-actor-mailbox",
    f"  dup .68 * {eye[2]} + INDEXOF_Z_POS {ids['cs_wide']} write-actor-mailbox",
    f"  .64 * .11 + INDEXOF_X_POS {ids['LookAt']} write-actor-mailbox",
    "then",
    "view 732 read-mailbox = 0 = if",
    f"  view if 0 else -5 then INDEXOF_Z_POS {ids['Turntable']} write-actor-mailbox",
    "  733 read-mailbox if 0 INDEXOF_ALIVE 733 read-mailbox write-actor-mailbox 0 733 write-mailbox then",
    "  view 732 write-mailbox 0 734 write-mailbox",
    *[
        f"  view {i} = if 10 0 0 {ids[name]} spawn-template 733 write-mailbox then"
        for i, name in enumerate(CAST, 1)
    ],
    "then",
    "733 read-mailbox 0 > if",
    "  734 read-mailbox INDEXOF_DELTA_TIME read-mailbox .1 min .12 * + dup floor - dup 734 write-mailbox",
    "  sin-rev .064 * INDEXOF_ROTATION_C 733 read-mailbox write-actor-mailbox",
    "then",
    "10 read-mailbox 0 = if",
    "1 10 write-mailbox",
]
for x, name in zip(PLACES, CAST):
    for part in ("Beacon", name):
        # Turn the line-up across the wide perspective view to show each face.
        a = -math.atan2(x - 0.255, 6.35) - 0.085
        scale = 1 / math.hypot(1, x / 6.35)
        forth.append(
            f"{x * 1.04:.5f} 0 0 {ids[part]} spawn-template dup {a / math.tau:.6f} set-rotation "
            f"dup {-(x - 0.255) * 0.028 / math.tau:.6f} INDEXOF_ROTATION_B rot write-actor-mailbox "
            f"{scale:.6f} 1 1 set-scale3"
        )
forth.append("then")
direct["wf_Script"] = "\n".join(forth) + "\n"
bpy.ops.wf.export_level(filepath=str(HERE / f"{NAME}.lev"))
