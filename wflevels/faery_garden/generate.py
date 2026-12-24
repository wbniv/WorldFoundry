"""Blender export for Færy Garden."""

import json
import os
import math
import subprocess
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / "wfsource/source/oas"
sys.path[:0] = [str(ROOT / "wftools"), str(HERE)]
import layout as L  # noqa: E402
import lightmaps  # noqa: E402
import timeline as tl  # noqa: E402
import director  # noqa: E402
import planting  # noqa: E402
from scene import add_alternate_layouts, build  # noqa: E402
import sky_dome  # noqa: E402
from materials import PALETTE, TILES  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402


tl.selftest()
source = os.getenv("FAERY_PLACEMENT", "blender")
beds = planting.beds(planting.areas(source))

# The planting reader leaves the authoring scene open. Scripted flower layouts
# still use the same authored camera trigger.
if source == "scripted":
    bpy.ops.wm.open_mainfile(
        filepath=str(HERE / "planting.blend"), load_ui=False, use_scripts=False
    )
trigger = bpy.context.scene.objects["BenchArrival"]
assert Path(trigger["wf_schema_path"]).stem.lower() == "actbox"
corners = [trigger.matrix_world @ Vector(v) for v in trigger.bound_box]
axes = list(zip(*corners))
centre = tuple((min(a) + max(a)) / 2 for a in axes)
half = tuple((max(a) - min(a)) / 2 for a in axes)
trigger_fields = {
    key: trigger["wf_" + key]
    for key in (
        "Activated By",
        "Activated By Actor",
        "MailBox",
        "MailBoxValue",
        "ClearOnExit",
        "Activated Actor Mailbox",
        "Visibility Mailbox",
        "Activation Mailbox",
        "Mailbox Exit Value",
    )
}
assert trigger_fields["MailBox"] == L.BENCH_MAILBOX

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()


def solid(key):
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    rgb = PALETTE[key.lstrip("+")]
    bsdf.inputs["Base Color"].default_value = tuple(c / 255 for c in rgb) + (1.0,)
    mat["wf_prelit"] = key.startswith("+")
    if key in ("+sun", "+blush"):
        mat["wf_shader"] = "EMIS"
        mat["wf_ESTR"] = 4.0 if key == "+sun" else 0.9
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
sun.rotation_euler = (0, math.radians(68), math.radians(58))
holder = actor(
    "FaerySettings",
    "faerysettings",
    **{"Editor Label": "Færy Garden"},
)

# Night, day and twilight retain their individual opacity and visibility controls.
sky_dome.build(
    ROOT,
    HERE,
    "haze.tga",
    "GardenSky",
    L.SKY,
    radius=250,
    centre_z=0,
    height=140,
    horizon_v=0.8,
)

fabric = bpy.data.materials.new("Surface")
fabric.use_nodes = True
tex = fabric.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(HERE / "garden.tga"))
fabric.node_tree.links.new(
    tex.outputs["Color"],
    fabric.node_tree.nodes.get("Principled BSDF").inputs["Base Color"],
)
materials = dict.fromkeys(TILES, fabric)
paint = fabric.copy()
paint.name = "Faery silk"
nodes, links = paint.node_tree.nodes, paint.node_tree.links
image = nodes[tex.name]
image.image = bpy.data.images.load(str(HERE / "silk.tga"))
# Runtime V starts at the top. Flip only the Blender preview.
coords = nodes.new("ShaderNodeTexCoord")
flip = nodes.new("ShaderNodeMapping")
flip.inputs["Location"].default_value = (0, 1, 0)
flip.inputs["Scale"].default_value = (1, -1, 1)
links.new(coords.outputs["UV"], flip.inputs["Vector"])
links.new(flip.outputs["Vector"], image.inputs["Vector"])
# Match the unlit runtime material in rendered preview.
emission = nodes.new("ShaderNodeEmission")
links.new(image.outputs["Color"], emission.inputs["Color"])
links.new(emission.outputs["Emission"], nodes["Material Output"].inputs["Surface"])
paint["wf_prelit"] = paint["wf_double_sided"] = True
membrane = paint.copy()
membrane.name = "Iridescent wing membrane"
membrane["wf_opacity"] = 0.56
nodes, links = membrane.node_tree.nodes, membrane.node_tree.links
blend = nodes.new("ShaderNodeMixShader")
blend.inputs[0].default_value = membrane["wf_opacity"]
links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], blend.inputs[1])
links.new(nodes[emission.name].outputs[0], blend.inputs[2])
links.new(blend.outputs[0], nodes["Material Output"].inputs["Surface"])

baked = fabric.copy()
baked.name = "Static diffuse"
baked["wf_shader"] = "LMAP"
baked["wf_lightmap"] = "irradiance.tga"
materials["receiver"] = baked
water = fabric.copy()
water.name = "Rippled water"
water["wf_shader"] = "WATR"
materials["water"] = water
scene = build(beds)
shared = {}
charts = lightmaps.verified(scene)
add_alternate_layouts(scene, charts)
for name, (m, at, cell) in scene.models.items():
    if id(m) in shared:
        mesh = shared[id(m)]
        obj = actor(name, "platform", at, mesh, **{"Visibility Mailbox": cell})
        obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = mesh.name + ".iff"
        continue
    mesh = bpy.data.meshes.new(name)
    shared[id(m)] = mesh
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    if name in scene.poses:
        mesh.materials.append(paint)
        mesh.materials.append(membrane)
        for poly, surface in zip(mesh.polygons, m.colors, strict=True):
            poly.material_index = int(surface == "membrane")
        uv = mesh.uv_layers.new(name="UVMap")
        for j, loop in enumerate(mesh.loops):
            uv.data[j].uv = m.uvs[loop.vertex_index]
        obj = actor(name, "platform", at, mesh, **{"Visibility Mailbox": cell})
        # Wings and hair skew the mean face normal. Neither faery is a ramp.
        if name in ("Faery0", "Faery1"):
            obj["wf_collision_box_only"] = True
        obj["wf_morph"] = mesh["wf_morph"] = True
        obj.shape_key_add(name="Basis")
        for i, pose in enumerate(scene.poses[name][1:]):
            assert pose.faces == m.faces and pose.uvs == m.uvs, name
            key = obj.shape_key_add(name="morph_pose" + str(i), from_mix=False)
            for v, xyz in zip(key.data, pose.vertices, strict=True):
                v.co = xyz
        continue
    uv = mesh.uv_layers.new(name="UVMap")
    if name.startswith("Smoke"):
        key = "smoke"
        if key not in materials:
            mat = solid("mist")
            mat["wf_opacity"] = 0.23
            materials[key] = mat
        mesh.materials.append(materials[key])
        actor(name, "platform", at, mesh, **{"Visibility Mailbox": cell})
        continue
    if name in charts:
        layer = mesh.uv_layers.new(name="Lightmap", do_init=False)
        for index, coords in charts[name].items():
            for j, pair in zip(mesh.polygons[index].loop_indices, coords, strict=True):
                layer.data[j].uv = pair
        mesh.uv_layers.active_index = 0
        uv = mesh.uv_layers[0]
    slots = {}
    for poly, key in zip(mesh.polygons, m.colors, strict=True):
        if key in TILES:
            for j in poly.loop_indices:
                u, v = m.uvs[mesh.loops[j].vertex_index]
                uv.data[j].uv = (
                    (TILES.index(key) % 2) * 0.5 + 0.01 + 0.48 * u,
                    (TILES.index(key) // 2) * 0.5 + 0.01 + 0.48 * v,
                )
            key = (
                "water"
                if key == "pond"
                else "receiver"
                if poly.index in charts.get(name, {})
                else TILES[0]
            )
        if key not in slots:
            if key not in materials:
                materials[key] = solid(key)
            slots[key] = len(mesh.materials)
            mesh.materials.append(materials[key])
        poly.material_index = slots[key]
    obj = actor(name, "platform", at, mesh, **{"Visibility Mailbox": cell})
    if cell in (L.SPLIT_BANKS, L.SPLIT_OAK):
        # Blender previews the default layout without coincident surfaces.
        obj.hide_render = True
        obj.hide_set(True)

# The garden director selects the nearest eight lit thresholds. The renderer
# knows only the light actors and their current powers.
actor(
    "BridgeBlocker",
    "target",
    (6.5, 6.5, 3.125),
    bounds=(-3, -1.5, -0.275, 3, 1.5, 0.275),
)
actor(
    "WickLight",
    "light",
    lightType="Point",
    lightRed=1.0,
    lightGreen=0.39,
    lightBlue=0.08,
    **{
        "Primary light": "True",
        "Light blocker": "BridgeBlocker",
        "Light parent": f"Tool{L.LANTERN_KEEPER}",
        "lightZ": -0.52,  # Wick below the handle, in the swinging prop's coordinates.
        "Point power": 14.0,
        "Point power scale": 0.0,
        "Point range": 7.0,
    },
)
for i in range(len(L.SITES)):
    actor(
        f"PorchLight{i}",
        "light",
        L.porch_position(i),
        lightType="Point",
        lightRed=1.0,
        lightGreen=0.47,
        lightBlue=0.13,
        **{"Point power": 3.8, "Point power scale": 0.0, "Point range": 30**0.5},
    )

actor(
    "BenchArrival",
    "actbox",
    centre,
    bounds=tuple(-x for x in half) + half,
    **trigger_fields,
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
missing = [nm for nm in director.ACTORS if nm not in indices]
assert not missing, f"actors the director writes are missing: {missing}"
direct["wf_Script"] = director.script(indices, fields, beds)
(HERE / "actor-map.json").write_text(json.dumps({"indices": indices}, indent=2) + "\n")
level_path = HERE / f"{L.LEVEL}.lev"
bpy.ops.wf.export_level(filepath=str(level_path))
# Strip the exporter’s trailing spaces on OBJ lines in the tracked source.
level_path.write_text(
    "".join(line.rstrip() + "\n" for line in level_path.read_text().splitlines())
)
tris = {nm: m.triangles() for nm, (m, _, _) in scene.models.items()}
print("Færy Garden", len(indices), "actors", sum(tris.values()), "triangles")
