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

    uvs: list = field(default_factory=list)

    def poly(self, pts, key, uv=None):
        """A convex polygon, wound counter-clockwise seen from its front, as a triangle fan."""
        base = len(self.vertices)
        pts = [tuple(float(c) for c in p) for p in pts]
        # Unwrap before triangulating. On walls and roofs the first edge
        # runs along the eaves, so all triangles share the same courses.
        if uv is None:
            uv = (
                [(0, 0), (1, 0), (1, 1), (0, 1)]
                if len(pts) == 4
                else [(0, 0), (1, 0), (0.5, 1)]
                if len(pts) == 3
                else [
                    (
                        0.5 + 0.49 * math.cos(math.tau * i / len(pts)),
                        0.5 + 0.49 * math.sin(math.tau * i / len(pts)),
                    )
                    for i in range(len(pts))
                ]
            )
        assert len(uv) == len(pts)
        self.uvs.extend(uv)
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


def gable_roof(m, cx, cy, z0, w, d, rh, rot, key, end_key=None, front_gable=False):
    """Ridge along local x, eaves overhanging 0.3 m; the gable ends in end_key (the walls' tone)."""
    P = _turn(cx, cy, rot)
    o = 0.3
    x0, x1, y0, y1, zr = -w / 2 - o, w / 2 + o, -d / 2 - o, d / 2 + o, z0 + rh
    # Close the soffits visible from the café and the low road views.
    # The hand pivots and dial project from the front gable. Stop the
    # horizontal soffit at its plaster face so it cannot cut through the dial.
    eave = -w / 2 if front_gable else x0
    m.poly([P(eave, y0, z0), P(eave, y1, z0), P(x1, y1, z0), P(x1, y0, z0)], "wood")
    for side in (-1, 1):
        u, v, b = P(0, side * (d / 2 + o), z0 - 0.062)
        box(m, u, v, b, w + 2 * o, 0.075, 0.085, rot, "ink")
    m.poly([P(eave, y0, z0), P(x1, y0, z0), P(x1, 0, zr), P(eave, 0, zr)], key)
    m.poly([P(x1, y1, z0), P(eave, y1, z0), P(eave, 0, zr), P(x1, 0, zr)], key)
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


def _split(poly, a, b):
    """Split a convex XYUV polygon along a directed edge, interpolating UVs."""

    def side(p):
        d = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        return 0 if abs(d) < 1e-10 else d

    left, right = [], []
    prev = poly[-1]
    d = side(prev)
    for p in poly:
        e = side(p)
        if d * e < 0:
            cut = tuple(x + (y - x) * d / (d - e) for x, y in zip(prev, p))
            left.append(cut)
            right.append(cut)
        if e >= 0:
            left.append(p)
        if e <= 0:
            right.append(p)
        prev, d = p, e
    return left, right


def _outside(poly, cutter):
    """Keep the portion outside a counterclockwise convex footprint."""
    for a, b in zip(cutter, cutter[1:] + cutter[:1]):
        poly, outside = _split(poly, a, b)
        if len(outside) >= 3:
            yield outside
        if len(poly) < 3:
            return


def _bounds(poly):
    xs, ys = zip(*(p[:2] for p in poly))
    return min(xs), min(ys), max(xs), max(ys)


def _pave(m, paths):
    # Give earlier strips priority at intersections. Round caps fill only
    # uncovered gaps, so each point has exactly one paving texture.
    covered = []

    def pave(poly):
        x0, y0, x1, y1 = _bounds(poly)
        parts = [poly]
        for (l, b, r, t), cutter in covered:
            if x0 < r and y0 < t and x1 > l and y1 > b:
                parts = [q for p in parts for q in _outside(p, cutter)]
                if not parts:
                    return
        # Follow both creases in the terrain, including oblique crossings.
        for y in (D.rise_start, D.village[3]):
            if y0 < y < y1:
                parts = [
                    q for p in parts for q in _split(p, (0, y), (1, y)) if len(q) >= 3
                ]
        for part in parts:
            m.poly(
                [(x, y, D.ground(y) + 0.055) for x, y, u, v in part],
                "paving",
                [(u, v) for x, y, u, v in part],
            )

    for w, path in paths:
        for (x, y), (u, v) in zip(path, path[1:]):
            length = math.hypot(u - x, v - y)
            dx, dy = (y - v) * w / (2 * length), (u - x) * w / (2 * length)
            steps = math.ceil(length / 0.7)

            def edge(k):
                X, Y = x + k * (u - x) / steps, y + k * (v - y) / steps
                # Mirror the strip every few metres to avoid a UV jump.
                tex = abs((k / 5) % 2 - 1)
                return [(X - dx, Y - dy, 0, tex), (X + dx, Y + dy, 1, tex)]

            for k in range(steps):
                a, b = edge(k)
                c, d = edge(k + 1)
                pave([a, c, d, b])
            a, b = edge(0)
            c, d = edge(steps)
            footprint = [a, c, d, b]
            covered.append((_bounds(footprint), footprint))

    for w, path in paths:
        for x, y in path:
            ring = []
            for i in range(12):
                a = i * math.tau / 12
                c, s = math.cos(a), math.sin(a)
                ring.append(
                    (x + w * 0.5 * c, y + w * 0.5 * s, 0.5 + 0.49 * c, 0.5 + 0.49 * s)
                )
            pave(ring)
            covered.append((_bounds(ring), ring))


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
                "grass" if key in ("green", "olive", "lime") else "hay",
            )
    s.add("Fields", m)
    m = Mesh()
    _pave(m, D.roads + D.drives)
    s.add("Roads", m)


def steeple(m, x):
    """Project the face just clear of the gable, behind the dial and owl."""
    sp = D.spire
    y, w = sp["centre_y"], sp["base"]
    front = y - w / 2
    box(m, x, y, 2.28, 3.9, w, 3.74, 0, "stucco")
    # Only the dark cornice owns the horizontal face under the spire.
    trim_z = sp["eave"] - 0.16
    box(m, x, y + 0.004, 6.02, w, w, trim_z - 6.02, 0, "stucco", top=False)
    for side in (-1, 1):
        box(m, x + side * 1.88, front, 2.28, 0.12, 0.09, 3.74, 0, "ivory")
        # Sloping shoulders carry the broad clock face into the belfry.
        a, b = side * 1.95, side * w / 2
        m.poly(
            [(x + a, front, 6.02), (x + b, front, 6.02), (x + b, front, 6.88)][::-side],
            "stucco",
        )
        m.poly(
            [
                (x + a, front, 6.02),
                (x + a, front + w, 6.02),
                (x + b, front + w, 6.88),
                (x + b, front, 6.88),
            ][::side],
            "shingle",
        )
    for turn in range(4):
        P = _turn(x, y + 0.004, turn * 90)
        for u in (-0.39, 0.39):
            v = -w / 2 - 0.018
            arch = [P(u - 0.21, v, 7.41), P(u + 0.21, v, 7.41)]
            for i in range(9):
                t = math.pi * i / 8
                arch.append(P(u + 0.21 * math.cos(t), v, 8.01 + 0.24 * math.sin(t)))
            m.poly(arch, "ink")
    box(m, x, y, trim_z, 2.48, 2.48, 0.16, 0, "ink")
    m.poly(
        [
            (x + a, y + b, trim_z)
            for a, b in [(-1.24, -1.24), (-1.24, 1.24), (1.24, 1.24), (1.24, -1.24)]
        ],
        "ink",
    )

    def ring(width, z):
        r = width / 2
        return [
            (x + a * r, y + b * r, z)
            for a, b in (
                (-0.65, -1),
                (0.65, -1),
                (1, -0.65),
                (1, 0.65),
                (0.65, 1),
                (-0.65, 1),
                (-1, 0.65),
                (-1, -0.65),
            )
        ]

    base, bend = ring(w, sp["eave"]), ring(sp["neck"], sp["bend"])
    for i, pigment in enumerate(
        ("slate", "blue", "ink", "slate", "blue", "lake", "slate", "sky")
    ):
        j = (i + 1) % 8
        m.poly([base[i], base[j], bend[j], bend[i]], pigment)
        m.poly([bend[i], bend[j], (x, y, sp["tip"])], pigment)


def house(s, site, name, cell=1):
    x, y, w, d, h, a, kind = site
    m = Mesh()
    z = D.ground(y)
    P = _turn(x, y, a)
    wall = "yellow" if kind == "cafe" else "stucco"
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
        "terracotta" if kind == "farm" else "shingle",
        wall,
        front_gable=kind == "clock",
    )

    if kind == "clock":
        steeple(m, x)

    def detail(u, v, b, W, D, H, c):
        box(m, *P(u, v, z + b), W, D, H, a, c)

    # Cornice, low plinth and a continuous timber fascia.
    if kind != "clock":
        detail(0, 0, h - roof - 0.09, w + 0.16, d + 0.16, 0.11, "ink")
    else:
        for sign in (-1, 1):
            detail(
                sign * (w / 2 - 0.12), -d / 2 - 0.03, 0, 0.20, 0.17, h - roof, "cream"
            )
        detail(0, -d / 2 - 0.11, 1.97, 1.5, 0.26, 0.14, "shutter")
        detail(0.36, -d / 2 - 0.13, 0.94, 0.1, 0.12, 0.12, "amber")
    detail(0, 0, 0, w + 0.09, d + 0.09, 0.22, "earth")
    if kind != "wing":
        detail(
            0, -d / 2 - 0.04, 0, min(w * 0.23, 1.1), 0.12, min(1.98, h * 0.45), "wood"
        )
        for side in (-1, 1):
            for offset in [0.22, 0.39] if kind == "farm" else [0.32]:
                u = side * w * offset
                detail(u, -d / 2 - 0.04, 0.86, 0.69, 0.12, 0.92, "shutter")
                detail(u, -d / 2 - 0.13, 0.81, 0.81, 0.26, 0.09, "ivory")
                detail(u, -d / 2 - 0.16, 1.29, 0.48, 0.08, 0.055, "wood")
                detail(u, -d / 2 - 0.16, 0.95, 0.045, 0.08, 0.74, "wood")
                detail(u, -d / 2 - 0.12, 0.95, 0.43, 0.06, 0.74, "glass")
            detail(side * w / 2, 0, 0.93, 0.12, 0.76, 0.8, "blue")
        if kind in ("farm", "loft", "cafe") and h - roof > 2.58:
            for t in (-1, 1):
                detail(
                    t * 0.26 * w,
                    -d / 2 - 0.045,
                    h - roof - 0.72,
                    0.49,
                    0.12,
                    0.5,
                    "shutter",
                )
                detail(
                    t * 0.26 * w,
                    -d / 2 - 0.12,
                    h - roof - 0.64,
                    0.3,
                    0.05,
                    0.32,
                    "glass",
                )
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
    box(m, -4.9, 2.52, 0.03, 4.6, 2.7, 0.08, 0, "paving")
    for x, y in D.tables:
        prism(m, x, y, 0.1, 0.20, 0.06, 10, "ink")
        prism(m, x, y, 0.81, 0.096, 0.02, 10, "cream")
        prism(m, x, y, 0.83, 0.063, 0.11, 10, "ivory")
        prism(m, x, y, 0.94, 0.05, 0.006, 10, "wood")
        prism(m, x, y, 0.1, 0.07, 0.64, 6, "ink")
        prism(m, x, y, 0.74, 0.34, 0.07, 10, "ivory")
        for t in (-1, 1):
            prism(m, x + t * 0.50, y, 0.45, 0.20, 0.06, 9, "ochre")
            for j in (-1, 1):
                prism(m, x + t * 0.38, y + j * 0.112, 0.10, 0.025, 0.36, 5, "wood")
                prism(m, x + t * 0.63, y + j * 0.112, 0.10, 0.025, 0.88, 5, "wood")
            for z in (0.72, 0.90):
                box(m, x + t * 0.63, y, z, 0.052, 0.26, 0.063, 0, "earth")
    for x in (-7.06, -2.74):
        box(m, x, 1.41, 0.08, 0.09, 0.09, 2.35, 0, "wood")
    s.add("Terrace", m)
    m = Mesh()
    for i in range(15):
        x = -7.2 + (i + 0.5) * 0.31
        box(m, x, 2.62, 2.35, 0.31, 2.62, 0.12, 0, "sun" if i % 2 else "straw")
        box(m, x, 1.32, 2.25, 0.31, 0.06, 0.14, 0, "amber" if i % 2 else "sun")
        disc(m, x, 1.28, 2.25, 0.15, 12, "straw" if i % 2 else "sun")
    for x in (-6.65, -5.55, -4.25, -3.15):
        prism(m, x, 3.59, 1.87, 0.13, 0.34, 8, "sun")
        prism(m, x, 3.59, 2.2, 0.17, 0.05, 8, "ink")
        prism(m, x, 3.59, 1.83, 0.15, 0.05, 8, "earth")
        prism(m, x, 3.59, 2.25, 0.022, 0.11, 5, "ink")
    s.add("LampAwning", m)


def tuft(m, site, tree=False):
    """F717 flame-shaped branches and F809 slumped stacks with sweeping skirts."""
    x, y, r, h = site
    n = 8 if tree else 14
    rings = (
        [
            (-0.05, 0.32),
            (0.14, 0.78),
            (0.37, 0.84),
            (0.60, 0.61),
            (0.77, 0.48),
            (0.90, 0.25),
            (1, 0.035),
        ]
        if tree
        else [
            (-0.08, 1),
            (0.10, 0.97),
            (0.34, 0.88),
            (0.57, 0.80),
            (0.78, 0.63),
            (0.93, 0.37),
            (1, 0.085),
        ]
    )
    key = "needles" if tree else "hay"

    def point(i, j):
        a = math.tau * i / n
        f, w = rings[j]
        lean = (0.29 * math.sin(x + 7 * f) if tree else 0.52 * math.sin(x)) * f
        radius = (
            r
            * w
            * (0.88 + 0.09 * math.cos(3 * a + j * 0.5) + 0.03 * math.sin(5 * a + x))
        )
        return (
            x + r * lean + radius * math.cos(a),
            y + radius * math.sin(a),
            D.ground(y) + h * f * (1 + 0.07 * math.sin(a + x) * (1 - f)),
        )

    for i in range(n):
        for j in range(len(rings) - 1):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            m.poly(
                [point(k, b) for k, b in corners],
                key,
                [(abs(1 - 2 * k / n), max(0, rings[b][0])) for k, b in corners],
            )
    m.poly([point(i, len(rings) - 1) for i in range(n)], key)
    # Short, tapered branches and loose locks break the contour of the core.
    key = "frond" if tree else "straw"  # Keep narrow silhouettes matte.
    for k in range(4 if tree else 8):
        a = k * 2.40 + x
        f = 0.19 + 0.11 * k if tree else 0.02
        width = 0.24 if tree else 0.18

        def lock(t, side):
            reach = (
                (0.47 + 0.4 * math.sin(t * 2.4)) * (1 - 0.65 * f)
                if tree
                else 0.95 - 0.38 * t * t
            )
            return (
                x + r * (reach * math.cos(a) - side * width * math.sin(a)),
                y + r * (reach * math.sin(a) + side * width * math.cos(a)),
                D.ground(y) + h * (f + t * (0.39 + 0.09 * math.cos(k))),
            )

        m.poly([lock(0, -1), lock(0, 1), lock(0.62, 0.65), lock(0.62, -0.65)], key)
        m.poly([lock(0.62, -0.65), lock(0.62, 0.65), lock(1, 0)], key)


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
    flowers(s)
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
        shutter = Mesh()
        box(shutter, 0, 0, 0, 0.57, 0.095, 1.03, 0, "shutter")
        for h in (0.14, 0.81):
            box(shutter, 0, -0.065, h, 0.55, 0.05, 0.085, 0, "ink")
        s.models[f"Hatch{int(t > 0)}"] = (
            shutter,
            (x + t * 0.29, y - 0.30, z - 0.51),
            1,
        )
    box(m, x, y - 0.10, z - 0.57, 1.34, 0.36, 0.1, 0, "wood")
    for u, v in D.bays:
        box(m, u, v, 0, 1.14, 0.16, 1.93, 0, "ink")
    s.add("Doorways", m)
    m = Mesh()
    oval(m, 0, 0.14, -0.055, 0.405, 0.18, 0.395, "ochre")
    disc(m, 0, 0, -0.155, 0.25, 12, "cream")
    for t in (-1, 1):
        oval(m, 0.34 * t, 0.06, -0.14, 0.106, 0.12, 0.23, "earth")
        for k in (0, 1):
            disc(
                m, t * (0.098 + 0.05 * k), -0.014, -0.215 - 0.077 * k, 0.036, 6, "ochre"
            )
    for t in (-1, 1):
        disc(m, t * 0.16, -0.03, 0.074, 0.17, 12, "sun")
        disc(m, t * 0.16, -0.055, 0.074, 0.085, 10, "ink")
        m.poly(
            [(t * 0.27 - 0.1, 0, 0.2), (t * 0.27 + 0.1, 0, 0.2), (t * 0.34, 0, 0.46)],
            "amber",
        )
    m.poly([(-0.09, -0.06, -0.04), (0, -0.06, -0.18), (0.09, -0.06, -0.04)], "amber")
    s.models["Owl"] = (m, (x, y - 0.12, z), 540)


def oval(m, x, y, z, rx, ry, rz, key):
    """Six latitude sections around a local centre."""

    def point(i, j):
        a = i * math.tau / 10
        b = (j - 3) * math.pi / 6
        return (
            x + rx * math.cos(a) * math.cos(b),
            y + ry * math.sin(a) * math.cos(b),
            z + rz * math.sin(b),
        )

    for i in range(10):
        for j in range(6):
            m.poly(
                [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)],
                key,
            )


def flowers(s):
    """Gold heads tipped at different angles along the two grass verges."""
    m = Mesh()
    for k in range(36):
        t = (-1) ** k
        x = t * (2.7 + (k % 9) * 0.62) + 0.39 * math.sin(k * 5)
        y = -6.7 + (k % 7) * 0.44
        h = 0.22 + 0.17 * (1 + math.sin(k * 4))
        prism(m, x, y, 0, 0.015, h, 4, "green")
        for f in (-1, 1):
            m.poly(
                [
                    (x, y, 0.36 * h),
                    (x + 0.13 * f, y - 0.02, 0.56 * h),
                    (x, y, 0.57 * h),
                ],
                "teal",
            )
        petal = ("straw", "cream", "amber", "red", "lake")[k % 5]
        for j in range(6):
            a = j * math.tau / 6
            disc(
                m, x + 0.048 * math.cos(a), y, h + 0.048 * math.sin(a), 0.034, 5, petal
            )
        disc(m, x, y - 0.018, h, 0.035, 6, "earth")
    s.add("Flowers", m)


def troupe(s):
    for i, (x, y) in enumerate(D.bays):
        coat = ("blue", "red", "teal", "ochre")[i]
        for j, t in enumerate((-1, 1)):
            leg = Mesh()
            prism(leg, t * 0.115, 0, -0.48, 0.096, 0.51, 7, "ink")
            oval(leg, t * 0.115, -0.056, -0.485, 0.104, 0.164, 0.08, "wood")
            s.models[f"Leg{i}{j}"] = (leg, (x, y - 0.4, 0.63), 1)
        m = Mesh()
        oval(m, 0, 0, 0.835, 0.293, 0.185, 0.404, coat)
        prism(m, 0, 0, 0.49, 0.258, 0.18, 9, coat)
        prism(m, 0, 0, 1.075, 0.151, 0.14, 8, "road")
        oval(m, 0, 0, 1.341, 0.217, 0.21, 0.234, "road")
        oval(m, 0, 0.075, 1.4, 0.23, 0.19, 0.213, "wood")
        for t in (-1, 1):
            oval(m, t * 0.194, -0.014, 1.324, 0.047, 0.053, 0.059, "road")
            if i == 2:
                disc(m, t * 0.09, -0.216, 1.35, 0.077, 12, "ink")
                disc(m, t * 0.09, -0.221, 1.35, 0.059, 12, "ivory")
            disc(m, t * 0.09, -0.233, 1.35, 0.028, 8, "ink")
        oval(m, 0, -0.201, 1.295, 0.046, 0.054, 0.057, "ochre")
        box(m, 0, -0.192, 1.215, 0.093, 0.023, 0.022, 0, "earth")
        if i == 0:
            prism(m, 0, 0, 1.486, 0.38, 0.043, 14, "straw")
            oval(m, 0, 0, 1.539, 0.221, 0.216, 0.128, "straw")
            prism(m, 0, 0, 1.532, 0.227, 0.046, 12, "earth")
            # Folded easel visible behind the brim.
            for side in (-1, 1):
                box(m, side * 0.18, 0.23, 0.28, 0.057, 0.064, 1.14, 0, "ochre")
            box(m, 0, 0.24, 0.81, 0.5, 0.08, 0.07, 0, "wood")
        elif i == 1:
            prism(m, 0, 0, 1.449, 0.24, 0.12, 11, "red")
            oval(m, 0.21, 0.03, 1.52, 0.09, 0.09, 0.083, "red")
            box(m, 0.265, 0.06, 1.215, 0.085, 0.07, 0.3, 0, "red")
            prism(m, -0.275, -0.08, 0.76, 0.024, 0.78, 5, "earth")
            oval(m, -0.275, -0.08, 1.58, 0.048, 0.045, 0.089, "lake")
        elif i == 2:
            oval(m, -0.049, 0, 1.52, 0.297, 0.257, 0.101, "blue")
            prism(m, -0.068, 0, 1.605, 0.036, 0.05, 6, "ink")
            box(m, 0, -0.219, 1.34, 0.055, 0.025, 0.02, 0, "ink")
        else:
            box(m, 0, -0.175, 0.48, 0.34, 0.06, 0.55, 0, "straw")
            oval(m, 0, 0, 1.501, 0.239, 0.222, 0.107, "wood")
            box(m, 0.257, -0.08, 0.42, 0.13, 0.13, 0.19, 0, "glass")
            for z in (0.385, 0.61):
                box(m, 0.257, -0.08, z, 0.16, 0.16, 0.04, 0, "wood")
        s.models[f"Painter{i}"] = (m, (x, y - 0.4, 0.08), 1)
        m = Mesh()
        for t in (-1, 1):
            prism(m, t * 0.302, 0, -0.54, 0.09, 0.54, 7, coat)
            oval(m, t * 0.302, 0, -0.59, 0.081, 0.09, 0.105, "road")
        s.models[f"Arms{i}"] = (m, (x, y - 0.4, 1.14), 1)
        m = Mesh()
        box(m, 0, 0, 0, 1.078, 0.055, 0.78, 0, "cream")
        # A single continuous painted sky, divided into four portable canvases.
        a, b = 0.08 + i * 0.21, 0.08 + (i + 1) * 0.21
        m.poly(
            [
                (-0.524, -0.035, 0.03),
                (0.524, -0.035, 0.03),
                (0.524, -0.035, 0.75),
                (-0.524, -0.035, 0.75),
            ],
            "canvas",
            [(a, 0.13), (b, 0.13), (b, 0.87), (a, 0.87)],
        )
        s.models[f"Panel{i}"] = (m, (x, y - 0.68, 0.54), 1)
    m = Mesh()
    disc(m, 0, 0, 0, 0.135, 12, "amber")
    disc(m, 0, -0.016, 0, 0.098, 12, "sun")
    s.models["Star"] = (m, (0, -1.32, 2.1), 541)
