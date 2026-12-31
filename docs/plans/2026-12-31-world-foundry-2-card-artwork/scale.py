"""Export the per-object scale plate into a separate build directory."""

import math
import sys
from pathlib import Path

import bpy

HERE = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
HERE.mkdir(parents=True, exist_ok=True)
ROOT = Path(__file__).resolve().parents[3]
OAS = ROOT / "wfsource/source/oas"
sys.path[:0] = [str(ROOT / "wftools"), str(HERE)]
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402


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


actor("Level", "levelobj")
actor("Room", "room", bounds=(-20, -20, -12, 20, 20, 20))
direct = actor("Director", "director")
actor("Player", "player", (0, 6, 2), **{"Visibility Mailbox": 0})
eye = (0, -8.4, 3.5)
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
actor("LookAt", "target", (0, 0, 2.9))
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


def model(name, pieces):
    verts, faces, slots = [], [], []
    mesh = bpy.data.meshes.new(name)
    for i, (lo, hi, r1, r2, n, c) in enumerate(pieces):
        mat = bpy.data.materials.new(name + str(i))
        mat.use_nodes = True
        mat["wf_double_sided"] = True
        mat.diffuse_color = (*c, 1)
        mat.node_tree.nodes.get("Principled BSDF").inputs[
            "Base Color"
        ].default_value = (*c, 1)
        mesh.materials.append(mat)
        b = len(verts)
        for r, z in [(r1, lo), (r2, hi)]:
            for j in range(n):
                a = j * math.tau / n + 0.11
                verts.append((r * math.cos(a), r * math.sin(a), z))
        for j in range(n):
            a = b + j
            k = b + (j + 1) % n
            faces.append((a, k, k + n, a + n))
        faces.append(tuple(range(b + n, b + 2 * n)))
        faces.append(tuple(reversed(range(b, b + n))))
        slots.extend([i] * (n + 2))
    mesh.from_pydata(verts, [], faces)
    for poly, slot in zip(mesh.polygons, slots):
        poly.material_index = slot
    mesh.update()
    return mesh


actor("Sky", "matte", **{"Matte Type": "Color", "Background Color": 0x244659})
pine = model(
    "Pine",
    [
        (0, 1, 0.2, 0.16, 10, (0.62, 0.28, 0.09)),
        (0.65, 2.2, 1.22, 0.15, 10, (0.014, 0.29, 0.20)),
        (1.3, 2.8, 1, 0.11, 10, (0.025, 0.47, 0.32)),
        (2, 3.5, 0.82, 0.02, 10, (0.055, 0.64, 0.38)),
        (2.68, 3.58, 0.48, 0.01, 10, (0.97, 0.94, 0.78)),
    ],
)
base = model(
    "Base",
    [
        (-0.27, -0.1, 2, 2, 32, (0.07, 0.18, 0.31)),
        (-0.1, 0, 2, 1.89, 32, (0.41, 0.67, 0.8)),
    ],
)
for i, (x, size) in enumerate([(-5.1, 0.6), (-0.75, 1), (4.15, 1.5)]):
    for name, data, s in [("Base", base, 1), ("Pine", pine, size)]:
        obj = actor(name + str(i), "platform", (x, 0, 0), data)
        obj.scale = (s, s, s)
        obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = name + ".iff"
shot = list(bpy.context.scene.objects).index(bpy.data.objects["cs_wide"]) + 1
direct["wf_Script"] = f"{shot} INDEXOF_CAMSHOT write-mailbox\n"
(HERE / "scalecard-standalone.iff.txt").write_text(
    (ROOT / "wflevels/impasto_study/impasto_study-standalone.iff.txt")
    .read_text()
    .replace("impasto_study", "scalecard")
)
bpy.ops.wf.export_level(filepath=str(HERE / "scalecard.lev"))
