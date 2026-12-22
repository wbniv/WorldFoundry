"""Build the four Walden ducks as textured meshes and render them for review.

Run in the Blender container (see build.sh). Each duck faces +X, floats with its waterline at z = 0,
is its real length in metres and carries vertex groups for a later rig. UV v counts from the top
of the atlas, the World Foundry convention; the preview material flips it for Blender.
"""

import json
import re
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ducks  # noqa: E402
from ducks import art  # noqa: E402

ATLAS = json.loads((HERE / "atlas.json").read_text())
REVIEW = HERE / "review"
GAP = 0.78  # metres between ducks in the review row


def flatten(d, steps=10):
    """An SVG path of absolute M, L, C and Z commands as a closed polygon."""
    tokens = re.findall(r"[MLCZ]|-?\d+\.?\d*", d)
    points, i, here = [], 0, None
    number = lambda j: float(tokens[j])  # noqa: E731
    while i < len(tokens):
        command = tokens[i]
        i += 1
        while i < len(tokens) and tokens[i] not in "MLCZ":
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
                here = (number(i), number(i + 1))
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


# The neck's centre line through the drawing's neck: x, y, half-depth, half-width. Both ends are buried.
NECK_SPINE = [(50, -32, 22, 12), (58, -48, 19, 10.5), (65, -62, 18, 9.5), (70, -76, 17, 9), (73, -88, 15, 9)]


class Builder:
    def __init__(self, kind):
        self.kind = kind
        self.name, cm, self.girth = ducks.DUCKS[kind]
        ends = [p[0] for d in (art.TAIL, ducks.BILLS[kind]) for p in flatten(d)]
        self.scale = cm / 100 / (max(ends) - min(ends))  # tail tip to bill tip is the real length
        self.bm = bmesh.new()
        self.uv = []
        self.group = []
        c = ATLAS["cells"][kind]
        left, top, fw, _ = ATLAS["frame"]
        k = c["w"] / fw
        w, h = ATLAS["size"]
        self.to_uv = lambda x, y: ((c["x"] + (x - left) * k) / w, (c["y"] + (y - top) * k) / h)

    def vertex(self, x, y, side, part):
        v = self.bm.verts.new((x * self.scale, side * self.scale, -y * self.scale))
        self.uv.append(self.to_uv(x, y))
        self.group.append(part)
        return v

    def loft(self, part, d, width, stations, ring, squarer=1.0):
        """Inflate a side-view outline: an elliptical ring at each station, a single vertex at each end."""
        outline = flatten(d)
        xs = [p[0] for p in outline]
        lo, hi = min(xs), max(xs)
        length = hi - lo
        rings = []
        for s in range(stations):
            t = 0.06 + 0.88 * s / (stations - 1)
            x = lo + length * t
            top, bottom = span(outline, x)
            centre, half = (top + bottom) / 2, (bottom - top) / 2
            w = width(t)
            row = []
            for i in range(ring):
                a = tau * i / ring
                lateral = sin(a)
                lateral = abs(lateral) ** squarer * (1 if lateral >= 0 else -1)
                row.append(self.vertex(x, centre - half * cos(a), w * lateral, part))
            rings.append(row)
        for a, b in zip(rings, rings[1:]):
            for i in range(ring):
                j = (i + 1) % ring
                self.bm.faces.new((a[i], a[j], b[j], b[i]))
        for x, row in ((lo, rings[0]), (hi, rings[-1])):
            near = min(outline, key=lambda p: abs(p[0] - x))
            tip = self.vertex(x, near[1], 0, part)
            for i in range(ring):
                self.bm.faces.new((tip, row[i], row[(i + 1) % ring]))

    def tube(self, part, spine, ring):
        """Rings square to a centre line of (x, y, radius in the drawing plane, radius sideways). Open ends."""
        rings = []
        for i, (x, y, deep, wide) in enumerate(spine):
            a, b = spine[max(i - 1, 0)], spine[min(i + 1, len(spine) - 1)]
            tx, ty = b[0] - a[0], b[1] - a[1]
            n = (tx * tx + ty * ty) ** 0.5
            nx, ny = -ty / n, tx / n
            row = []
            for k in range(ring):
                a = tau * k / ring
                row.append(self.vertex(x + deep * cos(a) * nx, y + deep * cos(a) * ny, wide * sin(a), part))
            rings.append(row)
        for a, b in zip(rings, rings[1:]):
            for i in range(ring):
                j = (i + 1) % ring
                self.bm.faces.new((a[i], a[j], b[j], b[i]))

    def build(self):
        kind = self.kind
        slim = kind == "merg"
        self.loft("tail", art.TAIL, lambda t: 3 + 9 * t, 3, 6)
        self.loft("body", art.BODY, lambda t: self.girth * sin(pi * t**0.8) ** 0.65, 12, 12, 0.85)
        self.tube("neck", NECK_SPINE, 8)
        self.loft("head", art.HEAD, lambda t: 10.5 * sin(pi * t) ** 0.5, 6, 8)
        bill = 2.4 if slim else 4.3 if kind.startswith("wood") else 5.6
        self.loft("head", ducks.BILLS[kind], lambda t: bill * (1 - 0.2 * t), 4, 6)
        if kind in ducks.CRESTS:
            self.loft("head", ducks.CRESTS[kind], lambda t: 1.2 + 2.6 * t, 3, 4)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.verts.index_update()  # creation order, matching self.uv and self.group
        layer = self.bm.loops.layers.uv.new("UVMap")
        for face in self.bm.faces:
            face.smooth = True
            for loop in face.loops:
                loop[layer].uv = self.uv[loop.vert.index]
        names = ["body", "tail", "neck", "head"]
        deform = self.bm.verts.layers.deform.verify()
        for v in self.bm.verts:
            v[deform][names.index(self.group[v.index])] = 1.0
        c = ATLAS["cells"][self.kind]
        w, h = ATLAS["size"]
        for u, v in self.uv:
            assert c["x"] / w <= u <= (c["x"] + c["w"]) / w and c["y"] / h <= v <= (c["y"] + c["h"]) / h, (self.kind, u, v)
        mesh = bpy.data.meshes.new(self.name)
        triangles = sum(len(f.verts) - 2 for f in self.bm.faces)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        for n in names:
            obj.vertex_groups.new(name=n)
        bpy.context.scene.collection.objects.link(obj)
        xs, ys, zs = zip(*(v.co for v in mesh.vertices))
        size = Vector((max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))
        s = self.scale
        assert 300 <= triangles <= 900, (self.kind, triangles)  # the Walden plan's budget for a bird
        assert abs(size.x - ducks.DUCKS[self.kind][1] / 100) < 0.001, (self.kind, size.x)
        return obj, dict(
            kind=kind,
            vertices=len(mesh.vertices),
            triangles=triangles,
            length_m=round(size.x, 3),
            width_m=round(size.y, 3),
            height_m=round(size.z, 3),
            draught_m=round(-min(v.co.z for v in mesh.vertices), 3),
            pivots_m=dict(neck=[round(52 * s, 3), 0, round(42 * s, 3)], head=[round(70 * s, 3), 0, round(84 * s, 3)]),
        )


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


def flat(name, colour, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    return m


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
    stats, birds = [], []
    for i, kind in enumerate(ducks.ORDER):
        obj, record = Builder(kind).build()
        obj.data.materials.append(material)
        obj.location.x = i * GAP
        birds.append(obj)
        stats.append(record)
        print(record)
    (HERE / "models.json").write_text(json.dumps(stats, indent=2) + "\n")

    # the review scene
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    water = bpy.context.object
    water.name = "Waterline"
    water.data.materials.append(flat("Pond", (0.42, 0.56, 0.55), 0.35))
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
    scene.cycles.use_denoising = True  # smooth pictures compress far better
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "walden-ducks.blend"), relative_remap=True)

    REVIEW.mkdir(exist_ok=True)
    middle = (len(birds) - 1) * GAP / 2 + 0.03
    water.hide_render = True
    render("side", camera, (0, 1, 0), 1800, 390, 3.3, (middle, 0, 0.09))
    water.hide_render = False
    render("quarter", camera, (-0.55, 0.75, -0.42), 1800, 570, 3.5, (middle, 0, 0.06))
    render("top", camera, (0, 0.0001, -1), 1800, 390, 3.3, (middle, 0, 0))
    # head-on: stand the four abreast
    water.hide_render = True
    for i, bird in enumerate(birds):
        bird.location = (0, (i - 1.5) * 0.42, 0)
    render("front", camera, (-1, 0, 0), 1800, 390, 1.9, (0, 0, 0.09))


main()
