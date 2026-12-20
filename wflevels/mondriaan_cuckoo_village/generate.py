"""Blender export for Pier Boogie."""

import json
import math
import numpy as np
import subprocess
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / "wfsource/source/oas"
sys.path[:0] = [str(ROOT / "wftools"), str(HERE)]
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402
import director  # noqa: E402
from scene import build  # noqa: E402
import sky_dome
from scene import SWATCHES  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402


tl.selftest()

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.load(str(HERE / "textures/src/paint.png"))
image.scale(1024, 1024)
# Reserve two neutral swatches inside the first tile for every dial mode.
rgba = np.empty(1024 * 1024 * 4, dtype=np.float32)
image.pixels.foreach_get(rgba)
atlas = rgba.reshape(1024, 1024, 4)
atlas[-96:, :96, :3] = 238 / 255
atlas[-96:, 96:192, :3] = 32 / 255
image.pixels.foreach_set(rgba)
image.filepath_raw = str(HERE / "paint.tga")
image.file_format = "TARGA_RAW"
image.save()
material = bpy.data.materials.new("Basswood")
material.use_nodes = True
tex = material.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = image
bsdf = next(nd for nd in material.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
material.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
material["wf_double_sided"] = (
    False  # solid models single-sided (HOWTO frame-budget pitfall)
)
glow = material.copy()
glow.name = "Basswood-glow"
glow["wf_prelit"] = (
    True  # the dial keeps its colour and light (and is the capture's key)
)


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
        obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = name + ".iff"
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

# Blender stores pixel rows bottom first. Skip the bands between skies.
source = bpy.data.images.load(str(HERE / "textures/src/horizon.png"))
w, h = source.size
rgba = np.empty(w * h * 4, dtype=np.float32)
source.pixels.foreach_get(rgba)
for name, top, end in [("day", 2, 293), ("warm", 298, 587), ("night", 594, 886)]:
    layer = rgba.reshape(h, w, 4)[h - end : h - top]
    sky_dome._save(HERE, name, layer.copy(), (1024, 256))
sky_dome.build(
    ROOT,
    HERE,
    "day.tga",
    "PierSky",
    L.SKY,
    radius=80,
    centre_z=0,
    height=42,
    horizon_v=0.8,
    dusk_source="warm.tga",
)
night = bpy.data.images["PierSkyNight"]
night.pixels.foreach_set(
    sky_dome._seamless(
        np.array(bpy.data.images["night"].pixels[:], dtype=np.float32).reshape(
            256, 1024, 4
        )
    ).ravel()
)
night.save()

scene = build()
for name, (m, at, cell) in scene.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    mesh.materials.append(material)
    mesh.materials.append(glow)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly, key in zip(mesh.polygons, m.colors, strict=True):
        poly.material_index = int(key.startswith("+"))
        key = key.lstrip("+")
        for i in poly.loop_indices:
            u, v = m.uvs[mesh.loops[i].vertex_index]
            if key in ("face", "black"):
                uv.data[i].uv = ((0.125 if key == "black" else 0.04), 0.05)
            else:
                row, col = divmod(SWATCHES.index(key), 3)
                uv.data[i].uv = (
                    (col + 0.09 + 0.82 * u) / 3,
                    (row + 0.34 + 0.55 * v) / 3,
                )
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
direct["wf_Script"] = director.script(indices, fields)
(HERE / "actor-map.json").write_text(json.dumps({"indices": indices}, indent=2) + "\n")
bpy.ops.wf.export_level(filepath=str(HERE / f"{L.LEVEL}.lev"))
tris = {nm: m.triangles() for nm, (m, _, _) in scene.models.items()}
print("Pier Boogie", len(indices), "actors", sum(tris.values()), "triangles")
