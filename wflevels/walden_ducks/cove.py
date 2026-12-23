"""The cove as plain geometry: water, bed and shore, woods, rushes, far shore, wakes, ice and the sky's colours.

Life-size metres, x east, y north, z up, water at z = 0; generate.py multiplies every point by timeline.SCALE.
Standard library only, so tests/test_walden_ducks_engine.py can measure it without Blender.

Every face is a triangle of one flat colour, wound outward. The colours are materials and not vertex colours: the
engine draws vertex colours unlit, and this shore has to grow dark at night with the ducks in front of it.
"""
from __future__ import annotations

from math import atan, cos, degrees, dist, hypot, pi, radians, sin, tan, tau
from random import Random

import timeline as tl

DEPTH = 1.4                      # m, the bed under the open water; the merganser dives to 0.9
KELVIN, CREST = 19.5, 54.7       # degrees off the track: the V's arms, and the crests along them
WAKE_BOW = 0.17                  # m ahead of the duck's middle: where the arms would meet
# Heights above the water. The flat layers stand 3 cm of LEVEL apart (docs/howto/cuckoo-clock-village/water.md).
LAYER = 0.03 / tl.SCALE
SHADE_Z, PAD_Z, WAKE_Z, GLINT_Z = (k * LAYER for k in (1, 2, 3, 4))
ICE_Z = LAYER                    # in winter, when none of those is drawn
# Opacities. The water shows the paddling feet and lets a diving merganser fade.
WATER_OPACITY, SHADE_OPACITY, GLINT_OPACITY, WAKE_OPACITY = 0.74, 0.38, 0.4, 0.5
WATER, FLOOR = "35686b", "22403c"


class Shape:
    def __init__(self):
        self.points, self.faces, self.colours = [], [], []

    def tri(self, a, b, c, colour):
        n = len(self.points)
        self.points += [tuple(a), tuple(b), tuple(c)]
        self.faces.append((n, n + 1, n + 2))
        self.colours.append(colour)

    def quad(self, a, b, c, d, colour):
        self.tri(a, b, c, colour)
        self.tri(a, c, d, colour)

    def up(self, a, b, c, colour):
        """A triangle seen from above, whichever way its corners were given."""
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
            b, c = c, b
        self.tri(a, b, c, colour)

    def loft(self, rings, colour, colours=None):
        """Rings of points counter-clockwise from above, from the bottom up; a ring of one point closes an end."""
        for k, (low, high) in enumerate(zip(rings, rings[1:])):
            c, n = colours[k] if colours else colour, max(len(low), len(high))
            for i in range(n):
                j = (i + 1) % n
                if len(low) == 1:
                    self.tri(low[0], high[j], high[i], c)
                elif len(high) == 1:
                    self.tri(low[i], low[j], high[0], c)
                else:
                    self.quad(low[i], low[j], high[j], high[i], c)

    def ball(self, p, r, colour, n=7, bands=4, rng=None, rough=0.0):
        x, y, z = p
        rings = [[(x, y, z - r[2])]]
        for b in range(1, bands):
            a = pi * (b / bands - 0.5)
            rings.append([])
            for i in range(n):
                t, g = tau * (i + b % 2 / 2) / n, 1 + (rng.uniform(-rough, rough) if rng else 0)
                rings[-1].append((x + r[0] * cos(a) * cos(t) * g, y + r[1] * cos(a) * sin(t) * g, z + r[2] * sin(a) * g))
        rings.append([(x, y, z + r[2])])
        self.loft(rings, colour)

    def post(self, a, b, r, t, colour, n=5):
        """A tapering trunk or stem from a up to b, with no ends."""
        self.loft([[(p[0] + w * cos(tau * i / n), p[1] + w * sin(tau * i / n), p[2]) for i in range(n)] for p, w in ((a, r), (b, t))], colour)


# ---- The land ---------------------------------------------------------------------------------------------------------
def north(x):
    """The shoreline's y."""
    y = 5.3 + 0.16 * sin(x * 0.55 + 0.6) + 0.07 * sin(x * 1.7)
    return y + (0.02 * (x - 11) ** 2 if x > 11 else 0)


def west(y):
    """The bank's x at the water."""
    return -10.72 - 0.12 * sin(y * 0.7 + 1) - 0.004 * (y + 1) ** 2


def height(x, y):
    n, w = y - north(x), west(y) - x
    shore = max(-DEPTH, 0.36 * n) if n < 0 else 0.2 * n if n < 3 else 0.6 + 0.11 * (n - 3)
    bank = max(-DEPTH, 1.3 * w) if w < 0 else 1.0 * w if w < 2 else 2.0 + 0.05 * (w - 2)
    return max(shore, bank)


def steps(low, high, near, far, edges):
    """Grid lines from low to high, `near` apart around the edges and up to `far` apart away from them."""
    out = [low]
    while out[-1] < high:
        away = min(abs(out[-1] - e) for e in edges)
        out.append(min(high, out[-1] + min(far, near + 0.3 * away)))
    return out


def land(snow=False):
    """The ground above and below the water. Winter's has the same shape under snow."""
    m, rng = Shape(), Random(1845)
    xs = steps(-34, 46, 1.0, 3.2, (-11, -7, -3, 1, 5, 9))
    ys = steps(-16, 38, 0.55, 3.5, (3.6, 4.6, 5.4, 6.2))
    # The bank runs north and south: its own fine columns.
    xs = sorted({round(v, 3) for v in xs if not -13.5 < v < -9.2} | {-13.2, -12.4, -11.6, -11.1, -10.8, -10.4, -9.9, -9.4})
    grid = []
    for y in ys:
        grid.append([])
        for x in xs:
            z = height(x, y)
            rough = 0.10 if z > 0.25 else 0.012
            grid[-1].append((x, y, z + rng.uniform(-rough, rough)))
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            for t in ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d)):
                z, x = sum(p[2] for p in t) / 3, sum(p[0] for p in t) / 3
                if snow and z > 0.03:
                    colour = rng.choice(("dfe6ea", "d3dde3", "e8edef"))
                elif z < -0.2:
                    colour = "4d5a43" if z > -0.8 else "33493f"
                elif z < 0.03:
                    colour = "8f855f"
                elif z < 0.3:
                    colour = rng.choice(("c2ad7a", "b8a26f", "bba877")) if x > -10 else "6f5a3c"
                else:
                    colour = rng.choice(("6c7a3a", "77843f", "646f36", "7d7a45"))
                m.up(*t, colour)
    # The deep bed beyond the grid, a hand lower so that it never shows through.
    f = -DEPTH - 0.1
    m.up((-300, -40, f), (300, -40, f), (0, 350, f), FLOOR)
    return m


def boulders():
    m, rng = Shape(), Random(7)
    spots = [(rng.uniform(-10, 14), rng.uniform(-0.15, 0.5)) for _ in range(22)]
    for x, inland in spots:
        if tl.RUSHES[0][0] - 0.3 < x < tl.RUSHES[0][1] + 0.3:
            continue
        y, r = north(x) + inland, rng.uniform(0.12, 0.42)
        m.ball((x, y, height(x, y) + 0.2 * r), (r * 1.25, r, r * 0.75), rng.choice(("8b8a82", "79786f", "9a978b")), 6, 3, rng, 0.14)
    return m


# ---- The woods --------------------------------------------------------------------------------------------------------
def sites():
    """(x, y, size, pine) of every tree, near ones first."""
    rng, out = Random(1854), []

    def add(x, y, size, pine, gap):
        if all(dist((x, y), t[:2]) > gap for t in out):
            out.append((x, y, size, pine))

    for k in range(150):         # the north shore, thinning up the slope
        x = rng.uniform(-13, 34)
        inland = rng.uniform(2.2, 6) if k < 90 else rng.uniform(6, 15)
        add(x, north(x) + inland, rng.uniform(0.75, 1.2) * (1 + inland * 0.03), rng.random() < 0.55, 1.5)
    for k in range(90):          # the west bank, to the water's edge
        y = rng.uniform(-13, 12)
        inland = rng.uniform(0.7, 3) if k < 45 else rng.uniform(5.5, 13)      # the railway's strip stays clear
        add(west(y) - inland, y, rng.uniform(0.7, 1.05), rng.random() < 0.4, 1.4)
    return out


def trunks():
    """Trunks, limbs and pines: what stands all year."""
    m, rng = Shape(), Random(3)
    for x, y, size, pine in sites():
        z = height(x, y) - 0.15
        if pine:
            tall = 9.5 * size
            m.post((x, y, z), (x, y, z + tall * 0.8), 0.17 * size, 0.06, "5a4130")
            colour = rng.choice(("2f4f34", "37583a", "294630"))
            tiers = 5
            for k in range(tiers):
                low = z + tall * (0.24 + 0.15 * k)
                wide, turn = (2.0 - 0.33 * k) * size, rng.random()
                skirt = [(x + wide * cos(tau * (i + turn) / 7), y + wide * sin(tau * (i + turn) / 7), low + rng.uniform(-0.12, 0.12)) for i in range(7)]
                m.loft([[(x, y, low + 0.3)], skirt, [(x, y, low + tall * 0.27)]], colour)
        else:
            lean = (-0.5 if x > -9.5 else 0.9) * size
            m.post((x, y, z), (x + lean * 0.4, y - 0.2, z + 3.4 * size), 0.16 * size, 0.10 * size, "6b5a49")
            for k in range(3):
                a = tau * (k / 3 + rng.random() * 0.2)
                m.post((x + lean * 0.35, y - 0.2, z + 3.0 * size), (x + lean + 1.2 * size * cos(a), y - 0.3 + 1.2 * size * sin(a), z + 5.0 * size), 0.09 * size, 0.04 * size, "6b5a49", 4)
    return m


LEAVES = {"Spring": ("9db861", "86a552", "b3c274"), "Summer": ("4f7a37", "5d8a3e", "456d33"), "Autumn": ("c4622d", "d9942f", "a83f2a")}


def leaves(season):
    """The broad-leaved crowns and the blueberry bushes at the water. The same shapes in each season's colours."""
    m, rng = Shape(), Random(11)
    for x, y, size, pine in sites():
        if pine:
            continue
        z, lean, colour = height(x, y), (-0.5 if x > -9.5 else 0.9) * size, LEAVES[season][rng.randrange(3)]
        for k in range(4):
            a, out = tau * (k / 3 + rng.uniform(-0.1, 0.1)), (1.25 if k < 3 else 0) * size
            r = rng.uniform(1.25, 1.6) * size
            m.ball((x + lean + out * cos(a), y - 0.3 + out * sin(a), z + (4.9 + (1.3 if k == 3 else rng.uniform(-0.3, 0.5))) * size),
                   (r, r, r * 0.78), colour, 6, 4 if y < north(x) + 5 else 3, rng, 0.1)
    for k in range(64):
        if k < 40:
            x = rng.uniform(-9.5, 24)
            y = north(x) + rng.uniform(0.7, 2.0)
        else:
            y = rng.uniform(-9, 5)
            x = west(y) - rng.uniform(0.15, 1.2)
        r = rng.uniform(0.35, 0.75)
        m.ball((x, y, height(x, y) + 0.45 * r), (r * 1.2, r, r * 0.85), LEAVES[season][rng.randrange(3)], 6, 3, rng, 0.14)
    return m


# ---- On and in the water ----------------------------------------------------------------------------------------------
def clear(x, y, room):
    """Whether nothing swims within `room` metres of the place."""
    return all(hypot(x - a, y - b) > room for r in (tl.FEED_ROUTE, tl.CROSSING_ROUTE, tl.BANK_ROUTE, tl.DEEP_ROUTE, tl.RAFT_ROUTE)
               for a, b in zip(r.xs, r.ys))


def rushes(dry):
    """The nursery. Blades keep off the swimming lines; a thick front row hides the place where the brood comes and goes."""
    m, rng = Shape(), Random(23)
    greens = ("a8935a", "96824d", "b8a468") if dry else ("5f7d33", "6f8c3b", "52702f", "7f9445")
    (x0, x1), (y0, y1) = tl.RUSHES
    hx, _ = tl.HOME
    front = [(hx + rng.uniform(-0.95, 0.95), rng.uniform(3.72, 4.06)) for _ in range(150)]
    body = [(rng.uniform(x0, x1), rng.uniform(y0, y1)) for _ in range(430)]
    for x, y in front + body:
        cx, cy = (2 * x - x0 - x1) / (x1 - x0), (2 * y - y0 - y1) / (y1 - y0)
        if not clear(x, y, 0.14) or (y > 4.1 and cx * cx + cy * cy > 1.05):
            continue
        tall, w = rng.uniform(0.75, 1.35) * (0.62 if y < 4.1 else 1), rng.uniform(0.010, 0.017)
        lean, away, z = rng.uniform(-0.16, 0.16), rng.uniform(-0.08, 0.08), -0.25
        mid = (x + lean * 0.35, y + away * 0.35, tall * 0.6)
        colour = rng.choice(greens)
        m.quad((x - w, y, z), (x + w, y, z), (mid[0] + w, mid[1], mid[2]), (mid[0] - w, mid[1], mid[2]), colour)
        m.tri((mid[0] - w, mid[1], mid[2]), (mid[0] + w, mid[1], mid[2]), (x + lean, y + away, tall), colour)
        if y > 4.4 and rng.random() < 0.16:                                  # a cattail
            m.post((x, y, tall * 0.8), (x, y, tall * 0.8 + 0.16), 0.02, 0.02, "5b3a22", 4)
    return m


def pads():
    """Water-target, one of the few leaves Thoreau found on Walden."""
    m, rng = Shape(), Random(5)
    for _ in range(110):
        if rng.random() < 0.6:
            x = rng.uniform(1.4, 6.5)
            y = north(x) - rng.uniform(0.25, 1.1)
        else:
            y = rng.uniform(1.5, 4.6)
            x = west(y) + rng.uniform(0.7, 2.4)
        if not clear(x, y, 0.24):
            continue
        r, turn = rng.uniform(0.05, 0.085), rng.random()
        ring = [(x + r * 1.25 * cos(tau * i / 7 + turn), y + r * sin(tau * i / 7 + turn), PAD_Z) for i in range(7)]
        colour = rng.choice(("6f8f45", "5f8140", "83914a"))
        for i in range(1, 6):
            m.up(ring[0], ring[i], ring[i + 1], colour)
    return m


def water():
    """One face, and one triangle: the engine sorts see-through faces by their middle, and this one's middle is far to
    the north of everything that lies on it, so wakes and glints are always drawn after it."""
    m = Shape()
    m.up((-300, -40, 0), (300, -40, 0), (0, 350, 0), WATER)
    return m


def ice():
    m = Shape()
    m.up((-300, -40, ICE_Z), (300, -40, ICE_Z), (0, 350, ICE_Z), "c9d6dc")
    return m


def shade():
    """The painted reflection of the woods: a dark band along the shore and the bank, broken at its edge."""
    m, rng = Shape(), Random(31)
    xs = [-10.6 + i * 0.8 for i in range(58)]
    edge = [north(x) - (1.5 if i % 2 else 2.3) - rng.uniform(0, 0.6) for i, x in enumerate(xs)]
    for (x, e), (u, f) in zip(zip(xs, edge), zip(xs[1:], edge[1:])):
        a, b, c, d = (x, e, SHADE_Z), (u, f, SHADE_Z), (u, north(u) + 0.05, SHADE_Z), (x, north(x) + 0.05, SHADE_Z)
        m.up(a, b, c, "16302a")
        m.up(a, c, d, "16302a")
    ys = [-14 + i * 0.8 for i in range(22)]
    edge = [west(y) + (0.9 if i % 2 else 1.5) + rng.uniform(0, 0.5) for i, y in enumerate(ys)]
    for (y, e), (v, f) in zip(zip(ys, edge), zip(ys[1:], edge[1:])):
        a, b, c, d = (west(y) - 0.05, y, SHADE_Z), (e, y, SHADE_Z), (f, v, SHADE_Z), (west(v) - 0.05, v, SHADE_Z)
        m.up(a, b, c, "16302a")
        m.up(a, c, d, "16302a")
    return m


def glints(seed):
    """Short bright ripples, wider apart and longer with distance."""
    m, rng = Shape(), Random(seed)
    for _ in range(210):
        y = -7 + 12 * rng.random() ** 1.4
        x = rng.uniform(-9, 20 + y)
        long, w = rng.uniform(0.05, 0.13) * (1 + max(0, y + 3) / 4), rng.uniform(0.005, 0.009)
        if y > north(x) - 0.4:
            continue
        tilt = rng.uniform(-0.03, 0.03)
        a, b, c, d = (x - long, y, GLINT_Z), (x, y - w + tilt / 2, GLINT_Z), (x + long, y + tilt, GLINT_Z), (x, y + w + tilt / 2, GLINT_Z)
        m.up(a, b, c, "e4efe9")
        m.up(a, c, d, "e4efe9")
    return m


def wake():
    """The V behind a swimming duck, in its own frame: it swims toward +x. Each arm lies at Kelvin's angle and is a row of
    short crests, one a wavelength behind the last, each set across the arm as the crests at the edge of a real wake are:
    54.7 degrees to the track, outer end aft."""
    m, k = Shape(), tan(radians(KELVIN))
    ux, uy = cos(radians(CREST)), sin(radians(CREST))
    for side in (-1, 1):
        for j in range(9):
            # Clear of the hull, or the first crest reads as a leg stub. Each crest is longer and slighter than the
            # last, as a real one spreads and dies: fat ones were shards from the low camera.
            s = 0.40 + tl.SPACING * j
            x, y, long, thin = WAKE_BOW - s, s * k, 0.04 + 0.004 * j, 0.006 - 0.0005 * j
            p = [(x + f * long * ux + g * thin * uy, side * (y - f * long * uy + g * thin * ux), WAKE_Z)
                 for f, g in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            m.up(p[0], p[1], p[2], "dfece8")
            m.up(p[0], p[2], p[3], "dfece8")
    return m


def wake_angles(m):
    """Degrees off the duck's line of every crest's middle, from the mesh itself."""
    out = []
    for i in range(0, len(m.points), 6):
        tips = m.points[i], m.points[i + 1 if dist(m.points[i], m.points[i + 1]) > dist(m.points[i], m.points[i + 2]) else i + 2]
        x, y = [(a + b) / 2 for a, b in zip(*tips)][:2]
        out.append(degrees(atan(abs(y) / (WAKE_BOW - x))))
    return out


def far_shore():
    """The other side of the pond, a hundred metres off: two ragged walls of trees facing the cove."""
    m, rng = Shape(), Random(17)
    for radius, top, colours in ((96, 9.5, ("587668", "5f7d6d")), (90, 5.5, ("4b6a57", "527260"))):
        turn = -50.0
        while turn < 112:
            wide = rng.uniform(1.1, 2.3)
            tall = top * rng.uniform(0.7, 1.12)
            a, b, c = (radians(turn + d) for d in (0, wide / 2, wide))
            p = [(radius * cos(t), radius * sin(t), z) for t, z in ((a, -0.3), (c, -0.3), (c, tall * 0.55), (b, tall), (a, tall * 0.6))]
            colour = rng.choice(colours)
            m.tri(p[0], p[3], p[1], colour)                                  # seen from the cove, inside the ring
            m.tri(p[1], p[3], p[2], colour)
            m.tri(p[0], p[4], p[3], colour)
            turn += wide * 0.93
    return m


# ---- The sky ------------------------------------------------------------------------------------------------------------
SKY_RADIUS, SKY_HEIGHT = 125.0, 90.0
SKY_LATITUDES = (-90, -6, 0, 5, 12, 22, 38, 60, 90)
# Colour from the horizon up; below the horizon it stays the horizon's.
SKY = {
    "Night": ((0, "1d2b44"), (12, "142038"), (38, "0a1226"), (90, "060b1a")),
    "Day": ((0, "d3e3e4"), (12, "a9cbdc"), (38, "6ea5cf"), (90, "4680b8")),
    "Warm": ((0, "f6b36a"), (12, "e89a7b"), (38, "a27f9a"), (90, "55608f")),
}


def rgb(code):
    return tuple(int(code[i:i + 2], 16) / 255 for i in (0, 2, 4))


def sky_colour(layer, latitude):
    ramp = SKY[layer]
    v = min(90, max(0, latitude))
    for (a, low), (b, high) in zip(ramp, ramp[1:]):
        if v <= b:
            return tuple(p + (q - p) * (v - a) / (b - a) for p, q in zip(rgb(low), rgb(high)))
    raise AssertionError(latitude)


# actor name -> (shape, opacity). Those with several looks are chosen by the season (stage.py).
def scenery():
    return {
        "Land": (land(), 1), "Snow": (land(True), 1), "Boulders": (boulders(), 1), "Trunks": (trunks(), 1), "FarShore": (far_shore(), 1),
        **{"Leaves" + s: (leaves(s), 1) for s in LEAVES},
        "Rushes": (rushes(False), 1), "RushesDry": (rushes(True), 1), "Pads": (pads(), 1), "Ice": (ice(), 1),
        "Pond": (water(), WATER_OPACITY), "Shade": (shade(), SHADE_OPACITY),
        "Glints0": (glints(41), GLINT_OPACITY), "Glints1": (glints(43), GLINT_OPACITY),
    }


def areas(shape, scale=1.0):
    """Each triangle's area, mm2 at that scale."""
    out = []
    for f in shape.faces:
        a, b, c = (shape.points[i] for i in f)
        u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        out.append(hypot(*n) / 2 * scale * scale * 1e6)
    return out
