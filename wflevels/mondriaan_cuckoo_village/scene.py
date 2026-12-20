"""Pier Boogie meshes. Basic solids and winding follow the Midnight Painters generator."""

from __future__ import annotations

from dataclasses import dataclass, field
import math

import layout as L
import zfight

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


import dial_numerals as dn

SWATCHES = "ivory stone sea red gold blue ink sand brown".split()


def block(m, x, y, z, w, d, h, color):
    """Boxes specified at their base, including the underside of moving pieces."""
    box(m, x, y, z, w, d, h, 0, color)
    m.poly(
        [
            (x + a * w / 2, y + b * d / 2, z)
            for a, b in [(-1, -1), (-1, 1), (1, 1), (1, -1)]
        ],
        color,
    )


def coast(s):
    land = Mesh()
    land.poly(
        [(-82, -82, -0.3), (82, -82, -0.3), (82, 82, -0.3), (-82, 82, -0.3)], "sea"
    )
    block(land, 0, 3, -0.51, 46, 12, 0.82, "stone")
    glints = Mesh()
    for side in [-1, 1]:
        block(land, side * 15, -7.5, -0.51, 15, 9, 0.82, "stone")
        block(land, side * 7.56, -7.5, 0.31, 0.12, 9, 0.08, "ink")
        for i in range(10):
            x, y = side * (3.5 + 1.35 * (i % 3)), -5 - i * 1.15
            block(land, x, y, -0.4, 0.1, 0.1, 0.9, "ink")
            # Recess the crossbar on both sides of the post.
            block(land, x, y, 0.15, 1.2, 0.06, 0.08, "ink")
            glints.poly(
                [
                    (x + a, y + b, -0.263)
                    for a, b in [
                        (-0.52, -0.54),
                        (0.87, -0.54),
                        (0.87, -0.43),
                        (-0.52, -0.43),
                    ]
                ],
                "+ivory",
            )
    s.models["Glints"] = (glints, (0, 0, 0), L.GLINTS)
    for i in range(14):
        y = -4.53 - i
        block(
            land,
            0,
            y,
            0.14,
            1.78,
            0.99,
            0.29,
            "red" if i in (1, 7, 12) else "blue" if i in (3, 10) else "gold",
        )
        if i % 2 == 0:
            for x in [-0.73, 0.73]:
                block(land, x, y, -0.46, 0.13, 0.13, 0.6, "ink")
    pulse = Mesh()
    block(pulse, 0, 0, 0.47, 1.65, 0.58, 0.04, "+ivory")
    s.models["Pulse"] = (pulse, (0, -17, 0), L.PULSE)
    s.add("Coast", land)
    for i, (x, y, w, d, h, angle, kind) in enumerate(D["houses"]):
        wall, lights = Mesh(), Mesh()
        accent = ["blue", "ink", "red", "ink", "ink"][i % 5]
        block(wall, x, y, 0.31, w, d, h, "ivory")
        block(wall, x, y, h + 0.31, w + 0.12, d + 0.12, 0.14, "ink")
        if kind != "shed":
            block(
                wall,
                x - 0.43,
                y,
                h + 0.45,
                1.4,
                1.5,
                0.66,
                "stone" if i % 5 else "gold",
            )
        block(wall, x - 0.65, y - d / 2 - 0.04, 0.42, 0.72, 0.08, 1.52, accent)
        block(wall, x - 0.43, y - d / 2 - 0.11, 1.03, 0.08, 0.07, 0.08, "gold")
        side = 1 if x < 0 else -1
        for m, offset, color in [(wall, 0.04, "ink"), (lights, 0.1, "+gold")]:
            a = 0.12 if m is lights else 0
            block(
                m,
                x + 0.58,
                y - d / 2 - offset,
                1.25 + a,
                0.91 - 2 * a,
                0.06,
                0.72 - 2 * a,
                color,
            )
            block(
                m,
                x + side * (w / 2 + offset),
                y,
                1.2 + a,
                0.06,
                1.35 - 2 * a,
                0.72 - 2 * a,
                color,
            )
            block(
                m,
                x,
                y + d / 2 + offset,
                1.24 + a,
                1.5 - 2 * a,
                0.06,
                0.7 - 2 * a,
                color,
            )
        # Narrow glazing bars and a high ribbon of windows in the deeper streets.
        for dx in (-0.23, 0.23):
            block(
                wall, x + side * (w / 2 + 0.16), y + dx, 1.22, 0.05, 0.045, 0.69, "ink"
            )
        block(wall, x + 0.58, y - d / 2 - 0.16, 1.26, 0.045, 0.04, 0.69, "ink")
        block(wall, x, y + d / 2 + 0.16, 1.24, 0.055, 0.045, 0.68, "ink")
        if h > 2.8:
            for sign in (-1, 1):
                block(
                    wall,
                    x,
                    y + sign * (d / 2 + 0.04),
                    h - 0.47,
                    2.36,
                    0.07,
                    0.45,
                    "ink",
                )
                for k in range(4):
                    block(
                        wall,
                        x - 0.85 + 0.565 * k,
                        y + sign * (d / 2 + 0.1),
                        h - 0.42,
                        0.47,
                        0.07,
                        0.35,
                        "sea" if k != i % 4 else accent,
                    )
        if kind == "loft":
            block(wall, x + 0.83, y + 0.75, h + 0.45, 0.33, 0.38, 0.83, "ivory")
            block(wall, x + 0.83, y + 0.75, h + 1.28, 0.4, 0.45, 0.11, "ink")
        # Shallow portico, stepped sill and accent overhang.
        block(wall, x - 0.65, y - d / 2 - 0.21, 0.32, 0.96, 0.41, 0.1, "sand")
        block(wall, x - 0.65, y - d / 2 - 0.21, 1.98, 1.01, 0.43, 0.1, accent)
        s.add(f"House{i}", wall, L.HOUSES + i)
        s.add(f"Window{i}", lights, L.WINDOWS + i)
        if i < 4:
            cap = Mesh()
            block(cap, x + 0.82, y, h + 0.45, 0.62, 0.63, 0.54, "red")
            s.add(f"Birthday{i}", cap, L.BIRTHDAY + i)


def tower(s):
    m = Mesh()
    block(m, 0, 1.9, 0.31, 4, 3.8, 8.74, "ivory")
    block(m, -2.5, 1.65, 0.31, 1, 3.1, 6.37, "blue")
    block(m, 3.35, 1.75, 0.31, 2.7, 3.4, 4.89, "red")
    block(m, 0, 1.3, 9.05, 1.68, 1.8, 1.5, "+gold")
    for x in [-0.81, 0, 0.81]:
        for y in [0.35, 2.25]:
            block(m, x, y, 9.05, 0.075, 0.1, 1.5, "ink")
    block(m, 0, 1.3, 10.55, 2, 2.15, 0.13, "ink")
    block(m, 0, 1.3, 10.68, 0.08, 0.08, 0.39, "ink")
    block(m, 0, -1.94, 0.25, 12.4, 4.18, 0.2, "ink")
    # Continue the yellow pier as a syncopated inlay across the lip.
    for i in range(40):
        c = {
            2: "blue",
            6: "red",
            7: "ivory",
            13: "blue",
            18: "red",
            23: "ivory",
            29: "red",
            33: "blue",
            38: "red",
        }.get(i, "gold")
        block(m, -5.85 + i * 0.3, -3.85, 0.45, 0.295, 0.25, 0.043, "+" + c)
    # The back of the lantern is a separate composition facing the inland street.
    for x, z, w, h, color in [
        # Split the crossbar at the edges of both vertical strips.
        (-1.52, 5.1, 0.96, 0.12, "ink"),
        (0.1275, 5.1, 2.095, 0.12, "ink"),
        (1.6425, 5.1, 0.715, 0.12, "ink"),
        (-0.98, 4.68, 0.12, 8.73, "ink"),
        (1.23, 6.75, 0.11, 4.55, "ink"),
        (0.12, 7.35, 2.08, 3.37, "gold"),
        (1.65, 2.74, 0.69, 4.44, "blue"),
        (-1.52, 1.4, 0.88, 2.08, "red"),
    ]:
        block(m, x, 3.84, z - h / 2, w, 0.08, h, color)
    for j in range(5):
        block(m, 0.06, 3.84, 1.12 + j * 0.69, 1.66, 0.08, 0.27, "ink")
        block(m, -2.45, 3.25, 1.18 + j * 0.97, 0.67, 0.08, 0.29, "ivory")
    for x, z, w, h, col in [
        (-1.86, 3.55, 0.09, 5.5, "ink"),
        # The yellow panel ends at the lintel, which fits between the uprights.
        (-1.3, 7.36, 0.94, 1.55, "gold"),
        (1.84, 3.54, 0.1, 5.51, "ink"),
        (-0.0125, 8.91, 3.605, 0.07, "ink"),
    ]:
        block(m, x, -0.055, z, w, 0.08, h, col)
    for y in (0.21, 2.7):
        block(m, 4.74, y, 0.32, 0.08, 0.105, 4.85, "ink")
    for j in range(3):
        block(m, 4.74, 1.48, 1.05 + j * 1.35, 0.08, 2.07, 0.43, "ivory")
    for x in [-6, -3, 0, 3, 6]:
        block(m, x, -0.58, 0.45, 0.13, 1.18, 2.92, "ink")
        block(m, x, -3.8, -0.4, 0.2, 0.2, 0.65, "ink")
    for i, (x, _, _) in enumerate(D["marks"]):
        block(m, x, -0.09, 0.45, 2.87, 0.13, 2.92, "+ink" if i % 2 else "+ivory")
    block(m, 0, -0.58, 3.37, 12.2, 1.18, 0.14, "stone")
    block(m, 0, -0.5, 7.10, 1.7, 1, 0.05, "ink")
    block(m, 0, -0.085, 7.94 - 0.79, 1.65, 0.16, 1.58, "ink")
    for side in [-1, 1]:
        door = Mesh()
        block(door, 0, -0.26, 7.15, 0.82, 0.11, 1.58, "blue")
        block(door, -side * 0.28, -0.34, 7.9, 0.08, 0.07, 0.1, "gold")
        s.models["Hatch" + str(int(side > 0))] = (door, (side * 0.41, 0, 0), 1)
    s.add("Tower", m)
    bird = Mesh()
    oval(bird, 0, 0, 0, 0.56, 0.29, 0.3, "+face")
    oval(bird, -0.09, -0.17, 0.07, 0.48, 0.17, 0.21, "+black")
    oval(bird, 0.31, 0, 0.31, 0.265, 0.24, 0.23, "+black")
    disc(bird, 0.35, -0.245, 0.34, 0.06, 10, "+face")
    disc(bird, 0.36, -0.277, 0.34, 0.03, 10, "+black")
    for x in (-0.16, 0.11):
        block(bird, x, 0, -0.48, 0.055, 0.07, 0.29, "+gold")
    for j in range(5):
        block(
            bird,
            0.59 + j * 0.105,
            0,
            0.21 + 0.006 * j,
            0.107,
            0.14 - j * 0.02,
            0.1 - 0.014 * j,
            "+red" if j < 2 else "+gold",
        )
    jaw = Mesh()
    block(jaw, 0.23, 0, -0.045, 0.48, 0.098, 0.046, "+red")
    s.models["Bill"] = (jaw, (0.53, -0.85, 7.93), L.BIRD)
    s.models["Bird"] = (bird, (0, -0.85, 7.72), L.BIRD)


def clock(s):
    m = Mesh()
    x, y, z = D["dial"]
    block(m, x, y, z - 1.57, 3.14, 0.27, 3.14, "+black")
    block(m, x, y - 0.17, z - 1.5, 3, 0.065, 3, "+face")
    for i in range(12):
        a = math.tau * i / 12
        m.poly(
            [
                (x + r * math.sin(a + t), y - 0.24, z + r * math.cos(a + t))
                for r, t in [
                    (1.19, -0.026),
                    (1.19, 0.026),
                    (1.40, 0.026),
                    (1.40, -0.026),
                ]
            ],
            "+black",
        )
    disc(m, x, y - 0.49, z, 0.1, 16, "+black")
    s.add("Dial", m)
    for name, h, w, offset in [
        ("Hour", 0.67, 0.12, 0.35),
        ("Minute", 1.09, 0.07, 0.43),
    ]:
        hand = Mesh()
        block(hand, 0, 0, -0.11, w, 0.04, h + 0.11, "+black")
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
                    "+black",
                )
        s.add(f"Labels{cell}", ring, cell)


def cast(s):
    for i, (x, _, _) in enumerate(D["marks"]):
        m = Mesh()
        jacket = ["+blue", "+ivory", "+red", "+gold"][i]
        block(m, 0, 0, 1.04, 0.54, 0.4, 0.74, jacket)
        block(m, 0, 0, 1.11, 0.56, 0.43, 0.09, "+ink")
        for z in [1.32, 1.52, 1.68]:
            disc(m, 0, -0.23, z, 0.034, 8, "+ink")
        oval(m, 0, 0, 2.04, 0.25, 0.23, 0.27, "sand")
        for sign in [-1, 1]:
            disc(m, 0.085 * sign, -0.224, 2.08, 0.023, 8, "+ink")
        prism(m, 0, 0, 2.24, 0.32, 0.06, 12, "+ink" if i % 2 == 0 else "+ivory")
        prism(m, 0, 0, 2.3, 0.22, 0.13, 12, jacket)
        s.models[f"Keeper{i}"] = (m, (x, -0.88, 0), 1)
        for j, sign in enumerate([-1, 1]):
            leg = Mesh()
            block(leg, 0.155 * sign, 0, -0.51, 0.2, 0.21, 0.56, "+sand")
            block(leg, 0.155 * sign, -0.045, -0.6, 0.235, 0.34, 0.14, "+brown")
            s.models[f"Leg{i}{j}"] = (leg, (x, -0.88, 1.05), 1)
            arm = Mesh()
            block(arm, sign * 0.36, -0.12, -0.53, 0.155, 0.23, 0.56, jacket)
            oval(arm, sign * 0.36, -0.13, -0.52, 0.114, 0.125, 0.125, "+sand")
            if i == 3:
                block(arm, sign * 0.36, -0.13, -1.04, 0.106, 0.109, 0.62, "+ivory")
            s.models[f"Arm{i}{j}"] = (arm, (x, -0.88, 1.68), 1)
        if i != 3:
            prop = Mesh()
            if i == 0:
                block(prop, -0.36, 0, -0.23, 0.37, 0.13, 1.24, "+red")
            if i == 1:
                block(prop, 0, 0, -0.14, 1.67, 0.14, 0.28, "+gold")
            if i == 2:
                block(prop, 0, 0, -0.33, 0.76, 0.13, 0.76, "+blue")
            s.models[f"Signal{i}"] = (prop, (x, -1.27, 1.13), 1)


def build():
    s = Scene()
    for part in (coast, tower, clock, cast):
        part(s)
    # Check a single pose. The animated figures, hands and alternative
    # numeral rings use local pivots and are positioned by the director.
    zfight.check_scene(
        (name, mesh, origin)
        for name, (mesh, origin, _) in s.models.items()
        if name.startswith(("House", "Window", "Birthday", "Hatch"))
        or name in {"Coast", "Glints", "Pulse", "Tower", "Dial"}
    )
    return s
