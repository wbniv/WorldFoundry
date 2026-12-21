"""Standalone Blender blockout. Standard materials and a camera review loop."""

import json, math, os, sys, subprocess
from pathlib import Path
from mathutils import Vector, Matrix
import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OAS = ROOT / "wfsource/source/oas"
OUT = Path(os.environ["WF_LEVEL_DIR"])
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
        obj["wf_Mesh Name"] = ""  # automatic mesh naming and content reuse
    else:
        obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
        obj["wf_had_authored_bbox"] = True
    return obj


actor("Level", "levelobj")
actor("Room", "room", bounds=(-360, -260, -40, 360, 260, 320))
direct = actor("Director", "director")
actor("Player", "player", (0, -16, 0.7), **{"Visibility Mailbox": 0})
layout = json.loads((HERE / "layout.json").read_text())
eye = layout["eye"]
look = (0, 0, eye[2])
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
# A single opaque, camera-centred matte for this daylight study.
sys.path.insert(0, str(ROOT / "wflevels/clock_common"))
import sky_dome

sky_dome.build(
    ROOT,
    OUT,
    None,
    "BeechSky",
    (1,),
    radius=620,
    centre_z=0,
    height=410,
    horizon_v=0.8,
    solid_colors=((205, 219, 220),) * 3,
)

holder = actor("BeechSettings", "beechsettings")
materials = {}


def material(c):
    if c not in materials:
        m = bpy.data.materials.new(f"C{c:06x}")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(
            ((c >> i) & 255) / 255 for i in (16, 8, 0)
        ) + (1,)
        materials[c] = m
    return materials[c]


# Retain the origin of each moving part. Static geometry can be centred in batches.
moving = {"VillageMinute", "VillageHour", "HearthMinute", "HearthHour", "foreground"}


# Gate every batch, including the separate beak, on the same species choice.
bird_gates = {f"ClockBird{i}": 700 + i for i in range(3)}


def emit():
    global vertices, faces, colors, serial
    if not faces:
        return
    name = f"Block{serial:03d}"
    center = Vector([(min(a) + max(a)) / 2 for a in zip(*vertices)])
    if group["layer"] in moving:
        assert len(group["items"]) == 1
        name = group["layer"]
        x, y, z = group["items"][0][0][12:15]
        center = Vector((x, -z, y))
    data = bpy.data.meshes.new(name)
    data.from_pydata([v - center for v in vertices], [], faces)
    data.update()
    slots = {}
    for face, color in zip(data.polygons, colors, strict=True):
        if color not in slots:
            slots[color] = len(slots)
            data.materials.append(material(color))
        face.material_index = slots[color]
    obj = actor(name, "platform", center, data)
    if group["layer"] in bird_gates:
        obj["wf_Visibility Mailbox"] = bird_gates[group["layer"]]
    serial += 1
    vertices, faces, colors = [], [], []


serial = 0
vertices, faces, colors = [], [], []
for group in json.loads((OUT.parent / "primitives.json").read_text()):
    vs = group["vertices"]
    ix = group["indices"]
    src = [Vector(vs[i : i + 3]) for i in range(0, len(vs), 3)]
    for m, c in group["items"]:
        mat = Matrix([m[i : i + 4] for i in range(0, 16, 4)]).transposed()
        offset = len(vertices)
        for point in src:
            x, y, z = mat @ point
            vertices.append(Vector((x, -z, y)))
        for i in range(0, len(ix), 3):
            face = [offset + j for j in ix[i : i + 3]]
            a, b, d = [vertices[j] for j in face]
            if (b - a).cross(d - a).length < 0.00015:
                continue
            faces.append(face)
            colors.append(c)
        if len(faces) > 1800:
            emit()
    emit()
fields = {
    f["key"]: f["index"]
    for f in json.loads(
        subprocess.check_output(
            [
                ROOT / "wftools/wf_attr_edit/target/release/catalog",
                holder["wf_schema_path"],
            ],
            text=True,
        )
    )["fields"]
    if f["width"]
}
idx = {o.name: i for i, o in enumerate(bpy.context.scene.objects, 1)}
lines = [f"{idx['cs_main']} INDEXOF_CAMSHOT write-mailbox"]
# Use the local clock with fractional seconds, including the desktop test override.
lines += [
    ": bb-seconds INDEXOF_WALL_SECOND read-mailbox ;",
    ": bb-minute INDEXOF_WALL_MINUTE read-mailbox bb-seconds 60 / + 60 / ;",
    ": bb-hour INDEXOF_WALL_HOUR read-mailbox bb-minute + 12 / dup floor - ;",
    ": bb-turn INDEXOF_ROTATION_B swap write-actor-mailbox ;",
]
for suffix in ["Hour", "Minute"]:
    lines.append(
        f"bb-{suffix.lower()} dup {idx['Village' + suffix]} bb-turn {idx['Hearth' + suffix]} bb-turn"
    )

# Review the surface first, then lower the foreground slice as the camera
# tracks the entrance. All geometry behind the cut stays at its world position.
b = layout["burrow"]


def flatten(pair):
    return [v for xyz in pair for v in xyz]


lines += [
    ": bb-open bb-seconds 9 - 6 / 0 max 1 min .5 * cos-rev -1 * 1 + .5 * ;",
    ": bb-patch INDEXOF_Z_POS " + str(idx["foreground"]) + " write-actor-mailbox ;",
]


def camera(name, source, destination=None):
    lines.append(f": bb-{name}")
    for j, v in enumerate(source):
        value = f"{v}"
        if destination is not None:
            value += f" bb-open {destination[j] - v:.4f} * +"
        for obj in ["Camera", "cs_main"] if j < 3 else ["LookAt"]:
            lines.append(
                f"{value} INDEXOF_{'XYZ'[j % 3]}_POS {idx[obj]} write-actor-mailbox"
            )
    lines.append(";")


camera("clock", (*eye, *look))
camera("burrow", flatten(b["door"]), flatten(b["section"]))
camera("wide", (-26, -41, 32, 0, 0, 1))
for i, pair in enumerate(layout["cameras"]):
    camera(f"view{i}", flatten(pair))

lines.extend(
    [
        ": bb-tour",
        " bb-seconds 7 < if -.45 bb-patch bb-clock else",
        " bb-seconds 22.5 < if -.45 bb-open 9 * - bb-patch bb-burrow else",
        " -.45 bb-patch",
        " bb-seconds 30 < if bb-view0 else",
        " bb-seconds 37.5 < if bb-view1 else",
        " bb-seconds 45 < if bb-view2 else",
        " bb-seconds 52.5 < if bb-view3 else bb-wide then then then then then then",
        ";",
        f": bb-setting {idx[holder.name]} swap property@ if else drop 0 then ;",
        "bb-tour",
        "",
    ]
)

lines.append(f"{fields['Clock bird']} bb-setting")
for species, gate in enumerate(bird_gates.values()):
    lines.append(f"dup {species} = if 1 else 0 then {gate} write-mailbox")
lines.append("drop")
direct["wf_Script"] = "\n".join(lines)
(OUT / "textile.flags").write_text(
    "PAGEX=1024\nPAGEY=1024\nPERMPAGEX=2048\nPERMPAGEY=2048\n"
)
(OUT / "gnome_preview-standalone.iff.txt").write_text(
    (
        ROOT
        / "wflevels/mondriaan_cuckoo_village/mondriaan_cuckoo_village-standalone.iff.txt"
    )
    .read_text()
    .replace("mondriaan_cuckoo_village", "gnome_preview")
)
bpy.ops.wf.export_level(filepath=str(OUT / "gnome_preview.lev"))
