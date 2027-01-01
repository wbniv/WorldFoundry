"""Marigold kit: the plain-data mesh and scene, and the block shapes the villages are made of (no bpy).

Shared by both Marigold villages (wflevels/marigold_common/README.md). Faces are wound counter-clockwise seen from
outside, and Scene.add puts every model's origin at its footprint's centre and lowest point, so each mesh rests on
local z = 0 (CLAUDE.md, "Mesh origin"). The shapes are scene3d.js's (docs/plans/2026-12-12-mexican-cuckoo-village/).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from pathlib import Path
import sys

COMMON = Path(__file__).resolve().parents[1] / 'clock_common'
if str(COMMON) not in sys.path:
    sys.path.insert(0, str(COMMON))
from marigold_materials import GROUND, TILING  # noqa: E402
from texture_geometry import fragments  # noqa: E402  the shared repeat-boundary splitter


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def face_axes(pts):
    """The directions of a face's picture: along its horizontal, and up its slope (x and y for a level face)."""
    nx = ny = nz = 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):                    # Newell's normal
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    size = math.hypot(nx, ny, nz) or 1.0
    nx, ny, nz = nx / size, ny / size, nz / size
    flat = math.hypot(nx, ny)
    if flat < 1e-3:
        return (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
    U = (-ny / flat, nx / flat, 0.0)
    return U, (ny * U[2] - nz * U[1], nz * U[0] - nx * U[2], nx * U[1] - ny * U[0])


@dataclass
class Mesh:
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    colors: list = field(default_factory=list)      # one palette key or texture map per face
    uvs: list = field(default_factory=list)         # one corner list per face, v = 0 the picture's top; None: a flat tone

    def poly(self, pts, key, uv=None, origin=None, scale=1.0):
        """A convex polygon, wound counter-clockwise seen from its front, as a triangle fan. `key` is a flat tone or a
        texture map. A tiling map (marigold_materials.TILING) without `uv` is laid at its real size, its picture's up
        along the face's up, and the face is cut where the picture repeats, because the atlas cannot wrap one image.
        It starts at the face's own lower left corner, or at `origin`, for faces that continue each other; the ground's
        maps are laid from above, from the world's origin."""
        pts = [tuple(float(c) for c in p) for p in pts]
        if uv is None and key in TILING:
            size = TILING[key] * scale
            if key in GROUND:
                flat = [(x / size, y / size) for x, y, _ in pts]
            else:
                U, V = face_axes(pts)
                flat = [(dot(p, U), dot(p, V)) for p in pts]
                o = (dot(origin, U), dot(origin, V)) if origin else (min(f[0] for f in flat), min(f[1] for f in flat))
                flat = [((a - o[0]) / size, (b - o[1]) / size) for a, b in flat]
            for piece, at in fragments([(*f, *p) for f, p in zip(flat, pts)], (0, 1), 1.0):
                self._fan([q[2:] for q in piece], key, [(u, 1 - v) for u, v in at])
            return
        self._fan(pts, key, uv)

    def _fan(self, pts, key, uv):
        base = len(self.vertices)
        self.vertices += pts
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
            cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if math.hypot(*cross) < 1e-9:              # degenerate (a side face where the hillside meets the flat)
                continue
            self.faces.append((base, base + i, base + i + 1))
            self.colors.append(key)
            self.uvs.append(None if uv is None else (uv[0], uv[i], uv[i + 1]))

    def triangles(self):
        return len(self.faces)


@dataclass
class Scene:
    models: dict = field(default_factory=dict)      # name -> (Mesh, origin, visibility mailbox[, turn])

    def add(self, name, mesh, cell=1, pivot=None, turned=None):
        """Store mesh with its origin at its footprint's centre and lowest point (base at local z = 0), or at `pivot`
        for a part the director turns or moves (a hand, a door, the dog). `turned`: the mesh is authored from its pivot
        and the actor is turned this many degrees about z (a string of papel picado)."""
        xs, ys, zs = zip(*mesh.vertices)
        origin = pivot or ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs))
        if turned is None:
            mesh.vertices = [(x - origin[0], y - origin[1], z - origin[2]) for x, y, z in mesh.vertices]
        assert name not in self.models, name
        self.models[name] = (mesh, origin, cell) if turned is None else (mesh, origin, cell, turned)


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


def gable_roof(m, cx, cy, z0, w, d, rh, rot, key, end_key=None, soffit=None):
    """Ridge along local x, eaves overhanging 0.3 m; the gable ends in end_key (the walls' tone), and the roof's
    underside, which shows under the eaves, in soffit."""
    P = turn(cx, cy, rot)
    o = 0.3
    x0, x1, y0, y1, zr = -w / 2 - o, w / 2 + o, -d / 2 - o, d / 2 + o, z0 + rh
    m.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, 0, zr), P(x0, 0, zr)], key)
    m.poly([P(x1, y1, z0), P(x0, y1, z0), P(x0, 0, zr), P(x1, 0, zr)], key)
    if soffit:
        for y, z in ((y0, z0), (y1, z0)):
            a, b = (x0, x1) if y > 0 else (x1, x0)
            m.poly([P(a, y, z), P(b, y, z), P(b, 0, zr), P(a, 0, zr)], soffit)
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
