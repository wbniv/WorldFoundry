"""Shared Blender actor, camera, and export setup for desktop previews."""

import json, math, os, sys, subprocess
from pathlib import Path
from mathutils import Vector, Matrix
import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / "wfsource/source/oas"
OUT = Path(os.environ.get("WF_LEVEL_DIR", HERE))
sys.path.insert(0, str(ROOT / "wftools"))
import wf_blender, wf_core
from wf_blender.export_level import _seed_defaults

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()


# Same object defaults and camera actor conventions as Pier Boogie.
def actor(name, cls, at=(0, 0, 0), data=None, bounds=None, **fields):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = at
    schema = OAS / (cls + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {
        "Mobility": "Anchored",
        "Model Type": "Mesh" if obj.type == "MESH" else "None",
        "Mass": 0.0,
        "Visibility Mailbox": 1,
        "Moves Between Rooms": "False",
        "Script": "",
        "Number Of Local Mailboxes": 0,
        "Script Controls Input": "False",
    }
    for k, v in {**values, **fields}.items():
        obj["wf_" + k] = v
    if obj.type == "MESH":
        obj["wf_Mesh Name"] = ""  # automatic mesh naming and content reuse
    else:
        obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
        obj["wf_had_authored_bbox"] = True
    return obj


actor("Level", "levelobj")
actor("Room", "room", bounds=(-360, -260, -40, 360, 260, 320))
direct = actor("Director", "director")
actor("Player", "player", (0, -16, 0.7), **{"Visibility Mailbox": 0})
layout = json.loads(
    (ROOT / "docs/plans/2026-12-22-gnome-cuckoo-village/layout.json").read_text()
)
eye = layout["eye"]
look = (0, 0, eye[2])
actor(
    "Camera",
    "camera",
    eye,
    **{
        "Mobility": "Camera",
        "Watercolor": True,
        "Moves Between Rooms": "True",
        "FoggingStartDistance": 900.0,
        "FoggingCompleteDistance": 1000.0,
    },
)
actor("LookAt", "target", look)
actor(
    "cs_main",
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
        "Hither": 0.09,
        "Yon": 780,
        "FOV": 60,
        "Pan Time In Seconds": 0.0,
    },
)
actor(
    "Ambient",
    "light",
    lightType="Ambient",
    lightRed=0.55,
    lightGreen=0.55,
    lightBlue=0.58,
)
sun = actor(
    "Sun",
    "light",
    lightType="Directional",
    lightRed=0.62,
    lightGreen=0.60,
    lightBlue=0.55,
)
sun.rotation_euler = (0, math.radians(40), math.radians(58))


def finish():
    (OUT / "textile.flags").write_text(
        "PAGEX=1024\nPAGEY=1024\nPERMPAGEX=2048\nPERMPAGEY=2048\n"
    )
    wrapper = HERE / "gnome_cuckoo_village-standalone.iff.txt"
    if OUT != HERE:
        (OUT / f"{OUT.name}-standalone.iff.txt").write_text(
            wrapper.read_text().replace("gnome_cuckoo_village", OUT.name)
        )
    path = OUT / f"{OUT.name}.lev"
    bpy.ops.wf.export_level(filepath=str(path))
    path.write_text(
        "\n".join(line.rstrip() for line in path.read_text().splitlines()) + "\n"
    )
