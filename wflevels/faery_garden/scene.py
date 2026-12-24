"""Færy Garden meshes. Basic solids and winding follow the Midnight Painters generator."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from math import tau, sin, cos

import layout as L
import costumes
import planting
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
            uv
            or (
                [(0, 0), (1, 0), (1, 1), (0, 1)][: len(pts)]
                if len(pts) <= 4
                else [(0, 0)] * len(pts)
            )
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
    sites: dict = field(default_factory=lambda: {"Spray": []})
    poses: dict = field(default_factory=dict)
    bank_faces: dict = field(default_factory=dict)  # section -> original Garden face IDs
    oak_faces: dict = field(default_factory=dict)  # section -> original OldOak face IDs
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


def botanical(m, x, y, z, radius, species, angle):
    # Study clock.js. Stagger successive whorls by half a petal.
    count, layers, shade, centre = {
        "lotus": (8, 2, "violet", "ivory"),
        "narcissus": (6, 1, "narcissus", "orange"),
        "dahlia": (12, 3, "lemon", "wine"),
        "cream": (6, 3, "coral", "gold"),
    }[species]
    for k in range(layers):
        r = radius * 0.68**k
        for j in range(count):
            a = angle + tau * (j + k * 0.5) / count

            def point(u, v):
                return (
                    x + r * (u * cos(a) + v * sin(a)),
                    y - 0.009 * k - 0.004 * v,
                    z + r * (v * cos(a) - u * sin(a)),
                )

            outline = [
                (0, 0),
                (0.15, 0.24),
                (0.2, 0.45),
                (0.15, 0.74),
                (0, 1),
                (-0.15, 0.74),
                (-0.2, 0.45),
                (-0.15, 0.24),
            ]
            if species == "cream":  # Peony, scalloped outer edge
                outline = [
                    (0, 0),
                    (0.44, 0.3),
                    (0.4, 0.8),
                    (0.2, 0.7),
                    (0, 1),
                    (-0.2, 0.7),
                    (-0.4, 0.8),
                    (-0.44, 0.3),
                ]
            color = "+" + (shade if (j + k) % 2 else species)
            for v, w in zip(outline, outline[1:] + outline[:1]):
                m.poly([point(0, 0.49), point(*v), point(*w)], color)
    disc(m, x, y - 0.009 * layers, z, radius * 0.27, 12, "+" + centre)


def knots(m, x, y, z):
    # W23. Four knots centred at 63 degrees and successive quarter turns.
    for j in range(64):

        def pos(i):
            return (x + 4.2 * sin(tau * i / 64), y - 0.12, z + 4.2 * cos(tau * i / 64))

        limb(m, pos(j), pos(j + 1), 0.044, 0.044, "leaf", 5)
    for j in range(4):
        for offset in (-2, -1, 1, 2, 0):
            u = abs(offset)
            a = math.radians(63 + 90 * j + 11 * offset)
            r = 0.035 * (120 + 2 * u if u else 125)
            size = 0.35 * (1.44 - 0.25 * u if u else 2.05)
            cx, cz = x + r * sin(a), z + r * cos(a)
            for delta, f in [(55, 1.64), (-67, 1.24)]:
                t = a + math.radians(delta)
                m.poly(
                    [
                        (
                            cx + size * (d * sin(t) + w * cos(t)),
                            y - 0.17,
                            cz + size * (d * cos(t) - w * sin(t)),
                        )
                        for d, w in [(0, 0), (0.55, 0.29), (f, 0), (0.55, -0.29)]
                    ],
                    "leaf",
                )
            botanical(
                m,
                cx,
                y - 0.30 + u * 0.04,
                cz,
                size,
                "cream" if u == 1 else "dahlia",
                a * 1.36,
            )


def clock(s):
    m = Mesh()
    x, y, z = D["dial"]
    tube(m, (x, y, z), 1.74, 0.25, 1, "rim", 48)
    disc(m, x, y - 0.17, z, 1.65, 48, "+ink")
    ticks, flowers = Mesh(), Mesh()
    for i in range(12):
        a = math.tau * i / 12
        ticks.poly(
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
        botanical(
            flowers,
            x + 1.43 * sin(a),
            y - 0.23,
            z + 1.43 * cos(a),
            0.10 if i % 3 else 0.165,
            "narcissus" if i % 3 else "lotus",
            a,
        )
    s.add("DialTicks", ticks, 541)
    s.add("DialFlowers", flowers, 540)
    disc(m, x, y - 0.49, z, 0.1, 16, "+ivory")
    s.add("Dial", m)
    for name, h, w, offset in [
        ("Hour", 0.82, 0.12, 0.35),
        ("Minute", 1.24, 0.07, 0.43),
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


def limb(m, a, b, r, q, key, n=5, *, uv=None):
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
        left = (i - 1) % n / n
        right = left + 1 / n
        coords = [uv(left, 1), uv(right, 1), uv(right, 0), uv(left, 0)] if uv else None
        m.poly([lo[i - 1], lo[i], hi[i], hi[i - 1]], key, coords)
    m.poly(hi, key, [uv(0.5, 0)] * n if uv else None)
    m.poly(lo[::-1], key, [uv(0.5, 1)] * n if uv else None)


def poses(s, name, fn, at, cell):
    # Six keyed poses. The director interpolates across the wrap as well.
    frames = [fn(i * math.tau / 6) for i in range(6)]
    s.models[name] = (frames[0], at, cell)
    s.poses[name] = frames


def jewel(m, p, w, d, h, key, n=7, *, uv=None):
    """Three rings and two poles, useful for buds, beads and heads."""
    x, y, z = p

    def ring(k):
        t = k * math.pi / 4
        return [
            (
                x + w * sin(t) * cos(a * tau / n),
                y + d * sin(t) * sin(a * tau / n),
                z + h * cos(t),
            )
            for a in range(n)
        ]

    a, b, c = map(ring, (1, 2, 3))
    for j in range(n):
        # +X is the face. Keep the longitude seam behind the bun.
        left = ((j - 1 + n // 2) % n) / n
        right = left + 1 / n
        mid = (left + right) / 2
        m.poly(
            [(x, y, z + h), a[j - 1], a[j]],
            key,
            [uv(mid, 0), uv(left, 0.25), uv(right, 0.25)] if uv else None,
        )
        for k, (u, v) in enumerate([(a, b), (b, c)], 1):
            top, bottom = k / 4, (k + 1) / 4
            m.poly(
                [u[j - 1], v[j - 1], v[j], u[j]],
                key,
                [uv(left, top), uv(left, bottom), uv(right, bottom), uv(right, top)]
                if uv
                else None,
            )
        m.poly(
            [(x, y, z - h), c[j], c[j - 1]],
            key,
            [uv(mid, 1), uv(right, 0.75), uv(left, 0.75)] if uv else None,
        )


def bloom(m, x, y, z, r, key, front=False):
    def pt(a, length, h):
        u, v = r * length * cos(a), r * length * sin(a)
        return (x + u, y - r * h, z + v) if front else (x + u, y + v, z + r * h)

    for i in range(7):
        a = i * tau / 7
        tip = pt(a, 1, 0.35)
        left, right = pt(a - 0.39, 0.71, 0.14), pt(a + 0.39, 0.71, 0.14)
        mid = pt(a, 0.55, 0.27)
        for u, v in [(left, tip), (tip, right), (right, (x, y, z)), ((x, y, z), left)]:
            m.poly([mid, u, v], key)
    jewel(m, pt(0, 0, 0.23), r * 0.27, r * 0.22, r * 0.24, "gold", 5)


def foliage(m, x, y, z, h, key="leaf"):
    for k in range(7):
        a = k * 2.4
        t = h * (0.8 + 0.25 * sin(k * 8))
        mid = (x + cos(a) * t * 0.47, y + sin(a) * t * 0.47, z + t * 0.53)
        tip = (x + cos(a) * t, y + sin(a) * t, z + t * (0.35 + 0.17 * (k % 4)))
        for v in [-1, 1]:
            edge = (
                mid[0] + v * t * 0.23 * sin(a),
                mid[1] - v * t * 0.23 * cos(a),
                mid[2] - 0.18 * t,
            )
            m.poly([(x, y, z), edge, mid], key)
            m.poly([mid, edge, tip], key if v < 0 else "lime")


def add_sections(scene, charts, source, sections, mailbox):
    """Copy a baked model into independently bounded sections in draw order."""
    original, origin, _ = scene.models[source]
    models = {}
    for name, faces in sections.items():
        mesh = Mesh()
        indices = {}
        layer = {}
        for i in faces:
            for j in original.faces[i]:
                if j not in indices:
                    indices[j] = len(mesh.vertices)
                    mesh.vertices.append(original.vertices[j])
                    mesh.uvs.append(original.uvs[j])
            if i in charts[source]:
                layer[len(mesh.faces)] = charts[source][i]
            mesh.faces.append(tuple(indices[j] for j in original.faces[i]))
            mesh.colors.append(original.colors[i])
        # Recentring each mesh would round common edges differently.
        models[name] = (mesh, origin, mailbox)
        charts[name] = layer
    # Only one layout is visible. Keep both at the source's draw position.
    ordered = {}
    for name, model in scene.models.items():
        ordered[name] = model
        if name == source:
            ordered.update(models)
    scene.models = ordered


def add_alternate_layouts(scene, charts):
    """Add the diagnostic copies only after verifying the original bake."""
    add_sections(scene, charts, "Garden", scene.bank_faces, L.SPLIT_BANKS)
    add_sections(scene, charts, "OldOak", scene.oak_faces, L.SPLIT_OAK)


def bank(s, rng):
    # The pond narrows to the stream under the bridge.
    bed = Mesh()
    # Record face IDs as the original triangles are emitted. Keep the canonical
    # Garden model intact for baking and the default layout.
    def section(name, points, key):
        first = bed.triangles()
        bed.poly(points, key)
        s.bank_faces.setdefault(name, []).extend(range(first, bed.triangles()))

    rows = L.STREAM
    for (y, a, b), (v, c, d) in zip(rows, rows[1:]):
        reach = "South" if y < -5 else "Middle" if y < 14 else "North"
        section("RiverSurface", [(a, y, 0), (b, y, 0), (d, v, 0), (c, v, 0)], "pond")
        for side, u, w in [(-1, a, c), (1, b, d)]:
            face = [
                (u, y, 0),
                (u + side * 0.65, y, 0.45),
                (w + side * 0.65, v, 0.45),
                (w, v, 0),
            ]
            name = "Bank" + ("West" if side < 0 else "East") + reach
            section(name, face if side > 0 else face[::-1], "moss")
            for j in range(10):
                width = 0.65 + j * 10
                pts = [
                    (u + side * width, y, 0.45),
                    (u + side * (width + 10), y, 0.45),
                    (w + side * (width + 10), v, 0.45),
                    (w + side * width, v, 0.45),
                ]
                section(name, pts if side > 0 else pts[::-1], "moss")
    s.add("Garden", bed, L.WHOLE_BANKS)
    for k in range(6):
        m = Mesh()
        for j in range(14):
            x, y = rng.uniform(-95, 95), rng.uniform(35, 70)
            z = rng.uniform(1, 6)
            jewel(
                m,
                (x, y, 0),
                rng.uniform(6, 14),
                10,
                z * 1.8,
                rng.choice(["pine", "sage", "dark", "leaf"]),
                8,
            )
            if abs(x - 9) > 9:
                limb(m, (x, y, z), (x + 0.4, y, z + 6), 0.73, 0.36, "wood")
                jewel(
                    m,
                    (x, y, z + 6),
                    4,
                    4,
                    rng.uniform(3, 6),
                    rng.choice(["leaf", "pine", "dark", "sage", "pink"]),
                )
        s.add(f"Hills{k}", m)
    for i in range(6):
        m = Mesh()
        for j in range(12):
            a = j * tau / 12
            b = a + 0.38
            m.poly(
                [
                    (r * cos(t), r * sin(t), 0)
                    for t, r in [(a, 0.97), (a, 1), (b, 1), (b, 0.97)]
                ],
                "foam",
            )
        s.models[f"Ripple{i}"] = (
            m,
            (1.2 + i * 1.55, -7 + i % 3 * 3, 0.09 + i * 0.003),
            L.WATER,
        )


def house(s, i, x, y, w, kind):
    m, lights = Mesh(), Mesh()
    r = w * 0.43
    prism(m, x, y, 0.22, r, 3.45, 16, "stone")
    # A mushroom cap with a rolled rim, spots on the upper surface.
    colour = ["red", "plum", "rose", "peach"][kind]

    def cap(t, a):
        return (
            x + 1.39 * r * cos(a) * cos(t),
            y + 1.39 * r * sin(a) * cos(t),
            3.68 + 0.84 * r * sin(t),
        )

    for j in range(18):
        a, b = j * tau / 18, (j + 1) * tau / 18
        for k in range(4):
            t, u = k * tau / 16, (k + 1) * tau / 16
            m.poly([cap(t, a), cap(t, b), cap(u, b), cap(u, a)], colour)
        m.poly([cap(0, b), cap(0, a), (x, y, 3.24)], "straw")
        if j % 2 == 0:
            p = cap(0.35 + (j % 3) * 0.33, a)
            jewel(m, p, 0.26, 0.25, 0.12, "cream", 6)
    door(m, x, y - r - 0.04, 0.46, 1)
    for v in [-1, 1]:
        u = x + v * r * 0.63
        f = y - r * 0.86
        disc(m, u, f, 2.16, 0.52, 14, "wood")
        disc(m, u, f - 0.02, 2.16, 0.414, 14, "ink")
        disc(lights, u, f - 0.045, 2.16, 0.4, 14, "+sun")
        block(m, u, f - 0.06, 1.76, 0.064, 0.05, 0.84, "rim")
        block(m, u, f - 0.09, 2.13, 0.85, 0.052, 0.067, "rim")
    if i == 3:
        for part in (m, lights):
            part.vertices = [(u, v, z + L.SHELF) for u, v, z in part.vertices]
        prism(m, x, y, -0.1, r + 1.6, L.SHELF + 0.52, 13, "stone")
        prism(m, x, y, L.SHELF + 0.4, r + 1.65, 0.05, 13, "moss")
    s.add(f"Cap{i}", m, L.HOUSES + i)
    s.add(f"Window{i}", lights, L.WINDOWS + i)


def door(m, x, y, z, r):
    for i, key in enumerate(["umber", "rim", "wood"]):
        w = r * (1 - i * 0.11)
        # Segmented round door over a shallow threshold.
        disc(m, x, y - i * 0.05, z + r, w, 24, key)
    disc(m, x + r * 0.46, y - 0.15, z + r, 0.088 * r, 9, "gold")
    disc(m, x, y - 0.13, z + r * 1.32, 0.25 * r, 14, "+ivory")
    block(m, x, y - 0.18, z + r * 1.07, 0.05 * r, 0.035, 0.5 * r, "brown")
    block(m, x, y - 0.21, z + r * 1.29, 0.49 * r, 0.03, 0.05 * r, "brown")


def oak(s, rng):
    m = Mesh()
    x, y, z = L.DIAL
    prism(m, x, y + 5.9, 0.13, 5.68, 17.7, 18, "oak")
    door(m, x, y - 0.03, 0.45, 2.05)
    roots = m.triangles()
    for j in range(10):
        a = j * tau / 10
        limb(
            m,
            (x, y + 6, 5),
            (x + cos(a) * 9, y + 6 + sin(a) * 7, 0.28),
            3,
            1.1,
            "oak",
            9,
        )
    branches = m.triangles()
    for i in range(9):
        a = i * 2.4
        elbow = (x + 8 * cos(a), y + 6 + 6 * sin(a), 16 + i * 0.61)
        limb(m, (x, y + 5, 13), elbow, 2.8, 1.1, "oak", 8)
        limb(m, elbow, (x + 16 * cos(a), elbow[1], elbow[2] + 3), 1.4, 0.5, "oak", 7)
    # The section order affects which overlapping fragments win depth ties.
    # Keep the measured order and compare the moving route after edits.
    s.oak_faces = {
        "OakBranches": range(branches, m.triangles()),
        "OakRoots": range(roots, branches),
        "OakTrunk": range(roots),
    }
    s.add("OldOak", m, L.WHOLE_OAK)
    for i in range(5):
        m = Mesh()
        for j in range(13):
            a = (i * 13 + j) * 2.4
            r = rng.uniform(6, 17)
            u = x + r * cos(a)
            v = y + 6 + 0.77 * r * sin(a)
            h = rng.uniform(18.7, 25)
            jewel(
                m,
                (u, v, h),
                4.8,
                4,
                3,
                rng.choice(["leaf", "dark", "pink", "lime", "blush"]),
                8,
            )
            s.sites["Spray"].append((u + 1.1 * cos(a), v - 2.65, h - 2.24))
            s.sites["Spray"].append((u - 1.2 * cos(a), v - 3.87, h - 0.36))
        s.add(f"Crown{i}", m)
    clock(s)
    for name, (mesh, at, cell) in list(s.models.items()):
        if name.startswith(("Dial", "Hand", "Labels")):
            mesh.vertices = [tuple(c * 2.1 for c in pt) for pt in mesh.vertices]
            s.models[name] = (
                mesh,
                tuple(o + 2.1 * (a - o) for o, a in zip(L.DIAL, at)),
                cell,
            )
    for i in range(12):
        a = (i + 1) * tau / 12
        m = Mesh()
        bloom(m, 0, 0, 0, 0.65, "+blush", True)
        s.models[f"Hour{i}"] = (
            m,
            (x + 4 * sin(a), y - 0.44, z + 4 * cos(a)),
            L.FLOWER + i,
        )
    m = Mesh()
    for j in range(28):
        a = j * tau / 28
        u = x + 4.19 * cos(a)
        h = z + 4.19 * sin(a)
        foliage(m, u, y - 0.11, h, 0.71)
        bloom(m, u, y - 0.34, h, 0.32, "pink" if j % 2 else "cream", True)
    s.add("Wreath", m, 543)
    m = Mesh()
    knots(m, x, y, z)
    s.add("FourKnots", m, 542)


def brook(s, rng):
    m = Mesh()

    def arch(x, y, offset):
        return (x, y, 3.7 - 0.067 * (x - 7) ** 2 + offset)

    for j in range(16):
        a, b = j * 0.875, (j + 1) * 0.875
        for y in (8, 10):
            m.poly(
                [arch(a, y, -0.84), arch(b, y, -0.84), arch(b, y, 0), arch(a, y, 0)],
                "stone",
            )
            limb(m, arch(a, y, 0.85), arch(b, y, 0.85), 0.078, 0.078, "wood")
            if j % 2 == 0:
                limb(m, arch(a, y, 0), arch(a, y, 0.9), 0.134, 0.103, "stone")
        for z in (0, -0.84):
            m.poly(
                [arch(a, 8, z), arch(b, 8, z), arch(b, 10, z), arch(a, 10, z)], "stone"
            )
    s.add("Bridge", m)
    m = Mesh()
    for i in range(36):
        x = rng.randrange(-4, 5)
        jewel(
            m,
            (7 + x * 2, 20 + rng.uniform(-1, 3), rng.uniform(0, 6)),
            2.6,
            2.3,
            2.8,
            "sage" if i % 3 else "moss",
        )
    for j in range(16):
        x = 4.72 if j % 2 else 10.28
        jewel(
            m,
            (x, 14.7 + j * 0.2, 0.4 + j * 0.5),
            1.26,
            0.94,
            0.88,
            "sage" if j % 3 else "dark",
        )
    for j in range(12):
        jewel(m, (4.8 + j * 0.43, 18.3, 7.86 + 0.1 * sin(j)), 0.57, 0.58, 0.29, "foam")
    for x in range(5, 10):
        m.poly(
            [(x, 14, 0), (x + 1, 14, 0), (x + 1, 18, 8), (x, 18, 8)],
            "stream" if x % 2 else "sky",
        )
        jewel(m, (x, 14, 0.1), 1.11, 0.9, 0.46, "foam")
    s.add("Cascade", m)
    for i in range(4):
        m = Mesh()
        for j in range(5):
            x = i * 0.22 + j - 2.45
            limb(m, (x, 0, 0), (x, 0.58, 1.16), 0.047, 0.02, "pearl", 3)
        s.models[f"Fall{i}"] = (m, (7.1, 14, 0), L.WATER)
    m = Mesh()
    block(m, -2.2, -5, 0.99, 3.3, 1.2, 0.16, "oak")
    for u in (-3.4, -1):
        limb(m, (u, -5, 0.35), (u, -5, 0.97), 0.16, 0.13, "wood")
    for u in (-5, 0):
        limb(m, (u, 2, 0.25), (u, 2, 5.9), 0.12, 0.08, "oak")
    limb(m, (-5, 2, 5.8), (0, 2, 5.8), 0.036, 0.036, "cream")
    # Seedling on the board directly under the cup.
    limb(m, (-1.89, -5.28, 1.15), (-1.89, -5.28, 1.45), 0.114, 0.199, "wood")
    foliage(m, -1.89, -5.28, 1.44, 0.32)
    s.add("Bench", m)
    m = Mesh()
    for i in range(8):
        a = -3.8 + i * 0.3
        b = a + 0.3
        m.poly(
            [
                (x, 2 + d * sin(x * 6), z)
                for x, z, d in [
                    (a, 5.82, 0.07),
                    (b, 5.82, 0.07),
                    (b, 4, 0.24),
                    (a, 4, 0.24),
                ]
            ],
            "ivory",
        )
    s.add("Laundry", m, L.LINEN)
    m = Mesh()
    jewel(m, (0, 0, 0.25), 1.85, 0.92, 0.29, "leaf")
    for i in range(8):
        jewel(
            m,
            ((i % 4 - 1.5) * 0.4, (i // 4 - 0.5) * 0.35, 0.59),
            0.21,
            0.21,
            0.21,
            "rose",
        )
    s.models["Boat"] = (m, (7, -3, 0), 1)
    m = Mesh()
    jewel(m, (0, 0, 0), 0.25, 0.25, 0.47, "+sun")
    s.models["Porch"] = (m, (-6, 4.4, 4.1), L.PORCH)
    for i in range(14):
        m = Mesh()
        jewel(m, (0, 0, 0), 0.068, 0.06, 0.085, "+sun", 5)
        s.models[f"Spark{i}"] = (m, (0, 0, 2), L.FIREFLIES)


def faery(t, i):
    """The local X axis points along the flight path. Pose zero is at rest."""
    m = Mesh()
    dress, wing, hair, style = L.RESIDENTS[i]
    skin = "tan" if i == 1 else "skin"
    # Key five puts down the cup. In flight we interpolate keys one to four.
    pouring = i < 2 and t > 4.9
    fly = 0 if pouring else sin(t / 2)
    beat = 0 if pouring else sin(t)
    hip = (0, 0, 1.03 - 0.12 * fly)
    shoulder = (0.33 * fly, 0, hip[2] + 0.64)
    head = (shoulder[0] + 0.055, 0, shoulder[2] + 0.335)

    def patch(name):
        return costumes.uv(name, i)

    skin_uv = patch(skin)
    wing_uv = patch("wing")
    pearl = patch("pearl")

    def rim_uv(u, v):
        # Share each tiny end ring's UV across all three sides.
        return pearl(0.5, v)

    limb(m, shoulder, head, 0.082, 0.072, skin, uv=skin_uv)
    limb(m, hip, shoulder, 0.144, 0.205, dress, 8, uv=patch("silk"))
    limb(
        m,
        (hip[0] - 0.15 * fly, 0, hip[2] - 0.29),
        hip,
        0.384,
        0.169,
        dress,
        9,
        uv=patch("skirt"),
    )
    limb(m, hip, (0, 0, hip[2] + 0.065), 0.184, 0.18, "gold", uv=patch("gold"))
    jewel(
        m,
        head,
        0.25,
        0.234,
        0.298,
        skin,
        12,
        uv=patch("tan_face" if i == 1 else "face"),
    )
    x, y, z = head
    jewel(m, (x - 0.079, 0, z + 0.115), 0.275, 0.269, 0.26, hair, 8, uv=patch("hair"))
    jewel(m, (x - 0.274, 0, z + 0.294), 0.165, 0.16, 0.164, hair, 8, uv=patch("hair"))
    for v in [-1, 1]:
        limb(
            m,
            (x - 0.06, v * 0.16, z),
            (x - 0.218, v * 0.34, z + 0.16),
            0.084,
            0.01,
            skin,
            uv=skin_uv,
        )
        jewel(
            m,
            (x - 0.055, v * 0.25, z + 0.18),
            0.085,
            0.07,
            0.081,
            wing,
            6,
            uv=patch("flower"),
        )
        knee = (0.058 - 0.34 * fly, v * 0.136, 0.54 + 0.12 * fly + v * 0.092 * beat)
        ankle = (-0.048 - 0.69 * fly, v * 0.15, 0.105 + 0.28 * fly + v * 0.109 * beat)
        limb(m, (0, v * 0.075, hip[2] - 0.065), knee, 0.098, 0.079, skin, uv=skin_uv)
        limb(m, knee, ankle, 0.079, 0.046, skin, uv=skin_uv)
        limb(
            m,
            ankle,
            (ankle[0] + 0.182, v * 0.15, ankle[2] - 0.05),
            0.079,
            0.05,
            dress,
            uv=patch("silk"),
        )
        elbow = (0.245 + 0.11 * fly, v * 0.242, 1.326 + 0.065 * beat)
        hand = (0.58 + fly * 0.04, v * 0.139, 1.38 + fly * 0.09)
        if pouring:
            hand = (0.19 if i == 1 else 0.09, v * 0.139, 0.93)
            elbow = (0.07, v * 0.24, 1.24)
        limb(
            m,
            (shoulder[0], v * 0.152, shoulder[2]),
            elbow,
            0.074,
            0.058,
            skin,
            uv=skin_uv,
        )
        limb(m, elbow, hand, 0.063, 0.049, skin, uv=skin_uv)
        jewel(m, hand, 0.07, 0.069, 0.064, skin, 6, uv=skin_uv)
        # Two veined wing lobes per side with delayed recovery of the tips.
        for k in (0, 1):
            base = (shoulder[0] - 0.125, v * 0.095, shoulder[2] - 0.11 * k)

            def pt(a):
                length = (1.55 + 0.15 * (style % 3)) if not k else 1.14
                spread = length * (1 - cos(a)) * 0.5
                cross = sin(a) * (0.29 + 0.03 * style)
                angle = 0.23 + 0.99 * fly + 0.45 * beat
                return (
                    base[0] - spread * (0.91 - 0.5 * fly + 0.21 * k) - cross * 0.5,
                    base[1] + v * (spread * sin(angle) + cross * 0.2),
                    base[2] + spread * (cos(angle) + 0.37 - k * 0.94) + cross,
                )

            angles = [(j + 0.04) * tau / 12 for j in range(12)]
            ring = [pt(a) for a in angles]
            coords = [wing_uv(0.5 - 0.5 * cos(a), 0.5 - 0.5 * sin(a)) for a in angles]
            for j, b in enumerate(ring):
                a = ring[j - 1]
                m.poly(
                    [base, a, b],
                    "membrane",
                    [wing_uv(0, 0.5), coords[j - 1], coords[j]],
                )
                limb(m, a, b, 0.018, 0.016, "ivory", 3, uv=rim_uv)
    return m


def prop(i):
    m = Mesh()
    if i == 0:
        limb(m, (0, 0, -0.153), (0, 0, 0.09), 0.13, 0.231, "rim", 10)
        jewel(m, (0, 0, 0.132), 0.16, 0.16, 0.13, "sky")
    if i == 1:
        limb(m, (0, 0, 0.12), (0, 0, -0.55), 0.034, 0.04, "wood")
        jewel(m, (0, 0, -0.56), 0.145, 0.041, 0.249, "sage")
    if i == 2:
        limb(m, (0, 0, -0.42), (0, 0, -0.14), 0.28, 0.43, "rim", 10)
        for a in [-1, 1]:
            limb(m, (0, 0, 0), (0, a * 0.36, -0.14), 0.021, 0.019, "wood")
            jewel(m, (0, 0.14 * a, -0.134), 0.193, 0.15, 0.134, "ivory")
    if i == 3:
        block(m, 0, 0, -0.68, 0.065, 1.18, 0.75, "blush")
    if i == L.LANTERN_KEEPER:
        limb(m, (0, 0, 0), (0, 0, -0.28), 0.032, 0.026, "wood")
        prism(m, 0, 0, -0.74, 0.192, 0.45, 6, "+sun")
        for z in (-0.79, -0.305):
            prism(m, 0, 0, z, 0.244, 0.07, 6, "rim")
        for j in range(4):
            x, y = 0.167 * cos(j * tau / 4), 0.167 * sin(j * tau / 4)
            limb(m, (x, y, -0.73), (x, y, -0.3), 0.023, 0.023, "wood")
    return m


def prototype(name, variant=0):
    m = Mesh()
    if name == "Bell":
        for j in range(9):
            a = j * 2.4
            z = 4.3 - j * 0.29
            v = (0.43 * cos(a), 0.43 * sin(a), z - 0.42)
            limb(m, (0, 0, z), v, 0.145, 0.32, "pink", 8)
            jewel(m, (v[0], v[1], v[2] - 0.09), 0.17, 0.16, 0.13, "gold", 5)
        limb(m, (0, 0, 0), (0, 0, 4.3), 0.099, 0.049, "leaf")
        foliage(m, 0, 0, 0, 0.75)
    elif name == "Lily":
        bloom(m, 0, 0, 0.07, 0.39, "pink")
        bloom(m, 0, 0, 0.13, 0.26, "pink")
        prism(m, 0, 0, 0, 0.47, 0.055, 11, "leaf")
    elif name == "Spray":
        rng = random.Random(514 + variant)
        for j in range(5):
            a = j * 2.4 + variant
            r = 0.53 * j**0.5
            bloom(
                m,
                r * cos(a),
                -0.14 * cos(j),
                r * sin(a),
                rng.uniform(0.33, 0.56),
                "pink",
                True,
            )
    elif name == "River":
        m = prototype("Bell")
        m.vertices = [tuple(c * 0.48 for c in v) for v in m.vertices]
    else:
        for i, u in enumerate([0] if name == "Meadow" else [-0.35, 0, 0.35]):
            z = 1.12 - 0.2 * i if name == "Meadow" else (0.68, 1.16, 0.84)[i]
            bloom(m, u, 0, z, 0.50 if name == "Meadow" else 0.34, "pink", i != 1)
            limb(m, (u, 0, 0), (u, 0, z), 0.036, 0.025, "dark", 4)
        foliage(m, 0, 0, 0, 0.49 if name == "Meadow" else 0.74)
    assert m.colors[0] == "pink"
    return m


def build(beds=None):
    s = Scene()
    rng = random.Random(121)
    bank(s, rng)
    for i, site in enumerate(L.SITES):
        house(s, i, *site)
    oak(s, rng)
    brook(s, rng)
    for i in range(len(L.RESIDENTS)):
        poses(s, f"Faery{i}", lambda t: faery(t, i), (0, 0, 2), L.RESIDENT + i)
        s.models[f"Tool{i}"] = (prop(i), (0, 0, 2), L.TOOL + i)
    s.sites.update(planting.beds() if beds is None else beds)
    for name, _, count, _, _, base in planting.FAMILIES:
        variants = [prototype(name, j) for j in range(5 if name == "Spray" else 1)]
        sites = s.sites[name]
        if name == "Spray":
            sites[:] = sites[::4] + sites[1::4] + sites[2::4] + sites[3::4]
        assert len(sites) == count
        for i, at in enumerate(sites):
            mesh = variants[i % len(variants)]
            if len(at) == 2:
                at = (*at, 0.025 if name == "Lily" else 0.45)
            s.models[f"{name}{i}"] = (mesh, at, base + i)
    return s
