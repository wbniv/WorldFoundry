"""Blender export for Shackleton Shift."""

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
import lunar_sky  # noqa: E402
from scene import build, Mesh  # noqa: E402
import sky_dome  # noqa: E402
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
    "ShackletonSettings",
    "shackletonsettings",
    **{"Editor Label": "Shackleton Shift"},
)

# Night, day and twilight retain their individual opacity and visibility controls.
sky_dome.build(
    ROOT,
    HERE,
    None,
    "LunarSky",
    L.SKY,
    radius=250,
    centre_z=0,
    height=140,
    horizon_v=0.8,
    solid_colors=((3, 4, 7), (5, 6, 8), (6, 6, 8)),
)

fabric = bpy.data.materials.new("Surface")
fabric.use_nodes = True
tex = fabric.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(HERE / "lunar.tga"))
fabric.node_tree.links.new(
    tex.outputs["Color"],
    fabric.node_tree.nodes.get("Principled BSDF").inputs["Base Color"],
)
materials = dict.fromkeys(("soil", "suit", "metal", "solar"), fabric)


def bind_suit(obj, m):
    from wf_blender.pose_chunk import joint_order
    from mathutils import Vector

    obj["wf_pose"] = True
    obj["wf_original_bbox"] = (-0.68, -0.91, -0.1, 0.68, 0.83, 2.12)
    obj["wf_had_authored_bbox"] = True
    obj["wf_Mesh Name"] = "suit0.iff"
    rig = bpy.data.objects.new(
        obj.name + "Rig", bpy.data.armatures.new(obj.name + "Rig")
    )
    bpy.context.scene.collection.objects.link(rig)
    rig.location = obj.location
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (head, parent) in m.joints.items():
        b = rig.data.edit_bones.new(name)
        b.head = head
        b.tail = Vector(head) + Vector((0, 0.15, 0))
        if parent:
            b.parent = rig.data.edit_bones[parent]
        group = obj.vertex_groups.new(name=name)
        for w in (1.0, 0.5):
            vertices = [i for i, owners in enumerate(m.weights) if (name, w) in owners]
            if vertices:
                group.add(vertices, w, "REPLACE")
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.modifiers.new("Suit", "ARMATURE").object = rig
    return [b.name for b in joint_order(rig)]


earth = bpy.data.materials.new("BlueMarble")
earth.use_nodes = True
image = earth.node_tree.nodes.new("ShaderNodeTexImage")
image.image = bpy.data.images.load(str(HERE / "earth.tga"))
base = earth.node_tree.nodes.get("Principled BSDF").inputs["Base Color"]
base.default_value = (1, 1, 1, 1)
earth.diffuse_color = (1, 1, 1, 1)
earth.node_tree.links.new(image.outputs["Color"], base)
materials["earth"] = earth
PALETTE.update(
    sun=(255, 248, 216),
    bright=(196, 214, 241),
    faint=(100, 122, 151),
    horizon=(14, 16, 21),
)
scene = build()
for name, model, cell in lunar_sky.geometry(Mesh):
    scene.models[name] = (model, (0, 0, 0), cell)
suits = {}
for name, (m, at, cell) in scene.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    slots = {}
    for poly, key in zip(mesh.polygons, m.colors, strict=True):
        if key == "earth":
            for j in poly.loop_indices:
                u, v = m.uvs[mesh.loops[j].vertex_index]
                uv.data[j].uv = (0.004 + 0.992 * u, 0.008 + 0.984 * v)
        if key in ("soil", "suit", "metal", "solar"):
            for j in poly.loop_indices:
                u, v = m.uvs[mesh.loops[j].vertex_index]
                uv.data[j].uv = (
                    (key in ("suit", "solar")) * 0.5 + 0.01 + 0.48 * u,
                    (key in ("solar", "metal")) * 0.5 + 0.01 + 0.48 * v,
                )
            key = "soil"
        if key not in slots:
            if key not in materials:
                materials[key] = solid(key)
            slots[key] = len(mesh.materials)
            mesh.materials.append(materials[key])
        poly.material_index = slots[key]
    obj = actor(
        name,
        "matte" if name == "FixedStars" else "platform",
        at,
        mesh,
        **{"Visibility Mailbox": cell},
    )
    if name == "FixedStars":
        obj["wf_Model Type"] = "Matte"
        obj["wf_Matte Type"] = "Mesh"
        obj["wf_Distance"] = 220.0
        obj["wf_Moves Between Rooms"] = "True"
    if name.startswith("Suit"):
        suits[name] = bind_suit(obj, m)
    if name == "DayDisk":
        obj.shape_key_add(name="Basis")
        night = obj.shape_key_add(name="morph_midnight", from_mix=False)
        for vert in night.data:
            vert.co.x = -abs(vert.co.x)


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
bpy.context.view_layer.update()
indices = {
    obj.name: i
    for i, obj in enumerate(
        (o for o in bpy.context.scene.objects if o.get("wf_schema_path")), 1
    )
}
bones = suits["Suit0"]
assert len(bones) == 15 and bones == suits["Suit1"]
missing = [nm for nm in director.ACTORS if nm not in indices]
assert not missing, f"actors the director writes are missing: {missing}"
direct["wf_Script"] = share_colors(
    bpy.data.objects,
    indices,
    director.script(indices, fields, bones),
    "mc-tick",
    [([f"Lab{i}" for i in range(2, 12)], [5])],
)
(HERE / "actor-map.json").write_text(
    json.dumps({"indices": indices, "bones": bones}, indent=2) + "\n"
)
bpy.ops.wf.export_level(filepath=str(HERE / f"{L.LEVEL}.lev"))
tris = {nm: m.triangles() for nm, (m, _, _) in scene.models.items()}
print("Shackleton Shift", len(indices), "actors", sum(tris.values()), "triangles")
