"""Build the four Walden ducks and the black duckling as textured, POSE-rigged meshes and render them for review.

Run in the Blender container (see build.sh). Each duck faces +X, floats with its waterline at z = 0
and is its real length in metres. Its left is +Y and its right is -Y. UV v counts from the top of
the atlas, the World Foundry convention; the preview material flips it for Blender.

The skeleton follows docs/howto/pose-rigging.md: bind axes aligned with the object, every bone head
at its hinge, one owner for each hard part and blended weights only along the neck. Each joint is
pulsed both ways at build time and the build fails if a vertex moves that should not.
"""

import json
import re
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "wftools")]
import ducks  # noqa: E402
from ducks import art  # noqa: E402
from wf_blender.pose_chunk import collect, joint_order  # noqa: E402

ATLAS = json.loads((HERE / "atlas.json").read_text())
REVIEW = HERE / "review"
GAP = 0.78  # metres between ducks in the review row
SPOT = -0.42  # where the duckling floats in that row, behind the black duck
LEVEL_SCALE = 4  # the Walden Ducks level is built four times life size
SMALLEST_MM2 = 30  # no triangle may be smaller than this at the level's scale
COVER_MARGIN = 1.5  # drawing units a hull vertex's colour is taken below the neck painted over it
TURN = tau

# Joint, parent, hinge in drawing units (x, y down, sideways toward the duck's left).
JOINTS = [
    ("body", None, (0, 0, 0)),
    ("tail", "body", (-86, -30, 0)),
    ("neck", "body", (54, -40, 0)),
    ("neck2", "neck", (65, -62, 0)),
    ("head", "neck2", (71, -82, 0)),
    ("leg_l", "body", (-24, 12, 11)),
    ("foot_l", "leg_l", (-36, 38, 11)),
    ("leg_r", "body", (-24, 12, -11)),
    ("foot_r", "leg_r", (-36, 38, -11)),
]
DUCKLING_JOINTS = [
    ("body", None, (0, 0, 0)),
    ("head", "body", (17, -17, 0)),
    ("leg_l", "body", (-8, 4, 6)),
    ("leg_r", "body", (-8, 4, -6)),
]
# The neck's centre line through the drawing's neck: x, y, half-depth, half-width, who carries the ring.
NECK = [
    (50, -32, 22, 12, {"body": 1}),
    (58, -48, 19, 10.5, {"body": 0.35, "neck": 0.65}),
    (65, -62, 18, 9.5, {"neck": 0.5, "neck2": 0.5}),
    (70, -76, 17, 9, {"neck2": 0.6, "head": 0.4}),
    (73, -88, 15, 9, {"head": 1}),
]
# One pose for each duck in the rig picture: joint, axis, turns.
POSES = {
    "black": [("neck", 1, 0.07), ("neck2", 1, 0.06), ("head", 1, 0.05), ("leg_l", 1, 0.10), ("leg_r", 1, -0.08)],
    "wood_m": [("head", 2, 0.13), ("tail", 2, -0.07), ("foot_l", 1, -0.10)],
    "wood_f": [("neck", 1, -0.05), ("head", 1, -0.04), ("tail", 1, -0.06), ("leg_r", 1, 0.11)],
    "merg": [("body", 1, 0.11), ("neck", 1, 0.05), ("head", 1, 0.04), ("leg_l", 1, 0.12), ("leg_r", 1, 0.12)],
    "duckling": [("head", 1, 0.06), ("leg_l", 1, 0.10), ("leg_r", 1, -0.08)],
}


def joints_of(kind):
    return DUCKLING_JOINTS if kind == "duckling" else JOINTS


def flatten(d, steps=10):
    """An SVG path of absolute M, L, C and Z commands, and relative l, as a closed polygon."""
    tokens = re.findall(r"[MLlCZ]|-?\d+\.?\d*", d)
    points, i, here = [], 0, None
    number = lambda j: float(tokens[j])  # noqa: E731
    while i < len(tokens):
        command = tokens[i]
        i += 1
        while i < len(tokens) and tokens[i] not in "MLlCZ":
            if command == "C":
                a, b, c = [(number(i + 2 * j), number(i + 2 * j + 1)) for j in range(3)]
                for s in range(1, steps + 1):
                    t = s / steps
                    u = 1 - t
                    points.append(
                        tuple(u**3 * p + 3 * u * u * t * q + 3 * u * t * t * r + t**3 * w for p, q, r, w in zip(here, a, b, c))
                    )
                here = c
                i += 6
            else:
                here = (number(i), number(i + 1)) if command != "l" else (here[0] + number(i), here[1] + number(i + 1))
                points.append(here)
                i += 2
    return points


def span(polygon, x):
    """Top and bottom of the outline where the vertical line at x crosses it."""
    hits = []
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1:
            hits.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return (min(hits), max(hits)) if hits else None


def smallest_mm2(bm):
    """The smallest triangle's area at life size, split the way the exporter splits faces."""
    cut = bm.copy()
    bmesh.ops.triangulate(cut, faces=cut.faces)
    area = min(f.calc_area() for f in cut.faces) * 1e6
    cut.free()
    return area


class Builder:
    def __init__(self, kind):
        self.kind = kind
        self.name, cm, self.girth = ducks.DUCKS[kind]
        ends = [p[0] for d in (ducks.TAILS[kind], ducks.BILLS[kind]) for p in flatten(d)]
        self.scale = cm / 100 / (max(ends) - min(ends))  # tail tip to bill tip is the real length
        self.bm = bmesh.new()
        self.uv, self.owners = [], []
        c = ATLAS["cells"][kind]
        left, top, fw, _ = c["frame"]
        k = c["w"] / fw
        w, h = ATLAS["size"]
        self.to_uv = lambda x, y: ((c["x"] + (x - left) * k) / w, (c["y"] + (y - top) * k) / h)

    def place(self, x, y, side):
        return Vector((x * self.scale, side * self.scale, -y * self.scale))

    def vertex(self, x, y, side, owner, paint=None):
        """A vertex carried by owner (a joint name, or weights by joint), textured from the side or from paint."""
        v = self.bm.verts.new(self.place(x, y, side))
        self.uv.append(self.to_uv(*(paint or (x, y))))
        self.owners.append({owner: 1} if isinstance(owner, str) else owner)
        return v

    def skin(self, a, b):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.bm.faces.new((a[i], a[j], b[j], b[i]))

    def beside(self, cover, x, y):
        """Where to take the colour of a hull vertex: its own place, or just below what is painted over it there."""
        crossing = cover and span(cover, x)
        if not crossing or not crossing[0] <= y <= crossing[1] + COVER_MARGIN:
            return None
        return x, crossing[1] + COVER_MARGIN

    def loft(self, owner, d, width, stations, ring, squarer=1.0, inset=(0.06, 0.06), cover=None, buried=False):
        """Inflate a side-view outline: an elliptical ring at each station, a single vertex at each end.

        inset is how far in from each end, as a share of the length, the first and last rings stand.
        buried leaves the first ring open, for an end nobody can see.
        cover is an outline the drawing paints over this part, whose colour must not reach it.
        """
        outline = flatten(d)
        cover = cover and flatten(cover)
        xs = [p[0] for p in outline]
        lo, hi = min(xs), max(xs)
        rings = []
        for s in range(stations):
            t = inset[0] + (1 - sum(inset)) * s / (stations - 1)
            x = lo + (hi - lo) * t
            top, bottom = span(outline, x)
            centre, half = (top + bottom) / 2, (bottom - top) / 2
            row = []
            for i in range(ring):
                a = tau * i / ring
                lateral = abs(sin(a)) ** squarer * (1 if sin(a) >= 0 else -1)
                y = centre - half * cos(a)
                row.append(self.vertex(x, y, width(t) * lateral, owner, self.beside(cover, x, y)))
            rings.append(row)
        for a, b in zip(rings, rings[1:]):
            self.skin(a, b)
        for x, row in ((lo, rings[0]), (hi, rings[-1]))[buried:]:
            near = min(outline, key=lambda p: abs(p[0] - x))
            tip = self.vertex(x, near[1], 0, owner, self.beside(cover, x, near[1]))
            for i in range(ring):
                self.bm.faces.new((tip, row[i], row[(i + 1) % ring]))

    def tube(self, spine, ring):
        """Rings square to a centre line. Both ends stay open, buried in the body and the head."""
        rings = []
        for i, (x, y, deep, wide, owner) in enumerate(spine):
            a, b = spine[max(i - 1, 0)], spine[min(i + 1, len(spine) - 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            n = (tx * tx + ty * ty) ** 0.5
            nx, ny = -ty / n, tx / n
            rings.append(
                [self.vertex(x + deep * cos(tau * k / ring) * nx, y + deep * cos(tau * k / ring) * ny, wide * sin(tau * k / ring), owner) for k in range(ring)]
            )
        for a, b in zip(rings, rings[1:]):
            self.skin(a, b)

    def leg(self, side, name):
        """A shank from a hip inside the hull to the ankle, and a webbed foot trailing from the ankle."""
        paint = ducks.leg_paint(self.kind)
        hip, ankle = (-24, 12), (-36, 38)
        r = 2.2
        ends = []
        for x, y in (hip, ankle):
            ends.append([self.vertex(x + dx, y, side + ds, "leg_" + name, paint) for dx, ds in ((r, 0), (0, r), (-r, 0), (0, -r))])
        self.skin(*ends)
        owner = "foot_" + name
        web = [(-36, 38, 0), (-55, 61, -10), (-62, 58, 0), (-55, 61, 10)]  # ankle, inner toe, middle toe, outer toe
        top = [self.vertex(x, y, side + s, owner, paint) for x, y, s in web]
        sole = [self.vertex(x + 0.9, y + 1.4, side + s, owner, paint) for x, y, s in web]
        self.bm.faces.new(top)
        self.bm.faces.new(sole[::-1])
        self.skin(top, sole)

    def adult(self):
        kind = self.kind
        self.loft("tail", art.TAIL, lambda t: 3 + 9 * t, 3, 6)
        self.loft("body", art.BODY, lambda t: self.girth * sin(pi * t**0.8) ** 0.65, 12, 12, 0.85, cover=ducks.COVERS[kind])
        hull = len(self.uv)
        self.tube(NECK, 8)
        self.loft("head", art.HEAD, lambda t: 10.5 * sin(pi * t) ** 0.5, 6, 8)
        bill = 2.4 if kind == "merg" else 4.3 if kind.startswith("wood") else 5.6
        self.loft("head", ducks.BILLS[kind], lambda t: bill * (1 - 0.2 * t), 4, 6)
        if kind in ducks.CRESTS:
            self.loft("head", ducks.CRESTS[kind], lambda t: 1.2 + 2.6 * t, 3, 4)
        self.leg(11, "l")
        self.leg(-11, "r")
        return hull

    def small_leg(self, side, name):
        """A duckling's shank and foot in one piece, carried by one joint."""
        paint, owner = ducks.leg_paint(self.kind), "leg_" + name
        r = 1.5
        ends = []
        for x, y in ((-8, 4), (-14, 15)):
            ends.append([self.vertex(x + dx, y, side + ds, owner, paint) for dx, ds in ((r, 0), (-r, r), (-r, -r))])
        self.skin(*ends)
        ankle, inner, outer, sole = [
            self.vertex(x, y, side + s, owner, paint) for x, y, s in ((-13, 14, 0), (-23, 23, -4.5), (-23, 23, 4.5), (-20.5, 24.5, 0))
        ]
        for face in ((ankle, inner, outer), (ankle, sole, inner), (ankle, outer, sole), (inner, sole, outer)):
            self.bm.faces.new(face)

    def duckling(self):
        self.loft("body", art.DUCKLING_BODY, lambda t: self.girth * sin(pi * t**0.9) ** 0.6, 5, 8, 0.85, (0.08, 0.08), ducks.COVERS["duckling"])
        hull = len(self.uv)
        # the tail: three sides from its tip to a base buried in the stern, dark all over
        tip = min(flatten(art.DUCKLING_TAIL))
        dark = (-29, -16)
        tail = [self.vertex(*tip, 0, "body", dark)]
        tail += [self.vertex(x, y, side, "body", dark) for x, y, side in ((-24, -21, 0), (-27, -8, 5), (-27, -8, -5))]
        for a, b in ((1, 2), (2, 3), (3, 1)):
            self.bm.faces.new((tail[0], tail[a], tail[b]))
        self.loft("head", art.DUCKLING_HEAD, lambda t: 10 * sin(pi * t) ** 0.5, 3, 6, inset=(0.12, 0.12))
        self.loft("head", art.DUCKLING_BILL, lambda t: 3.6 - t, 2, 4, inset=(0.02, 0.15), buried=True)
        self.small_leg(6, "l")
        self.small_leg(-6, "r")
        return hull

    def build(self):
        kind = self.kind
        hull = self.duckling() if kind == "duckling" else self.adult()
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.verts.index_update()  # creation order, matching self.uv and self.owners
        layer = self.bm.loops.layers.uv.new("UVMap")
        for face in self.bm.faces:
            face.smooth = True
            for loop in face.loops:
                loop[layer].uv = self.uv[loop.vert.index]
        c = ATLAS["cells"][kind]
        w, h = ATLAS["size"]
        for u, v in self.uv:
            assert c["x"] / w <= u <= (c["x"] + c["w"]) / w and c["y"] / h <= v <= (c["y"] + c["h"]) / h, (kind, u, v)
        mesh = bpy.data.meshes.new(self.name)
        triangles = sum(len(f.verts) - 2 for f in self.bm.faces)
        area = smallest_mm2(self.bm)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        xs, ys, zs = zip(*(v.co for v in mesh.vertices))
        low, high = (100, 160) if kind == "duckling" else (300, 900)  # the Walden plans' budgets
        assert low <= triangles <= high, (kind, triangles)
        assert abs(max(xs) - min(xs) - ducks.DUCKS[kind][1] / 100) < 0.001, (kind, max(xs) - min(xs))
        record = dict(
            kind=kind,
            object=self.name,
            vertices=len(mesh.vertices),
            triangles=triangles,
            length_m=round(max(xs) - min(xs), 3),
            width_m=round(max(ys) - min(ys), 3),
            height_m=round(max(zs) - min(zs), 3),
            draught_m=round(-min(zs[:hull]), 3),  # the hull alone; the feet hang lower
            smallest_triangle_mm2=round(area, 2),
            smallest_triangle_mm2_at_level_scale=round(area * LEVEL_SCALE**2, 1),
        )
        return obj, record


def bind(obj, builder):
    """Give the mesh its skeleton, as wflevels/crabs/generate.py does: aligned bones, a group for each joint."""
    obj["wf_pose"] = True
    arm = bpy.data.objects.new(obj.name + "Rig", bpy.data.armatures.new(obj.name + "Rig"))
    bpy.context.scene.collection.objects.link(arm)
    arm.location = obj.location
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.data.edit_bones
    pivots = {}
    for name, parent, (x, y, side) in joints_of(builder.kind):
        bone = bones.new(name)
        bone.head = pivots[name] = builder.place(x, y, side)
        bone.tail = bone.head + Vector((0, 0.05, 0))
        bone.roll = 0
        if parent:
            bone.parent = bones[parent]
        group = obj.vertex_groups.new(name=name)
        for i, owner in enumerate(builder.owners):
            if owner.get(name):
                group.add([i], owner[name], "REPLACE")
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.modifiers.new("Skeleton", "ARMATURE").object = arm
    for bone in arm.pose.bones:
        bone.rotation_mode = "XYZ"
    return arm, pivots


def shape(obj):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    posed = obj.evaluated_get(graph)
    mesh = posed.to_mesh()
    points = [v.co.copy() for v in mesh.vertices]
    posed.to_mesh_clear()
    return points


def ancestry(name, parent):
    chain = []
    while parent[name]:
        name = parent[name]
        chain.append(name)
    return chain


def pulse(obj, arm, pivots, owners, joints):
    """Turn each joint alone, both ways, on each axis. Its own vertices turn rigidly about the hinge; no others move."""
    rest = shape(obj)
    parent = {name: p for name, p, _ in joints}
    report = {}
    for name, _, _ in joints:
        carried = {n for n in parent if n == name or name in ancestry(n, parent)}
        mine = [i for i, o in enumerate(owners) if set(o) <= carried]
        others = [i for i, o in enumerate(owners) if not set(o) & carried]
        assert mine, name
        bone = arm.pose.bones[name]
        for axis in range(3):
            for turns in (0.05, -0.05):
                bone.rotation_euler[axis] = turns * TURN
                now = shape(obj)
                turn = Matrix.Rotation(turns * TURN, 4, "XYZ"[axis])
                for i in mine:
                    want = pivots[name] + turn @ (rest[i] - pivots[name])
                    assert (now[i] - want).length < 1e-5, (obj.name, name, axis, turns, i)
                for i in others:
                    assert (now[i] - rest[i]).length < 1e-6, (obj.name, name, axis, turns, i)
                bone.rotation_euler[axis] = 0
        assert all((a - b).length < 1e-6 for a, b in zip(shape(obj), rest)), (obj.name, name, "did not return to rest")
        report[name] = dict(carries=len(mine), still=len(others))
    return report


def directions(obj, arm):
    """What a positive turn does, in the duck's own terms. The engine has to agree at every heading."""
    rest = shape(obj)
    xs = [p.x for p in rest]
    bill, tail_tip = xs.index(max(xs)), xs.index(min(xs))
    low = min(p.z for p in rest if p.y > 0)
    toe = next(i for i, p in enumerate(rest) if p.y > 0 and p.z == low)
    moves = {}
    cases = [("head", 1, bill, "bill"), ("tail", 2, tail_tip, "tail tip"), ("leg_l", 1, toe, "left toe"), ("body", 1, bill, "bill")]
    for joint, axis, probe, label in cases:
        if joint not in arm.pose.bones:
            continue  # the duckling's tail belongs to its body
        bone = arm.pose.bones[joint]
        bone.rotation_euler[axis] = 0.05 * TURN
        d = shape(obj)[probe] - rest[probe]
        bone.rotation_euler[axis] = 0
        moves[f"{joint} +0.05 turns on {'XYZ'[axis]}"] = dict(probe=label, moved_mm=[round(c * 1000, 1) for c in d])
    assert moves["leg_l +0.05 turns on Y"]["moved_mm"][0] < 0  # the left foot, on +Y, pushes back
    assert moves["head +0.05 turns on Y"]["moved_mm"][2] < 0  # the bill nods down
    assert abs(moves["head +0.05 turns on Y"]["moved_mm"][1]) < 0.01  # and a nod has no sideways part
    assert "tail" not in arm.pose.bones or moves["tail +0.05 turns on Z"]["moved_mm"][1] < 0  # the tail swings to the duck's right
    return moves


def plumage():
    m = bpy.data.materials.new("WaldenDucks")
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.75
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(HERE / ATLAS["atlas"]))
    coords = nodes.new("ShaderNodeTexCoord")
    flip = nodes.new("ShaderNodeMapping")  # preview only: the UVs count v from the top
    flip.inputs["Location"].default_value = (0, 1, 0)
    flip.inputs["Scale"].default_value = (1, -1, 1)
    links.new(coords.outputs["UV"], flip.inputs["Vector"])
    links.new(flip.outputs["Vector"], image.inputs["Vector"])
    links.new(image.outputs["Color"], shader.inputs["Base Color"])
    return m


def plain(name, colour, roughness, glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    if glow:
        shader.inputs["Emission Color"].default_value = (*colour, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return m


def markers(arm, material):
    """A ball at each posed hinge and a stick to its parent, for the rig picture."""
    made = []
    bpy.context.view_layer.update()
    for bone in arm.pose.bones:
        here = arm.matrix_world @ bone.head
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, segments=10, ring_count=6, location=here)
        made.append(bpy.context.object)
        if bone.parent:
            there = arm.matrix_world @ bone.parent.head
            along = here - there
            bpy.ops.mesh.primitive_cylinder_add(radius=0.0028, depth=along.length, vertices=6, location=(here + there) / 2)
            stick = bpy.context.object
            stick.rotation_euler = along.to_track_quat("Z", "Y").to_euler()
            made.append(stick)
    for o in made:
        o.data.materials.append(material)
    return made


def render(name, camera, direction, width, height, scale, centre):
    scene = bpy.context.scene
    d = Vector(direction).normalized()
    camera.location = Vector(centre) - d * 8
    camera.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.filepath = str(REVIEW / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def main():
    ducks.check_outlines()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    material = plumage()
    stats, birds, rigs = [], [], []
    for i, kind in enumerate(ducks.ORDER):
        builder = Builder(kind)
        obj, record = builder.build()
        obj.data.materials.append(material)
        obj.location.x = i * GAP if kind in ducks.ADULTS else SPOT
        arm, pivots = bind(obj, builder)
        order = [b.name for b in joint_order(arm)]
        joints, _wave, _vertices = collect(obj)  # the exporter's own checks: weights, modifier, bind axes
        assert len(joints) == len(joints_of(kind)), (kind, len(joints))
        record["joints"] = order
        record["mailboxes"] = 3 * len(order)
        record["pivots_m"] = {n: [round(c, 4) for c in pivots[n]] for n in order}
        record["pulse"] = pulse(obj, arm, pivots, builder.owners, joints_of(kind))
        record["positive_turns"] = directions(obj, arm)
        birds.append(obj)
        rigs.append(arm)
        stats.append(record)
        print({k: record[k] for k in ("kind", "vertices", "triangles", "length_m", "width_m", "height_m", "draught_m", "mailboxes")})
    for r in stats:
        life, level = r["smallest_triangle_mm2"], r["smallest_triangle_mm2_at_level_scale"]
        print(f"smallest triangle  {r['object']:15} {life:6.2f} mm2 at life size  {level:7.1f} mm2 at {LEVEL_SCALE} times")
    for r in stats:
        assert r["smallest_triangle_mm2_at_level_scale"] >= SMALLEST_MM2, r["object"]
    assert len({tuple(r["joints"]) for r in stats if r["kind"] in ducks.ADULTS}) == 1  # one channel order for all four adults
    manifest = dict(left="+Y", right="-Y", forward="+X", up="+Z", angles="local X, Y, Z in turns", level_scale=LEVEL_SCALE, ducks=stats)
    (HERE / "models.json").write_text(json.dumps(manifest, indent=2) + "\n")

    # the review scene
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    water = bpy.context.object
    water.name = "Waterline"
    water.data.materials.append(plain("Pond", (0.42, 0.56, 0.55), 0.35))
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (0.85, 0.1, -0.6)
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("Sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.86, 0.88, 0.86, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    scene.world = world
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.type = "ORTHO"
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "walden-ducks.blend"), relative_remap=True)

    REVIEW.mkdir(exist_ok=True)
    middle = (len(ducks.ADULTS) - 1) * GAP / 2 - 0.05
    water.hide_render = True
    render("side", camera, (0, 1, 0), 1800, 390, 3.5, (middle, 0, 0.07))
    small = birds[ducks.ORDER.index("duckling")]
    near = (small.location.x, 0, 0.012)
    others = [b for b in birds if b != small]
    for bird in others:
        bird.hide_render = True
    render("duckling-side", camera, (0, 1, 0), 450, 330, 0.17, near)
    render("duckling-front", camera, (-1, 0, 0), 450, 330, 0.17, near)
    water.hide_render = False
    render("duckling-quarter", camera, (-0.55, 0.75, -0.42), 450, 330, 0.17, near)
    render("duckling-top", camera, (0, 0.0001, -1), 450, 330, 0.17, near)
    for bird in others:
        bird.hide_render = False
    render("quarter", camera, (-0.55, 0.75, -0.42), 1800, 570, 3.7, (middle, 0, 0.06))
    render("top", camera, (0, 0.0001, -1), 1800, 390, 3.5, (middle, 0, 0))
    # the rig at work: a different pose for each duck, then the hinges alone on a clear ground
    water.hide_render = True
    for kind, arm in zip(ducks.ORDER, rigs):
        for joint, axis, turns in POSES[kind]:
            arm.pose.bones[joint].rotation_euler[axis] = turns * TURN
    render("rig", camera, (0, 1, 0), 1800, 420, 3.5, (middle, 0, 0.06))
    red = plain("Hinge", (0.74, 0.13, 0.08), 0.5, glow=1.5)
    hinges = [m for arm in rigs for m in markers(arm, red)]
    for bird in birds:
        bird.hide_render = True
    scene.render.film_transparent = True
    render("rig-hinges", camera, (0, 1, 0), 1800, 420, 3.5, (middle, 0, 0.06))
    scene.render.film_transparent = False
    # head-on at rest: stand them abreast
    for hinge in hinges:
        hinge.hide_render = True
    for i, (bird, arm) in enumerate(zip(birds, rigs)):
        for bone in arm.pose.bones:
            bone.rotation_euler = (0, 0, 0)
        bird.hide_render = False
        bird.location = arm.location = (0, (i - 1.5) * 0.42 if bird != small else -0.9, 0)
    render("front", camera, (-1, 0, 0), 1800, 460, 1.9, (0, -0.05, 0.07))


main()
