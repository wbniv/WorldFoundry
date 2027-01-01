"""Blender authoring primitives shared by the release studies. Z is up."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "wftools"))
import wf_blender as wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults, export_scene_to_lev  # noqa: E402

pi = math.pi
tau = math.tau


def actor(name, kind, at=(0, 0, 0), mesh=None, bounds=None, **fields):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = at
    schema = ROOT / "wfsource/source/oas" / (kind + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    defaults = {
        "Mobility": "Anchored",
        "Mass": 0.0,
        "Model Type": "Mesh" if mesh else "None",
        "Visibility Mailbox": int(mesh is not None),
        "Script": "",
        "Moves Between Rooms": "False",
        "Number Of Local Mailboxes": 0,
        "Script Controls Input": "False",
    }
    if mesh:
        defaults["Mesh Name"] = obj["wf_original_mesh_name"] = mesh.name + ".iff"
    if bounds or mesh is None:
        obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
        obj["wf_had_authored_bbox"] = True
    for key, value in (defaults | fields).items():
        obj["wf_" + key] = value
    return obj


def light(name, kind, color, at=(0, 0, 0), **fields):
    return actor(
        name,
        "light",
        at,
        lightType=kind,
        lightRed=color[0],
        lightGreen=color[1],
        lightBlue=color[2],
        **fields,
    )


def material(name, color, *, single=False, flat=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color[:3], 1)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    mat["wf_double_sided"] = not single
    mat.use_backface_culling = single
    if flat:
        mat["wf_prelit"] = True
    return mat


class Shape:
    """Accumulate faces before export, so decoration needn't create an actor per face."""

    def __init__(self):
        self.verts, self.faces, self.slots, self.materials = [], [], [], []

    def add(self, mat, verts, faces, at=(0, 0, 0), rot=(0, 0, 0)):
        if mat not in self.materials:
            self.materials.append(mat)
        offset = len(self.verts)
        rotation = Euler(rot).to_matrix()
        self.verts.extend(Vector(at) + rotation @ Vector(v) for v in verts)
        for f in faces:
            self.faces.append(tuple(offset + j for j in f))
            self.slots.append(self.materials.index(mat))
        return self

    def box(self, mat, at, size, rot=(0, 0, 0)):
        verts = [
            (x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)
            for z in (-1, 1)
            for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        return self.add(
            mat,
            verts,
            [
                (3, 2, 1, 0),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ],
            at,
            rot,
        )

    def lathe(self, mat, at, profile, n=32, rot=(0, 0, 0)):
        verts = [
            (r * math.cos(tau * i / n), r * math.sin(tau * i / n), z)
            for r, z in profile
            for i in range(n)
        ]
        faces = [
            (k + i, k + (i + 1) % n, k + (i + 1) % n + n, k + i + n)
            for k in range(0, len(verts) - n, n)
            for i in range(n)
        ]
        return self.add(mat, verts, faces, at, rot)

    def disc(self, mat, at, r, h, rot=(0, 0, 0), n=32, hole=0.001):
        return self.lathe(
            mat,
            at,
            [(hole, -h / 2), (r, -h / 2), (r, h / 2), (hole, h / 2), (hole, -h / 2)],
            n,
            rot,
        )

    def ball(self, mat, at, r, n=24, rot=(0, 0, 0)):
        if isinstance(r, (int, float)):
            r = (r, r, r)
        angles = [pi * (i / (n // 2) - 0.5) for i in range(n // 2 + 1)]
        verts = [
            (
                r[0] * math.cos(tau * i / n) * max(0.001, math.cos(a)),
                r[1] * math.sin(tau * i / n) * max(0.001, math.cos(a)),
                r[2] * math.sin(a),
            )
            for a in angles
            for i in range(n)
        ]
        faces = [
            (k + i, k + (i + 1) % n, k + (i + 1) % n + n, k + i + n)
            for k in range(0, len(verts) - n, n)
            for i in range(n)
        ]
        return self.add(mat, verts, faces, at, rot)

    def mesh(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for m in self.materials:
            mesh.materials.append(m)
        for p, i in zip(mesh.polygons, self.slots):
            p.material_index = i
        mesh.update()
        return mesh

    def place(self, name, at=(0, 0, 0), rot=(0, 0, 0), **fields):
        obj = actor(name, "platform", at, self.mesh(name), **fields)
        obj.rotation_euler = rot
        return obj


def shot(name, eye, target=(0, 0, 0), fov=60):
    focus = name + "Aim"
    actor(focus, "target", target)
    return actor(
        name,
        "camshot",
        eye,
        Follow=focus,
        Target=focus,
        Rotation="Fixed",
        Hither=0.06,
        Yon=150.0,
        FOV=float(fov),
        **{
            "Track Object": focus,
            "Position X": "Absolute",
            "Position Y": "Absolute",
            "Position Z": "Absolute",
            "Pan Time In Seconds": 0.0,
        },
    )


def start(
    eye=(0, -9, 1),
    target=(0, 0, 0),
    ambient=(0.35, 0.42, 0.54),
    sky=0x0B192E,
    sun=(0.95, 0.82, 0.66),
    settings="levelsettings",
    **fields,
):
    actor("Level", "levelobj")
    actor("Room", "room", bounds=(-60, -60, -40, 60, 60, 60))
    actor("Director", "director")
    actor("Player", "player", (0, 25, 0))
    actor(
        "Camera",
        "camera",
        eye,
        Mobility="Camera",
        **{
            "Moves Between Rooms": "True",
            "FoggingStartDistance": 80.0,
            "FoggingCompleteDistance": 100.0,
        },
    )
    shot("Main", eye, target)
    light("Fill", "Ambient", ambient)
    if sun:
        light("Key", "Directional", sun).rotation_euler = (
            0,
            math.radians(52),
            math.radians(150),
        )
    actor("Sky", "matte", **{"Matte Type": "Color", "Background Color": sky})
    actor("Settings", settings, **{"Show framerate": 0, **fields})


# Shared director. Left and right take over from the automatic loop. A toggles
# the feature, up toggles the second view, down restores the initial state.
CONTROLS = """
: held INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox & if 1 else 0 then ;
: pressed dup held swap 716 read-mailbox & 0 = if else drop 0 then ;
: dt INDEXOF_DELTA_TIME read-mailbox 0 max .1 min ;
: t 710 read-mailbox ;
: phase 711 read-mailbox ;
: enabled 712 read-mailbox 0 = if 1 else 0 then ;
: alternate 713 read-mailbox ;
: drive 8192 held 16384 held - ;
: action 1 pressed ;
: advance
  4096 held if 0 710 write-mailbox 0 711 write-mailbox 0 712 write-mailbox 0 713 write-mailbox 0 714 write-mailbox
  else
    t dt + 710 write-mailbox
    drive if 1 714 write-mailbox then
    714 read-mailbox if phase drive dt * .24 * + else phase dt .1 * + then
    dup floor - 711 write-mailbox
    action if enabled 712 write-mailbox then
    2048 pressed if 1 alternate - 713 write-mailbox then
  then ;
: wave phase sin-rev ;
"""


def finish(path, script):
    scene = bpy.context.scene
    ids = {
        o.name: i
        for i, o in enumerate((o for o in scene.objects if o.get("wf_schema_path")), 1)
    }
    view = "alternate if {Side} else {Main} then" if "Side" in ids else "{Main}"
    controls = (
        CONTROLS.replace("phase dt .1 * +", "phase dt 3 / +")
        if path.stem == "pose_ray"
        else CONTROLS
    )
    # RunScript compiles through the final definition once, then runs the
    # remaining body every frame. Keep advance and camera selection in the body.
    definitions, terminator, body = script.rpartition(";")
    code = (
        controls
        + definitions
        + terminator
        + "\nadvance\n"
        + view
        + " INDEXOF_CAMSHOT write-mailbox\n"
        + body
        + "\nINDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox 716 write-mailbox\n"
    )
    scene.objects["Director"]["wf_Script"] = code.format_map(ids)
    bpy.context.view_layer.update()
    ok, message = export_scene_to_lev(bpy.context, str(path))
    if not ok:
        raise RuntimeError(message)


def setting(key, default=1):
    """Use the OAD catalog so edits to a settings sheet cannot shift the field."""
    import json
    import subprocess

    obj = bpy.data.objects["Settings"]
    catalog = json.loads(
        subprocess.check_output(
            [
                ROOT / "wftools/wf_attr_edit/target/release/catalog",
                obj["wf_schema_path"],
            ]
        )
    )
    field = next(
        row["index"] for row in catalog["fields"] if row["width"] and row["key"] == key
    )
    return (
        f"{{Settings}} {field} property@ if else drop {default} then",
        f"{{Settings}} {field} property! drop",
    )


def toggle(key):
    read, write = setting(key)
    return f"action if 1 {read} - {write} then 4096 held if 1 {write} then\n"


def smooth(obj, grain=False):
    mesh = obj.data
    attr = mesh.attributes.new("wf_normal", "FLOAT_VECTOR", "CORNER")
    if grain:
        brush = mesh.attributes.new("wf_grain", "FLOAT_VECTOR", "CORNER")
    for i, loop in enumerate(mesh.loops):
        v = mesh.vertices[loop.vertex_index]
        attr.data[i].vector = v.normal
        if grain:
            brush.data[i].vector = Vector((-v.co.y, v.co.x, 0.001)).normalized()
    return obj
