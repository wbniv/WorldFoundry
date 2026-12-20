"""Winter on the Ice meshes. Basic solids and winding follow the Midnight Painters generator."""

from __future__ import annotations

from dataclasses import dataclass, field
import math

import layout as L
import dial_numerals as dn
import random

D = {"dial": L.DIAL}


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
        self.vertices += pts
        self.uvs.extend(
            uv or [(0, 0), (1, 0), (1, 1), (0, 1)][: len(pts)]
            if len(pts) <= 4
            else [(0, 0)] * len(pts)
        )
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
    poses: dict = field(default_factory=dict)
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


def clock(s):
    m = Mesh()
    x, y, z = D["dial"]
    tube(m, (x, y, z), 1.74, 0.25, 1, "rim", 48)
    disc(m, x, y - 0.17, z, 1.65, 48, "+ink")
    for i in range(12):
        a = math.tau * i / 12
        m.poly(
            [
                (x + r * math.sin(a + t), y - 0.24, z + r * math.cos(a + t))
                for r, t in [
                    (1.31, -0.026),
                    (1.31, 0.026),
                    (1.55, 0.026),
                    (1.55, -0.026),
                ]
            ],
            "+ivory",
        )
    disc(m, x, y - 0.49, z, 0.1, 16, "+ivory")
    s.add("Dial", m)
    for name, h, w, offset in [
        ("Hour", 0.82, 0.12, 0.35),
        ("Minute", 1.27, 0.07, 0.43),
    ]:
        hand = Mesh()
        block(hand, 0, 0, -0.11, w, 0.04, h + 0.11, "+ivory")
        s.models["Hand" + name] = (hand, (x, y - offset, z), 1)
    size = dict(dn.LABEL_SIZES["roman"], h=0.26, r=0.91)
    assert not dn.label_fit("roman", size, 1.185, 0.1)
    for style, late, cell in [
        ("roman", False, L.ROMAN),
        ("arabic", False, L.EARLY),
        ("arabic", True, L.LATE),
    ]:
        ring = Mesh()
        for i, label in enumerate(dn.labels(style, late)):
            a = math.tau * i / 12
            if style == "roman":
                shapes = [
                    dn.quad(p, q, 0.26 * size["t"])
                    for p, q in dn.strokes(label, 0.26, size["t"], size["gap"])
                ]
            else:
                shapes = [
                    [(a, b), (c, b), (c, d), (a, d)]
                    for a, b, c, d in dn.seven_segment_boxes(label, 0.25)
                ]
            for shape in shapes:
                ring.poly(
                    [
                        (
                            x + 0.91 * math.sin(a) + u,
                            y - 0.27,
                            z + 0.91 * math.cos(a) + v,
                        )
                        for u, v in shape
                    ],
                    "+ivory",
                )
        s.add(f"Labels{cell}", ring, cell)


def block(m, x, y, z, w, d, h, key):
    box(m, x, y, z, w, d, h, 0, key)
    m.poly(
        [
            (x + u * w / 2, y + v * d / 2, z)
            for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))
        ],
        key,
    )


def tube(m, p, r, length, axis, key, n=12, caps=True):
    """Cylinder around a principal axis. Use the full fabric along a barrel."""

    def ring(i, end):
        q = list(p)
        q[axis] += end * length * 0.5
        q[(axis + 1) % 3] += r * math.cos(math.tau * i / n)
        q[(axis + 2) % 3] += r * math.sin(math.tau * i / n)
        return tuple(q)

    for j in range(n):
        m.poly(
            [ring(j, -1), ring(j + 1, -1), ring(j + 1, 1), ring(j, 1)],
            key,
            [(0, 0), (0.5, 0), (0.5, 1), (0, 1)],
        )
    if caps:
        for side in (-1, 1):
            m.poly(
                [ring(i * side, side) for i in range(n)],
                key,
            )


def limb(m, a, b, r, q, key, n=5):
    """Two rings normal to a bone. Keep the same topology through the whole cycle."""

    def cross(a, b):
        x, y, z = a
        u, v, w = b
        return (y * w - z * v, z * u - x * w, x * v - y * u)

    def unit(v):
        return tuple(c / math.hypot(*v) for c in v)

    axis = unit(tuple(y - x for x, y in zip(a, b)))
    u = unit(cross(axis, (0, 1, 0) if abs(axis[1]) < 0.94 else (1, 0, 0)))
    v = cross(axis, u)

    def ring(p, r):
        return [
            tuple(
                c
                + r * (x * math.cos(i * math.tau / n) + y * math.sin(i * math.tau / n))
                for c, x, y in zip(p, u, v)
            )
            for i in range(n)
        ]

    lo, hi = ring(a, r), ring(b, q)
    for i in range(n):
        m.poly([lo[i - 1], lo[i], hi[i], hi[i - 1]], key)
    m.poly(hi, key)
    m.poly(lo[::-1], key)


def roof(m, x, y, z, w, d, h, angle, wall="wall"):
    P = _turn(x, y, angle)
    for side in (-1, 1):
        m.poly(
            [
                P(-w / 2 * side, side * d / 2, z),
                P(0, side * d / 2, z + h),
                P(w / 2 * side, side * d / 2, z),
            ],
            wall,
        )
        # Snow extends over the eaves, with a dark fascia underneath.
        a, b = side * (w / 2 + 0.4), d / 2 + 0.42
        m.poly(
            [
                P(0, -side * b, z + h + 0.28),
                P(a, -side * b, z + 0.06),
                P(a, side * b, z + 0.06),
                P(0, side * b, z + h + 0.28),
            ],
            "snow",
        )
        m.poly(
            [
                P(a, -side * b, z - 0.21),
                P(a, side * b, z - 0.21),
                P(a, side * b, z + 0.06),
                P(a, -side * b, z + 0.06),
            ],
            "wood",
        )
        for t in (-1, 1):
            limb(m, P(0, b * t, z + h + 0.13), P(a, b * t, z), 0.14, 0.18, "ivory", 5)


def cottage(s, i, x, y, w, angle):
    m, lit = Mesh(), Mesh()
    P = _turn(x, y, angle)
    h = 3.1 + (i % 3) * 0.6
    d = 6 + i % 3

    def bar(u, v, z, b, depth, t, k, mesh=m):
        box(mesh, *P(u, v, z), b, depth, t, angle, k)

    bar(0, 0, 0.18, w, d, h - 0.18, "wall" if i % 3 else "timber")
    roof(m, x, y, h, w, d, w * 0.57, angle)
    bar(w * 0.27, 0.6, h + 1, 1, 1.2, w * 0.4, "wall")
    bar(w * 0.27, 0.6, h + w * 0.4 + 0.96, 1.19, 1.36, 0.22, "snow")
    bar(0, -d / 2, 0.26, 1.3, 0.18, 2.18, "timber")
    bar(0, -d / 2 - 0.1, 2.42, 1.6, 0.18, 0.19, "ink")
    for u in (-w * 0.46, -0.77, 0.77, w * 0.46):
        bar(u, -d / 2, 0.21, 0.15, 0.23, h - 0.12, "bark")
    bar(0, -d / 2, h - 0.25, w + 0.18, 0.32, 0.2, "bark")
    for u, z in ((-w * 0.28, 1.25), (w * 0.28, 1.25), (0, h + 0.6)):
        bar(u, -d / 2 - 0.06, z, 1.14, 0.13, 1.29, "ink")
        bar(u, -d / 2 - 0.14, z + 0.09, 0.94, 0.04, 1.05, "+ivory", lit)
        bar(u, -d / 2 - 0.19, z, 0.1, 0.1, 1.28, "bark")
        bar(u, -d / 2 - 0.23, z + 0.66, 1.16, 0.1, 0.12, "bark")
        bar(u, -d / 2 - 0.19, z - 0.08, 1.4, 0.34, 0.12, "snow")
    for side in (-1, 1):
        for v in (-1.7, 1.7):
            bar(w * side / 2, v, 1.2, 0.16, 1.05, 1.2, "bark")
            bar(w * side / 2, v, 1.1, 0.35, 1.26, 0.15, "snow")
    s.add(f"Cottage{i}", m, L.HOUSES + i)
    s.add(f"Glow{i}", lit, L.WINDOWS + i)


def church(s):
    m = Mesh()
    x, y, z = L.DIAL
    # Square belfry, stepped cornices, four short pinnacles and a steep snow cap.
    box(m, x, y + 4, 0, 7.6, 7.6, 16, 0, "wall")
    for a in (-1, 1):
        for b in (-1, 1):
            X, Y = x + a * 3.57, y + 4 + b * 3.57
            box(m, X, Y, 0, 0.89, 0.84, 16.5, 0, "stone")
            limb(m, (X, Y, 16.5), (X, Y, 18), 0.63, 0.04, "ivory", 4)
    for h in (7.4, 15.7):
        block(m, x, y + 4, h, 8.16, 8.16, 0.26, "wood")
        block(m, x, y + 4, h + 0.27, 8.22, 8.22, 0.16, "snow")
    for u in [-3.95, 3.95]:
        for t in [-2, 0, 2]:
            block(m, x + u, y + 4 + t, 10, 0.5, 0.97, 3.8, "bark")
    for i in range(4):
        corners = [
            (x + dx, y + 4 + dy, 16.18)
            for dx, dy in ((-4, -4), (4, -4), (4, 4), (-4, 4))
        ]
        m.poly([corners[i - 1], corners[i], (x, y + 4, 20.4)], "snow")
    block(m, x, y + 4, 20, 0.13, 0.16, 2, "ink")
    block(m, x, y + 4, 21.3, 1.13, 0.17, 0.14, "ink")
    block(m, x, y + 0.08, 0.2, 2.75, 0.46, 4, "bark")
    disc(m, x, y - 0.17, 4, 1.37, 16, "bark")
    box(m, x, y + 14, 0, 11, 17, 7.5, 0, "wall")
    roof(m, x, y + 14, 7.5, 11, 17, 5.5, 0)
    for a in [-1, 1]:
        for v in range(8, 22, 3):
            block(m, x + a * 5.55, y + v, 2, 0.18, 1.4, 4, "bark")
            box(m, x + a * 5.7, y + v + 1.5, 0, 0.85, 0.55, 7.6, 0, "stone")
    s.add("Church", m)
    clock(s)
    for name, (mesh, at, cell) in list(s.models.items()):
        if name.startswith(("Dial", "Hand", "Labels")):
            mesh.vertices = [tuple(c * 1.94 for c in pt) for pt in mesh.vertices]
            loc = tuple(o + 1.94 * (a - o) for o, a in zip(L.DIAL, at))
            s.models[name] = (mesh, loc, cell)


def tree(m, x, y, h, rng, depth=4):
    # A fork's projected width tapers with its children. Thin twigs use ribbons.
    def fork(p, length, angle, lean, r, level):
        u = length * math.sin(angle)
        end = p[0] + u, p[1] + length * lean, p[2] + length * math.cos(angle)
        if level >= 2:
            limb(m, p, end, r, r * 0.71, "bark", 5)
        else:
            v = (r * math.cos(angle), 0, -r * math.sin(angle))
            m.poly(
                [
                    (p[0] - v[0], p[1], p[2] - v[2]),
                    (p[0] + v[0], p[1], p[2] + v[2]),
                    end,
                ],
                "wood",
            )
        if abs(angle) > 0.58 and level:
            limb(
                m,
                (p[0], p[1] - 0.035, p[2] + r),
                (end[0], end[1] - 0.035, end[2] + r * 0.76),
                max(0.018, r * 0.22),
                max(0.009, r * 0.12),
                "ivory",
                3,
            )
        if level:
            for i in [-1, 0, 1]:
                fork(
                    end,
                    length * rng.uniform(0.51, 0.75),
                    angle * 0.8 + i * rng.uniform(0.4, 1.13) + rng.uniform(-0.24, 0.24),
                    rng.uniform(-0.35, 0.35),
                    r * (0.76 if i == 0 else 0.58),
                    level - 1,
                )

    fork((x, y, 0.15), h * 0.32, rng.uniform(-0.22, 0.22), 0, h * 0.024, depth)


def river(s, rng):
    # Shared riverbank vertices give one continuous edge from the near ice to the bend.
    points = [
        (-65, -30, 26),
        (-24, -21, 14),
        (-16, -18, 9),
        (-12, -17, 5),
        (-7, -15, 4),
        (0, -14, 6),
        (7, -16, 5),
        (12, -17, 3),
        (18, -17, 1),
        (24, -18, -1),
        (30, -20, -5),
        (48, -33, -15),
        (82, -45, -27),
    ]
    ground = Mesh()
    for (a, left, r), (b, u, v) in zip(points, points[1:]):
        ground.poly([(left, a, 0), (r, a, 0), (v, b, 0), (u, b, 0)], "ice")
        for sign, p, q in [(-1, left, u), (1, r, v)]:
            t = [
                (p, a, 0),
                (p + sign * 0.64, a, 0.46),
                (q + sign * 0.64, b, 0.46),
                (q, b, 0),
            ]
            if sign < 0:
                t.reverse()
            ground.poly(t, "stone")
            for i in range(7):
                p0 = p + sign * (0.64 + i * 12)
                q0 = q + sign * (0.64 + i * 12)
                t = [
                    (p0, a, 0.46),
                    (p0 + sign * 12, a, 0.46),
                    (q0 + sign * 12, b, 0.46),
                    (q0, b, 0.46),
                ]
                ground.poly(t if sign > 0 else t[::-1], "snow")
            for i in range(6):
                f = (i + rng.uniform(0.17, 0.83)) / 6
                limb(
                    ground,
                    (p + (q - p) * f, a + (b - a) * f, 0.06),
                    (p + (q - p) * f + sign * 0.5, a + (b - a) * f + 0.2, 0.76),
                    0.045,
                    0.009,
                    "wood",
                    3,
                )
    for i in range(70):
        x, y = rng.uniform(-12, 1), -15 + i * 0.5 + rng.uniform(-0.16, 0.16)
        ground.poly(
            [(x, y, 0.038), (x + 1.4, y, 0.038), (x + 0.32, y + 0.06, 0.038)],
            rng.choice(["mist", "strawshade"]),
        )

    # Irregular contours and repeated strokes soften the horizon.
    def ridge(i, u):
        return (
            i * 2.7
            + 3.4
            + math.sin(0.049 * u + i * 2) * 1.4
            + math.cos(0.12 * u - i) * 0.62
        )

    for i in range(5):
        y = 73 + 19 * i
        for x in range(-240, 240, 5):
            a, b = ridge(i, x), ridge(i, x + 5)
            ground.poly(
                [(x, y, -1), (x + 5, y, -1), (x + 5, y + 6, b), (x, y + 6, a)],
                ["straw", "mist", "straw", "mist", "straw"][i],
            )
        for j in range(35):
            x = -137 + j * 8 + rng.uniform(-3.5, 3.5) + i * 3.7
            base = ridge(i, x) - 2.2
            top = base + rng.uniform(2.3, 4.5)
            key = "buff" if i < 2 else "ochre"
            if j % 3:
                # Leafless copses in the distance.
                for k in (-1, 0, 1):
                    ground.poly(
                        [
                            (x - 0.23, y + 7 + 0.11 * k, base),
                            (x + 0.16, y + 7 + 0.11 * k, base),
                            (x + k * 0.96, y + 7 + 0.11 * k, top - 0.3 * abs(k)),
                        ],
                        key,
                    )
            else:
                w = rng.uniform(0.9, 2.1)
                if (j * 7 + i * 3) % 11 < 5:
                    continue
                # Sink the foundation behind the crest to occlude the lower storey.
                box(ground, x, y + 8, base, 2 * w, 1.7, top - base, 0, key)
                roof(ground, x, y + 8, top, 2 * w, 1.7, 1.1, 0, key)
    for x, h in [(-56, 9), (-43, 13), (-24, 10), (-12, 8), (52, 11)]:
        box(ground, x, 151, 12, 3, 3, h * 0.57, 0, "ochre")
        limb(ground, (x, 151, 12 + h * 0.57), (x, 151, 12 + h), 2, 0.07, "ochre", 4)
    s.add("River", ground)
    # Small pollards, snow hummocks and stalks along the banks.
    for i, (x, y) in enumerate(
        [
            (-17, -6),
            (-20, -13),
            (8, -17),
            (14, -18),
            (-16, 7),
            (7, 4),
            (5, 14),
            (-20, 19),
        ]
    ):
        tuft = Mesh()
        for j in range(12):
            u = x + rng.uniform(-1.6, 1.6)
            v = y + rng.uniform(-1, 1)
            h = rng.uniform(0.63, 1.6)
            limb(
                tuft,
                (u, v, 0.38),
                (u + rng.uniform(-0.5, 0.5), v + 0.12, h),
                0.056,
                0.013,
                "wood",
                3,
            )
        for j in (-1, 1):
            oval(tuft, x + j * 0.73, y, 0.35, 0.9, 0.68, 0.4, "ivory")
        tree(tuft, x, y, rng.uniform(2, 4), rng, 3)
        s.add(f"Shrub{i}", tuft)
    for i, (x, y, h) in enumerate(
        [
            (20.5, -10, 28),
            (23.5, -5, 23),
            (7, -14, 5.3),
            (-17, -9, 14),
            (-18, 10, 12),
            (31, 19, 15),
            (-25, 26, 13),
            (-6, 29, 11),
            (5, 13, 6.6),
            (39, -9, 16),
            (-32, 6, 14),
        ]
    ):
        m = Mesh()
        tree(m, x, y, h, rng, 5 if i < 2 else 4)
        s.add(f"Tree{i}", m)
    for i in range(4):
        m = Mesh()
        for j in range(15):
            tree(
                m, rng.uniform(-88, 84), rng.uniform(48, 80), rng.uniform(4, 11), rng, 2
            )
        s.add(f"Grove{i}", m)


def poses(s, name, fn, at, cell):
    # Six keyed poses. The director interpolates across the wrap as well.
    frames = [fn(i * math.tau / 6) for i in range(6)]
    s.models[name] = (frames[0], at, cell)
    s.poses[name] = frames


def skater(t, coat, stick=False, walk=False, skirt=False):
    """Local +X is forward. A bent support knee takes the weight before the push."""
    m = Mesh()
    sway = 0.115 * math.sin(t)
    hip = (0, sway, 0.82 - 0.06 * math.cos(2 * t))
    shoulder = (0.18, sway * 1.6, hip[2] + 0.49)
    limb(m, (-0.055, sway, 0.57), shoulder, 0.235, 0.18, coat, 7)
    limb(m, shoulder, (0.25, shoulder[1], shoulder[2] + 0.18), 0.15, 0.135, "wood", 7)
    limb(
        m,
        (0.235, shoulder[1], shoulder[2] + 0.14),
        (0.18, shoulder[1], shoulder[2] + 0.28),
        0.185,
        0.125,
        "ink",
        7,
    )
    # Brim, scarf and flared skirts break up the figures' silhouettes.
    hat = shoulder[2] + 0.148
    limb(
        m,
        (0.225, shoulder[1], hat),
        (0.222, shoulder[1], hat + 0.042),
        0.211,
        0.205,
        "bark",
        7,
    )
    limb(
        m,
        (0.185, shoulder[1], shoulder[2] - 0.025),
        (0.2, shoulder[1], shoulder[2] + 0.06),
        0.173,
        0.152,
        "ivory" if skirt else "russet",
        6,
    )
    if skirt:
        limb(m, (-0.08, sway, 0.32), (0, sway, 0.91), 0.35, 0.18, coat, 9)
    if not walk:
        m.poly(
            [
                (
                    0.51 * math.cos(i * math.tau / 9) - 0.07,
                    0.27 * math.sin(i * math.tau / 9),
                    0.032,
                )
                for i in range(9)
            ],
            "strawshade",
        )
    for a in (-1, 1):
        push = max(0, -a * math.sin(t))
        recovery = max(0, a * math.cos(t)) * push
        boot = (-0.38 * push, 0.16 * a + sway + 0.42 * a * push, 0.1 + 0.23 * recovery)
        knee = (
            0.18 - 0.29 * push,
            0.13 * a + sway + 0.15 * a * push,
            0.49 + 0.11 * recovery,
        )
        if walk:
            boot = (
                0.32 * math.sin(t) * a,
                a * 0.115,
                0.09 + 0.18 * max(0, a * math.cos(t)),
            )
            knee = (boot[0] * 0.5 + boot[2] * 0.7, a * 0.11, 0.43 + boot[2] * 0.4)
        limb(m, (0, sway + 0.09 * a, hip[2]), knee, 0.11, 0.085, "umber")
        limb(m, knee, boot, 0.083, 0.055, "bark")
        limb(m, boot, (boot[0] + 0.23, boot[1], boot[2] - 0.01), 0.072, 0.058, "ink")
        if not walk:
            block(
                m, boot[0] + 0.08, boot[1], boot[2] - 0.099, 0.37, 0.028, 0.04, "slate"
            )
        u = (0.14, shoulder[1] + 0.13 * a, shoulder[2] - 0.045)
        swing = 0.44 * math.sin(t) * a
        hand = (
            0.58 if stick else 0.19 + swing,
            u[1] + a * (0.07 if stick else 0.31),
            u[2] - 0.32 + 0.11 * math.cos(t),
        )
        elbow = (hand[0] * 0.48, u[1] + a * 0.19, u[2] - 0.24)
        limb(m, u, elbow, 0.09, 0.073, coat)
        limb(m, elbow, hand, 0.073, 0.052, coat)
    if stick:
        end = (1 - 0.2 * math.sin(t), 0.25, 0.035)
        limb(m, hand, end, 0.024, 0.021, "ink")
        limb(m, end, (end[0] + 0.24, 0.25, 0.04), 0.043, 0.032, "ink")
    return m


def dragon(t):
    """Span along X, head toward -Y. Fold the outer membrane on recovery."""
    m = Mesh()
    spine = []
    for i in range(20):
        y = (i - 6) * 0.74
        bend = math.sin(t - 0.44 * i)
        spine.append(
            (
                bend * (0.16 + max(0, i - 8) * 0.16),
                y,
                0.12 * math.cos(t - 0.46 * i) + 0.43 * math.sin(0.45 * i),
            )
        )
    radii = [
        0.37,
        0.29,
        0.26,
        0.32,
        0.48,
        0.68,
        0.81,
        0.76,
        0.65,
        0.49,
        0.39,
        0.34,
        0.3,
        0.26,
        0.22,
        0.18,
        0.14,
        0.1,
        0.07,
        0.024,
    ]
    for i, (a, b) in enumerate(zip(spine, spine[1:])):
        limb(m, a, b, radii[i], radii[i + 1], "umber", 7)
        if i < 13:
            m.poly([a, b, (b[0], b[1] + 0.13, b[2] + radii[i] + 0.38)], "bark")
    x, y, z = spine[0]
    limb(m, (x, y, z), (x, y - 1, z - 0.16), 0.47, 0.24, "bark", 7)
    for side in [-1, 1]:
        limb(
            m,
            (x + side * 0.23, y, z + 0.1),
            (x + side * 0.56, y + 0.74, z + 0.68),
            0.16,
            0.017,
            "ink",
        )
        for i in (5, 8):
            a = spine[i]
            b = (side * 0.85, a[1] - 0.19, a[2] - 0.79)
            limb(m, a, b, 0.26, 0.18, "umber")
            limb(m, b, (side * 0.73, a[1] + 0.76, a[2] - 1.14), 0.16, 0.058, "ink")
        root = (0, -0.74, 0.29)

        def joint(p, length, angle, sweep):
            return (
                p[0] + side * length * math.cos(angle),
                p[1] + sweep,
                p[2] + length * math.sin(angle),
            )

        elbow = joint(root, 2.45, 0.29 + 0.59 * math.sin(t), 0.67)
        wrist = joint(elbow, 2.23, -0.15 + 0.85 * math.sin(t - 0.59), -1.63)
        tip = joint(wrist, 3.12, -0.17 + 0.91 * math.sin(t - 1.01), 0.29)
        for a, b, r in ((root, elbow, 0.24), (elbow, wrist, 0.17), (wrist, tip, 0.1)):
            limb(m, a, b, r, r * 0.58, "bark")
        fan = [tip]
        for k in range(1, 5):
            fan.append(
                joint(
                    wrist,
                    3.1 - 1.44 * k,
                    -0.17 + 0.8 * math.sin(t - 0.99),
                    1.64 + 0.79 * k,
                )
            )
        for a, b in zip(fan, fan[1:]):
            scallop = tuple(
                (u + v) / 2 * 0.78 + w * 0.22 for u, v, w in zip(a, b, wrist)
            )
            m.poly([wrist, a, scallop], "wood")
            m.poly([wrist, scallop, b], "stone")
            limb(m, wrist, b, 0.079, 0.014, "bark", 4)
        for a, b in [
            (root, elbow),
            (elbow, fan[-1]),
            (fan[-1], spine[10]),
            (spine[10], root),
        ]:
            m.poly([wrist, a, b], "wood")
    return m


def bird(t, size, air=False, flutter=False):
    m = Mesh()
    limb(m, (-0.16, 0, 0.27), (0.28, 0, 0.34), 0.14, 0.12, "ink")
    limb(m, (-0.14, 0, 0.26), (-0.5, 0, 0.27), 0.095, 0.042, "bark")
    h = (0.29 + 0.08 * math.sin(t), 0, 0.36 + 0.135 * math.cos(t))
    limb(m, (0.18, 0, 0.31), h, 0.106, 0.084, "ink")
    limb(m, h, (h[0] + 0.18, 0, h[2] - 0.06), 0.067, 0.014, "ink")
    for i in (-1, 1):
        if air or flutter:
            spread = 1 if air else 0.15 + 0.85 * math.sin(t / 2)
            a = (0, 0.51 * i * spread, 0.36 + 0.34 * math.sin(t) * spread)
            b = (-0.18, 0.96 * i * spread, 0.39 + 0.58 * math.sin(t - 0.86) * spread)
            m.poly([(0.17, 0, 0.33), a, (-0.26, 0, 0.29)], "bark")
            m.poly([a, b, (-0.26, 0, 0.29)], "ink")
        if not air:
            limb(
                m, (0.02, 0.046 * i, 0.24), (0.112, 0.08 * i, 0), 0.016, 0.012, "ink", 3
            )
    m.vertices = [tuple(c * size for c in p) for p in m.vertices]
    return m


def bank(s):
    m = Mesh()
    # Propped plank and its thread. The nearby feeding birds never spring it.
    for i in range(5):
        x = 7.4 + 0.32 * i
        limb(
            m,
            (x, -15, 0.58),
            (x + 0.51, -13.34, 1.6),
            0.21,
            0.21,
            "wood" if i % 2 else "umber",
            4,
        )
    limb(m, (8.44, -13.44, 0.45), (8.49, -13.45, 1.58), 0.046, 0.036, "bark")
    limb(m, (8.44, -13.44, 0.58), (18, 1, 2), 0.019, 0.013, "wood", 3)
    # A pair of crows silhouetted on a branch reaching over the ice.
    limb(m, (7, -14, 1.8), (2.3, -15, 3.43), 0.18, 0.05, "bark")
    limb(m, (3, -14.85, 3.18), (1.45, -14.6, 3.96), 0.071, 0.011, "bark")
    limb(m, (12.4, -14.5, 0.29), (11.6, -15.4, 2.49), 0.079, 0.018, "bark")
    limb(m, (11.81, -15.17, 1.9), (10.24, -15.42, 2.09), 0.052, 0.014, "bark")
    for i, (x, y, z, size) in enumerate(
        [(3, -14.85, 3.18, 1.34), (4.7, -14.49, 2.61, 1.19)]
        + [(9.5 + i % 4 * 0.84, -16.35 + i // 4 * 1.16, 0.46, 0.66) for i in range(8)]
    ):
        poses(
            s, f"Perch{i}", lambda t: bird(t, size, flutter=i == 2), (x, y, z), L.BIRDS
        )
    # Split rails along the river and a scatter of reeds at the waterline.
    for side in [-1, 1]:
        last = None
        for k in range(9):
            a = (side * (9 + 0.54 * k) - 5, 10 + 1.4 * k, 0.32)
            b = (a[0] + 0.12, a[1] + 0.11, 1.62 - 0.06 * (k % 3))
            limb(m, a, b, 0.087, 0.056, "wood")
            if last is not None:
                for dz, key in [(0, "ivory"), (-0.095, "bark"), (-0.56, "wood")]:
                    limb(
                        m,
                        (last[0], last[1], last[2] + dz),
                        (b[0], b[1], b[2] + dz),
                        0.063,
                        0.055,
                        key,
                    )
            last = b
    # Snowy footbridge across the far bend and a boat frozen in against the bank.
    block(m, -10, 26, 1, 21, 2, 0.23, "wood")
    for i in range(-19, 1, 3):
        block(m, i, 26, -0.11, 0.25, 0.37, 2.3, "bark")
    block(m, -10, 26, 2, 21, 0.13, 0.14, "ivory")
    for v in (-1, 1):
        for i in range(6):

            def board(k):
                return (
                    -13 + 0.71 * k,
                    1 + v * 0.78 * math.sin(k * math.pi / 6),
                    0.56 + 0.05 * (k - 3) ** 2,
                )

            a, b = board(i), board(i + 1)
            limb(m, a, b, 0.116, 0.116, "ivory", 4)
            limb(
                m,
                (a[0], a[1], a[2] - 0.27),
                (b[0], b[1], b[2] - 0.27),
                0.31,
                0.3,
                "timber",
                4,
            )
    limb(m, (-31, 66, 0), (-31, 66, 9), 3, 1.72, "wood", 8)
    limb(m, (-31, 66, 9), (-31, 66, 11), 2, 0.09, "snow", 8)
    s.add("Bank", m)
    blades = Mesh()
    for i in range(4):
        a = i * math.pi / 2

        def pt(r, w):
            return (
                r * math.cos(a) - w * math.sin(a),
                0,
                r * math.sin(a) + w * math.cos(a),
            )

        blades.poly([pt(1, 0), pt(7, 0), pt(7, 0.87), pt(1, 0.58)], "buff")
        limb(blades, pt(0, 0), pt(7, 0), 0.129, 0.088, "wood", 4)
    s.models["Mill"] = (blades, (-31, 63, 8), L.BACKGROUND)


def build():
    s = Scene()
    river(s, random.Random(1565))
    for i, site in enumerate(L.SITES):
        cottage(s, i, *site)
    church(s)
    bank(s)
    poses(s, "Dragon", dragon, (0, 30, 22), L.DRAGON)
    poses(s, "Bird", lambda t: bird(t, 2.6), (12, 21, 7.9), L.BIRD)
    for i in range(5):
        poses(s, f"Fly{i}", lambda t: bird(t, 1.39, True), (0, 13, 17), L.BIRDS)
    for i in range(20):
        coat = ["red", "ink", "green", "umber", "slate"][i % 5]
        poses(
            s,
            f"Skate{i}",
            lambda t: skater(t, coat, i % 4 == 0, skirt=i % 4 == 2),
            (0, 0, 0),
            L.SKATERS,
        )
    # Two kolf players trade a ball down the near strip of ice.
    for i, coat in enumerate(("red", "slate")):
        poses(
            s,
            f"Player{i}",
            lambda t: skater(t, coat, stick=True),
            (-12 + i * 8, -15.25 + 0.5 * i, 0),
            L.SKATERS,
        )
    ball = Mesh()
    oval(ball, 0, 0, 0.105, 0.109, 0.109, 0.105, "ink")
    s.models["Ball"] = (ball, (-8, -15, 0), L.SKATERS)
    for i in range(4):
        poses(
            s,
            f"Troupe{i}",
            lambda t: skater(t, "red" if i % 2 else "bark"),
            (0, 0, 0),
            L.PARADE,
        )
    for i in range(2):
        poses(
            s,
            f"Walker{i}",
            lambda t: skater(t, "wood", walk=True),
            (0, 25.6, 1.26),
            L.BACKGROUND,
        )
    for i in range(5):
        m = Mesh()
        oval(m, 0, 0, 0, 0.4 + i * 0.11, 0.37 + i * 0.08, 0.63, "mist")
        s.models[f"Smoke{i}"] = (m, (-15, 34, 8), L.BACKGROUND)
    # Check all static surfaces together. Moving props have independent poses.
    import zfight

    zfight.check_scene(
        [
            (name, m, at)
            for name, (m, at, cell) in s.models.items()
            if name not in s.poses and not name.startswith(("Labels", "Smoke"))
        ]
    )
    return s
