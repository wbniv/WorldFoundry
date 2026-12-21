"""Shackleton Shift meshes. Basic solids and winding follow the Midnight Painters generator."""

from __future__ import annotations

from dataclasses import dataclass, field
import math

import layout as L
import dial_numerals as dn
import random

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


def terminator(s):
    """50E. Front faces point down -Y. Separate depth planes for the readout."""
    x, y, z = D["dial"]
    m = Mesh()
    tube(m, (x, y, z), 1.48, 0.32, 1, "dark", 64)
    disc(m, x, y - 0.18, z, 1.45, 64, "+steel")
    disc(m, x, y - 0.20, z, 1.40, 64, "+space")
    disc(m, x, y - 0.22, z, 1.05, 64, "+slate")

    def point(a, r, depth):
        return (x + r * math.sin(a), y - depth, z + r * math.cos(a))

    def arc(target, start, end, r0, r1, depth, key):
        target.poly(
            [
                point(a, r, depth)
                for a, r in [(start, r0), (end, r0), (end, r1), (start, r1)]
            ],
            key,
        )

    for i in range(12):
        a = i * math.tau / 12
        # Raised, chamfered radiator vanes around the original mounting circle.
        pts = [
            point(a + t, r, 0.15)
            for t, r in [(-0.19, 1.42), (0.19, 1.42), (0.092, 1.73), (-0.06, 1.73)]
        ]
        m.poly(pts, "light")
        for p, q in zip(pts, pts[1:] + pts[:1]):
            m.poly([q, p, (p[0], y + 0.09, p[2]), (q[0], y + 0.09, q[2])], "rim")
        arc(m, a - 0.058, a + 0.067, 1.49, 1.67, 0.17, "+slate")
        arc(m, a - 0.018, a + 0.018, 1.29, 1.38, 0.245, "+steel")
        segment = Mesh()
        for k in range(5):
            start = (5 * i + k) * math.tau / 60
            end = start + math.tau / 60
            arc(m, start, end, 1.18, 1.26, 0.236, "+slate")
            arc(segment, start, end, 1.18, 1.26, 0.264, "+cyan")
        s.add(f"Arc{i}", segment, L.ARCS + i)
    for k in range(4):
        tip = Mesh()
        arc(tip, k * math.tau / 60, (k + 1) * math.tau / 60, 1.18, 1.26, 0.264, "+cyan")
        tip.vertices = [(u - x, v - y, w - z) for u, v, w in tip.vertices]
        s.models[f"Tip{k}"] = (tip, (x, y, z), L.TIPS + k)

    # Collapse the right edge of each horizontal strip onto the left limb at
    # midnight. One MRPH weight moves the entire terminator continuously.
    disk = Mesh()
    for i in range(40):
        a, b = [math.pi * (j / 40 - 0.5) for j in (i, i + 1)]
        disk.poly(
            [
                (x + side * 1.04 * math.cos(t), y - 0.25, z + 1.04 * math.sin(t))
                for side, t in [(-1, a), (1, a), (1, b), (-1, b)]
            ],
            "+amber",
        )
    disk.vertices = [(u - x, v - y, w - z) for u, v, w in disk.vertices]
    s.models["DayDisk"] = (disk, (x, y, z), L.DIGITAL)
    for u, v, r in [(-0.38, 0.59, 0.17), (0.35, -0.65, 0.135), (0.57, -0.52, 0.046)]:
        disc(m, x + u, y - 0.275, z + v, r, 20, "+space")
        disc(m, x + u, y - 0.29, z + v, r * 0.8, 20, "+slate")
    block(m, x, y - 0.33, z - 0.34, 1.64, 0.052, 0.68, "+space")
    for sign in (-1, 1):
        disc(m, x + sign * 0.82, y - 0.361, z, 0.34, 24, "+space")
        disc(m, x, y - 0.40, z + sign * 0.105, 0.044, 10, "+ivory")
    for d, cx in enumerate([-0.715, -0.305, 0.305, 0.715]):
        for k, (u, v, vertical) in enumerate(
            [
                (0, 0.239, 0),
                (0.137, 0.12, 1),
                (0.137, -0.12, 1),
                (0, -0.239, 0),
                (-0.137, -0.12, 1),
                (-0.137, 0.12, 1),
                (0, 0, 0),
            ]
        ):
            seg = Mesh()
            w, h = (0.069, 0.216) if vertical else (0.258, 0.068)
            seg.poly(
                [
                    (x + cx + u + sx * w / 2, y - 0.4, z + v + sz * h / 2)
                    for sx, sz in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                ],
                "+ivory",
            )
            s.add(f"Digit{d}{k}", seg, L.DIGITS + 7 * d + k)
    s.add("Crown", m, L.DIGITAL)


def clock(s):
    terminator(s)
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
    s.add("Dial", m, L.ANALOG)
    for name, h, w, offset in [
        ("Hour", 0.82, 0.12, 0.35),
        ("Minute", 1.27, 0.07, 0.43),
    ]:
        hand = Mesh()
        block(hand, 0, 0, -0.11, w, 0.04, h + 0.11, "+ivory")
        s.models["Hand" + name] = (hand, (x, y - offset, z), L.ANALOG)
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


PALETTE = dict(
    amber=(255, 182, 92),
    cyan=(142, 246, 255),
    steel=(135, 157, 181),
    slate=(35, 57, 76),
    space=(7, 20, 33),
    ink=(18, 22, 26),
    ivory=(245, 239, 219),
    rim=(123, 120, 111),
    light=(204, 201, 191),
    dark=(54, 54, 53),
    gold=(227, 157, 41),
    rock=(95, 88, 82),
    dust=(128, 115, 103),
    black=(15, 15, 16),
    lamp=(255, 192, 102),
    glass=(30, 49, 62),
    red=(204, 61, 32),
    green=(70, 238, 176),
)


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
                "rim" if key in ("suit", "metal") else key,
            )


def grade(y):
    return max(0, min(57, y - 10)) * 0.13


def shadow(m, x, y, z, w, d):
    # Contact silhouettes live in the same moving mesh as their owners.
    m.poly(
        [
            (
                x + w * math.cos(i * math.tau / 16),
                y + d * math.sin(i * math.tau / 16),
                z + 0.041 + grade(y + d * math.sin(i * math.tau / 16)) - grade(y),
            )
            for i in range(16)
        ],
        "ink",
    )


def landscape(s):
    rng = random.Random(1969)
    # Level service yard and one continuous slope shared by all support legs.
    for band in range(4):
        m = Mesh()
        for x in range(-150 + 75 * band, -75 + 75 * band, 5):
            for y in range(-150, 150, 5):
                m.poly(
                    [
                        (a, b, grade(b))
                        for a, b in [(x, y), (x + 5, y), (x + 5, y + 5), (x, y + 5)]
                    ],
                    "soil",
                    [
                        (u ^ ((x // 5) & 1), v ^ ((y // 5) & 1))
                        for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]
                    ],
                )
        s.add(f"Ground{band}", m)
    m = Mesh()
    for j in range(2):
        ring = []
        for i in range(128):
            a = math.tau * i / 128
            r = rng.uniform(118, 135) + j * 39
            h = 10 + 7 * j + 6 * math.sin(5 * a) + rng.uniform(-3, 5)
            ring.append(
                [
                    (rr * math.cos(a), rr * math.sin(a), z)
                    for rr, z in [
                        (r - 32, -2),
                        (r - 12, h * 0.6),
                        (r, h),
                        (r + 12, h * 0.82),
                        (r + 26, 0),
                    ]
                ]
            )
        for a, b in zip(ring, ring[1:] + ring[:1]):
            for k in range(4):
                m.poly(
                    [a[k], b[k], b[k + 1], a[k + 1]],
                    rng.choice(["rock", "soil", "dark", "soil"]),
                )
    s.add("Rim", m)
    for band in range(3):
        m = Mesh()
        for _ in range(175):
            x, y = rng.uniform(-105, 105), rng.uniform(-53, 90)
            if (
                abs(x) < 18
                and -32 < y < 25
                or -37 < y < 5
                or any(abs(x - u) < 6 and abs(y - v) < 4 for u, v, *_ in D["houses"])
            ):
                continue
            r = rng.uniform(0.1, 1.35)
            pts = [
                (
                    x + r * math.cos(i * 1.257),
                    y + r * 0.7 * math.sin(i * 1.257),
                    grade(y) - 0.2 * r,
                )
                for i in range(5)
            ]
            for i in range(5):
                m.poly(
                    [
                        pts[i - 1],
                        pts[i],
                        (x + 0.25 * r, y - 0.12 * r, grade(y) + r * 0.62),
                    ],
                    rng.choice(["dark", "rock", "rim"]),
                )
        s.add(f"Boulders{band}", m)
    m = Mesh()
    for path in (D["road"], D["spur"]):
        for a, b in zip(path, path[1:]):
            u, v = b[0] - a[0], b[1] - a[1]
            for offset in (-1.12, 1.12):
                x = (a[0] + b[0]) / 2 - offset * v / math.hypot(u, v)
                y = (a[1] + b[1]) / 2 + offset * u / math.hypot(u, v)
                angle = math.degrees(math.atan2(v, u))
                box(
                    m, x, y, 0.012, math.hypot(u, v) - 0.33, 0.42, 0.021, angle, "metal"
                )
    for x, y in D["bays"]:
        for u in (-0.87, 0.87):
            for i in range(29):
                box(
                    m,
                    x + u,
                    y - i * 0.21,
                    0.025,
                    0.29,
                    0.066,
                    0.013,
                    (-1 if i % 2 else 1) * 13,
                    "dark",
                )
    s.add("Ruts", m)
    m = Mesh()
    # Break up the flat apron with fragments outside the operating lanes.
    for _ in range(340):
        x, y = rng.uniform(-30, 30), rng.uniform(-18, 6)
        if (
            abs(x) < 2
            or any(abs(x - u) < 1.23 for u, v in D["bays"])
            or abs(y + 15) < 1.7
        ):
            continue
        r = rng.uniform(0.024, 0.17)
        a = [(x - r, y, -0.01), (x + r, y - r, -0.01), (x + 0.6 * r, y + r, -0.01)]
        for k in range(3):
            m.poly([a[k - 1], a[k], (x, y, r * 0.79)], ["rock", "rim", "dark"][k])
    s.add("Scree", m)
    m = Mesh()
    # Distribution line from the mast bases to the service spine.
    path = [*D["arrays"], (65, 57), (65, 25), (0, 25), (0, 19)]
    for a, b in zip(path, path[1:]):
        steps = math.ceil(math.dist(a, b) / 2)
        for k in range(steps):
            x, y = [u + (v - u) * (k + 0.5) / steps for u, v in zip(a, b)]
            angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            box(
                m,
                x,
                y,
                grade(y) - 0.17,
                math.dist(a, b) / steps - 0.025,
                0.23,
                0.43,
                angle,
                "dark",
            )
            if k % 4 == 1:
                box(m, x, y, grade(y), 0.26, 0.28, 0.32, angle, "gold")
    s.add("Conduit", m)


def habitat(s):
    for j, (x, y) in enumerate(D["core"]):
        m = Mesh()
        z = grade(y)
        shadow(m, x - 0.65, y, z, 3.95, 3.1)
        tube(m, (x, y, z + 1.5), 2.55, 4, 2, "metal", 20)
        tube(m, (x, y, z + 6), 3.25, 6.5, 2, "suit", 24)
        for h in [2.72, 3.1, 6.05, 9.23]:
            tube(m, (x, y, z + h), 3.32, 0.16, 2, "rim", 24)
        tube(m, (x, y, z + 9.58), 2.36, 0.57, 2, "light", 20)
        for i in range(12):
            a = math.tau * i / 12
            block(
                m,
                x + 3.24 * math.cos(a),
                y + 3.24 * math.sin(a),
                z + 2.68,
                0.1,
                0.1,
                6.7,
                "rim",
            )
        for side in (-1, 1):
            block(m, x + side * 1.42, y - 3, z + 2.6, 0.13, 0.18, 6.8, "gold")
            disc(m, x + side, y - 3.25, z + 5, 0.43, 14, "ink")
            disc(m, x + side, y - 3.28, z + 5, 0.31, 14, "glass")
            for i in range(3):
                tube(
                    m,
                    (x + side * (1.4 + i * 0.55), y - 2, z + 1.22),
                    0.24,
                    2.64,
                    2,
                    "light",
                    8,
                )
        block(m, x, y, z + 9.84, 0.11, 0.11, 1.93, "dark")
        s.add(f"Hab{j}", m)
    for i, (x, y, *_) in enumerate(D["houses"]):
        z = grade(y)
        m = Mesh()
        shadow(m, x - 0.34, y, z, 5, 2.52)
        tube(m, (x, y, z + 2.75), 2, 8.9, 0, "suit", 16)
        for u in [-4.28, -2, 2, 4.28]:
            tube(m, (x + u, y, z + 2.75), 2.08, 0.17, 0, "rim", 16)
            for v in [-1.2, 1.2]:
                block(m, x + u, y + v, z - 0.28, 0.19, 0.22, 1.62, "dark")
        for side in (-1, 1):
            tube(m, (x + side * 4.5, y, z + 2.75), 1.35, 0.19, 0, "light")
            tube(m, (x + side * 4.62, y, z + 2.75), 0.9, 0.11, 0, "dark")
        block(m, x, y, z + 4.69, 2.3, 1, 0.42, "light")
        block(
            m,
            x - 2.1,
            y - 2,
            z + 2.72,
            0.57,
            0.11,
            0.78,
            ["gold", "red", "glass"][i % 3],
        )
        lamps = Mesh()
        for u in [-1, 0, 1]:
            disc(m, x + u, y - 2.01, z + 2.8, 0.36, 10, "ink")
            disc(lamps, x + u, y - 2.06, z + 2.8, 0.24, 10, "+lamp")
        s.add(f"Lab{i}", m, L.HOUSES + i)
        s.add(f"Port{i}", lamps, L.WINDOWS + i)
    m = Mesh()
    for x, y, h, length, axis in [(0, 9, 2.25, 16, 0), (0, 10, 2.25, 16, 1)]:
        tube(m, (x, y, h), 1.3, length, axis, "suit", 16)
        for j in range(-7, 8):
            tube(
                m,
                (x + j * (axis == 0), y + j * (axis == 1), h),
                1.36,
                0.14,
                axis,
                "dark",
                12,
                False,
            )
    s.add("Spine", m)


def gantry(s):
    m = Mesh()
    block(m, 0, 2.6, -0.1, 6.35, 4.9, 4.3, "suit")
    for x in [-3.14, -2.7, 2.7, 3.14]:
        block(m, x, 0, 0, 0.19, 0.32, 8.62, "rim")
        for h in [1, 4.2, 6.4, 8.41]:
            block(m, x, -0.01, h, 0.32, 0.42, 0.28, "dark")
    for h in [4.12, 4.7, 8.22, 8.52]:
        block(m, 0, 0.09, h, 6.83, 0.34, 0.17, "light")
    for side in (-1, 1):
        block(m, side * 2.25, -0.23, 0.2, 0.11, 0.12, 7.9, "gold")
        for i in range(15):
            block(m, side * 2.51, -0.19, 0.42 + i * 0.51, 0.47, 0.08, 0.07, "rim")
        block(m, side * 2.3, -0.26, 2, 0.56, 0.18, 0.51, "dark")
        block(m, side * 2.3, -0.37, 2.2, 0.32, 0.07, 0.11, "+green")
    for i in range(6):
        block(m, 0, -0.84 - i * 0.36, 0, 3.65, 0.352, 0.76 - i * 0.12, "rim")
        for sign in (-1, 1):
            block(
                m,
                sign * 1.82,
                -0.84 - i * 0.36,
                0.72 - i * 0.12,
                0.065,
                0.065,
                1.1,
                "gold",
            )
            block(
                m,
                sign * 1.82,
                -0.84 - i * 0.36,
                1.78 - i * 0.12,
                0.1,
                0.37,
                0.08,
                "gold",
            )
    for r, y, key in [(1.64, 0.015, "dark"), (1.5, -0.16, "rim"), (1.25, -0.33, "ink")]:
        tube(m, (0, y, 2.17), r, 0.23, 1, key, 24)
    for i in range(12):
        a = math.tau * i / 12
        disc(m, 1.41 * math.cos(a), -0.32, 2.17 + 1.41 * math.sin(a), 0.067, 7, "light")
    block(m, 0, -0.16, 3.94, 1.85, 0.43, 0.82, "ink")
    s.add("Airlock", m)
    for k in range(2):
        door = Mesh()
        for i in range(13):
            x = (i + 0.5) * 0.09
            h = math.sqrt(1.21**2 - x * x)
            block(door, (-1 if k == 0 else 1) * x, 0, -h, 0.089, 0.09, 2 * h, "light")
        block(
            door, (-1 if k == 0 else 1) * 0.34, -0.07, -0.16, 0.27, 0.09, 0.32, "gold"
        )
        s.models[f"Door{k}"] = (door, (0, -0.54, 2.17), 1)
        hatch = Mesh()
        block(hatch, 0, 0, 0, 0.825, 0.12, 0.71, "rim")
        block(hatch, 0, -0.08, 0.33, 0.73, 0.05, 0.07, "gold")
        s.models[f"Hatch{k}"] = (hatch, (0, -0.49, 4), 1)
    bird = Mesh()
    oval(bird, 0, 0, 0, 0.4, 0.35, 0.32, "dark")
    disc(bird, 0, -0.36, 0.04, 0.22, 12, "glass")
    disc(bird, 0.07, -0.38, 0.09, 0.066, 8, "+ivory")
    block(bird, 0, -0.4, -0.14, 0.29, 0.37, 0.085, "gold")
    s.models["Bird"] = (bird, (0, -0.79, 4.36), L.BIRD)
    lamps = Mesh()
    for x in [-2.38, 2.38]:
        block(lamps, x, -0.48, 3.65, 0.64, 0.24, 0.18, "+lamp")
    for x, y in D["core"]:
        for i in [-1, 1]:
            disc(lamps, x + i, y - 3.33, grade(y) + 5, 0.29, 14, "+lamp")
    s.add("Flood", lamps, L.LAMPS)


def equipment(s):
    for i, (x, y) in enumerate(D["arrays"]):
        z = grade(y)
        m = Mesh()
        tube(m, (x, y, z + 5.3), 0.2, 11.3, 2, "rim", 8)
        tube(m, (x, y, z + 0.55), 1.25, 1.65, 2, "dark", 8)
        for offset in [-1.56, 1.56]:
            block(m, x + offset, y, z + 2.4, 0.12, 0.35, 8.4, "gold")
        for j in range(4):
            block(m, x, y - 0.31, z + 2.5 + j * 2.09, 3.06, 0.18, 2, "solar")
        s.add(f"Array{i}", m)
    m = Mesh()
    for x, y in D["cargo"]:
        block(m, x, y, 0, 3.62, 2.7, 2.3, "metal")
        for u in [-1.3, 1.3]:
            block(m, x + u, y, -0.01, 0.22, 2.82, 2.4, "gold")
    for x, y, h in [(*D["relay"], 9), (-64, -8, 6)]:
        tube(m, (x, y, grade(y) + h * 0.5), 0.36, h + 0.6, 2, "light")
        tube(m, (x, y, grade(y) + 0.45), 1.4, 1.45, 2, "rim")
    s.add("Freight", m)
    m = Mesh()
    for i in range(24):

        def pt(j, r, d):
            a = math.tau * j / 24
            return (
                r * math.cos(a),
                -0.68 * r * math.sin(a) - 0.73 * d,
                0.73 * r * math.sin(a) - 0.68 * d,
            )

        m.poly([pt(i, 2.9, 1.4), pt(i + 1, 2.9, 1.4), (0, 0, 0)], "light")
        m.poly([pt(i + 1, 2.9, 1.4), pt(i, 2.9, 1.4), (0, 0, 0)], "rim")
    tube(m, (0, -1, 0.1), 0.19, 3, 1, "gold")
    x, y = D["relay"]
    s.models["Relay"] = (m, (x, y, grade(y) + 10.9), 1)
    m = Mesh()
    block(m, 1.4, 0, -0.28, 8.1, 0.52, 0.54, "gold")
    block(m, -2.27, 0, -0.5, 1.3, 1.52, 1.2, "dark")
    block(m, 5, 0, -2, 0.08, 0.08, 2, "dark")
    s.models["Boom"] = (m, (-64, -8, 6), 1)
    m = Mesh()
    block(m, 0, 0, -1, 2, 1.45, 1.34, "suit")
    for x in [-0.65, 0.65]:
        block(m, x, 0, -1.03, 0.11, 1.49, 1.43, "gold")
    block(m, 0, 0, 0.32, 0.06, 0.06, 2.94, "dark")
    s.models["Load"] = (m, (-59, -8, 3), 1)


def vehicles(s):
    # Open two-seat utility rover at the western service stand.
    m = Mesh()
    block(m, 0, 0, 0.44, 3.55, 1.79, 0.27, "rim")
    for v in (-0.56, 0.56):
        block(m, -0.33, v, 0.71, 0.61, 0.65, 0.22, "dark")
        block(m, -0.66, v, 0.88, 0.14, 0.62, 0.73, "ink")
        block(m, 0.61, v, 1.14, 0.31, 0.64, 0.23, "metal")
        for u in (-1.25, 0.97):
            tube(m, (u, v * 1.86, 0.46), 0.46, 0.35, 1, "ink", 12)
            tube(m, (u, v * 1.86, 0.46), 0.23, 0.39, 1, "gold", 10)
        for u in (-0.97, 0.82):
            tube(m, (u, v * 1.47, 1.36), 0.047, 1.72, 2, "light", 7)
        block(m, -0.075, v * 1.47, 2.16, 1.86, 0.075, 0.083, "gold")
    for u in (-0.97, 0.82):
        block(m, u, 0, 2.14, 0.09, 1.6, 0.11, "light")
    block(m, -1.47, 0, 0.7, 0.54, 1.52, 0.66, "suit")
    shadow(m, -0.2, 0, 0.01, 2.22, 1.12)
    s.models["Buggy"] = (m, (-14, -4, 0), 1)

    for i, (x, y) in enumerate(D["bays"]):
        m = Mesh()
        shadow(m, -0.17, 0, 0.023, 1.28, 0.91)
        for u in (-0.67, 0.67):
            block(m, u, 0, 0.24, 0.09, 1.4, 0.33, "rim")
            block(m, u, -0.71, 0.34, 0.11, 0.06, 0.26, "gold")
        for j in range(7):
            block(m, (j - 3) * 0.109, -0.684, 0.415, 0.049, 0.06, 0.19, "rim")
        block(m, 0, 0, 0.8, 1.19, 0.86, 0.074, "metal")
        block(m, 0, 0, 0.32, 1.7, 1.32, 0.33, "dark")
        block(m, 0, 0, 0.64, 1.61, 1.13, 0.2, "light")
        for side in (-1, 1):
            block(m, 0.55 * side, -0.69, 0.52, 0.24, 0.075, 0.097, "+lamp")
            wheels = Mesh()
            for u in (-0.87, 0.87):
                tube(wheels, (u, 0, 0), 0.318, 0.305, 0, "ink", 12)
                tube(wheels, (u, 0, 0), 0.19, 0.34, 0, "rim", 10)
                block(wheels, u, 0, -0.17, 0.36, 0.057, 0.34, "gold")
            s.models[f"Axle{i}{int(side > 0)}"] = (
                wheels,
                (x, y + side * 0.55, 0.32),
                1,
            )
        tool = Mesh()
        if i == 0:
            tube(m, (0, 0, 1.14), 0.133, 0.74, 2, "rim")
            block(tool, 0, 0, -0.73, 0.13, 0.13, 0.78, "light")
            block(tool, 0, 0, 0, 0.86, 0.32, 0.32, "light")
            for u in [-0.26, 0.26]:
                disc(tool, u, -0.18, 0.16, 0.116, 10, "+ink")
        if i == 1:
            for u in [-0.63, 0.63]:
                block(m, u, 0, 0.79, 0.12, 0.2, 0.76, "rim")
            tube(tool, (0, 0, 0), 0.44, 1, 0, "gold", 16)
            for u in (-0.52, 0.52):
                tube(tool, (u, 0, 0), 0.55, 0.06, 0, "dark")
                block(tool, u, 0, -0.49, 0.09, 0.09, 0.98, "light")
            block(tool, 0, -0.43, -0.06, 1.05, 0.036, 0.12, "ink")
        if i == 2:
            tube(m, (0, 0, 1.14), 0.195, 0.68, 2, "gold")
            block(tool, 0.46, 0, -0.085, 1.1, 0.2, 0.17, "light")
            tube(tool, (0.95, 0, 0), 0.16, 0.24, 1, "dark")
            block(tool, 1.04, 0, -0.52, 0.13, 0.12, 0.57, "gold")
            for u in [0.93, 1.16]:
                block(tool, u, 0, -0.69, 0.06, 0.09, 0.21, "dark")
        if i == 3:
            block(tool, 0, 0, 0, 1.57, 0.98, 0.1, "rim")
            for u in [-0.54, -0.18, 0.18, 0.54]:
                for v in [-0.23, 0.23]:
                    tube(tool, (u, v, 0.41), 0.16, 0.65, 2, "light", 8)
                    tube(tool, (u, v, 0.74), 0.17, 0.08, 2, "gold", 8)
            for u in [-0.6, 0.6]:
                block(tool, u, 0, -0.52, 0.12, 0.11, 0.52, "rim")
        s.models[f"Cart{i}"] = (m, (x, y, 0), 1)
        s.models[f"Tool{i}"] = (tool, (x, y, [1.6, 1.41, 1.48, 0.85][i]), 1)
    for i, (x, y) in enumerate([(-47, -15), (-81, -16)]):
        m = Mesh()
        shadow(m, -0.18, 0, 0.04, 3.15, 1.64)
        block(m, 0, 0, 0.56, 5, 2.34, 0.46, "dark")
        for j, u in enumerate(L.AXLES):
            axle = Mesh()
            for v in (-1.22, 1.22):
                tube(axle, (0, v, 0), 0.59, 0.47, 1, "ink", 16)
                tube(axle, (0, v, 0), 0.31, 0.52, 1, "rim", 10)
                block(axle, 0, v, -0.27, 0.085, 0.54, 0.54, "gold")
            s.models[f"Wheel{i}{j}"] = (axle, (x + u, y, 0.59), 1)
        if i == 0:
            block(m, -0.32, 0, 1, 4, 2.12, 1.82, "suit")
            block(m, 1.63, 0, 1.21, 1.56, 2.17, 1.32, "light")
            block(m, 1.87, 0, 1.69, 1.19, 2.25, 0.65, "glass")
            for u in [-1.88, -1, -0.12, 0.75]:
                block(m, u, 0, 1, 0.13, 2.22, 1.88, "gold")
            for v in [-0.85, 0.85]:
                block(m, 2.48, v, 1, 0.14, 0.38, 0.18, "+ivory")
            s.models["Cruiser"] = (m, (x, y, 0), 1)
        else:
            block(m, 0, 0, 1, 2.9, 2, 0.81, "gold")
            block(m, 0, 0, 1.82, 2.74, 1.95, 0.13, "solar")
            s.models["Digger"] = (m, (x, y, 0), 1)
            for j, u in enumerate([-3, 3]):
                drum = Mesh()
                tube(drum, (0, 0, 0), 0.65, 2.56, 1, "rim", 10)
                for k in range(5):
                    a = math.tau * k / 5
                    block(
                        drum,
                        0.64 * math.cos(a),
                        0,
                        0.64 * math.sin(a) - 0.07,
                        0.15,
                        2.6,
                        0.14,
                        "gold",
                    )
                s.models[f"Drum{j}"] = (drum, (x + u, y, 0.7), 1)


def crew(s):
    """One aligned bind mesh. The actor carries travel and the skeleton carries the suit."""
    m = Mesh()
    m.joints = {}
    m.weights = []

    def joint(name, pivot, parent=None):
        m.joints[name] = (pivot, parent)

    def own(name, other=None):
        owners = ((name, 1.0),) if other is None else ((name, 0.5), (other, 0.5))
        m.weights.extend([owners] * (len(m.vertices) - len(m.weights)))

    joint("Pelvis", (0, 0, 0.82))
    block(m, 0, 0, 0.765, 0.57, 0.395, 0.18, "suit")
    block(m, 0, 0, 0.887, 0.59, 0.42, 0.068, "dark")
    block(m, 0, -0.222, 0.898, 0.118, 0.04, 0.052, "rim")
    own("Pelvis")
    joint("Chest", (0, 0, 0.925), "Pelvis")
    block(m, 0, 0, 0.93, 0.602, 0.445, 0.473, "suit")
    block(m, 0, 0.319, 0.89, 0.53, 0.292, 0.636, "rim")
    block(m, 0, 0.462, 0.94, 0.46, 0.044, 0.535, "light")
    for j in range(4):
        block(m, 0, 0.489, 1.25 + j * 0.045, 0.33, 0.015, 0.022, "dark")
    block(m, 0, -0.242, 1.11, 0.346, 0.093, 0.207, "dark")
    block(m, 0, -0.291, 1.18, 0.297, 0.018, 0.11, "rim")
    for j, key in enumerate(("+green", "+lamp", "red")):
        block(m, -0.094 + 0.094 * j, -0.305, 1.135, 0.049, 0.015, 0.028, key)
    prism(m, 0, 0, 1.36, 0.295, 0.084, 16, "dark")
    own("Chest")
    joint("Helmet", (0, 0, 1.43), "Chest")
    oval(m, 0, 0, 1.666, 0.337, 0.31, 0.34, "light")
    oval(m, 0, -0.166, 1.675, 0.302, 0.212, 0.248, "ink")
    oval(m, 0, -0.191, 1.683, 0.279, 0.21, 0.218, "glass")
    oval(m, -0.086, -0.382, 1.746, 0.097, 0.012, 0.019, "+steel")
    block(m, 0, -0.215, 1.912, 0.33, 0.135, 0.044, "gold")
    for sign in (-1, 1):
        block(m, sign * 0.322, 0, 1.61, 0.067, 0.139, 0.155, "dark")
    own("Helmet")
    for sign, suffix in ((-1, "L"), (1, "R")):
        x = sign * 0.2
        thigh, shin, boot = [part + suffix for part in ("Thigh", "Shin", "Boot")]
        joint(thigh, (x, 0, 0.82), "Pelvis")
        joint(shin, (x, 0, 0.48), thigh)
        joint(boot, (x, 0, 0.14), shin)
        tube(m, (x, 0, 0.666), 0.141, 0.322, 2, "suit")
        block(m, x, -0.126, 0.616, 0.16, 0.059, 0.12, "light")
        own(thigh)
        oval(m, x, 0, 0.48, 0.135, 0.145, 0.119, "dark")
        own(thigh, shin)
        tube(m, (x, 0, 0.31), 0.13, 0.30, 2, "suit")
        tube(m, (x, 0, 0.415), 0.135, 0.043, 2, "rim")
        tube(m, (x, 0, 0.195), 0.134, 0.056, 2, "dark")
        block(m, x, -0.122, 0.422, 0.16, 0.055, 0.113, "light")
        own(shin)
        block(m, x, -0.061, 0.04, 0.259, 0.412, 0.112, "rim")
        block(m, x, -0.163, 0.136, 0.245, 0.19, 0.037, "light")
        block(m, x, -0.061, 0, 0.27, 0.433, 0.052, "ink")
        own(boot)
        u = sign * 0.408
        upper, fore, glove = [part + suffix for part in ("Arm", "Forearm", "Glove")]
        joint(upper, (u, 0, 1.32), "Chest")
        joint(fore, (u, 0, 1.055), upper)
        joint(glove, (u, 0, 0.823), fore)
        oval(m, u, 0, 1.329, 0.144, 0.151, 0.141, "suit")
        tube(m, (u, 0, 1.206), 0.119, 0.214, 2, "light")
        tube(m, (u, 0, 1.243), 0.126, 0.066, 2, "red")
        own(upper)
        oval(m, u, 0, 1.055, 0.114, 0.121, 0.103, "dark")
        own(upper, fore)
        tube(m, (u, 0, 0.942), 0.117, 0.184, 2, "suit")
        tube(m, (u, 0, 0.85), 0.116, 0.061, 2, "rim")
        own(fore)
        oval(m, u, -0.013, 0.747, 0.099, 0.117, 0.126, "light")
        block(m, u, -0.033, 0.717, 0.18, 0.202, 0.075, "dark")
        own(glove)
    for j, x in enumerate((-14, 14)):
        shade = Mesh()
        shadow(shade, -0.16, 0, -0.024, 0.63, 0.37)
        s.models[f"Shade{j}"] = (shade, (x, 3, 0), 1)
        s.models[f"Suit{j}"] = (m, (x, 3, 0), 1)


def build():
    s = Scene()
    for make in [landscape, habitat, gantry, clock, equipment, vehicles, crew]:
        make(s)
    return s
