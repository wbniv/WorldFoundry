"""Blender export for The Midnight Painters."""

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
import relief  # noqa: E402
import director  # noqa: E402
from scene import build  # noqa: E402
import sky_dome
from materials import SWATCHES, paint_uv, SIZE, material_for, pixels, uv_material  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

L.D.validate()
tl.selftest()

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.new("auvers.tga", width=SIZE, height=SIZE, alpha=False)
image.pixels.foreach_set(pixels())
image.filepath_raw = str(HERE / "auvers.tga")
image.file_format = "TARGA_RAW"
image.save()
material = bpy.data.materials.new("Auvers")
material.use_nodes = True
tex = material.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = image
bsdf = next(nd for nd in material.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
material.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
material["wf_double_sided"] = (
    False  # solid models single-sided (HOWTO frame-budget pitfall)
)
glow = material.copy()
glow.name = "Auvers-glow"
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
    "MidnightPaintersSettings",
    "midnightpainterssettings",
    **{"Editor Label": "The Midnight Painters"},
)

# Separate pigment atlas so the dial and other flat accents keep exact colours.
paint = material.copy()
paint.name = "Paint"
atlas = bpy.data.images.load(str(HERE / "textures/atlas.png"))
atlas.scale(1024, 1024)
atlas.filepath_raw = str(HERE / "impasto.tga")
atlas.file_format = "TARGA_RAW"
atlas.save()
next(n for n in paint.node_tree.nodes if n.type == "TEX_IMAGE").image = atlas

# Keep the pigment mip chain intact. Pack slopes into the ordinary texture page.
size = 512
small = atlas.copy()
small.scale(size, size)
rgba = np.empty((size, size, 4), dtype=np.float32)
small.pixels.foreach_get(rgba.ravel())
rgba[:, :, :3] = relief.bake(rgba[:, :, :3], SWATCHES)
ridge = bpy.data.images.new("ridge.tga", width=size, height=size, alpha=False)
ridge.colorspace_settings.name = "Non-Color"
ridge.pixels.foreach_set(rgba.ravel())
ridge.filepath_raw = str(HERE / "ridge.tga")
ridge.file_format = "TARGA_RAW"
ridge.save()
accents = {}
for key, (strength, gloss, roughness) in relief.ACCENTS.items():
    mat = paint.copy()
    mat.name = "Impasto " + key
    mat.wf_shader_picker = "IMPA"
    mat.wf_relief = "ridge.tga"
    mat.wf_STRN, mat.wf_GLOS, mat.wf_RGHN = strength, gloss, roughness
    accents[key] = mat


sky_dome.build(
    ROOT,
    HERE,
    "textures/day.png",
    "PaintSky",
    L.SKY,
    radius=80,
    centre_z=0,
    height=42,
    horizon_v=0.80,
)
# Keep the shared matte layers, opacity curves and lighting. The stars have
# their own painted map because tinting the day clouds cannot reveal them.
night = bpy.data.images["PaintSkyNight"]
source = bpy.data.images.load(str(HERE / "textures/night.png"))
night.scale(2048, 512)
source.scale(*night.size)
rgba = np.empty(night.size[0] * night.size[1] * 4, dtype=np.float32)
source.pixels.foreach_get(rgba)
night.pixels.foreach_set(
    sky_dome._seamless(rgba.reshape(night.size[1], night.size[0], 4)).ravel()
)
night.save()
# Frame the cluster between the two eddies behind the tower. Rotate the
# matte geometry only, keeping the painter panels on the same original UVs.
from mathutils import Matrix

bpy.data.objects["PaintSkyNight"].data.transform(
    Matrix.Rotation(-0.19 * math.tau, 4, "Z")
)

picture = glow.copy()
picture.name = "JoinedNight"
next(n for n in picture.node_tree.nodes if n.type == "TEX_IMAGE").image = night
scene = build()
for name, (m, at, cell) in scene.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    mesh.materials.append({"glow": glow, "plain": material}[material_for(name)])
    surfaces = {}
    for key in set(m.colors):
        pigment = relief.DETAILS.get(key, key)
        if pigment in SWATCHES:
            surfaces[key] = relief.surface(name, key)
        elif key in ("glass", "canvas"):
            surfaces[key] = key
    slots = {}
    for key, mat in {"glass": glow, "canvas": picture, "oil": paint, **accents}.items():
        if key in surfaces.values():
            slots[key] = len(mesh.materials)
            mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly, color in zip(mesh.polygons, m.colors, strict=True):
        poly.material_index = slots.get(surfaces.get(color), 0)
        color = relief.DETAILS.get(color, color)
        mapped = color in SWATCHES
        for i in poly.loop_indices:
            j = mesh.loops[i].vertex_index
            if color == "canvas":
                u, v = m.uvs[j]
            elif mapped:
                u, v = paint_uv(color, *m.uvs[j])
            else:
                u, v = uv_material(
                    "amber" if color == "glass" else color, *m.vertices[j]
                )
            uv.data[i].uv = (u, 1 - v)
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
print("Midnight Painters", len(indices), "actors", sum(tris.values()), "triangles")
