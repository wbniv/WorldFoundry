"""Under the Beech desktop blockout."""
import json, math, sys, subprocess
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent))
from preview_scene import HERE, ROOT, OUT, actor, direct, eye, finish, layout, look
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

holder = actor(
    "BeechSettings",
    "beechsettings",
    **{"Bloom intensity": 45, "Bloom radius": 34, "Scene resolution": "Full"},
)
materials = {}


def material(c):
    emitting = (group["layer"].startswith("Flame") and c == 0xFFBB49) or c == 0xFFC651
    key = (c, emitting)
    if key not in materials:
        m = bpy.data.materials.new(f"C{c:06x}")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(
            ((c >> i) & 255) / 255 for i in (16, 8, 0)
        ) + (1,)
        if emitting:
            m["wf_shader"] = "EMIS"
            m["wf_ESTR"] = 2.25
            m["wf_prelit"] = True
        materials[key] = m
    return materials[key]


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
    if group["layer"].startswith("Flame"):
        name = group["layer"]
        center.z = min(v.z for v in vertices)
    if group["layer"] in ("Lantern", "TrailLantern"):
        name = group["layer"]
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
    if group["layer"] == "dials" or name.endswith(("Hour", "Minute")):
        obj["wf_Receive local light"] = "False"
    if name == "Lantern":
        obj["wf_Linked light"] = "WickLight"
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


# Native Blender point lights and parent attachment exercise the exporter.
def point(name, at, power, radius, parent=None):
    lamp = bpy.data.lights.new(name, "POINT")
    lamp.energy = 4 * math.pi * power
    lamp.color = (1, 0.38, 0.075)
    lamp.use_custom_distance = True
    lamp.cutoff_distance = radius
    obj = actor(name, "light", at, lamp)
    if parent:
        obj.parent = parent
    return obj


lantern = bpy.data.objects["Lantern"]
wick = point("WickLight", (0, -0.19, 0), 1.5, 3, lantern)
wick["wf_Primary light"] = "True"
trail = bpy.data.objects["TrailLantern"]
trail["wf_Linked light"] = "TrailLight"
point("TrailLight", (0, -0.19, 0), 1.5, 3, trail)
position = bpy.data.objects["Flame1"].location.copy()
position.y -= 0.6
position.z += 0.48
fire = point("FireLight", position, 1.2, 2.5)
bpy.context.view_layer.update()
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
tick = [f"{idx['cs_main']} INDEXOF_CAMSHOT write-mailbox"]
lines = []
# Use the local clock with fractional seconds, including the desktop test override.
lines += [
    ": bb-seconds INDEXOF_WALL_SECOND read-mailbox ;",
    ": bb-minute INDEXOF_WALL_MINUTE read-mailbox bb-seconds 60 / + 60 / ;",
    ": bb-hour INDEXOF_WALL_HOUR read-mailbox bb-minute + 12 / dup floor - ;",
    ": bb-turn INDEXOF_ROTATION_B swap write-actor-mailbox ;",
]
for suffix in ["Hour", "Minute"]:
    tick.append(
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


camera("home", flatten(b["section"]))
camera("lamp", (6.65, -5.7, 1.2, 6.25, -2, 1.18))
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
        f": bb-mode {fields['Camera']} bb-setting ;",
        ": bb-view bb-mode 0 = if bb-tour else bb-mode 2 = if -9.45 bb-patch bb-home else -.45 bb-patch bb-mode 3 = if bb-lamp else bb-clock then then then ;",
        "",
    ]
)
lines += [
    f": bb-t INDEXOF_TIME read-mailbox {fields['Flame motion']} bb-setting * ;",
    ": bb-fire bb-mode 2 = if 1 else bb-mode 0 = bb-seconds 22.5 < & if bb-open else 0 then then ;",
]
lines += tick + [
    "bb-view",
    f"bb-t .52 * sin-rev .12 * {lantern.location.x:.4f} + INDEXOF_X_POS {idx['Lantern']} write-actor-mailbox",
    f"{fields['Lantern light']} bb-setting 1.5 * INDEXOF_POINT_POWER {idx['WickLight']} write-actor-mailbox",
    f"{fields['Lantern emission']} bb-setting INDEXOF_EMISSION_SCALE {idx['Lantern']} write-actor-mailbox",
    f"{fields['Lantern light']} bb-setting 1.5 * INDEXOF_POINT_POWER {idx['TrailLight']} write-actor-mailbox",
    f"{fields['Lantern emission']} bb-setting INDEXOF_EMISSION_SCALE {idx['TrailLantern']} write-actor-mailbox",
    f"bb-t 1.7 * sin-rev .095 * 1.2 + bb-fire * {fields['Firelight']} bb-setting * INDEXOF_POINT_POWER {idx['FireLight']} write-actor-mailbox",
]
for i in range(3):
    flame = idx[f"Flame{i}"]
    lines += [
        f"bb-t {1.1 + 0.23 * i:.2f} * {i * 0.31:.2f} + sin-rev .18 * 1 + INDEXOF_Z_SCALE {flame} write-actor-mailbox",
        f"bb-t {0.67 + i * 0.08:.2f} * {i * 0.35:.2f} + sin-rev .019 * INDEXOF_ROTATION_B {flame} write-actor-mailbox",
        f"bb-fire {fields['Hearth emission']} bb-setting * INDEXOF_EMISSION_SCALE {flame} write-actor-mailbox",
    ]
lines.append(f"{fields['Clock bird']} bb-setting")
for species, gate in enumerate(bird_gates.values()):
    lines.append(f"dup {species} = if 1 else 0 then {gate} write-mailbox")
lines.append("drop")
direct["wf_Script"] = "\n".join(lines)
finish()
