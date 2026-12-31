"""Build a World Foundry level from the release page's robot studio study."""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / "wfsource/source/oas"
sys.path[:0] = [str(ROOT / "wftools"), str(HERE)]
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

NAME = "spawn_study"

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


PLACES = (-3.84, -1.28, 1.28, 3.84)
# Colours are sRGB vertex values. Bake the fixed studio lights into the geometry.
NAVY = (0.13, 0.21, 0.28)
STEEL = (0.31, 0.45, 0.54)
GOLD = (0.85, 0.51, 0.24)
CREAM = (0.97, 0.91, 0.86)
RED = (0.96, 0.255, 0.16)
WIRE = (0.21, 0.71, 0.68)
GLOW = (0.73, 0.97, 1)
BLACK = (0.115, 0.17, 0.21)
KEY = Vector((-0.55, -0.58, 0.76)).normalized()
RIM = Vector((0.4, 0.57, 0.74)).normalized()
VIEW = Vector((3, -13, 3.64)).normalized()


def shade(p, n, color):
    if color == GLOW:
        return color
    if color == STEEL:
        if n.z > 0.8:
            return Vector((0.19, 0.29, 0.36))
        return Vector(color) * (0.42 + 0.47 * max(0, n.dot(KEY)))
    up = max(n.z, 0)
    brightness = 0.54 + 0.47 * max(0, n.dot(KEY)) + 0.15 * up + 0.2 * max(0, n.dot(RIM))
    if color == WIRE:
        return Vector(color) * brightness
    # Softbox reflections and warm bounce from the floor.
    reflected = (-VIEW).reflect(n)
    key = max(0, reflected.dot(KEY)) ** 10
    rim = max(0, reflected.dot(RIM)) ** 7
    metal = color == GOLD
    strip = math.exp(-(((reflected.x + 0.55) / 0.16) ** 2)) * max(0, -reflected.y)
    light = Vector((1, 0.97, 0.9)) * (0.62 * key + (0.52 if metal else 0.18) * strip)
    light += Vector((0.62, 0.84, 1)) * (0.84 * rim + 0.12 * up)
    if metal:
        brightness += 0.14 * math.cos(8 * n.z) - 0.22 * max(0, n.y)
    if color in (CREAM, RED, GOLD) and p.z < 1.65:
        brightness *= 1 - 0.42 * math.exp(-(((p.z - 1.58) / 0.14) ** 2))
    if color == NAVY and p.z < 0.65:
        brightness *= 0.75
    if color in (RED, CREAM, GOLD):
        brightness += 0.06 * math.cos(4 * p.z - 2 * p.x)
        light += Vector((0.84, 0.97, 1)) * (0.10 * max(0, n.z) ** 3)
    return (
        Vector(color) * brightness + light + Vector((0.08, 0.03, 0.01)) * max(0, -n.z)
    )


class Model:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.colors = []

    def part(self, color, bevel=0, wire=False):
        obj = bpy.context.object
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel:
            mod = obj.modifiers.new("Rounded edges", "BEVEL")
            mod.width, mod.segments = bevel, 4 if wire else 7
        if wire:
            mod = obj.modifiers.new("Template cage", "WIREFRAME")
            mod.thickness = 0.023
        obj = bpy.context.evaluated_depsgraph_get().objects[obj.name]
        data = obj.data
        start = len(self.verts)
        for v in data.vertices:
            p = v.co + obj.location
            self.verts.append(tuple(p))
            self.colors.append(shade(p, v.normal, color))
        self.faces.extend(tuple(start + i for i in f.vertices) for f in data.polygons)
        bpy.data.objects.remove(obj.original, do_unlink=True)

    def box(self, loc, size, bevel, color):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        bpy.context.object.scale = size
        self.part(color, bevel, color == WIRE)

    def orb(self, loc, size, color):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
        bpy.context.object.scale = size
        self.part(color)

    def disc(self, z, r, h, color):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=64, radius=r, depth=h, location=(0, 0, z)
        )
        self.part(color, min(0.035, h / 5, r / 4))

    def export(self, name, pos=(0, 0, 0), template=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()
        mesh.materials.append(material)
        layer = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        for loop in mesh.loops:
            layer.data[loop.index].color_srgb = (*self.colors[loop.vertex_index], 1)
        obj = actor(name, "platform", pos, mesh)
        obj["wf_baked_vertex_color"] = "shade"
        if template:
            obj["wf_Template Object"] = "True"
        return obj


def chassis():
    m = Model()
    for side in (-1, 1):
        m.box((0.36 * side, 0, 0.4), (0.55, 0.87, 0.45), 0.12, NAVY)
        m.orb((0.78 * side, 0, 1.13), (0.22, 0.34, 0.43), GOLD)
        m.orb((0.32 * side, -0.64, 2), (0.09, 0.045, 0.16), GLOW)
    m.box((0, -0.54, 2), (1.32, 0.17, 0.55), 0.08, BLACK)
    m.disc(2.64, 0.046, 0.42, GOLD)
    m.orb((0, 0, 2.89), (0.13,) * 3, GLOW)
    return m


def shell(color):
    m = Model()
    m.box((0, 0, 1.06), (1.31, 0.94, 1.11), 0.26, color)
    m.box((0, 0, 2), (1.64, 1.12, 0.93), 0.23, color)
    return m


def pedestal():
    m = Model()
    m.disc(0.09, 1.12, 0.18, STEEL)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.98,
        minor_radius=0.035,
        major_segments=72,
        minor_segments=8,
        location=(0, 0, 0.18),
    )
    m.part(GLOW)
    # A radial falloff around the luminous strip and soft contact under both feet.
    for i in range(33):
        r = 0.001 + i * 0.033
        for j in range(64):
            t = math.tau * j / 64
            x, y = r * math.cos(t), r * math.sin(t)
            c = Vector((0.18, 0.29, 0.36)) + Vector(GLOW) * (
                0.6 * math.exp(-(((r - 0.98) / 0.068) ** 2))
            )
            c *= 1 - 0.84 * math.exp(-(((abs(x) - 0.36) / 0.33) ** 4) - (y / 0.49) ** 4)
            k = len(m.verts)
            m.verts.append((x, y, 0.183))
            m.colors.append(c)
            if i:
                q = k + 1 if j < 63 else k - 63
                m.faces.append((k - 64, k, q, q - 64))
    return m


def stage():
    m = Model()
    # More samples along the contact shadows and reflected pools of colour.
    ys = (
        [-19, -14, -10, -8, -6, -5]
        + [i / 6 for i in range(-24, 25)]
        + [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
    )
    for y in ys:
        for i in range(101):
            x = (i - 50) * 0.16 * max(1, 1 + y / 5)
            wash = math.exp(-(((y - 2) / 6) ** 2) - (x / 7) ** 2)
            c = Vector((0.079, 0.103, 0.124)) + Vector((0.13, 0.27, 0.38)) * wash
            for cx, col in zip(PLACES, (WIRE, CREAM, RED, GOLD)):
                r = math.hypot(x - cx - (cx - 0.255) * y / 5.17, y / 0.76)
                c += Vector(col) * (
                    0.38
                    * math.exp(
                        -(((x - cx - (cx - 0.255) * y / 5.17) / 0.75) ** 2)
                        - ((y + 1.4) / 1.1) ** 2
                    )
                )
                c += Vector(GLOW) * (0.20 * math.exp(-(((r - 1.15) / 0.2) ** 2)))
                c *= 1 - 0.8 * math.exp(-((r / 1.22) ** 6))
            j = len(m.verts)
            m.verts.append((x, y, 0.14 * max(0, y - 6) ** 2))
            m.colors.append(c)
            if i and j >= 101:
                m.faces.append((j - 102, j - 101, j, j - 1))
    return m


material = bpy.data.materials.new("Studio")
material.use_nodes = True
material["wf_baked_vertex_color"] = material["wf_prelit"] = True
material["wf_double_sided"] = True
nodes = material.node_tree.nodes
attr = nodes.new("ShaderNodeVertexColor")
attr.layer_name = "shade"
emission = nodes.new("ShaderNodeEmission")
material.node_tree.links.new(attr.outputs["Color"], emission.inputs["Color"])
material.node_tree.links.new(
    emission.outputs["Emission"], nodes.get("Material Output").inputs["Surface"]
)
actor("Level", "levelobj")
actor("Room", "room", bounds=(-40, -45, -12, 40, 70, 30))
direct = actor("Director", "director")
actor("Player", "player", (0, 6, 2), **{"Visibility Mailbox": 0})
eye = (0.255, -5.17, 2.74)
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
actor("LookAt", "target", (0.11, 0, 1.42))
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
    "Ambient", "light", lightType="Ambient", lightRed=1.0, lightGreen=1.0, lightBlue=1.0
)
actor("Backdrop", "matte", **{"Matte Type": "Color", "Background Color": 0x13181C})
stage().export("StudioFloor")
platform = pedestal().export("Plinth", (PLACES[0], 0, 0))
for i, x in enumerate(PLACES):
    obj = (
        platform
        if i == 0
        else actor("Plinth" + str(i), "platform", (x, 0, 0), platform.data)
    )
    # A foreshortened pedestal seen from the side looks skewed. Orient and
    # size its two horizontal axes so its projected rim stays level.
    depth = 0.76
    k = (x - 0.255) * depth / 5.17
    a, b, c = 1 + k * k, k * depth, depth * depth
    delta = math.hypot(a - c, 2 * b)
    obj.scale = (math.sqrt((a + c + delta) / 2), math.sqrt((a + c - delta) / 2), 1)
    obj.rotation_euler.z = math.atan2(2 * b, a - c) / 2
    obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = "plinth.iff"
    obj["wf_baked_vertex_color"] = "shade"
# Template actors live outside the room. The director places them on first update.
chassis().export("Chassis", (0, -80, 0), True)
shells = ("Cage", "Porcelain", "Vermilion", "Brass")
for name, color in zip(shells, (WIRE, CREAM, RED, GOLD)):
    shell(color).export(name, (0, -80, 0), True)
ids = {o.name: i for i, o in enumerate(bpy.context.scene.objects, 1)}
forth = [
    f"{ids['cs_wide']} INDEXOF_CAMSHOT write-mailbox",
    "10 read-mailbox 0 = if",
    "1 10 write-mailbox",
]
for x, name in zip(PLACES, shells):
    for part in ("Chassis", name):
        # Turn the line-up across the wide perspective view to show each face.
        a = -math.atan2(x - 0.255, 5.17) - 0.215
        scale = 1 / math.hypot(1, x / 5.17)
        forth.append(
            f"{x * 1.04:.5f} 0 0 {ids[part]} spawn-template dup {a / math.tau:.6f} set-rotation "
            f"dup {-(x - 0.255) * 0.028 / math.tau:.6f} INDEXOF_ROTATION_B rot write-actor-mailbox "
            f"{scale:.6f} 1 1 set-scale3"
        )
forth.append("then")
direct["wf_Script"] = "\n".join(forth) + "\n"
bpy.ops.wf.export_level(filepath=str(HERE / f"{NAME}.lev"))
