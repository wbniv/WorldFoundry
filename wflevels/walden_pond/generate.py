"""Blender source for the fixed-eye Mirror Cove clock."""

import json
import math
from math import sin, cos, pi, tau
from pathlib import Path
import random
import subprocess
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT / "wftools")]
import atmosphere  # noqa: E402
import flock  # noqa: E402
import seasonal_fauna  # noqa: E402
import wildlife  # noqa: E402
from walden_ducks import generate as birds  # noqa: E402
import performance  # noqa: E402
import railway  # noqa: E402
import maps  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
# Keep projected hands and the near pond beyond the desktop near clip.
UNITS = 2.0
DISTANCE = 3.35
EYE = Vector((0, -DISTANCE, 0.65))
HUB = Vector((-0.86, 0, 0))
RADIUS = 1.20
rng = random.Random(1845)


def actor(name, cls, at=(0, 0, 0), mesh=None, bounds=None, **settings):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(at) * UNITS
    schema = ROOT / "wfsource/source/oas" / (cls + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    fields = {
        "Mobility": "Anchored",
        "Model Type": "Mesh" if mesh else "None",
        "Mass": 0.0,
        "Visibility Mailbox": 1,
        "Moves Between Rooms": "False",
        "Script": "",
        "Number Of Local Mailboxes": 0,
        "Script Controls Input": "False",
    }
    for k, v in {**fields, **settings}.items():
        obj["wf_" + k] = v
    if mesh:
        obj["wf_Mesh Name"] = ""
    else:
        obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
        obj["wf_had_authored_bbox"] = True
    return obj


actor("Level", "levelobj")
actor("Room", "room", bounds=(-180, -30, -30, 180, 150, 90))
director = actor("Director", "director")
actor("Player", "player", (0, -12, 0.7), **{"Visibility Mailbox": 0})
actor(
    "Camera",
    "camera",
    EYE,
    Mobility="Camera",
    Watercolor=True,
    FoggingStartDistance=300.0,
    FoggingCompleteDistance=400.0,
    **{"Moves Between Rooms": "True"},
)
actor("LookAt", "target", (0, 0, 0.02))
actor(
    "cs_main",
    "camshot",
    EYE,
    Follow="LookAt",
    Target="LookAt",
    Rotation="Fixed",
    Hither=0.08,
    Yon=300,
    FOV=90,
    **{
        "Track Object": "LookAt",
        "Pan Time In Seconds": 0.0,
        "Position X": "Absolute",
        "Position Y": "Absolute",
        "Position Z": "Absolute",
    },
)
actor(
    "Fill", "light", lightType="Ambient", lightRed=0.65, lightGreen=0.63, lightBlue=0.68
)
sun = actor(
    "Sun",
    "light",
    lightType="Directional",
    lightRed=0.68,
    lightGreen=0.60,
    lightBlue=0.45,
)
sun.rotation_euler = (0, math.radians(40), math.radians(58))
holder = actor("WaldenSettings", "waldensettings")
paths = maps.write(HERE)
images = {k: bpy.data.images.load(str(v)) for k, v in paths.items()}


def material(name, rgb, texture=None, *, wash=False, lit=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    base = tree.nodes["Principled BSDF"].inputs["Base Color"]
    base.default_value = tuple(c / 255 for c in rgb) + (1.0,)
    if texture:
        image = tree.nodes.new("ShaderNodeTexImage")
        image.image = images[texture]
        tree.links.new(image.outputs["Color"], base)
    if wash:
        mat["wf_shader"] = "WCOL"
    elif not lit:
        mat["wf_prelit"] = True
    return mat


class Batch:
    def __init__(self):
        self.points, self.faces, self.slots, self.uvs, self.normals = [], [], [], [], []

    def face(self, mat, points, uv=None, normals=None):
        start = len(self.points)
        self.points.extend(points)
        uv = uv or [(0, 0)] * len(points)
        for i in range(1, len(points) - 1):
            js = (0, i, i + 1)
            self.faces.append(tuple(start + j for j in js))
            self.slots.append(mat)
            self.uvs.extend(uv[j] for j in js)
            if normals:
                self.normals.extend(normals[j] for j in js)

    def emit(self, name, at=(0, 0, 0), gate=1):
        data = bpy.data.meshes.new(name)
        data.from_pydata([Vector(p) * UNITS for p in self.points], [], self.faces)
        data.update()
        mats = list(dict.fromkeys(self.slots))
        for m in mats:
            data.materials.append(m)
        for f, m in zip(data.polygons, self.slots, strict=True):
            f.material_index = mats.index(m)
        if any(u or v for u, v in self.uvs):
            layer = data.uv_layers.new(name="UVMap")
            for loop, uv in zip(layer.data, self.uvs, strict=True):
                loop.uv = uv
        if self.normals:
            attr = data.attributes.new("wf_normal", "FLOAT_VECTOR", "CORNER")
            for loop, n in zip(attr.data, self.normals, strict=True):
                loop.vector = n
        return actor(name, "platform", at, data, **{"Visibility Mailbox": gate})


def projected(point, scale):
    # Along an eye ray the pixel position stays constant. Put the virtual
    # image in front of the opaque receiver while keeping the true silhouette.
    return EYE + (Vector(point) - EYE) * scale


def arch(reflected):
    batch = Batch()
    # Keep both arcs on the same eye rays ahead of the ice at depth 1.29.
    amount = 0.30 if reflected else flock.SPACE
    sign = -1 if reflected else 1
    texture = "wet" if reflected else "bark"
    wood = material(texture, (255, 255, 255), texture, lit=True)
    segments, sides = 96, 12

    def vertex(i, j):
        a, b = pi * i / segments, tau * (j / sides - 0.5)
        axis = Vector((cos(a), 0, sign * sin(a)))
        normal = cos(b) * Vector((0, -1, 0)) + sin(b) * axis
        # A slender, continuous bend. Keep bark character in the grain.
        thickness = 0.041 + 0.002 * cos(2 * a) + 0.001 * sin(4 * a + 3 * b)
        center = RADIUS * axis
        return (center + thickness * normal) * amount, (i / segments, j / sides), normal

    for i in range(segments):
        for j in range(sides):
            # At the crown the tangent points left and the radial points up.
            corners = [
                vertex(i, j),
                vertex(i, j + 1),
                vertex(i + 1, j + 1),
                vertex(i + 1, j),
            ]
            if reflected:
                corners.reverse()
            batch.face(wood, *zip(*corners))
    name = "Mirror" if reflected else "Sapling"
    # Phong needs STND. Both versions use one source surface and UV layout.
    batch.emit(name, projected(HUB, amount), gate=775 if reflected else 702)
    painted = material(texture + "Wash", (255, 255, 255), texture, wash=True)
    batch.slots = [painted] * len(batch.faces)
    batch.normals.clear()
    batch.emit(name + "Wash", projected(HUB, amount), gate=776 if reflected else 703)


def inset(batch, mat, angle, y, profile, scale=1.0):
    # Width is measured clockwise from the radial axis.
    pts = [
        (
            scale * (w * cos(angle) + r * sin(angle)),
            y * scale,
            scale * (r * cos(angle) - w * sin(angle)),
        )
        for w, r in profile
    ]
    batch.face(mat, pts)


ink = material("Ink", (38, 25, 25))
ivory = material("Fresh cut", (255, 227, 161))
cool = material("Wet cut", (236, 198, 141))

for wet in (False, True):
    arch(wet)
    mark_scale = 0.27 if wet else flock.SPACE
    marks = Batch()
    for hour in range(4, 9) if wet else range(-3, 4):
        major = hour % 3 == 0
        w, h = (0.026, 0.086) if major else (0.016, 0.061)
        for m, d, y in [(ink, 0.008, -0.051), (cool if wet else ivory, 0, -0.057)]:
            inset(
                marks,
                m,
                hour * pi / 6,
                y,
                [
                    (-w - d, 1.2 - h * 0.56),
                    (-0.24 * w, 1.2 - h - d),
                    (w + d, 1.2 - h * 0.71),
                    (0.85 * w + d, 1.2 + h * 0.67),
                    (0.35 * w, 1.2 + h + d),
                    (-0.67 * w - d, 1.2 + h * 0.62),
                ],
                mark_scale,
            )
    marks.emit("LowerMarks" if wet else "Cuts", projected(HUB, mark_scale))


def wing(name, length, chord, side, scale, sweep):
    """Edge-on wing with the wrist swept forward and the primary on time."""
    hand = Batch()
    vane = material(name + "Vane", (255, 255, 255), name.lower())
    # Span, leading edge displacement, and thickness. Both ends are on
    # the time axis. The inner arm curves more sharply than the primaries.
    stations = [
        (0, 0, 1),
        (0.12, 0.31, 0.94),
        (0.25, 0.63, 0.87),
        (0.39, 0.91, 0.83),
        (0.48, 1, 0.82),
        (0.55, 0.97, 0.74),
        (0.68, 0.74, 0.60),
        (0.82, 0.41, 0.42),
        (0.94, 0.14, 0.23),
        (1, 0, 0),
    ]

    def vertex(section, fraction):
        t, offset, width = section
        transverse = sweep * offset + chord * width * (fraction - 0.5)
        # Rounded leading edge turning into a stack of thin trailing vanes.
        depth = -0.010 * width * sin(pi * fraction)
        return (side * transverse * scale, depth * scale, length * t * scale)

    # Carry the feather pattern along the curve, tapering the entire
    # cross-section into a single tip without a separate end cap.
    rails = [0, 0.28, 0.59, 0.86, 1]
    for a, b in zip(stations, stations[1:]):
        for u, v in zip(rails, rails[1:]):
            strip = [(a, v), (b, v)]
            if b[2]:
                strip.append((b, u))
            strip.append((a, u))
            if side < 0:
                strip.reverse()
            hand.face(
                vane,
                [vertex(s, f) for s, f in strip],
                [(s[0], 1 - f) for s, f in strip],
            )
    hand.emit(name, projected(HUB, scale))


# The short wing passes in front so its tip remains visible at crossings.
wing("Hour", 0.68, 0.049, 1, 0.235, 0.068)
wing("Minute", 1.015, 0.038, -1, 0.25, 0.043)


# The two wings rotate about HUB. Only the breast and head move.
def waterbird():
    # Drawing units match the Mirror Cove study. The medium bird spans
    # one tenth of the dial from tail to bill. Keep its feet at the hub.
    unit = 2 * RADIUS * 0.10 / 177
    coat = material("Plumage", (255, 255, 255), "loon")
    dark = material("LoonBill", (14, 25, 31))
    pearl = material("LoonRidge", (155, 179, 176))
    red = material("LoonEye", (185, 71, 44))
    shadow = material("LoonReflection", (37, 52, 57))

    def emit(mesh, name, gate=1):
        mesh.points = [
            (x * unit * 0.22, d * unit * 0.22, -y * unit * 0.22)
            for x, d, y in mesh.points
        ]
        mesh.emit(name, projected(HUB, 0.22), gate=gate)

    def shell(rings):
        # Front and rear share a painted side projection. Elliptical
        # cross sections give the cheek depth when the head turns.
        mesh = Batch()

        def vertex(row, i):
            y, left, right, depth = row
            a = tau * i / 24
            x = (left + right + (right - left) * sin(a)) / 2
            return (x, -depth * cos(a), y), ((x + 102) / 192, (26 - y) / 88)

        for bottom, top in zip(rings, rings[1:]):
            for i in range(24):
                mesh.face(
                    coat,
                    *zip(
                        vertex(bottom, i),
                        vertex(bottom, i + 1),
                        vertex(top, i + 1),
                        vertex(top, i),
                    ),
                )
        return mesh

    body = shell(
        [
            (17, -29, 7, 3),
            (16, -62, 35, 9),
            (13, -95, 58, 15),
            (9, -85, 50, 18),
            (3, -75, 35, 20),
            (-4, -67, 26, 20),
            (-10, -59, 22, 19),
            (-15, -49, 21, 18),
            (-20, -32, 21, 15),
            (-24, -24, 20, 12),
        ]
    )
    emit(body, "Pivot")
    head = shell(
        [
            (-14, -23, 20, 15),
            (-22, -24, 22, 17),
            (-29, -22, 27, 18),
            (-36, -20, 34, 19),
            (-41, -18, 34, 19),
            (-46, -15, 30, 17),
            (-51, -9, 23, 13),
            (-54, -3, 16, 9),
            (-55, 2, 10, 5),
        ]
    )
    bill = [(30, 0, -44), (30, -10, -41), (30, 0, -35), (30, 10, -41)]
    for i, mat in enumerate((pearl, dark, dark, pearl)):
        head.face(mat, [bill[i], bill[(i + 1) % 4], (82, 0, -40)])
    emit(head, "LoonHead")

    eye = Batch()
    for radius, depth, mat in ((3.8, -19, red), (1.3, -20, dark)):
        eye.face(
            mat,
            [
                (
                    17 + radius * cos(tau * i / 12),
                    depth,
                    -41 - radius * sin(tau * i / 12),
                )
                for i in range(12)
            ],
        )
    emit(eye, "LoonEye", gate=1132)

    for name, gate, strokes in [
        (
            "LoonWake",
            1083,
            [
                (-110, -23, 14, ivory),
                (-9, 79, 15, cool),
                (-68, 16, 19, shadow),
                (-25, 34, 25, shadow),
                (-8, 15, 31, shadow),
            ],
        ),
        ("LoonShadow", 1082, [(-78, 44, 17, shadow)]),
    ]:
        mesh = Batch()
        for left, right, y, mat in strokes:
            x = (left + right) / 2
            mesh.face(mat, [(left, 0, y), (x, 0, y + 2), (right, 0, y), (x, 0, y - 1)])
        emit(mesh, name, gate)


waterbird()

# The study has a single fixed lens. Each strip of pond covers a similar
# number of rows so a world-space perspective does not starve the near water.
white = (255, 255, 255)
sky = Batch()
sky.face(
    material("Evening", white, "sky"),
    [(-76, 60, -1), (76, 60, -1), (76, 60, 37), (-76, 60, 37)],
    [(0, 1), (1, 1), (1, 0), (0, 0)],
)
sky.slots[0]["wf_opacity"] = 0.99
sky.emit("Twilight", gate=799)
# One uninterrupted gradient covers the taller reflected field of view.
sky.points = [(x * 1.005, y + 0.32, 67 if z > 0 else z) for x, y, z in sky.points]
sky.slots = [material("Cold", white, "winter")] * len(sky.faces)
sky.emit("NeutralSky")


def bank(i, side):
    depth = 0.65 * ((60 + DISTANCE) / 0.65) ** (i / 48)
    # Extend the foreground along its eye rays, leaving clearance for the
    # colour layers at every pixel, including the near edge of the pond.
    d = max(depth, 1.32)
    return ((side - 0.5) * 2.4 * d, d - DISTANCE, 0.65 - 0.65 * d / depth), (
        side,
        0.65 / depth,
    )


for season, key in enumerate(("thaw", "pond", "copper", "pond")):
    pond = Batch()
    water = material("Water" + key, white, key)
    for i in range(48):
        pond.face(water, *zip(bank(i, 0), bank(i, 1), bank(i + 1, 1), bank(i + 1, 0)))
    pond.emit("Lake" + str(season), gate=770 + season)

# Place the painted sunset immediately above the receiver. Leave room
# for the travelling highlights, train, shore and ice in front.
sheen = Batch()
sun_path = material("SunPath", white, "sheen")
sun_path["wf_opacity"] = 0.85


def shine(i, side):
    point, (u, v) = bank(i, 0.5 + 0.5 * side)
    return projected(point, 0.997), (side, v)


for i in range(48):
    sheen.face(
        sun_path, *zip(shine(i, 0), shine(i, 1), shine(i + 1, 1), shine(i + 1, 0))
    )
sheen.emit("Sheen", gate=1081)

# Short dark strokes at each waterline crossing sit behind the markers.
contacts = Batch()
contact = material("Contact", (41, 43, 46))
contact["wf_opacity"] = 0.55
for side in (-1, 1):
    for dx, z, w in [(0, -0.012, 0.13), (0.05, -0.033, 0.071), (-0.06, -0.043, 0.04)]:
        x = HUB.x + side * (RADIUS + dx)
        points = [(x - w, 0, z), (x, 0, z - 0.009), (x + w, 0, z), (x, 0, z + 0.007)]
        contacts.face(contact, [projected(p, 0.34) for p in points])
contacts.emit("FootShadows", gate=1083)

# Layered ridgelines and a ragged pine silhouette across the water.
for k, (y, colour) in enumerate(
    [(50, (154, 117, 116)), (39, (110, 95, 99)), (28, (55, 68, 72))]
):
    shore, reflection = Batch(), Batch()
    hill = material("Hills" + str(k), colour)
    tree = material("Pines" + str(k), tuple(c - 10 for c in colour))
    lake = material("Shadow" + str(k), tuple(int(0.64 * c + 23) for c in colour))
    count = 320

    def section(i):
        u = i / count
        height = (
            0.008
            + 0.012 * (2 - k)
            + 0.022 * cos(u * 8 - 1 + k)
            + 0.045 * abs(u - 0.68)
            + 0.007 * sin(23 * u + k * 2)
            + 0.002 * sin(66 * u + k)
        )
        if k == 2 and railway.in_clearing((u - 0.5) * 2.4):
            height = 0.004
        return (u - 0.5) * (y + DISTANCE) * 2.4, max(0.004, height) * (y + DISTANCE)

    def silhouette(mat, points):
        shore.face(mat, [(x, y, z) for x, z in points])
        reflection.face(
            lake,
            [
                projected((x, y, -z), (4.4 - 0.15 * k) / (y + DISTANCE))
                for x, z in reversed(points)
            ],
        )

    for i in range(count):
        x, h = section(i)
        xx, hh = section(i + 1)
        silhouette(hill, [(x, 0), (xx, 0), (xx, hh), (x, h)])
        if k > 0:
            top = h + rng.uniform(0.22, 1.3)
            for j in range(3):
                z = h - 0.12 + (top - h) * j * 0.24
                w = rng.uniform(0.13, 0.32) * (1 - 0.2 * j)
                if k == 2 and railway.in_clearing(x / (y + DISTANCE)):
                    continue
                silhouette(tree, [(x - w, z), (x + w, z), (x, top - 0.22 + 0.11 * j)])
    shore.emit("Shore" + str(k))
    reflection.emit("Reflection" + str(k), gate=700)

# Broken highlights move tangentially. The hour positions never move.
for n in range(3):
    wave = Batch()
    gold = material(
        "Glint" + str(n), [(247, 202, 134), (229, 163, 105), (255, 228, 171)][n]
    )
    gold["wf_opacity"] = 0.99
    for i in range(55):
        d = rng.uniform(1.35, 12)
        x = d * (0.48 + rng.gauss(0, 0.044))
        w = rng.uniform(0.003, 0.034) * d
        y = d - DISTANCE
        wave.face(
            gold,
            [
                (x - w, y, 0.006),
                (x, y - 0.005 * d, 0.006),
                (x + w, y, 0.006),
                (x, y + 0.005 * d, 0.006),
            ],
        )
    wave.emit("Wave" + str(n), gate=788)

# Frame the water with rushes. The centre stays open even at 3:15.
# Group by root position. Each narrow clump rocks about the waterline.
# The submerged ends cover the small variation in depth across the clump.
rushes = {}
stems = [
    material("Rush" + str(i), colour)
    for i, colour in enumerate(
        [(25, 38, 37), (42, 54, 42), (75, 76, 47), (126, 99, 54)]
    )
]
for side in (-1, 1):
    for n in range(46):
        distance = rng.uniform(0.84, 1.37)
        x = side * distance * rng.uniform(0.73, 1.11)
        y = distance - DISTANCE
        clump = round(x / 0.12)
        root = clump * 0.12
        if clump not in rushes:
            rushes[clump] = Batch()
        reach = rng.uniform(0.11, 0.52)
        # Leave a view of the root flare on the wooded bank.
        if side < 0:
            reach *= .42
        bend = rng.uniform(-0.17, 0.17)
        width = rng.uniform(0.003, 0.014)
        for j in range(4):

            def edge(t, sign):
                return (
                    x - root + bend * t * t + width * sign * (1 - t),
                    y,
                    reach * t if t else -0.012,
                )

            a, b = j / 4, (j + 1) / 4
            pts = [edge(a, -1), edge(a, 1), edge(b, 1)]
            if j != 3:
                pts.append(edge(b, -1))
            rushes[clump].face(stems[n % 4], pts)
for clump, grass in rushes.items():
    grass.emit("Rush" + str(clump + 20), (clump * 0.12, 0, 0))

# Parallel veils sit behind the lower cuts. Separate in eye depth so the
# translucent sorter keeps the same blend order on both triangles.
looks = [
    ("Dawn", (255, 194, 167), 0.23),
    ("Day", (185, 222, 251), 0.21),
    ("Dusk", (147, 59, 67), 0.28),
    ("Night", (9, 22, 63), 0.63),
]
for index, (label, colour, opacity) in enumerate(looks):
    veil = Batch()
    tint = material(label, colour)
    tint["wf_opacity"] = opacity
    veil.face(tint, atmosphere.screen(EYE, 1.072 + index * 0.013))
    veil.emit(label, gate=750 + index)

atmosphere.build(Batch, material, EYE)
performance.build(Batch, material, projected, HUB, inset)
rail_scale = railway.build(Batch, material, EYE, projected)
flock.wakes(Batch, material, birds)
birds.ducks(HERE, scale=UNITS * flock.SIZE)
flock.waterline(birds)
solo_orders = wildlife.build(actor, material, UNITS, Batch)
season_orders = seasonal_fauna.build(actor, material, UNITS, Batch)

# The settings field IDs come from the same OAD used to seed Blender.
bpy.context.view_layer.update()
ids = {
    obj.name: i
    for i, obj in enumerate(
        (o for o in bpy.context.scene.objects if o.get("wf_schema_path")), 1
    )
}
catalog = ROOT / "wftools/wf_attr_edit/target/release/catalog"
fields = {
    f["key"]: f["index"]
    for f in json.loads(subprocess.check_output([catalog, holder["wf_schema_path"]]))[
        "fields"
    ]
    if f["width"]
}
loon_scale = "\n".join(
    f"    loon-size INDEXOF_{axis}_SCALE {ids[name]} write-actor-mailbox"
    for name in ("Pivot", "LoonHead", "LoonEye", "LoonWake", "LoonShadow")
    for axis in "XYZ"
    if (name, axis) != ("Pivot", "Z")
)
script = f"""
: setting {ids["WaldenSettings"]} swap property@ if else drop 0 then ;
: minute-turn INDEXOF_WALL_MINUTE read-mailbox
              INDEXOF_WALL_SECOND read-mailbox 60 / + 60 / ;
: hour-turn INDEXOF_WALL_HOUR read-mailbox minute-turn + 12 / dup floor - ;
: turn INDEXOF_ROTATION_B swap write-actor-mailbox ;

: cove-look {ids["WaldenSettings"]} {fields["Time of day"]} property@ if else drop 0 then ;
{performance.words(ids, fields, UNITS)}
{flock.words(ids, fields, UNITS, birds, EYE)}
{wildlife.words(ids, fields, solo_orders, UNITS, EYE)}
{seasonal_fauna.words(ids, fields, season_orders, UNITS, EYE)}
: loon-size {fields["Loon size"]} setting .2 * .8 + ;
: loon-tick
{loon_scale}
    1083 read-mailbox 0 = 1082 show-gate
    elapsed 4.6 / sin-rev .045 * {fields["Breathing"]} setting * 1 + loon-size *
    INDEXOF_Z_SCALE {ids["Pivot"]} write-actor-mailbox
    elapsed 7.7 / fraction .32 - abs .012 < {fields["Blinking"]} setting &
    0 = 1132 show-gate
    elapsed 16 / fraction .18 - abs .13 / 1 swap - ease
    780 read-mailbox if show-t abs 2 / 1 swap - ease max then
    -.06 * {fields["Head turns"]} setting *
    dup INDEXOF_ROTATION_C {ids["LoonHead"]} write-actor-mailbox
    INDEXOF_ROTATION_C {ids["LoonEye"]} write-actor-mailbox ;
: cove-tick
{ids["cs_main"]} INDEXOF_CAMSHOT write-mailbox
minute-turn {ids["Minute"]} turn
hour-turn {ids["Hour"]} turn
year-turn
flock-tick
quarters
hour-show
pond-life
loon-tick
800 read-mailbox 0 > 700 show-gate

{fields["Ripples"]} setting 774 read-mailbox * 701 write-mailbox
701 read-mailbox 799 read-mailbox * 788 write-mailbox
{fields["Wash"]} setting 0 > if 0 702 write-mailbox 1 703 write-mailbox
else 1 702 write-mailbox 0 703 write-mailbox then
1083 read-mailbox 702 read-mailbox * 775 write-mailbox
1083 read-mailbox 703 read-mailbox * 776 write-mailbox
{fields["Smooth wood"]} setting
dup INDEXOF_PHONG {ids["Sapling"]} write-actor-mailbox
INDEXOF_PHONG {ids["Mirror"]} write-actor-mailbox
"""
# Reuse the three glint oscillators for the current. Wind crosses the
# foreground in a separate travelling wave, even when the pond is still.
for i in range(3):
    script += (
        f"INDEXOF_TIME read-mailbox {0.12 + i * 0.053:.3f} * sin-rev dup "
        f"701 read-mailbox * .0032 * {760 + i} write-mailbox "
        f".047 * INDEXOF_X_POS {ids['Wave' + str(i)]} write-actor-mailbox\n"
    )
script += f"""{fields["Breeze"]} setting .00014 * 763 write-mailbox
INDEXOF_TIME read-mailbox .34 * 764 write-mailbox
"""
for clump in rushes:
    script += (
        f"764 read-mailbox {clump * 0.043:.4f} - sin-rev 763 read-mailbox * "
        f"{760 + clump % 3} read-mailbox + {ids['Rush' + str(clump + 20)]} turn\n"
    )

script += ";\n" + railway.director(ids, fields, rail_scale, UNITS, EYE.z)
director["wf_Script"] = script.strip()
(HERE / "actor-map.json").write_text(json.dumps({"indices": ids}, indent=2) + "\n")
(HERE / "textile.flags").write_text(
    "PAGEX=2048\nPAGEY=2048\nPERMPAGEX=2048\nPERMPAGEY=2048\n"
    + "MIPMAP_TEXTURES="
    # The mipmap path strips cutout coverage, leaving black cards.
    + ",".join(p.name for key, p in paths.items() if key != "vapour")
    + "\n"
)
level = HERE / "walden_pond.lev"
bpy.ops.wf.export_level(filepath=str(level))
level.write_text(
    "\n".join(line.rstrip() for line in level.read_text().splitlines()) + "\n"
)
