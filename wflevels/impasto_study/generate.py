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
    strokes = []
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
            if cy < -0.9 + 0.42 * math.cos(cx * 1.3) and r > 1.55:
                strokes.append((cx, cy, a, length, z))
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
    return color / 255, np.clip(relief, 0, 255) / 255, strokes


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


pigment, relief, water = paint()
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
eye = (0, -0.05, 2.10 * math.sqrt(3))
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


# Cut moving pieces from the same pigment/relief pair. The full canvas stays
# behind them so a moving edge never exposes an empty texel.
def patch(name, pivot, height, ellipses):
    verts, faces, coords = [], [], []
    for x, y, radius, width, angle, layers, count in ellipses:
        c, s = math.cos(angle), math.sin(angle)
        first = len(verts)
        for i in range(count + 1):
            a = i * math.tau / count
            u = radius * math.cos(a) if i < count else 0
            v = width * math.sin(a) if i < count else 0
            px, py = x + u * c - v * s, y + u * s + v * c
            verts.append((px - pivot[0], py - pivot[1], layers))
            coords.append((0.5 + px / 9.2, 0.5 - py / 4.6))
            if i < count:
                faces.append((first + count, first + i, first + (i + 1) % count))
    part = bpy.data.meshes.new(name)
    part.from_pydata(verts, [], faces)
    part.materials.append(material)
    mapping = part.uv_layers.new(name="UVMap")
    for loop in part.loops:
        mapping.data[loop.index].uv = coords[loop.vertex_index]
    part.update()
    actor(name, "platform", (*pivot, height), data=part)


patch("Halo", (1.2, 0.56), 0.006, [(1.2, 0.56, 1.07, 1.07, 0, 0, 96)])
patch("Heart", (1.2, 0.56), 0.012, [(1.2, 0.56, 0.56, 0.56, 0, 0, 64)])
# Group individual daubs by position along the travelling wave.
groups = [[] for _ in range(12)]
for x, y, angle, length, h in water:
    if abs(x) + length >= 4.56 or abs(y) + 0.32 >= 2.26:
        continue
    groups[int((x + 4.6) * 12 / 9.2)].append(
        (x, y, length * 0.93, 0.136, angle, h * 0.055, 16)
    )
for i, group in enumerate(groups):
    if group:
        patch(f"Wave{i}", (0, 0), 0.019 + i * 0.0005, group)

holder = actor(
    "MidnightPaintersSettings",
    "midnightpainterssettings",
    **{
        "Editor Label": "Impasto study",
        "Sun bearing": 155,
        "Sweep light": 1,
        "Show framerate": 0,
    },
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


# The second browser view follows the primary's phase and switch states.
# 720 selects that view, 721 holds turns, 722–725 hold live overrides.
shots = [(0, 0, 2.10), (0.73, 0.32, 1.65), (1.13, 0.53, 1.04), (0.18, -0.53, 1.53)]
moves = []
for index, (a, b) in enumerate(zip(shots, shots[1:] + shots[:1])):
    moves.append(f"beat floor {index} = if")
    for slot, (left, right) in enumerate(zip(a, b), 730):
        moves.append(f"ease {right - left:.4f} * {left:.4f} + {slot} write-mailbox")
    moves.append("then")
waves = [
    f"phase 2 * {i / 6:.5f} - sin-rev .137 * flow * dup INDEXOF_Y_POS {indices[f'Wave{i}']} write-actor-mailbox .31 * INDEXOF_X_POS {indices[f'Wave{i}']} write-actor-mailbox"
    for i, group in enumerate(groups)
    if group
]
direct["wf_Script"] = f"""
: phase 721 read-mailbox ;
: beat phase 4 * ;
: ease beat dup floor - dup dup * swap 2 * 3 swap - * ;
: flow 723 read-mailbox 0 = if 1 else 0 then ;
: keys INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox ;
: toggle swap dup keys & swap 716 read-mailbox & 0 = if
    if dup read-mailbox 1 swap - swap write-mailbox else drop then
  else drop drop then ;
{indices["cs_wide"]} INDEXOF_CAMSHOT write-mailbox
720 read-mailbox 0 = if
  phase INDEXOF_DELTA_TIME read-mailbox .1 min 20 / + dup floor - 721 write-mailbox
  16384 722 toggle 8192 723 toggle 2048 724 toggle 1 725 toggle
  keys 4096 & if 0 721 write-mailbox 0 722 write-mailbox 0 723 write-mailbox 0 724 write-mailbox 0 725 write-mailbox then
  keys 716 write-mailbox
then
{setting("Camera motion", 0)} 722 read-mailbox + if
  0 730 write-mailbox 0 731 write-mailbox 2.1 732 write-mailbox
else
  {chr(10).join(moves)}
then
730 read-mailbox dup INDEXOF_X_POS {indices["LookAt"]} write-actor-mailbox dup INDEXOF_X_POS {indices["Camera"]} write-actor-mailbox INDEXOF_X_POS {indices["cs_wide"]} write-actor-mailbox
731 read-mailbox dup INDEXOF_Y_POS {indices["LookAt"]} write-actor-mailbox .05 - dup INDEXOF_Y_POS {indices["Camera"]} write-actor-mailbox INDEXOF_Y_POS {indices["cs_wide"]} write-actor-mailbox
732 read-mailbox 4.49 730 read-mailbox - INDEXOF_DISPLAY_ASPECT read-mailbox 1 max / min
1.73205 * dup INDEXOF_Z_POS {indices["Camera"]} write-actor-mailbox INDEXOF_Z_POS {indices["cs_wide"]} write-actor-mailbox
phase sin-rev .061 * flow * dup INDEXOF_ROTATION_C {indices["Halo"]} write-actor-mailbox
-.68 * INDEXOF_ROTATION_C {indices["Heart"]} write-actor-mailbox
{chr(10).join(waves)}
720 read-mailbox 725 read-mailbox + if 0 else {setting("Surface relief", 100)} 100 / then 578 write-mailbox
{setting("Sun bearing", 155)} {setting("Sweep light", 1)} if
  724 read-mailbox 0 = if phase sin-rev 65 * + then then
360 + 360 / dup floor - INDEXOF_ROTATION_C {indices["Sun"]} write-actor-mailbox
"""
bpy.ops.wf.export_level(filepath=str(HERE / f"{NAME}.lev"))
