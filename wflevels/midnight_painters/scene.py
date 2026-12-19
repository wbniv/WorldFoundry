"""Mesh primitives following the Marigold Plaza winding and origin conventions."""

from __future__ import annotations

from dataclasses import dataclass, field
import math

import layout as L

D = L.D


@dataclass
class Mesh:
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    colors: list = field(default_factory=list)  # one palette key per face

    def poly(self, pts, key):
        """A convex polygon, wound counter-clockwise seen from its front, as a triangle fan."""
        base = len(self.vertices)
        pts = [tuple(float(c) for c in p) for p in pts]
        self.vertices += pts
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
            cross = (
                u[1] * v[2] - u[2] * v[1],
                u[2] * v[0] - u[0] * v[2],
                u[0] * v[1] - u[1] * v[0],
            )
            if (
                math.hypot(*cross) < 1e-9
            ):  # degenerate (a side face where the hillside meets the flat)
                continue
            self.faces.append((base, base + i, base + i + 1))
            self.colors.append(key)

    def triangles(self):
        return len(self.faces)


@dataclass
class Scene:
    models: dict = field(
        default_factory=dict
    )  # name -> (Mesh, origin, visibility mailbox)

    def add(self, name, mesh, cell=1):
        """Store mesh with its origin at its footprint's centre and lowest point (base at local z = 0)."""
        xs, ys, zs = zip(*mesh.vertices)
        origin = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs))
        mesh.vertices = [
            (x - origin[0], y - origin[1], z - origin[2]) for x, y, z in mesh.vertices
        ]
        assert name not in self.models, name
        self.models[name] = (mesh, origin, cell)


# ---- shapes (scene3d.js's box, gableRoof, prism and disc) -------------------------------------------------------------
def _turn(cx, cy, rot):
    a = math.radians(rot)
    c, s = math.cos(a), math.sin(a)
    return lambda lx, ly, z: (cx + lx * c - ly * s, cy + lx * s + ly * c, z)


def box(m, cx, cy, z0, w, d, h, rot, key, top=True):
    P = _turn(cx, cy, rot)
    x0, x1, y0, y1, z1 = -w / 2, w / 2, -d / 2, d / 2, z0 + h
    m.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], key)
    m.poly([P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], key)
    m.poly([P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], key)
    m.poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], key)
    if top:
        m.poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], key)


def gable_roof(m, cx, cy, z0, w, d, rh, rot, key, end_key=None):
    """Ridge along local x, eaves overhanging 0.3 m; the gable ends in end_key (the walls' tone)."""
    P = _turn(cx, cy, rot)
    o = 0.3
    x0, x1, y0, y1, zr = -w / 2 - o, w / 2 + o, -d / 2 - o, d / 2 + o, z0 + rh
    m.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, 0, zr), P(x0, 0, zr)], key)
    m.poly([P(x1, y1, z0), P(x0, y1, z0), P(x0, 0, zr), P(x1, 0, zr)], key)
    m.poly(
        [P(-w / 2, d / 2, z0), P(-w / 2, -d / 2, z0), P(-w / 2, 0, zr)], end_key or key
    )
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
    m.poly(
        [
            (
                cx + r * math.cos(2 * math.pi * k / n),
                cy,
                cz + r * math.sin(2 * math.pi * k / n),
            )
            for k in range(n)
        ],
        key,
    )


def landscape(s):
    m = Mesh()
    edges = [-145, -58, -42, -27, -14, -4, 7, 14, 22, 31, 38, 51, 64, 80, 98, 145]
    for j, (a, b) in enumerate(zip(edges, edges[1:])):
        for i, x in enumerate(range(-150, 150, 15)):
            key = ("olive", "lime", "green", "straw", "olive", "green", "lime")[
                (i * 5 + j * 2) % 7
            ]
            if -14 <= a < 14 and -30 <= x < 30:
                key = "olive"
            m.poly(
                [
                    (u, v, D.ground(v))
                    for u, v in [(x, a), (x + 15, a), (x + 15, b), (x, b)]
                ],
                key,
            )
    s.add("Fields", m)
    m = Mesh()
    for w, path in D.roads + D.drives:
        # Round off the outside of each bend where adjacent strips diverge.
        for x, y in path:
            ring = []
            for i in range(12):
                a = i * math.tau / 12
                v = y + w * 0.5 * math.sin(a)
                ring.append((x + w * 0.5 * math.cos(a), v, D.ground(v) + 0.062))
            m.poly(ring, "road")
        for (x, y), (u, v) in zip(path, path[1:]):
            length = math.hypot(u - x, v - y)
            dx, dy = (y - v) * w / (2 * length), (u - x) * w / (2 * length)
            steps = math.ceil(length / 0.7)

            def edge(k):
                X, Y = x + k * (u - x) / steps, y + k * (v - y) / steps
                return [
                    (X + t * dx, Y + t * dy, D.ground(Y + t * dy) + 0.055)
                    for t in (-1, 1)
                ]

            for k in range(steps):
                a, b = edge(k)
                c, d = edge(k + 1)
                m.poly([a, c, d, b], "road")
    s.add("Roads", m)


def house(s, site, name, cell=1):
    x, y, w, d, h, a, kind = site
    m = Mesh()
    z = D.ground(y)
    P = _turn(x, y, a)
    wall = {
        "farm": "cream",
        "cafe": "straw",
        "clock": "cream",
        "wing": "cream",
        "loft": "ivory",
    }.get(kind, "road")
    roof = h * (0.32 if kind != "wing" else 0.21)
    box(m, x, y, z, w, d, h - roof, a, wall)
    gable_roof(
        m,
        x,
        y,
        z + h - roof,
        d if kind == "clock" else w,
        w if kind == "clock" else d,
        roof,
        a + 90 if kind == "clock" else a,
        "tile" if kind == "farm" else "slate",
        wall,
    )

    def detail(u, v, b, W, D, H, c):
        box(m, *P(u, v, z + b), W, D, H, a, c)

    if kind != "wing":
        detail(
            0, -d / 2 - 0.04, 0, min(w * 0.23, 1.1), 0.12, min(1.98, h * 0.45), "wood"
        )
        for side in (-1, 1):
            for offset in [0.22, 0.39] if kind == "farm" else [0.32]:
                u = side * w * offset
                detail(u, -d / 2 - 0.04, 0.86, 0.69, 0.12, 0.92, "teal")
                detail(u, -d / 2 - 0.12, 0.95, 0.43, 0.06, 0.74, "sun")
            detail(side * w / 2, 0, 0.93, 0.12, 0.76, 0.8, "blue")
        if kind != "clock":
            detail(0.29 * w, 0.16 * d, h * 0.78, 0.38, 0.46, h * 0.29, "earth")
    if kind == "farm":
        for t in (-1, 1):
            detail(t * w / 2, -d / 2 - 2, 0, 0.21, 4, 0.73, "road")
            detail(t * (w / 4 + 0.6), -d / 2 - 4, 0, w / 2 - 1.2, 0.23, 0.73, "road")
            detail(t * 1.2, -d / 2 - 4, 0, 0.38, 0.38, 1.48, "cream")
    s.add(name, m, cell)


def terrace(s):
    m = Mesh()
    box(m, -4.9, 2.52, 0.03, 4.6, 2.7, 0.08, 0, "ochre")
    for x, y in D.tables:
        prism(m, x, y, 0.1, 0.07, 0.64, 6, "ink")
        prism(m, x, y, 0.74, 0.34, 0.07, 10, "ivory")
        for t in (-1, 1):
            box(m, x + t * 0.49, y, 0.44, 0.34, 0.34, 0.08, 0, "earth")
            box(m, x + t * 0.64, y, 0.1, 0.06, 0.34, 0.84, 0, "wood")
            box(m, x + t * 0.36, y, 0.1, 0.06, 0.34, 0.34, 0, "wood")
    for x in (-7.06, -2.74):
        box(m, x, 1.41, 0.08, 0.09, 0.09, 2.35, 0, "wood")
    s.add("Terrace", m)
    m = Mesh()
    for i in range(15):
        x = -7.2 + (i + 0.5) * 0.31
        box(m, x, 2.62, 2.35, 0.31, 2.62, 0.12, 0, "sun" if i % 2 else "straw")
        box(m, x, 1.32, 2.2, 0.31, 0.06, 0.2, 0, "amber" if i % 2 else "sun")
    for x in (-6.65, -5.55, -4.25, -3.15):
        box(m, x, 3.65, 1.9, 0.18, 0.18, 0.32, 0, "sun")
    s.add("LampAwning", m)


def tuft(m, site, tree=False):
    x, y, r, h = site
    colors = (
        ("ink", "teal", "cypress", "cypress", "green")
        if tree
        else ("ochre", "amber", "straw", "sun", "straw")
    )
    rings = (
        [(-0.04, 0.36), (0.18, 0.96), (0.6, 0.66), (0.82, 0.39), (1, 0.04)]
        if tree
        else [(-0.05, 1), (0.28, 0.92), (0.62, 0.77), (0.89, 0.49), (1, 0.12)]
    )
    n = 7 if tree else 13

    def point(i, j):
        a = math.tau * i / n
        f, w = rings[j]
        bend = 0.18 * math.sin(x + 6 * f) * f
        radius = r * w * (0.89 + 0.09 * math.cos(3 * a + j))
        return (
            x + r * bend + radius * math.cos(a),
            y + radius * math.sin(a),
            D.ground(y) + h * f * (1 + 0.044 * math.sin(2 * a + x)),
        )

    for i in range(n):
        for j in range(4):
            m.poly(
                [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)],
                colors[(i + j // 2) % 5 if tree else j + i % 2],
            )
    m.poly([point(i, 4) for i in range(n)], colors[-1])


def build():
    s = Scene()
    landscape(s)
    for i, site in enumerate(D.houses):
        house(s, site, f"House{i}", L.HOUSES + i)
    for i, site in enumerate([D.clock, D.cafe, *D.wings]):
        house(s, site, f"Square{i}")
    terrace(s)
    for i, site in enumerate(D.cypresses):
        m = Mesh()
        tuft(m, site, True)
        s.add(f"Cypress{i}", m, L.TREES + i)
    m = Mesh()
    for x, y, r, h in D.trees:
        prism(m, x, y, 0, 0.15, h / 2, 6, "wood")
        tuft(m, (x, y, r, h), True)
    s.add("Garden", m)
    for i in range(2):
        m = Mesh()
        for sites in D.stacks.values():
            for site in sites[i::2]:
                tuft(m, site)
        s.add(f"Harvest{i}", m, L.WHEAT + i)
    clock(s)
    troupe(s)
    return s


def clock(s):
    m = Mesh()
    x, y, z = D.dial
    disc(m, x, y, z, 1.56, 48, "ink")
    disc(m, x, y - 0.03, z, 1.5, 48, "sun")
    for i in range(60):
        a = i * math.tau / 60
        w, r = (0.058, 1.12) if i % 5 == 0 else (0.018, 1.35)
        m.poly(
            [
                (x + d * math.cos(a + t), y - 0.055, z + d * math.sin(a + t))
                for d, t in [(r, -w), (1.42, -w), (1.42, w), (r, w)]
            ],
            "ink",
        )
    disc(m, x, y - 0.25, z, 0.12, 12, "ink")
    s.add("Dial", m)
    for name, h, w, offset in [
        ("Hour", 0.89, 0.16, 0.11),
        ("Minute", 1.24, 0.09, 0.19),
    ]:
        m = Mesh()
        box(m, 0, 0, -0.17, w, 0.045, h + 0.17, 0, "ink")
        s.models["Hand" + name] = (m, (x, y - offset, z), 1)
    m = Mesh()
    x, y, z = D.hatch
    box(m, x, y, z - 0.51, 1.14, 0.12, 1.02, 0, "ink")
    for t in (-1, 1):
        box(m, x + t * 0.78, y, z - 0.51, 0.37, 0.14, 1.02, 0, "teal")
    for u, v in D.bays:
        box(m, u, v, 0, 1.14, 0.16, 1.93, 0, "ink")
    s.add("Doorways", m)
    m = Mesh()
    disc(m, 0, 0, 0, 0.385, 13, "ochre")
    for t in (-1, 1):
        disc(m, t * 0.16, -0.03, 0.074, 0.17, 12, "sun")
        disc(m, t * 0.16, -0.055, 0.074, 0.085, 10, "ink")
        m.poly(
            [(t * 0.27 - 0.1, 0, 0.2), (t * 0.27 + 0.1, 0, 0.2), (t * 0.34, 0, 0.46)],
            "amber",
        )
    m.poly([(-0.09, -0.06, -0.04), (0, -0.06, -0.18), (0.09, -0.06, -0.04)], "amber")
    s.models["Owl"] = (m, (x, y - 0.12, z), 540)


def troupe(s):
    for i, (x, y) in enumerate(D.bays):
        m = Mesh()
        for t in (-1, 1):
            box(m, t * 0.115, 0, 0, 0.13, 0.2, 0.54, 0, "ink")
            box(m, t * 0.115, -0.06, 0, 0.16, 0.33, 0.13, 0, "wood")

        box(m, 0, 0, 0.48, 0.51, 0.34, 0.67, 0, ("blue", "red", "teal", "ochre")[i])
        prism(m, 0, 0, 1.12, 0.217, 0.39, 9, "road")
        for t in (-1, 1):
            disc(m, t * 0.09, -0.218, 1.35, 0.067 if i == 2 else 0.033, 8, "ink")
        prism(
            m,
            0,
            0,
            1.48,
            (0.39, 0.24, 0.28, 0.23)[i],
            0.078,
            10,
            ("straw", "red", "blue", "wood")[i],
        )
        prism(m, 0, 0, 1.55, 0.19, 0.105, 9, "straw" if i == 0 else "ink")
        s.models[f"Painter{i}"] = (m, (x, y - 0.4, 0.08), 1)
        m = Mesh()
        for t in (-1, 1):
            box(m, t * 0.32, -0.06, -0.59, 0.14, 0.16, 0.64, 0, "blue")
            box(m, t * 0.32, -0.09, -0.68, 0.14, 0.18, 0.15, 0, "road")
        s.models[f"Arms{i}"] = (m, (x, y - 0.4, 1.14), 1)
        m = Mesh()
        box(m, 0, 0, 0, 1.08, 0.055, 0.78, 0, "cream")
        box(m, 0, -0.04, 0.035, 1.02, 0.04, 0.71, 0, "slate")
        for j in range(10):
            v = 0.37 + 0.2 * math.sin((i * 10 + j) * 0.26)
            disc(m, -0.45 + j * 0.10, -0.08, v, 0.085, 7, "lake")
        if i == 0:
            box(m, -0.19, -0.11, 0.08, 0.13, 0.04, 0.48, 0, "teal")
        if i == 3:
            disc(m, 0.22, -0.11, 0.51, 0.16, 12, "sun")
        s.models[f"Panel{i}"] = (m, (x, y - 0.68, 0.54), 1)
