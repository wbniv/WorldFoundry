"""Build a World Foundry level from the release page's character studio."""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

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


PLACES = (-4.8, -2.4, 0, 2.4, 4.8)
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

    def part(self, color, bevel=0):
        obj = bpy.context.object
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel:
            mod = obj.modifiers.new("Rounded edges", "BEVEL")
            mod.width, mod.segments = bevel, 7
        obj = bpy.context.evaluated_depsgraph_get().objects[obj.name]
        data = obj.data
        start = len(self.verts)
        for v in data.vertices:
            p = v.co + obj.location
            self.verts.append(tuple(p))
            self.colors.append(shade(p, v.normal, color))
        self.faces.extend(tuple(start + i for i in f.vertices) for f in data.polygons)
        bpy.data.objects.remove(obj.original, do_unlink=True)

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


# Small sculpted parts use the same vertex-lighting pass as the studio.
INK = (0.065, 0.05, 0.085)
MILK = (0.98, 0.95, 0.86)
PINK = (0.99, 0.49, 0.45)
HONEY = (1, 0.66, 0.11)
MOSS = (0.28, 0.69, 0.23)
JADE = (0.08, 0.5, 0.38)
GREY = (0.47, 0.45, 0.48)
COAL = (0.115, 0.10, 0.145)
SCARLET = (0.91, 0.16, 0.12)
TANGERINE = (1, 0.405, 0.055)
PEACH = (1, 0.735, 0.585)
PEARL = (0.93, 0.93, 1)
WATER = (0.11, 0.44, 0.74)
FUR = (0.945, 0.688, 0.41)
BUFF = (1, 0.872, 0.677)
SIGNS = (-1, 1)


class Figure(Model):
    def lathe(self, color, rows, tilt=0, n=16):
        """Connect elliptical cross-sections (x, y, z, radius X, radius Y)."""
        origin = Vector(rows[len(rows) // 2][:3])

        rotation = Matrix.Rotation(tilt, 3, "Y")
        for j, (x, y, z, w, d) in enumerate(rows):
            lo = rows[max(j - 1, 0)]
            hi = rows[min(j + 1, len(rows) - 1)]
            for i in range(n):
                a = i * math.tau / n
                c, s = math.cos(a), math.sin(a)
                p = origin + rotation @ (Vector((x + w * c, y + d * s, z)) - origin)
                tangent = Vector((-w * s, d * c, 0))
                slope = Vector(
                    (
                        hi[0] - lo[0] + (hi[3] - lo[3]) * c,
                        hi[1] - lo[1] + (hi[4] - lo[4]) * s,
                        hi[2] - lo[2],
                    )
                )
                normal = rotation @ tangent.cross(slope).normalized()
                k = len(self.verts)
                self.verts.append(tuple(p))
                self.colors.append(shade(p, normal, color) if color != INK else INK)
                if j:
                    q = k + 1 if i < n - 1 else k + 1 - n
                    self.faces.append((k - n, q - n, q, k))

    def ball(self, color, x, y, z, w, d=None, h=None, tilt=0, n=14):
        d = d or w
        h = h or w
        rows = []
        for i in range(9):
            a = (i / 8 - 0.5) * math.pi
            f = max(0.003, math.cos(a))
            rows.append((x, y, z + h * math.sin(a), w * f, d * f))
        self.lathe(color, rows, tilt, n)

    def tail(self, points, colors):
        """Continuous bent tube. Change the band colour at each centreline interval."""
        previous = []
        for j, (*xyz, r) in enumerate(points):
            t = (
                Vector(points[min(j + 1, len(points) - 1)][:3])
                - Vector(points[max(0, j - 1)][:3])
            ).normalized()
            right = t.cross(Vector((0, 1, 0))).normalized()
            up = t.cross(right)
            ring = []
            for i in range(12):
                a = i * math.tau / 12
                normal = right * math.cos(a) + up * math.sin(a)
                p = Vector(xyz) + r * normal
                ring.append((p, normal))
            if previous:
                # Duplicate the seam so the lemur's bands have crisp edges.
                color = colors[j % len(colors)]
                base = len(self.verts)
                for pos, normal in previous + ring:
                    self.verts.append(tuple(pos))
                    self.colors.append(shade(pos, normal, color))
                for i in range(12):
                    k, q = base + i, base + (i + 1) % 12
                    self.faces.append((k, q, q + 12, k + 12))
            previous = ring
        x, y, z, r = points[-1]
        self.ball(colors[(len(points) - 1) % len(colors)], x, y, z, r)

    def eye(self, x, y, z, r, iris=HONEY):
        self.ball(INK, x, y, z, r, r * 0.55, r * 1.1)
        self.ball(iris, x, y - r * 0.23, z, r * 0.89, r * 0.46, r * 0.93)
        self.ball(INK, x, y - r * 0.58, z, r * 0.61, r * 0.25, r * 0.78)
        self.ball(GLOW, x - r * 0.25, y - r * 0.82, z + r * 0.35, r * 0.22)

    def seated(self, coat, bib):
        self.ball(coat, 0, 0.04, 0.82, 0.49, 0.4, 0.65)
        self.ball(bib, 0, -0.235, 0.79, 0.365, 0.205, 0.48)
        for s in SIGNS:
            self.ball(coat, s * 0.41, -0.03, 0.54, 0.225, 0.32, 0.30)
            self.ball(coat, s * 0.29, -0.305, 0.73, 0.145, 0.16, 0.40, -s * 0.16)
            self.ball(bib, s * 0.24, -0.405, 0.316, 0.19, 0.245, 0.134)


def gnome():
    m = Figure()
    m.ball(WATER, 0, 0, 0.83, 0.59, 0.45, 0.62)
    for s in SIGNS:
        m.ball(COAL, s * 0.32, -0.13, 0.34, 0.28, 0.43, 0.16)
        m.ball(WATER, s * 0.57, 0, 0.98, 0.17, 0.21, 0.39, -s * 0.32)
        m.ball(MOSS, s * 0.68, -0.095, 0.74, 0.165, 0.19, 0.205)
    m.ball(MILK, 0, -0.12, 1.43, 0.60, 0.48, 0.61)
    for i in range(-2, 3):
        m.ball(
            MILK, i * 0.164, -0.35, 1.15 + abs(i) * 0.105, 0.20, 0.255, 0.49, -i * 0.16
        )
    m.lathe(
        SCARLET,
        [
            (0, 0, 1.58, 0.54, 0.48),
            (0, 0, 1.7, 0.71, 0.57),
            (0, 0, 1.83, 0.69, 0.57),
            (0.04, 0, 2.07, 0.55, 0.48),
            (0.13, 0, 2.32, 0.4, 0.36),
            (0.25, 0, 2.5, 0.31, 0.23),
            (0.39, 0, 2.63, 0.18, 0.13),
            (0.53, 0, 2.7, 0.015, 0.015),
        ],
        n=28,
    )
    m.ball(HONEY, 0.56, 0, 2.68, 0.122)
    for s in SIGNS:
        m.ball(CREAM, s * 0.21, -0.605, 1.32, 0.28, 0.11, 0.13, s * 0.32)
    m.ball((1, 0.61, 0.41), 0, -0.61, 1.53, 0.255, 0.235, 0.21)
    return m


def dragon():
    m = Figure()
    m.seated(TANGERINE, PEACH)
    for s in SIGNS:
        m.lathe(
            (0.74, 0.215, 0.065),
            [
                (s * 0.44, 0.24, 0.67, 0.02, 0.01),
                (s * 0.62, 0.27, 0.98, 0.24, 0.06),
                (s * 0.74, 0.26, 1.23, 0.29, 0.08),
                (s * 0.9, 0.25, 1.63, 0.09, 0.04),
                (s * 0.98, 0.25, 1.81, 0.01, 0.005),
            ],
        )
        m.tail(
            [
                (s * 0.43, 0.18, 0.88, 0.09),
                (s * 0.72, 0.16, 1.34, 0.067),
                (s * 0.96, 0.16, 1.75, 0.013),
            ],
            [TANGERINE],
        )
        m.lathe(
            PEARL,
            [
                (s * 0.38, 0.04, 1.96, 0.125, 0.13),
                (s * 0.5, 0.04, 2.32, 0.15, 0.145),
                (s * 0.54, 0.12, 2.55, 0.075, 0.09),
                (s * 0.49, 0.19, 2.72, 0.005, 0.005),
            ],
        )
        m.ball(TANGERINE, s * 0.65, 0.055, 1.94, 0.13, 0.135, 0.31, s * 0.95)
    m.ball(TANGERINE, 0, 0, 1.73, 0.694, 0.535, 0.651, n=24)
    m.ball((1, 0.575, 0.275), 0, -0.459, 1.505, 0.47, 0.32, 0.29, n=20)
    for s in SIGNS:
        m.eye(s * 0.326, -0.464, 1.87, 0.156, (0.46, 0.94, 0.77))
        m.ball(INK, s * 0.167, -0.749, 1.59, 0.049, 0.027, 0.066)
        m.ball(PEARL, s * 0.286, -0.644, 1.322, 0.046, 0.044, 0.094)
    for y, z in [(-0.26, 2.314), (0.023, 2.414), (0.29, 2.32)]:
        m.ball(PEACH, 0, y, z, 0.059, 0.138, 0.165)
    return m


def pepe():
    m = Figure()
    m.tail(
        [
            (0.36, 0.15, 0.44, 0.155),
            (0.6, 0.14, 0.49, 0.195),
            (0.796, 0.08, 0.67, 0.211),
            (0.875, 0.02, 0.94, 0.212),
            (0.866, 0, 1.17, 0.174),
            (0.823, 0, 1.31, 0.12),
        ],
        [FUR, FUR, FUR, FUR, (0.97, 0.742, 0.47), (0.98, 0.806, 0.62)],
    )
    m.seated(FUR, BUFF)
    m.ball(BUFF, 0, -0.346, 0.91, 0.36, 0.14, 0.44)
    for i in range(-3, 4):
        m.ball(
            BUFF,
            i * 0.105,
            -0.363,
            1.01 + 0.043 * abs(i),
            0.151,
            0.163,
            0.29 - 0.038 * abs(i),
            -i * 0.167,
        )
    for s in SIGNS:
        for j in range(3):
            m.ball(
                FUR,
                s * (0.47 + 0.064 * j),
                -0.115,
                1.343 + 0.14 * j,
                0.149,
                0.165,
                0.236,
                -s * 0.59,
            )
        for y, w, c in [(0, 0.29, FUR), (-0.188, 0.17, PINK)]:
            m.lathe(
                c,
                [
                    (s * 0.414, y, 1.82, w, 0.16),
                    (s * 0.455, y, 2.08, w * 0.86, 0.135),
                    (s * 0.576, y, 2.4, w * 0.4, 0.082),
                    (s * 0.65, y, 2.55, 0.012, 0.01),
                ],
            )
    m.ball(FUR, 0, 0, 1.69, 0.744, 0.57, 0.645, n=24)
    for s in SIGNS:
        m.eye(s * 0.314, -0.518, 1.737, 0.15, (0.81, 0.814, 0.525))
        m.ball(BUFF, s * 0.127, -0.54, 1.49, 0.19, 0.13, 0.16)
        for j in range(2):
            m.tail(
                [
                    (s * 0.22, -0.63, 1.46 + j * 0.081, 0.015),
                    (s * 0.72, -0.595, 1.39 + j * 0.18, 0.008),
                ],
                [MILK],
            )
    m.ball((0.775, 0.338, 0.217), 0, -0.686, 1.571, 0.079, 0.055, 0.059)
    for j in range(-1, 2):
        m.ball(
            (0.738, 0.442, 0.23),
            j * 0.132,
            -0.395,
            2.119,
            0.041,
            0.078,
            0.155,
            j * 0.21,
        )
    return m


def chameleon():
    m = Figure()
    m.seated(MOSS, (0.81, 0.91, 0.25))
    m.ball(MOSS, -0.112, 0, 1.627, 0.722, 0.49, 0.541, n=22)
    m.lathe(
        JADE,
        [
            (-0.12, 0.1, 1.91, 0.51, 0.26),
            (-0.045, 0.18, 2.21, 0.35, 0.19),
            (0.159, 0.24, 2.518, 0.02, 0.01),
        ],
    )
    for s in SIGNS:
        x = -0.11 + s * 0.352
        m.ball(MOSS, x, -0.296, 1.887, 0.331, 0.31, 0.36)
        m.ball((0.81, 0.92, 0.19), x, -0.49, 1.909, 0.26, 0.155, 0.26)
        m.eye(x - 0.048, -0.637, 1.918, 0.146, (1, 0.57, 0.094))
        for j in range(3):
            m.ball(JADE, s * (0.325 + j * 0.08) - 0.112, -0.434, 1.566, 0.032)
    m.tail(
        [
            (-0.58, -0.41, 1.479, 0.022),
            (-0.31, -0.48, 1.405, 0.022),
            (-0.1, -0.49, 1.394, 0.022),
            (0.13, -0.47, 1.449, 0.022),
        ],
        [INK],
    )
    spiral = [(0.31, 0.23, 0.47, 0.127)]
    for j in range(24):
        a = -math.pi * 0.6 + j * 0.345
        r = 0.425 - 0.015 * j
        spiral.append(
            (0.704 + r * math.cos(a), 0.12, 0.96 + r * math.sin(a), 0.108 - 0.0019 * j)
        )
    m.tail(spiral, [JADE, MOSS, MOSS])
    return m


def lemur():
    m = Figure()
    m.seated(GREY, MILK)
    m.tail(
        [
            (0.3, 0.24, 0.44, 0.14),
            (0.66, 0.23, 0.6, 0.159),
            (0.84, 0.24, 0.86, 0.164),
            (0.91, 0.28, 1.14, 0.166),
            (0.92, 0.29, 1.47, 0.164),
            (0.91, 0.3, 1.79, 0.17),
            (0.84, 0.31, 2.1, 0.18),
            (0.69, 0.32, 2.385, 0.188),
            (0.43, 0.33, 2.6, 0.19),
            (0.125, 0.34, 2.713, 0.19),
            (-0.19, 0.34, 2.733, 0.183),
            (-0.48, 0.34, 2.65, 0.172),
            (-0.69, 0.32, 2.49, 0.148),
        ],
        [COAL, MILK],
    )
    for s in SIGNS:
        m.ball(MILK, s * 0.608, 0.013, 1.98, 0.235, 0.163, 0.255, s * 0.73)
        m.ball(COAL, s * 0.635, -0.124, 1.99, 0.136, 0.064, 0.162, s * 0.73)
    m.ball(MILK, 0, 0, 1.687, 0.689, 0.523, 0.619, n=24)
    m.ball(COAL, 0, -0.075, 2.11, 0.452, 0.293, 0.206)
    for s in SIGNS:
        m.ball(INK, s * 0.272, -0.434, 1.76, 0.315, 0.135, 0.269, s * 0.57)
        m.eye(s * 0.262, -0.552, 1.74, 0.157, (0.71, 0.92, 0.066))
        m.ball(MILK, s * 0.205, -0.445, 1.989, 0.277, 0.089, 0.064, -s * 0.34)
    m.ball(MILK, 0, -0.519, 1.475, 0.245, 0.188, 0.187)
    m.ball(INK, 0, -0.671, 1.527, 0.124, 0.088, 0.082)
    return m


CAST = {
    "Gnome": gnome,
    "Ember": dragon,
    "Pepe": pepe,
    "Chameleon": chameleon,
    "Lemur": lemur,
}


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
            # Extend the right wing for the portrait dolly without moving the lineup.
            if i > 96:
                x += (i - 96) * 2
            wash = math.exp(-(((y - 2) / 6) ** 2) - (x / 7) ** 2)
            wash += 0.72 * math.exp(-(((y - 2) / 5) ** 2) - ((x - 10) / 3) ** 2)
            c = Vector((0.079, 0.103, 0.124)) + Vector((0.13, 0.27, 0.38)) * wash
            for cx, col in zip(PLACES, (SCARLET, TANGERINE, FUR, MOSS, GREY)):
                r = math.hypot(x - cx - (cx - 0.255) * y / 6.35, y / 0.76)
                c += Vector(col) * (
                    0.38
                    * math.exp(
                        -(((x - cx - (cx - 0.255) * y / 6.35) / 0.75) ** 2)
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
eye = (0.255, -6.35, 2.74)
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
    k = (x - 0.255) * depth / 6.35
    a, b, c = 1 + k * k, k * depth, depth * depth
    delta = math.hypot(a - c, 2 * b)
    obj.scale = (math.sqrt((a + c + delta) / 2), math.sqrt((a + c - delta) / 2), 1)
    obj.rotation_euler.z = math.atan2(2 * b, a - c) / 2
    obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = "plinth.iff"
    obj["wf_baked_vertex_color"] = "shade"
actor("Settings", "levelsettings", **{"Show framerate": 0})
# Template actors live outside the room. The director places them on first update.
for name, make in CAST.items():
    make().export(name, (0, -80, 0), True)
# One reusable glowing badge on each plinth.
badge = Figure()
badge.ball(GLOW, 0, -0.758, 0.22, 0.096, 0.096, 0.059)
badge.export("Beacon", (0, -80, 0), True)
# A second stage beside the wide shot keeps the camera path clear of the cast.
portrait = actor("Turntable", "platform", (10, 0, -5), platform.data)
portrait["wf_Mesh Name"] = portrait["wf_original_mesh_name"] = "plinth.iff"
portrait["wf_baked_vertex_color"] = "shade"
target = actor("Aim", "target", (10, 0, 1.45))
camera = bpy.data.objects["cs_wide"].copy()
camera.name = "Portrait"
bpy.context.scene.collection.objects.link(camera)
camera.location = (10, -3.08, 2.03)
for field in ("Follow", "Target", "Track Object"):
    camera["wf_" + field] = target.name
ids = {o.name: i for i, o in enumerate(bpy.context.scene.objects, 1)}
forth = [
    ": tapped dup INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox & swap 731 read-mailbox & 0 = if else drop 0 then ;",
    ": view 730 read-mailbox ;",
    f"1 tapped 8192 tapped + if view 1 + dup {len(CAST)} > if drop 0 then 730 write-mailbox then",
    f"16384 tapped if view 1 - dup 0 < if drop {len(CAST)} then 730 write-mailbox then",
    "4096 tapped if 0 730 write-mailbox then",
    "INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox 731 write-mailbox",
    f"view if {ids['Portrait']} else {ids['cs_wide']} then INDEXOF_CAMSHOT write-mailbox",
    # A 12-second dolly arc. Pull back at both ends to keep the outer plinths in frame.
    "view 0 = if",
    "  735 read-mailbox INDEXOF_DELTA_TIME read-mailbox .1 min 12 / + dup floor - dup 735 write-mailbox",
    f"  sin-rev dup 1.65 * {eye[0]} + INDEXOF_X_POS {ids['cs_wide']} write-actor-mailbox",
    f"  dup dup * .85 * {eye[1]} swap - INDEXOF_Y_POS {ids['cs_wide']} write-actor-mailbox",
    f"  dup .68 * {eye[2]} + INDEXOF_Z_POS {ids['cs_wide']} write-actor-mailbox",
    f"  .64 * .11 + INDEXOF_X_POS {ids['LookAt']} write-actor-mailbox",
    "then",
    "view 732 read-mailbox = 0 = if",
    f"  view if 0 else -5 then INDEXOF_Z_POS {ids['Turntable']} write-actor-mailbox",
    "  733 read-mailbox if 0 INDEXOF_ALIVE 733 read-mailbox write-actor-mailbox 0 733 write-mailbox then",
    "  view 732 write-mailbox 0 734 write-mailbox",
    *[
        f"  view {i} = if 10 0 0 {ids[name]} spawn-template 733 write-mailbox then"
        for i, name in enumerate(CAST, 1)
    ],
    "then",
    "733 read-mailbox 0 > if",
    "  734 read-mailbox INDEXOF_DELTA_TIME read-mailbox .1 min .12 * + dup floor - dup 734 write-mailbox",
    "  sin-rev .064 * INDEXOF_ROTATION_C 733 read-mailbox write-actor-mailbox",
    "then",
    "10 read-mailbox 0 = if",
    "1 10 write-mailbox",
]
for x, name in zip(PLACES, CAST):
    for part in ("Beacon", name):
        # Turn the line-up across the wide perspective view to show each face.
        a = -math.atan2(x - 0.255, 6.35) - 0.085
        scale = 1 / math.hypot(1, x / 6.35)
        forth.append(
            f"{x * 1.04:.5f} 0 0 {ids[part]} spawn-template dup {a / math.tau:.6f} set-rotation "
            f"dup {-(x - 0.255) * 0.028 / math.tau:.6f} INDEXOF_ROTATION_B rot write-actor-mailbox "
            f"{scale:.6f} 1 1 set-scale3"
        )
forth.append("then")
direct["wf_Script"] = "\n".join(forth) + "\n"
bpy.ops.wf.export_level(filepath=str(HERE / f"{NAME}.lev"))
