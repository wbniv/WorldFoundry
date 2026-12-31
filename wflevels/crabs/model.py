"""Faceted, vertex-lit shoreline models. All measurements are in level coordinates."""

from math import cos, sin, tau
from random import Random

from mathutils import Vector


def rgb(hexcode, gain=1):
    return tuple(min(1, int(hexcode[i : i + 2], 16) * gain / 255) for i in (0, 2, 4))


class Mesh:
    def __init__(self):
        self.points, self.faces, self.colours = [], [], []
        self.weights, self.joints, self.waves, self.morph = [], {}, [], []
        self.current = "root"
        self.wave = (0, 0)
        self.feed = 0

    def vertex(self, p, c):
        self.points.append(tuple(p))
        self.colours.append(c)
        self.weights.append(self.current)
        self.waves.append(self.wave)
        self.morph.append(self.feed)
        return len(self.points) - 1

    def link(self, start, n):
        for i in range(n):
            a, b = start + i, start + (i + 1) % n
            self.faces.append((a - n, b - n, b, a))

    def ball(self, p, r, c, n=9, m=5):
        # Single vertices at the poles avoid tiny perforations and redundant triangles.
        x, y, h = p
        bottom = self.vertex((x, y, h - r[2]), rgb(c, 0.46))
        for j in range(1, m):
            z = sin((j / m - 0.5) * tau / 2)
            rr = cos((j / m - 0.5) * tau / 2)
            start = len(self.points)
            for i in range(n):
                t = i * tau / n
                v = (cos(t) * rr, sin(t) * rr, z)
                self.vertex(
                    [a + b * d for a, b, d in zip(p, r, v)],
                    rgb(c, 0.74 + 0.28 * z - 0.19 * v[0] - 0.10 * v[1]),
                )
            if j > 1:
                self.link(start, n)
        top = self.vertex((x, y, h + r[2]), rgb(c, 1.02))
        for i in range(n):
            k = (i + 1) % n
            self.faces.append((bottom, bottom + 1 + k, bottom + 1 + i))
            self.faces.append((top, top - n + i, top - n + k))

    def rod(self, a, b, r, t, c, n=6):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.cross(Vector((0, 0, 1) if abs(axis.z) < 0.95 else (1, 0, 0))).normalized()
        v = axis.cross(u)
        for p, w in ((a, r), (b, t)):
            start = len(self.points)
            for i in range(n):
                normal = u * cos(tau * i / n) + v * sin(tau * i / n)
                self.vertex(
                    p + w * normal, rgb(c, 0.78 + 0.26 * normal.z - 0.19 * normal.x - 0.08 * normal.y)
                )
        self.link(start, n)
        self.faces.append(tuple(range(start, start + n)))
        self.faces.append(tuple(reversed(range(start - n, start))))

    def joint(self, name, p, parent="root"):
        self.joints[name] = (p, parent)
        self.current = name

    def blade(self, p, length, width, lean, c, wave=False):
        for i in range(6):
            t = i / 5
            w = width * (0.15 + sin(t * 3.14))
            start = len(self.points)
            if wave:
                self.wave = (0.09 * t * t, t * 0.28 + p[1])
            for j in (-1, 0, 1):
                self.vertex(
                    (
                        p[0] + lean * t + length * 0.085 * sin(t * 6) + w * j,
                        p[1] + 0.14 * t - 0.03 * (1 - abs(j)),
                        p[2] + length * t,
                    ),
                    rgb(c, 0.56 + 0.5 * t - 0.12 * j),
                )
            if i:
                for a in (start, start + 1):
                    self.faces.append((a - 3, a - 2, a + 1, a))
        self.wave = (0, 0)


# Shell, leg, underside and accent colours.
PALETTE = {
    "Fiddler": ("8c4430", "c16538", "efb65b", "fff1a2"),
    "Female": ("a35736", "c17142", "ffbf73", "ffd17c"),
    "Ghost": ("ffda90", "fff2be", "cc7931", "fff6ce"),
    "Bubbler": ("e9ae62", "96c9d2", "634238", "ffda92"),
    "Blue": ("429791", "168bd8", "56cfff", "3588e5"),
    "Spider": ("ed6232", "ff7439", "ffcf93", "ffe6b3"),
    "Decorator": ("8d7c47", "be884a", "d7ce8b", "fcdd96"),
    "Red": ("e72d23", "f83d26", "94162e", "ff5035"),
}


def crab(kind, size, *, mesh_factory=Mesh):
    body, leg, trim, claw = PALETTE[kind]
    m = mesh_factory()
    m.joint("root", (0, 0, 0), None)
    spider = kind == "Spider"
    blue = kind == "Blue"
    rx = 0.36 if spider else 0.67 if blue else 0.51
    z = 0.65 if spider else 0.34
    # Low contact shade under the carapace. Leave the swimming crab free to lift off the bed.
    if not blue:
        soil = {
            "Ghost": "e7b779",
            "Red": "9b8b48",
            "Fiddler": "a8714b",
            "Female": "a8714b",
            "Bubbler": "dfac6d",
            "Spider": "217e88",
            "Decorator": "217e88",
        }[kind]
        shadow_z = -0.018 / size if kind in ("Spider", "Decorator") else 0.007
        for j, fade in enumerate((0.22, 0.40, 0.68, 1.14)):
            start = len(m.points)
            for i in range(16):
                a = tau * i / 16
                w = (0.015, 0.49, 0.76, 1.0)[j] * (1.08 if spider else 0.82)
                m.vertex((0.04 + cos(a) * w, 0.04 + sin(a) * w * 0.78, shadow_z), rgb(soil, fade))
            if j:
                m.link(start, 16)
    # Taper the front of the spider and decorator shells. Give the swimmer
    # a lower, wider carapace with projecting lateral spines.
    shell_start = len(m.points)
    m.ball((0, 0, z), (rx, 0.42, 0.26), body, 16, 8)
    if spider or kind == "Decorator":
        for i in range(shell_start, len(m.points)):
            x, y, h = m.points[i]
            m.points[i] = (x * (0.95 + 0.55 * y), y, h)
    m.ball((0, -0.24, z - 0.07), (rx * 0.85, 0.21, 0.19), trim, 12)
    rng = Random(25)
    for i in range(18 if kind != "Red" else 5):
        x, y = rng.uniform(-0.69, 0.69), rng.uniform(-0.58, 0.58)
        r = rng.uniform(0.013, 0.04)
        m.ball(
            (rx * x, 0.42 * y, z + 0.26 * (1 - x * x - y * y) ** 0.5),
            (r, r, 0.013 if not spider else 0.045),
            trim,
            5,
            3,
        )
    if kind in ("Female", "Fiddler"):
        m.ball((0, -0.245, z + 0.184), (0.31, 0.085, 0.04), "178ed2")
    if kind == "Decorator":
        for i in range(16):
            m.blade(
                (rng.uniform(-0.3, 0.3), rng.uniform(-0.25, 0.25), 0.52),
                rng.uniform(0.25, 0.61),
                0.065,
                rng.uniform(-0.32, 0.32),
                rng.choice(["67af36", "c8d533", "32b68c", "da5642"]),
                True,
            )
    for sign, key in [(-1, "l"), (1, "r")]:
        if blue:
            # Each side ends at a moving finger. Shell spines belong to the
            # carapace even when the opposite claw was built just before them.
            m.current = "root"
            spine_start = len(m.points)
            for j in range(7):
                m.rod(
                    (sign * 0.51, -0.27 + j * 0.06, z),
                    (sign * (0.65 + j * 0.035), -0.26 + j * 0.07, z + 0.04),
                    0.09,
                    0.005,
                    body,
                )
            assert set(m.weights[spine_start:]) == {"root"}, f"{key} shell spines must be rigid"
        ex = sign * (0.12 if kind in ("Female", "Fiddler") else rx * 0.52)
        base = (ex, -0.30, z + 0.06)
        eye = (ex, -0.405, z + (0.37 if kind == "Ghost" else 0.24))
        m.joint(key + "eye", base)
        m.rod(base, eye, 0.038, 0.051, leg)
        m.ball(eye, (0.075, 0.064, 0.105), "16202c", 9)
        m.ball((ex - 0.024, -0.45, eye[2] + 0.054), (0.025, 0.024, 0.026), "ffffff", 6, 4)
        m.current = "root"
        m.feed = 0.048
        m.ball((sign * 0.047, -0.445, z - 0.018), (0.042, 0.04, 0.056), "602532", 7, 4)
        m.feed = 0
        for i in range(4):
            hip = (sign * rx * 0.7, -0.21 + i * 0.14, z)
            reach = (1.13, 1.24, 1.18, 0.94)[i] * (1.86 if spider else 1)
            bend = (-0.41, -0.09, 0.27, 0.57)[i] * (1.65 if spider else 1)
            knee = (sign * reach * 0.76, bend, z + (0.48 if spider else 0.19))
            foot = (sign * reach, bend * 1.4, 0.017)
            a = key + str(i)
            m.joint(a, hip)
            m.rod(hip, knee, 0.091, 0.057, leg)
            if spider:
                for t in (0.32, 0.52, 0.77):
                    p = Vector(hip).lerp(Vector(knee), t)
                    m.ball(p, (0.079, 0.072, 0.075), trim, 6, 3)
            m.ball(knee, (0.072,) * 3, trim, 7, 4)
            m.joint(a + "shin", knee, a)
            ankle = Vector(knee).lerp(Vector(foot), 0.68)
            m.rod(knee, ankle, 0.065, 0.044, leg)
            if blue and i == 3:
                m.joint(key + "paddle", ankle, a + "shin")
                m.ball((ankle.x, ankle.y + 0.19, ankle.z), (0.18, 0.325, 0.057), "32bded", 12)
                m.rod(ankle, (ankle.x, ankle.y + 0.42, ankle.z + 0.04), 0.04, 0.01, "e6effe")
            else:
                m.rod(ankle, foot, 0.046, 0.006, trim)
        big = kind == "Fiddler" and sign == 1
        small = kind in ("Bubbler", "Female") or (kind == "Fiddler" and sign < 0)
        f = 1.78 if big else 0.63 if small else 0.86 if kind == "Spider" else 1
        base = (sign * 0.29, -0.2, z)
        elbow = (sign * (0.55 if small else 0.78), -0.54, z + 0.04)
        palm = (sign * (0.52 if small else 0.71), -1.46 if spider else -0.82, z + (0.2 if big else 0.07))
        m.joint(key + "arm", base)
        m.rod(base, elbow, 0.126, 0.092, leg)
        m.joint(key + "fore", elbow, key + "arm")
        m.rod(elbow, palm, 0.097, 0.108, leg)
        m.ball(elbow, (0.103,) * 3, trim, 7, 4)
        m.joint(key + "palm", palm, key + "fore")

        def tip(u, v, w=0):
            return (palm[0] - sign * u * f, palm[1] - v * f, palm[2] + w * f)

        m.ball(palm, (0.197 * f, 0.158 * f, 0.16 * f), claw, 12, 6)
        m.rod(tip(0.07, 0.09), tip(0.23, 0.20), 0.082 * f, 0.048 * f, claw)
        m.rod(tip(0.23, 0.2), tip(0.42, 0.18), 0.05 * f, 0.006, claw)
        m.joint(key + "finger", tip(0.11, -0.04), key + "palm")
        m.rod(tip(0.1, -0.035), tip(0.28, -0.02), 0.072 * f, 0.048 * f, claw)
        m.rod(tip(0.28, -0.02), tip(0.43, 0.075), 0.05 * f, 0.005, claw)
    m.points = [tuple(v * size for v in p) for p in m.points]
    m.joints = {n: (tuple(v * size for v in p), parent) for n, (p, parent) in m.joints.items()}
    return m
