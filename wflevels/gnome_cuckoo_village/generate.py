"""Build the playable woodland and the desktop camera study."""

import json, math, sys, subprocess, os
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from beech_scene import HERE, ROOT, OUT, actor, direct, eye, finish, layout, look

sys.path.insert(0, str(ROOT / "wflevels/clock_common"))
import sky_dome
import performance
import rigs
import beech_textures
import winter_ground
import gzip
import hashlib

textured = os.environ.get("WF_BEECH_TEXTURES") == "1"
batch_trial = os.environ.get("WF_BEECH_BATCH_TRIAL") == "1"
if batch_trial:
    assert OUT != HERE and not textured
maps = beech_textures.write_maps(OUT) if textured else {}
images = {name: bpy.data.images.load(str(path)) for name, path in maps.items()}

sky_dome.build(
    ROOT,
    OUT,
    None,
    "BeechSky",
    (740, 741, 742),
    radius=620,
    centre_z=0,
    height=410,
    horizon_v=0.8,
    solid_colors=((19, 30, 53), (205, 219, 220), (255, 163, 92)),
)

holder = actor(
    "BeechSettings",
    "beechsettings",
    Camera="Journey" if OUT == HERE or textured or batch_trial else "Tour",
)
if batch_trial:
    holder["wf_schema_path"] = str(OUT.parent / "oas/beechsettings.oad")
    holder["wf_Cottage groups"] = "Cycle"
materials = {}


def material(c, texture=None, *, clock_ink=False):
    emitting = (group["layer"].startswith("Flame") and c == 0xFFBB49) or c == 0xFFC651
    window = group["layer"].startswith("home") and c == 0xFFBB49
    dial = group["layer"] in ("TreeFace", "MantelFace")
    # Keep the clockwork and emitting cores crisp. Give the tiny bird
    # less pigment than the bark and the walls.
    layer = group["layer"]
    mode = "STND" if clock_ink else (
        "WLIN" if layer.startswith("ClockBird") else "WCOL"
    )
    key = (c, emitting, window, dial, texture, mode)
    if key not in materials:
        m = bpy.data.materials.new(f"C{c:06x}")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(
            ((c >> i) & 255) / 255 for i in (16, 8, 0)
        ) + (1,)
        if texture:
            tree = m.node_tree
            node = tree.nodes.new("ShaderNodeTexImage")
            node.image = images[texture]
            tree.links.new(
                node.outputs["Color"],
                tree.nodes["Principled BSDF"].inputs["Base Color"],
            )
        if dial:
            m["wf_prelit"] = True
        if emitting or window:
            m["wf_shader"] = "EMIS"
            m["wf_ESTR"] = 1.05 if window else 2.25
            m["wf_prelit"] = True
        elif mode != "STND":
            m["wf_shader"] = mode
        materials[key] = m
    return materials[key]


# Retain the origin of each moving part. Static geometry can be centred in batches.
moving = {"VillageMinute", "VillageHour", "HearthMinute", "HearthHour", "foreground"}


# Gate every batch, including the separate beak, on the same species choice.
bird_gates = {f"ClockBird{i}": 700 + i for i in range(3)}


gates = dict(
    bird_gates,
    winter=710,
    snowFront=710,
    twigs=710,
    summer=711,
    leaves=711,
    foreground=711,
    prints=712,
    frontPrints=713,
    breath=714,
    burrow=715,
    MantelFace=715,
    HearthMinute=715,
    HearthHour=715,
)
for i in range(3):
    gates[f"drift{i}"] = 720 + i
    gates[f"bank{i}"] = 726 + i
    gates[f"doorFlakes{i}"] = 729 + i
    gates[f"flakes{i}"] = 723 + i
    gates[f"Flame{i}"] = 715
for i in range(len(layout["houses"])):
    for kind, base in (("home", 800), ("cap", 900), ("ice", 1000)):
        gates[f"{kind}{i}"] = base + i
animated = []
bones = {}
owners = []


winter_meshes = []
face_uvs = []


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
    layer = group["layer"]
    if layer.startswith(
        ("Hat", "Worker", "ClockBird", "Tool", "home", "HareEar", "Mouse")
    ):
        name = layer
        if layer == "HareEar":
            center.z = min(v.z for v in vertices)
    data = bpy.data.meshes.new(name)
    data.from_pydata([v - center for v in vertices], [], faces)
    data.update()
    uv = data.uv_layers.new(name="UVMap") if any(face_uvs) else None
    slots = {}
    for face, slot in zip(data.polygons, colors, strict=True):
        color, clock_ink = slot
        if slot not in slots:
            slots[slot] = len(slots)
            texture = beech_textures.surface(layer, color) if textured else None
            data.materials.append(material(color, texture, clock_ink=clock_ink))
        face.material_index = slots[slot]
        if uv and face_uvs[face.index]:
            for loop, xy in zip(face.loop_indices, face_uvs[face.index], strict=True):
                uv.data[loop].uv = xy
    face_uvs.clear()
    obj = actor(name, "platform", center, data)
    layer = group["layer"]
    if layer.startswith(("Worker", "ClockBird")):
        bones[name] = rigs.bind(obj, owners, layout)
    owners.clear()
    if layer == "winter":
        winter_meshes.append(obj)
    if layer in gates:
        obj["wf_Visibility Mailbox"] = gates[layer]
    if layer.startswith(("flakes", "doorFlakes")) or layer in (
        "breath",
        "frontPrints",
        "snowFront",
    ):
        animated.append((layer, obj))
    if layer in ("TreeFace", "MantelFace") or name.endswith(("Hour", "Minute")):
        obj["wf_Receive local light"] = "False"
    if name == "Lantern":
        obj["wf_Linked light"] = "WickLight"
    serial += 1
    vertices, faces, colors = [], [], []


serial = 0
vertices, faces, colors = [], [], []
# Merge the different primitive shapes of each entrance into one actor per gate.
if OUT == HERE or textured or batch_trial:
    with gzip.open(HERE / "woodland.json.gz") as stream:
        source = json.load(stream)
    for path, digest in source["inputs"].items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise RuntimeError(
                f"{path} changed. Run python3 wflevels/gnome_cuckoo_village/bake.py"
            )
    groups = source["groups"]
else:
    groups = json.loads((OUT.parent / "primitives.json").read_text())
if batch_trial:
    # Duplicate the three independently gated layers only in the trial.
    # Keep the same primitive transforms and the luminous window materials.
    for g in groups.copy():
        for kind, gate in (("home", 783), ("cap", 784), ("ice", 785)):
            if g["layer"].startswith(kind) and g["layer"][len(kind):].isdigit():
                layer = kind + "Batch" + str(int(g["layer"][len(kind):]) // 5)
                gates[layer] = gate
                groups.append(dict(g, layer=layer))
groups.sort(key=lambda g: g["layer"])
for j, group in enumerate(groups):
    vs = group["vertices"]
    ix = group["indices"]
    src = [Vector(vs[i : i + 3]) for i in range(0, len(vs), 3)]
    for m, c, joint, clock_ink in group["items"]:
        owners.extend([joint] * len(src))
        mat = Matrix([m[i : i + 4] for i in range(0, 16, 4)]).transposed()
        offset = len(vertices)
        for point in src:
            x, y, z = mat @ point
            vertices.append(Vector((x, -z, y)))
        texture = beech_textures.surface(group["layer"], c) if textured else None
        for i in range(0, len(ix), 3):
            face = [offset + j for j in ix[i : i + 3]]
            a, b, d = [vertices[j] for j in face]
            if (b - a).cross(d - a).length < 0.00015:
                continue
            faces.append(face)
            colors.append((c, clock_ink))
            if textured:
                face_uvs.append(
                    beech_textures.texcoords(texture, [src[k - offset] for k in face])
                    if texture
                    else None
                )
        if len(faces) > (6000 if group["layer"].startswith("Worker") or "Batch" in group["layer"] else 1800):
            emit()
    if j + 1 == len(groups) or groups[j + 1]["layer"] != group["layer"]:
        emit()


performance.numerals(actor, lambda c: material(c, clock_ink=True))


# Native Blender point lights and parent attachment exercise the exporter.
def point(name, at, power, radius, parent=None):
    lamp = bpy.data.lights.new(name, "POINT")
    lamp.energy = 4 * math.pi * power
    lamp.color = (1, 0.38, 0.075)
    lamp.use_custom_distance = True
    lamp.cutoff_distance = radius
    obj = actor(name, "light", at, lamp)
    obj["wf_Point power scale"] = 0.0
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
position.y -= 1.1
position.z += 0.45
position.z += 0.48
fire = point("FireLight", position, 2.76, 5)
fill = point("RoomLight", position + Vector((-2.5, -0.35, 0.4)), 3, 7)
fill.data.color = (1, 0.65, 0.34)
point("PorchLight", (0, -3, 2.12), 4, 11)
point("PerchLight", (-6.5, -2, 5.9), 0.66, 2.6)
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
# Keep the original indices stable. The four-way diagnostic adds its own layouts.
ground_trial = os.environ.get("WF_BEECH_GROUND_TRIAL") == "1"
if not ground_trial:
    (ground,) = winter_meshes
    boxes = winter_ground.separate(ground, 791)
    winter_ground.tiles(ground, boxes, 791)
    bpy.context.view_layer.update()
idx = {
    o.name: i
    for i, o in enumerate(
        (o for o in bpy.context.scene.objects if o.get("wf_schema_path")), 1
    )
}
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
        f": bb-setting {idx[holder.name]} swap property@ if else drop 0 then ;",
        f": bb-houses {fields['Houses']} bb-setting ;",
        *performance.definitions(idx, fields, layout),
        ": bb-tour",
        " bb-seconds 7 < bb-houses 0 = bb-seconds 22.5 < & | if -.45 bb-patch bb-clock else",
        " bb-seconds 22.5 < if -.45 bb-open 9 * - bb-patch bb-burrow else",
        " -.45 bb-patch",
        " bb-seconds 30 < if bb-view0 else",
        " bb-seconds 37.5 < if bb-view1 else",
        " bb-seconds 45 < if bb-view2 else",
        " bb-seconds 52.5 < if bb-view3 else bb-wide then then then then then then",
        ";",
        f": bb-mode {fields['Camera']} bb-setting ;",
        ": bb-view bb-mode 0 = if bb-journey else bb-mode 4 = if bb-tour else bb-mode 2 = bb-houses 0 > & if -9.45 bb-patch bb-home else -.45 bb-patch bb-mode 3 = if bb-lamp else bb-clock then then then then ;",
        "",
    ]
)
lines += [
    f": bb-t INDEXOF_TIME read-mailbox {fields['Flame motion']} bb-setting * ;",
    ": bb-fire bb-houses 0 = if 0 else bb-mode 2 = if 1 else bb-mode 0 = if bb-reveal else bb-mode 4 = bb-seconds 22.5 < & if bb-open else 0 then then then then ;",
]
# Day of the March-based Gregorian year, as in the Iceland village.
# December starts at day 275. The leap day belongs to the end of winter.
lines += [
    ": bb-calendar INDEXOF_WALL_DAY read-mailbox 730425 + dup 146097 / floor 146097 * - dup 716 write-mailbox",
    " dup 1460 / floor - 716 read-mailbox 36524 / floor + 716 read-mailbox 146096 / floor - 365 / floor",
    " dup 365 * over 4 / floor + swap 100 / floor - 716 read-mailbox swap - 274 > ;",
    f": bb-winter {fields['Season']} bb-setting dup 0 = if drop {fields['Seasonal events']} bb-setting if bb-calendar else 0 then else 2 = then ;",
    ": bb-gate swap if 1 else 0 then swap write-mailbox ;",
    ": bb-site dup 774 bb@ < if 1 else 0 then over 800 + write-mailbox",
    " dup 800 + read-mailbox 710 read-mailbox * over 900 + write-mailbox",
    " dup 900 + bb@ 775 bb@ * swap 1000 + bb! ;",
    ": bb-time INDEXOF_TIME read-mailbox ;",
    "bb-winter 710 bb-gate 1 710 read-mailbox - 711 write-mailbox",
    f"710 read-mailbox {fields['Animal tracks']} bb-setting * 712 write-mailbox",
    "bb-houses 0 > 715 bb-gate 715 read-mailbox 712 read-mailbox * 713 write-mailbox",
    f"710 read-mailbox {fields['Visible breath']} bb-setting * {fields['Forest life']} bb-setting * 714 write-mailbox",
]
if not ground_trial:
    lines += [
        f"710 bb@ {fields['Adaptive winter ground']} bb-setting * 791 bb!",
        "710 bb@ 791 bb@ - 790 bb!",
    ]
for i in range(3):
    lines += [
        f"{fields['Snow accumulation']} bb-setting {i} = if 710 read-mailbox else 0 then {720 + i} write-mailbox",
        f"{fields['Snowfall']} bb-setting {i} > if 710 read-mailbox else 0 then {723 + i} write-mailbox",
        f"715 read-mailbox {720 + i} read-mailbox * {726 + i} write-mailbox",
        f"bb-fire 0 > if 0 else {723 + i} read-mailbox then {729 + i} write-mailbox",
    ]
lines.append(f"bb-houses 774 bb! {fields['Icicles']} bb-setting 775 bb!")
if batch_trial:
    lines += [
        f"{fields['Cottage groups']} bb-setting 786 bb!",
        "786 bb@ 2 = if 781 bb@ 30 < if 0 else 781 bb@ 45 < if 1 else 0 then then 786 bb! then",
        "bb-houses 100 = if 786 bb@ else 0 then 783 bb!",
        "783 bb@ 710 bb@ * 784 bb! 784 bb@ 775 bb@ * 785 bb!",
        "783 bb@ if 0 774 bb! then",
    ]
lines.extend(f"{i} bb-site" for i in range(len(layout["houses"])))
lines += (
    tick
    + performance.motion(idx, fields, bones)
    + [
        f"764 read-mailbox INDEXOF_POINT_POWER_SCALE {idx['PorchLight']} write-actor-mailbox",
        f"764 read-mailbox INDEXOF_POINT_POWER_SCALE {idx['PerchLight']} write-actor-mailbox",
        f"1 bb-f bb@ - bb-fire * {fields['Firelight']} bb-setting * INDEXOF_POINT_POWER_SCALE {idx['RoomLight']} write-actor-mailbox",
        "bb-view",
        f"{fields['Lantern light']} bb-setting INDEXOF_POINT_POWER_SCALE {idx['WickLight']} write-actor-mailbox",
        f"{fields['Lantern emission']} bb-setting INDEXOF_EMISSION_SCALE {idx['Lantern']} write-actor-mailbox",
        f"{fields['Lantern light']} bb-setting INDEXOF_POINT_POWER_SCALE {idx['TrailLight']} write-actor-mailbox",
        f"{fields['Lantern emission']} bb-setting INDEXOF_EMISSION_SCALE {idx['TrailLantern']} write-actor-mailbox",
        f"bb-t 1.7 * sin-rev .07916667 * 1 + bb-fire * {fields['Firelight']} bb-setting * INDEXOF_POINT_POWER_SCALE {idx['FireLight']} write-actor-mailbox",
    ]
)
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
for layer, obj in animated:
    actor_id = idx[obj.name]
    x, y, z = obj.location
    lines.append(f"{gates[layer]} read-mailbox if")
    if layer.startswith(("flakes", "doorFlakes")):
        k = int(layer[-1])
        lines += [
            f"bb-time {0.17 + 0.034 * k:.3f} * dup floor - 6 * {z:.5f} swap - {actor_id} bb-write-z",
            f"bb-time {0.085 + 0.012 * k:.3f} * sin-rev .36 * {x:.5f} + {actor_id} bb-write-x",
        ]
    elif layer == "breath":
        lines += [
            "bb-time .39 * dup floor - dup",
            f".52 * {x:.4f} + {actor_id} bb-write-x",
            "dup .5 * sin-rev dup * .01 +",
        ]
        for axis in "XYZ":
            lines.append(f"dup INDEXOF_{axis}_SCALE {actor_id} write-actor-mailbox")
        lines.append(
            f"drop .29 * {z:.5f} + INDEXOF_Z_POS {actor_id} write-actor-mailbox"
        )
    else:
        lines.append(
            f"INDEXOF_Z_POS {idx['foreground']} read-actor-mailbox {z + 0.45:.5f} + INDEXOF_Z_POS {actor_id} write-actor-mailbox"
        )
    lines.append("then")
(OUT / "actor-map.json").write_text(
    json.dumps({"indices": idx, "bones": bones}, indent=2) + "\n"
)
if batch_trial:
    lines.extend(f"{idx['homeBatch' + str(i)]} bb-window" for i in range(20))
direct["wf_Script"] = "\n".join(lines)
finish()
if textured:
    with (OUT / "textile.flags").open("a") as flags:
        flags.write("MIPMAP_TEXTURES=" + ",".join(p.name for p in maps.values()) + "\n")
