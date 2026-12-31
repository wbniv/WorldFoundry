"""Bake 600 overlapping elliptical paint daubs for the stock IMPA shader."""

import json
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / "wfsource/source/oas"
sys.path[:0] = [str(ROOT / "wftools"), str(HERE)]
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

NAME = "impasto_study"

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()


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
    if bounds or not data:
        obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
        obj["wf_had_authored_bbox"] = True
    return obj


def paint():
    # Match the layout and random draws in the release artwork's impasto_shading.
    rng = random.Random(23)
    jade, blue, steel, navy = (
        (49, 167, 166),
        (51, 106, 167),
        (59, 109, 148),
        (17, 43, 64),
    )
    gold, red, cream = (242, 177, 70), (220, 56, 28), (248, 237, 203)
    width, height = 1024, 512
    y, x = np.ogrid[-2.3:2.3:512j, -4.6:4.6:1024j]
    depth = np.zeros((height, width))
    color = np.full((height, width, 3), (9, 23, 44), dtype=float)
    for row in range(25):
        for col in range(24):
            cx = col * 0.4 - 4.6 + rng.uniform(-0.12, 0.12)
            cy = row * 0.23 - 2.7 + rng.uniform(-0.09, 0.09)
            r = math.hypot(cx - 1.2, cy - 0.56)
            tint = rng.choice([jade, blue, blue, steel])
            a = math.atan2(cy - 0.56, cx - 1.2) + math.pi / 2
            if r < 0.91:
                tint = rng.choice([gold, gold, red, cream])
            elif r < 1.2:
                tint = gold
            elif cy < -0.9 + 0.42 * math.cos(cx * 1.3):
                tint = rng.choice([jade, jade, navy, steel])
                a = -0.54 * math.sin(1.3 * cx)
            z = rng.uniform(0.03, 0.14)
            length = rng.uniform(0.25, 0.53)
            a += rng.uniform(-0.23, 0.23)
            ix = np.flatnonzero(abs(x.ravel() - cx) < length)
            iy = np.flatnonzero(abs(y.ravel() - cy) < length)
            region = np.ix_(iy, ix)
            dx, dy = x[:, ix] - cx, y[iy] - cy
            u = (dx * math.cos(a) + dy * math.sin(a)) / length
            v = (dy * math.cos(a) - dx * math.sin(a)) / 0.146
            cap = 1 - u * u - v * v
            top = z + 0.10 * np.sqrt(np.maximum(0, cap))
            mask = (cap > 0) & (top > depth[region])
            depth[region] = np.where(mask, top, depth[region])
            color[region] = np.where(mask[..., None], tint, color[region])

    # Contact occlusion stays in the pigment. Directional highlights are live.
    above = np.zeros_like(depth)
    for offset in (3, 8, 15):
        for axis in (0, 1):
            for sign in (-1, 1):
                above += np.maximum(0, np.roll(depth, sign * offset, axis) - depth)
    color *= np.exp(-1.8 * above[..., None])
    dy, dx = np.gradient(depth, 9.2 / width)
    relief = np.stack((132 - 97 * dx, 132 + 97 * dy, 220 * (depth > 0)), axis=-1)
    return color / 255, np.clip(relief, 0, 255) / 255


def texture(name, data):
    h, w, _ = data.shape
    image = bpy.data.images.new(name, width=w, height=h, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((h, w, 4), dtype=np.float32)
    pixels[:, :, :3] = data
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(HERE / name)
    image.file_format = "TARGA_RAW"
    image.save()
    return image


pigment, relief = paint()
material = bpy.data.materials.new("Impasto")
material.use_nodes = True
nodes = material.node_tree.nodes
tex = nodes.new("ShaderNodeTexImage")
tex.image = texture("paint.tga", pigment)
texture("ridge.tga", relief)
material.node_tree.links.new(
    tex.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"]
)
material.wf_shader_picker = "IMPA"
material.wf_relief = "ridge.tga"
material.wf_STRN, material.wf_GLOS, material.wf_RGHN = 1.0, 0.47, 0.35

actor("Level", "levelobj")
actor("Room", "room", bounds=(-20, -20, -12, 20, 20, 20))
direct = actor("Director", "director")
actor("Player", "player", (0, 6, 2), **{"Visibility Mailbox": 0})
eye = (0, -0.05, 3.86)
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
actor("LookAt", "target")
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
    "Ambient",
    "light",
    lightType="Ambient",
    lightRed=0.30,
    lightGreen=0.36,
    lightBlue=0.45,
)
sun = actor(
    "Sun",
    "light",
    lightType="Directional",
    lightRed=0.98,
    lightGreen=0.92,
    lightBlue=0.84,
)
sun.rotation_euler = (0, math.radians(63), math.radians(155))
mesh = bpy.data.meshes.new("Canvas")
mesh.from_pydata(
    [(-4.6, -2.3, 0), (4.6, -2.3, 0), (4.6, 2.3, 0), (-4.6, 2.3, 0)], [], [(0, 1, 2, 3)]
)
mesh.materials.append(material)
uv = mesh.uv_layers.new(name="UVMap")
for i, pair in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
    uv.data[i].uv = (pair[0], 1 - pair[1])
mesh.update()
actor("Canvas", "platform", data=mesh)
holder = actor(
    "MidnightPaintersSettings",
    "midnightpainterssettings",
    **{"Editor Label": "Impasto study", "Sun bearing": 155, "Sweep light": 1},
)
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


def setting(key, default):
    return f"{indices['MidnightPaintersSettings']} {fields[key]} property@ if else drop {default} then"


direct["wf_Script"] = f"""
{indices["cs_wide"]} INDEXOF_CAMSHOT write-mailbox
{setting("Surface relief", 100)} 100 / 578 write-mailbox
{setting("Sun bearing", 155)} {setting("Sweep light", 1)} if
  INDEXOF_WALL_SECOND read-mailbox 20 / sin-rev 65 * + then
360 + 360 / dup floor - INDEXOF_ROTATION_C {indices["Sun"]} write-actor-mailbox
"""
bpy.ops.wf.export_level(filepath=str(HERE / f"{NAME}.lev"))
