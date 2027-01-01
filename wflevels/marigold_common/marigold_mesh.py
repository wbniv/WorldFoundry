"""Marigold kit: the plain-data mesh and scene, and the block shapes the villages are made of (no bpy).

Shared by both Marigold villages (wflevels/marigold_common/README.md). Faces are wound counter-clockwise seen from
outside, and Scene.add puts every model's origin at its footprint's centre and lowest point, so each mesh rests on
local z = 0 (CLAUDE.md, "Mesh origin"). The shapes are scene3d.js's (docs/plans/2026-12-12-mexican-cuckoo-village/).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math


@dataclass
class Mesh:
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    colors: list = field(default_factory=list)      # one palette key per face

    def poly(self, pts, key):
        """A convex polygon, wound counter-clockwise seen from its front, as a triangle fan."""
        base = len(self.vertices)
        pts = [tuple(float(c) for c in p) for p in pts]
        self.vertices += pts
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
            cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if math.hypot(*cross) < 1e-9:              # degenerate (a side face where the hillside meets the flat)
                continue
            self.faces.append((base, base + i, base + i + 1))
            self.colors.append(key)

    def triangles(self):
        return len(self.faces)


@dataclass
class Scene:
    models: dict = field(default_factory=dict)      # name -> (Mesh, origin, visibility mailbox)

    def add(self, name, mesh, cell=1, pivot=None):
        """Store mesh with its origin at its footprint's centre and lowest point (base at local z = 0), or at `pivot`
        for a part the director turns or moves (a hand, a door, the dog)."""
        xs, ys, zs = zip(*mesh.vertices)
        origin = pivot or ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs))
        mesh.vertices = [(x - origin[0], y - origin[1], z - origin[2]) for x, y, z in mesh.vertices]
        assert name not in self.models, name
        self.models[name] = (mesh, origin, cell)


# ---- shapes (scene3d.js's box, gableRoof, prism and disc) -------------------------------------------------------------
def turn(cx, cy, rot):
    a = math.radians(rot)
    c, s = math.cos(a), math.sin(a)
    return lambda lx, ly, z: (cx + lx * c - ly * s, cy + lx * s + ly * c, z)


def box(m, cx, cy, z0, w, d, h, rot, key, top=True, front=True, back=True):
    P = turn(cx, cy, rot)
    x0, x1, y0, y1, z1 = -w / 2, w / 2, -d / 2, d / 2, z0 + h
    if front:
        m.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], key)
    if back:
        m.poly([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], key)
    m.poly([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], key)
    m.poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], key)
    if top:
        m.poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], key)


def gable_roof(m, cx, cy, z0, w, d, rh, rot, key, end_key=None):
    """Ridge along local x, eaves overhanging 0.3 m; the gable ends in end_key (the walls' tone)."""
    P = turn(cx, cy, rot)
    o = 0.3
    x0, x1, y0, y1, zr = -w / 2 - o, w / 2 + o, -d / 2 - o, d / 2 + o, z0 + rh
    m.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, 0, zr), P(x0, 0, zr)], key)
    m.poly([P(x1, y1, z0), P(x0, y1, z0), P(x0, 0, zr), P(x1, 0, zr)], key)
    m.poly([P(-w / 2, d / 2, z0), P(-w / 2, -d / 2, z0), P(-w / 2, 0, zr)], end_key or key)
    m.poly([P(w / 2, -d / 2, z0), P(w / 2, d / 2, z0), P(w / 2, 0, zr)], end_key or key)


def prism(m, cx, cy, z0, r, h, n, key):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
        p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        m.poly([(*p0, z0), (*p1, z0), (*p1, z0 + h), (*p0, z0 + h)], key)
        m.poly([(cx, cy, z0 + h), (*p0, z0 + h), (*p1, z0 + h)], key)


def disc(m, cx, cy, cz, r, n, key):
    """A vertical disc facing -Y (toward the front camera)."""
    m.poly([(cx + r * math.cos(2 * math.pi * k / n), cy, cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)], key)


CELL = 4.0                       # ground faces are cut into cells of at most 4 m


def cells(x0, x1):
    """The edges that cut [x0, x1] into cells of at most CELL."""
    n = max(1, math.ceil((x1 - x0) / CELL - 1e-9))
    return [x0 + (x1 - x0) * k / n for k in range(n + 1)]
