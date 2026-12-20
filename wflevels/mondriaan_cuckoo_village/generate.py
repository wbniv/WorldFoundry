"""Blender export for Pier Boogie."""

import json
import math
import subprocess
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "clock_common"))
from model_colors import share_colors  # noqa: E402
ROOT = HERE.parents[1]
OAS = ROOT / "wfsource/source/oas"
sys.path[:0] = [str(ROOT / "wftools"), str(HERE)]
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402
import director  # noqa: E402
from scene import build  # noqa: E402
import sky_dome
from scene import PALETTE  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402


tl.selftest()

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()


def solid(key):
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    rgb = PALETTE[key.lstrip("+")]
    bsdf.inputs["Base Color"].default_value = tuple(c / 255 for c in rgb) + (1.0,)
    mat["wf_prelit"] = key.startswith("+")
    return mat


def actor(name, cls, at=(0, 0, 0), data=None, bounds=None, **fields):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = at
    schema = OAS / (cls + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {
        "Mobility": "Anchored",
        "Model Type": "Mesh" if data else "None",
        "Mass": 0.0,
        "Visibility Mailbox": 1,
        "Moves Between Rooms": "False",
        "Script": "",
        "Number Of Local Mailboxes": 0,
        "Script Controls Input": "False",
    }
    for k, v in {**values, **fields}.items():
        obj["wf_" + k] = v
    if data:
        obj['wf_Mesh Name'] = ''  # automatic mesh naming and content reuse
    else:
        obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
        obj["wf_had_authored_bbox"] = True
    return obj


actor("Level", "levelobj")
actor("Room", "room", bounds=L.ROOM)
direct = actor("Director", "director")
actor("Player", "player", (0, -16, 0.7), **{"Visibility Mailbox": 0})
eye, look = L.FRONT[:3], L.FRONT[3:]
actor(
    "Camera",
    "camera",
    eye,
    **{
        "Mobility": "Camera",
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
        "Hither": L.HITHER,
        "Yon": L.YON,
        "FOV": L.FOV_V,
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
holder = actor(
    "MondriaanSettings",
    "mondriaansettings",
    **{"Editor Label": "Pier Boogie"},
)

# Night, day and twilight retain their individual opacity and visibility controls.
sky_dome.build(
    ROOT, HERE, None, "PierSky", L.SKY,
    radius=80, centre_z=0, height=42, horizon_v=0.8,
    solid_colors=((16, 39, 107), (148, 189, 239), (255, 202, 145)),
)

materials = {}
scene = build()
for name, (m, at, cell) in scene.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    slots = {}
    for poly, key in zip(mesh.polygons, m.colors, strict=True):
        if key not in slots:
            if key not in materials:
                materials[key] = solid(key)
            slots[key] = len(mesh.materials)
            mesh.materials.append(materials[key])
        poly.material_index = slots[key]
    actor(name, "platform", at, mesh, **{"Visibility Mailbox": cell})

catalog = json.loads(
    subprocess.check_output(
        [
            ROOT / "wftools/wf_attr_edit/target/release/catalog",
            holder["wf_schema_path"],
        ],
        text=True,
    )
)
fields = {f["key"]: f["index"] for f in catalog["fields"] if f["width"]}
indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
missing = [nm for nm in director.ACTORS if nm not in indices]
assert not missing, f"actors the director writes are missing: {missing}"
direct["wf_Script"] = share_colors(
    bpy.data.objects, indices, director.script(indices, fields), "mc-tick",
    [(["Keeper0", "Keeper2"], [0]),
     (["Arm00", "Arm10", "Arm20"], [0]),
     (["Arm01", "Arm11", "Arm21"], [0])],
)
(HERE / "actor-map.json").write_text(json.dumps({"indices": indices}, indent=2) + "\n")
bpy.ops.wf.export_level(filepath=str(HERE / f"{L.LEVEL}.lev"))
tris = {nm: m.triangles() for nm, (m, _, _) in scene.models.items()}
print("Pier Boogie", len(indices), "actors", sum(tris.values()), "triangles")
