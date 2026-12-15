# Layout 3 (docs/plans/2026-12-15-gompa-village-climb.md) replaced what this reads: it reproduces layout 2 only at 7f22d7817.
#!/usr/bin/env python3
"""Build the Cloudgate Gompa layout-2 mockup and check every walker's route.

Writes layout-3d.html beside this script: a live 3D placeholder-block model of the proposed layout (newlayout.py),
its path network, portals, camera route and an hour of walker traffic, with the shipped layout
(wflevels/monastery_village/layout.py) switchable beside it. The checks are printed and shown in the page.

    python3 build_mockup.py        # exit status 1 if any check fails
"""
import heapq
import json
import math
import sys
from pathlib import Path

if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
    print(__doc__)
    sys.exit(0)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import newlayout as NL  # noqa: E402

OLD = NL.OLD
TAU = math.tau

COL = {
    'rock': '#8b837a', 'rockdark': '#6e675f', 'earth': '#a39069', 'grass': '#8f9a5a', 'wall': '#b7ab97',
    'court': '#d3c5aa', 'stone': '#c9bfae', 'white': '#efe9dc', 'roofred': '#8c2f2a', 'darkred': '#73231f',
    'gold': '#d8a52e', 'wood': '#86603b', 'darkwood': '#4e3626', 'black': '#0d0d0f', 'snow': '#f4f6fa',
    'cream': '#f6f1e2', 'water': '#9cc8ea', 'glow': '#f2b84a', 'grass2': '#8fa45c', 'shrub': '#6f8a3c',
    'shrubred': '#b0503e', 'chorten': '#f3efe6',
}


def sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ---- scene: placeholder geometry plus the volumes the checks need ---------------------------------------------------
def rect_xy(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flat(poly):
    return [round(c, 3) for pt in poly for c in pt]


def unflat(f):
    return [(f[i], f[i + 1]) for i in range(0, len(f), 2)]


def ear_clip(poly):
    """Triangles (index triples) covering a simple polygon, for drawing its top."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside_tri(pt, a, b, c):
        return cross(a, b, pt) >= 0 and cross(b, c, pt) >= 0 and cross(c, a, pt) >= 0
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(inside_tri(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append([i0, i1, i2])
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        tris.append(idx[:])
    return tris


class Scene:
    def __init__(self):
        self.boxes = []        # [x0, y0, z0, x1, y1, z1, top colour, side colour, flags, house]  flags: 1 solid, 2 no outline;
        #                        house: 0, or the site number (1-24) of the house it belongs to (the Houses setting)
        self.prisms = []       # [flat outline, z0, z1, top colour, side colour, flags, house, top triangles]
        self.grp = 0           # the house group new geometry goes into
        self.discs = []        # [x, y, z, r, colour, n]: a disc facing -Y (the dial)
        self.quads = []        # [[12 floats], colour]
        self.carve = []        # openings walkers may pass through: (outline, z0, z1)
        self.floors = []       # floors inside openings, for the support check: (outline, z)
        self.labels = []       # [text, x, y, z, size, house]
        self.portals = []      # [flat outline, z0, z1, name, house]
        self.zones = []        # [x0, y0, z0, x1, y1, z1, colour]: translucent marker volumes (the shipped layout)

    def box(self, x0, y0, z0, x1, y1, z1, top, side=None, solid=True, outline=True):
        self.boxes.append([round(v, 3) for v in (x0, y0, z0, x1, y1, z1)] + [top, side or top, (1 if solid else 0) | (0 if outline else 2),
                                                                           self.grp])

    def prism(self, poly, z0, z1, top, side=None, solid=True, outline=True):
        self.prisms.append([flat(poly), round(z0, 3), round(z1, 3), top, side or top, (1 if solid else 0) | (0 if outline else 2),
                            self.grp, ear_clip(poly)])
        return poly

    def obox(self, cx, cy, yaw, u0, v0, u1, v1, z0, z1, top, side=None, solid=True, outline=True):
        """A box in a turned frame (centre cx, cy; heading yaw degrees; local u along the front, v toward the back)."""
        poly = [NL.local_xy(cx, cy, yaw, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        return self.prism(poly, z0, z1, top, side, solid, outline)

    def recess(self, x0, y0, z0, x1, y1, z1, name=None, carve_pad=0.0):
        """A dark opening: drawn black, not solid, and carved out for the checks."""
        self.box(x0, y0, z0, x1, y1, z1, 'black', solid=False, outline=False)
        self.carve.append((rect_xy(x0 - carve_pad, y0 - carve_pad, x1 + carve_pad, y1 + carve_pad), z0 - 0.05, z1))
        self.floors.append((rect_xy(x0, y0, x1, y1), z0))
        if name:
            self.portals.append([flat(rect_xy(x0, y0, x1, y1)), z0, z1, name, self.grp])

    def orecess(self, cx, cy, yaw, u0, v0, u1, v1, z0, z1, name=None):
        poly = self.obox(cx, cy, yaw, u0, v0, u1, v1, z0, z1, 'black', solid=False, outline=False)
        self.carve.append((poly, z0 - 0.05, z1))
        self.floors.append((poly, z0))
        if name:
            self.portals.append([flat(poly), z0, z1, name, self.grp])

    def label(self, text, x, y, z, size=1):
        self.labels.append([text, round(x, 2), round(y, 2), round(z, 2), size, self.grp])

    def flagstring(self, x0, y0, z0, x1, y1, z1, sag, pitch=0.6):
        colours = ('#2f6fd0', '#f2f2ee', '#c23b32', '#3f8f4e', '#e3b52c')
        n = max(2, int(math.dist((x0, y0, z0), (x1, y1, z1)) / pitch))
        dx, dy = x1 - x0, y1 - y0
        hl = math.hypot(dx, dy) or 1
        ux, uy = dx / hl * .26, dy / hl * .26
        for i in range(1, n):
            u = i / n
            x, y = x0 + dx * u, y0 + dy * u
            z = z0 + (z1 - z0) * u - 4 * sag * u * (1 - u)
            self.quads.append([[round(v, 3) for v in (x - ux, y - uy, z, x + ux, y + uy, z, x + ux, y + uy, z - .55, x - ux, y - uy, z - .55)],
                               colours[(i - 1) % 5]])


def house(S, h, door='S', walls='white', roof='roofred', windows=True):
    """A house (or the byre) in its own turned frame: walls, the dark-red band under the eaves, a flat roof, a dark
    doorway on its front (local -v) face and lit windows on every face (so a house seen from behind still reads)."""
    name, typ, cx, cy, yaw, w, d, hh, z = h
    S.obox(cx, cy, yaw, -w / 2, -d / 2, w / 2, d / 2, z, z + hh, walls)
    S.obox(cx, cy, yaw, -w / 2 - .02, -d / 2 - .02, w / 2 + .02, d / 2 + .02, z + hh - .55, z + hh - .1, 'darkred', solid=False, outline=False)
    S.obox(cx, cy, yaw, -w / 2 - .3, -d / 2 - .3, w / 2 + .3, d / 2 + .3, z + hh, z + hh + .35, roof)
    if door == 'S':
        S.orecess(cx, cy, yaw, -.45, -d / 2 - .04, .45, -d / 2 + 1.3, z, z + 1.9, name)
    elif door == 'B':                                   # the byre: a wide door, deep enough for the whole pack yak
        S.orecess(cx, cy, yaw, -.7, -d / 2 - .04, .7, -d / 2 + 2.6, z, z + 2.0, name)
    if windows:
        wz = z + hh * .55
        for du in (-w * .3, w * .3):
            S.obox(cx, cy, yaw, du - .25, -d / 2 - .05, du + .25, -d / 2, wz, wz + .55, 'glow', solid=False, outline=False)
            S.obox(cx, cy, yaw, du - .22, d / 2, du + .22, d / 2 + .05, wz, wz + .5, 'glow', solid=False, outline=False)
        for su in (-1, 1):
            S.obox(cx, cy, yaw, su * w / 2 - (.05 if su > 0 else 0) + (0 if su > 0 else -.05), -.22,
                   su * w / 2 + (.05 if su > 0 else 0), .22, wz, wz + .5, 'glow', solid=False, outline=False)
        if hh > 3.6:                                    # an upper floor on the tall houses
            for du in (-w * .3, w * .3):
                S.obox(cx, cy, yaw, du - .25, -d / 2 - .05, du + .25, -d / 2, z + hh - 1.25, z + hh - .75, 'glow', solid=False, outline=False)
    lx, ly = NL.local_xy(cx, cy, yaw, 0, -d / 2)
    S.label(name, lx, ly, z + hh + .9, 0)


def stair_flight(S, xa, xb, y0, y1, zb, base, steps, rise, tread, parapet=True):
    d = 1 if xb > xa else -1
    for i in range(steps):
        a, b2 = xa + d * tread * i, xa + d * tread * (i + 1)
        top = zb + rise * (i + 1)
        S.box(min(a, b2), y0, base, max(a, b2), y1, top, 'stone', 'wall')
        if parapet:
            S.box(min(a, b2), y0 - .14, top, max(a, b2), y0, top + .75, 'white', solid=True, outline=False)


def lane_flight(S, a, b, hw=0.5):
    """A flight of steps from lane point a down (or up) to b: n steps of the rise STEP_RISE standing on the lower level."""
    top, bot = (a, b) if a[2] > b[2] else (b, a)
    n = max(1, round((top[2] - bot[2]) / NL.STEP_RISE))
    rise = (top[2] - bot[2]) / n
    L = math.hypot(bot[0] - top[0], bot[1] - top[1])
    ux, uy = (bot[0] - top[0]) / L, (bot[1] - top[1]) / L
    nx, ny = -uy, ux
    tread = L / n
    for i in range(n - 1):
        s0, s1 = tread * i, tread * (i + 1)
        poly = [(top[0] + ux * s0 + nx * hw, top[1] + uy * s0 + ny * hw), (top[0] + ux * s1 + nx * hw, top[1] + uy * s1 + ny * hw),
                (top[0] + ux * s1 - nx * hw, top[1] + uy * s1 - ny * hw), (top[0] + ux * s0 - nx * hw, top[1] + uy * s0 - ny * hw)]
        S.prism(poly, bot[2] - .02, top[2] - rise * (i + 1), 'stone', 'wall', outline=False)


def flight_outline(a, b, hw=0.5):
    top, bot = (a, b) if a[2] > b[2] else (b, a)
    L = math.hypot(bot[0] - top[0], bot[1] - top[1])
    ux, uy = (bot[0] - top[0]) / L, (bot[1] - top[1]) / L
    nx, ny = -uy, ux
    return [(top[0] + nx * hw, top[1] + ny * hw), (bot[0] + nx * hw, bot[1] + ny * hw), (bot[0] - nx * hw, bot[1] - ny * hw),
            (top[0] - nx * hw, top[1] - ny * hw)]


def chorten(S, cx, cy, z):
    """A stupa: two square steps, a dome, the harmika and a gilded spire."""
    S.box(cx - 1.3, cy - 1.3, z, cx + 1.3, cy + 1.3, z + 1.0, 'chorten')
    S.box(cx - 1.0, cy - 1.0, z + 1.0, cx + 1.0, cy + 1.0, z + 1.6, 'chorten')
    S.prism([(cx + .95 * math.cos(k * math.pi / 4 + math.pi / 8), cy + .95 * math.sin(k * math.pi / 4 + math.pi / 8)) for k in range(8)],
            z + 1.6, z + 3.0, 'chorten')
    S.box(cx - .45, cy - .45, z + 3.0, cx + .45, cy + .45, z + 3.5, 'gold')
    S.box(cx - .17, cy - .17, z + 3.5, cx + .17, cy + .17, z + 5.6, 'gold')
    S.box(cx - .5, cy - .5, z + 5.6, cx + .5, cy + .5, z + 5.75, 'gold', solid=False)


def monastery(S, stable, wheel_row_to=None, wheel_row=True):
    """The shipped monastery top: courtyard, hall, gate tower, dial, doors, horns, wheel row and the stable."""
    z = OLD.COURT_Z
    x0, y0, x1, y1 = OLD.COURT
    S.box(x0, y0, z - .02, x1, y1, z + .01, 'court', solid=False)
    hx0, hy0, hx1, hy1 = OLD.HALL
    S.box(hx0, hy0, z, hx1, hy1, z + 3.0, 'white')
    S.box(hx0 - .05, hy0 - .05, z + 3.0, hx1 + .05, hy1 + .05, z + 5.0, 'darkred')
    S.box(hx0 - .8, hy0 - .8, z + 5.0, hx1 + .8, hy1 + .8, z + 5.7, 'gold')
    S.box(hx0 + .8, hy0 + .2, z + 5.7, hx1 - .8, hy1 - .2, z + 6.9, 'darkred')
    S.box(hx0 + .2, hy0 + .2, z + 6.9, hx1 - .2, hy1 - .2, z + 7.6, 'gold')
    dx = OLD.DOOR[0]
    S.box(dx - OLD.DOOR_W, hy0 - .05, z, dx + OLD.DOOR_W, hy0, z + OLD.DOOR_H, 'black', solid=False, outline=False)
    tx0, ty0, tx1, ty1 = OLD.TOWER
    base = z + 7.6
    S.box(tx0, ty0, base, tx1, ty1, base + 9.6, 'darkred')
    S.box(tx0 - .6, ty0 - .6, base + 9.6, tx1 + .6, ty1 + .6, base + 10.5, 'gold')
    S.box(tx0 + .4, ty0 + .4, base + 10.5, tx1 - .4, ty1 - .4, base + 11.6, 'gold')
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    S.box(cx - .45, cy - .45, base + 11.6, cx + .45, cy + .45, base + 13.0, 'gold')
    d = OLD.DIAL
    S.discs.append([d['x'], d['y'] - .02, d['z'], d['r'] + .2, 'gold', 28])
    S.discs.append([d['x'], d['y'] - .04, d['z'], d['r'], 'cream', 28])
    for name, (bx, by, bz, way) in OLD.HORNS.items():
        xa, xb = (bx, bx + way * OLD.HORN_LEN * OLD.HORN_REST)
        S.box(min(xa, xb), by - .12, bz - .12, max(xa, xb), by + .12, bz + .12, 'gold', solid=False, outline=False)
    if wheel_row:
        wx0, wy, wz = OLD.COURT_WHEELS[0]
        wx1 = OLD.COURT_WHEELS[-1][0] if wheel_row_to is None else wheel_row_to
        S.box(wx0 - .34, wy - .35, wz, wx1 + .34, wy + .35, wz + 1.12, 'darkwood', 'roofred')
    # the stable
    sx0, sy0, sx1, sy1 = stable
    S.box(sx0, sy1 - .4, z, sx1, sy1, z + 3.0, 'wood')
    S.box(sx1 - .4, sy0, z, sx1, sy1, z + 3.0, 'wood')
    S.box(sx0, sy0, z, sx1, sy0 + .4, z + 3.0, 'wood')
    S.box(sx0, sy0 - .1, z + 3.0, sx1 + .3, sy1 + .3, z + 3.5, 'roofred', solid=False)


def peaks(S):
    """Distant snow peaks for scale (not part of the level geometry: the skydome paints them)."""
    out = []
    for k in range(13):
        a = TAU * (k / 13 + .03 * math.sin(k * 7.1))
        r = 190 + 50 * math.sin(k * 2.3)
        h = 70 + 35 * math.sin(k * 1.7 + 1)
        out.append([round(r * math.cos(a), 1), round(r * math.sin(a) + 20, 1), -40, round(26 + 8 * math.sin(k), 1), round(h, 1)])
    return out


# ---- layout 2 (proposed) -----------------------------------------------------------------------------------------------
def build_new():
    S = Scene()
    for x0, y0, x1, y1, z0, z1, c in NL.PILLAR + NL.FAR:
        S.box(x0, y0, z0, x1, y1, z1, c)
    for x0, y0, x1, y1, z0, z1 in NL.SNOWCAPS:
        S.box(x0, y0, z0, x1, y1, z1, 'snow')
    for k, (name, z, front, back) in enumerate(NL.BANDS):
        S.prism(NL.BAND_POLY[name], NL.BASE, z, 'grass' if k % 2 == 0 else 'grass2', 'wall')
    for x0, y0, x1, y1, z0, z1, c in NL.VILLAGE_ROCK:
        S.box(x0, y0, z0, x1, y1, z1, c)
    for i, (a, b) in enumerate(zip(NL.STAIR_PATH, NL.STAIR_PATH[1:])):
        na, nb = NL.stair_normal(i), NL.stair_normal(i + 1)
        poly = [(a[0]-na[0]*.82, a[1]-na[1]*.82),
                (b[0]-nb[0]*.82, b[1]-nb[1]*.82),
                (b[0]+nb[0]*1.25, b[1]+nb[1]*1.25),
                (a[0]+na[0]*1.25, a[1]+na[1]*1.25)]
        S.prism(poly, b[2]-.18, b[2], 'stone', 'wall')
    for a, b, ln in NL.LANE_SEGS:
        if NL.is_flight(a, b):
            lane_flight(S, a, b)
    for cx, cy, z, L, hd in NL.WALLS:
        S.obox(cx, cy, hd, -L / 2, -.12, L / 2, .12, z, z + .5, 'stone', 'wall', outline=False)
    for kind, x, y, z, w, d, h, hd in NL.DECOR:
        if kind == 'boulder':
            S.obox(x, y, hd, -w / 2, -d / 2, w / 2, d / 2, z - .1, z + h, 'rockdark', 'rock')
        else:
            S.prism([(x + w / 2 * math.cos(k * math.pi / 3 + hd), y + w / 2 * math.sin(k * math.pi / 3 + hd)) for k in range(6)],
                    z, z + h, 'shrubred' if int(x * 10) % 3 == 0 else 'shrub', outline=False)
    for k, h in enumerate(NL.HOUSES):
        S.grp = k + 1
        house(S, h)
    S.grp = 0
    house(S, NL.BYRE, door='B', walls='darkwood', roof='wood', windows=False)
    for x, y, z, hgt in NL.FLAG_POLES:
        S.box(x - .07, y - .07, z, x + .07, y + .07, z + hgt, 'darkwood', solid=False, outline=False)
    chorten(S, NL.CHORTEN[0], NL.CHORTEN[1], NL.COURT_Z)
    monastery(S, NL.STABLE, wheel_row=False)
    # the hall's west door, the stable's stalls and the well
    hx, hy = NL.HALL_WEST_DOOR
    S.recess(hx - 1.0, hy - .04, NL.COURT_Z, hx + 1.0, hy + 2.6, NL.COURT_Z + 2.6, 'Hall west door')
    for sx in (20.3, 21.7):
        S.box(sx - .05, 7.6, NL.COURT_Z, sx + .05, 9.6, NL.COURT_Z + 1.2, 'darkwood')
    wx0, wy0, wx1, wy1, wz0, wz1 = NL.WELL
    S.box(wx0, wy0, wz1 - .02, wx1, wy1, wz1 + .025, 'black', solid=False, outline=False)
    S.carve.append((rect_xy(wx0, wy0, wx1, wy1), wz0 - .05, wz1 + .1))
    S.carve.append((rect_xy(19.0, -0.4, 23.0, wy0 + .1), wz0 - .05, wz0 + 2.0))    # the passage at the well's foot, into the tunnel
    S.portals.append([flat(rect_xy(wx0, wy0, wx1, wy1)), wz1, wz1 + .05, 'Stable well', 0])
    n = 6
    for i in range(n):      # the well's steps, for the checks (out of sight under the floor)
        ya, yb = wy0 + (wy1 - wy0) * i / n, wy0 + (wy1 - wy0) * (i + 1) / n
        S.box(wx0, ya, wz0 - 1.0, wx1, yb, wz0 + (wz1 - wz0) * i / n + .001, 'stone', solid=True, outline=False)
    # the gatehouse and its tunnel mouth
    gx0, gy0, gx1, gy1, gz0, gz1 = NL.GATEHOUSE
    by = NL.BRIDGE['y']
    S.box(gx0, gy0, gz0, gx1, gy1, gz1, 'white')
    S.box(gx0 - .3, gy0 - .3, gz1, gx1 + .35, gy1 + .3, gz1 + .45, 'roofred')
    S.box(gx0 - .1, gy0 - .1, gz1 + .45, gx1 + .1, gy1 + .1, gz1 + .7, 'gold', solid=False, outline=False)
    S.recess(21.0, by - 1.0, gz0, gx1 + .04, by + 1.0, gz0 + 2.6, 'Gatehouse')
    # the far gate (an open gateway) and the far tunnel mouth
    fx0, fy0, fx1, fy1, fz0, fz1 = NL.FAR_GATE
    S.box(fx0, fy0, fz0, fx1, fy0 + .55, fz1 - 1.2, 'white')
    S.box(fx0, fy1 - .55, fz0, fx1, fy1, fz1 - 1.2, 'white')
    S.box(fx0 - .2, fy0 - .2, fz1 - 1.2, fx1 + .2, fy1 + .2, fz1 - .6, 'darkred')
    S.box(fx0 - .4, fy0 - .4, fz1 - .6, fx1 + .4, fy1 + .4, fz1, 'gold')
    S.recess(48.46, by - 1.0, 4.0, 52.0, by + 1.0, 6.6, 'Far tunnel')
    # the bridge
    b = NL.BRIDGE
    bridge(S, b['x0'], b['x1'], b['y'], b['z'], b['sag'], b['half_w'])
    # the waterfall and the water wheel move to the east ledge, south of the gatehouse
    S.box(23.6, -3.6, 13.6, 26.0, -0.6, 15.0, 'rockdark')
    S.box(24.4, -3.15, NL.CLOUD_FLOOR, 25.4, -2.95, 13.6, 'water', solid=False, outline=False)
    S.box(23.4, -3.05, 4.0, 26.6, -2.75, 7.2, 'darkwood', solid=False)
    for x0, y0, z0, x1, y1, z1, sag in NL.STRINGS:
        S.flagstring(x0, y0, z0, x1, y1, z1, sag)
    for text, x, y, z in (('Gate tower and dial (unchanged)', 7.0, 11.3, 33.5), ('Courtyard (unchanged)', 7.0, 3.0, 18.6),
                          ('Stable: stalls and tunnel well', 19.0, 3.0, 22.3), ('Gatehouse: tunnel mouth', 25.2, -1.7, 8.6),
                          ('Gorge bridge, 18 m', 36.0, 0.5, 5.6), ('Far gate: the road beyond', 47.0, 0.5, 9.0),
                          ('Switchback stair, 4 flights', -9.0, -5.4, 17.0), ('Village: terrace pieces at nine heights', -30.0, -20.0, 9.0),
                          ('Byre: the pack yak', NL.BYRE[2], NL.BYRE[3] - 1.6, 11.6), ('Hall west door', NL.HALL_WEST_DOOR[0], NL.HALL_WEST_DOOR[1], 21.6),
                          ('Chorten in its ring of prayer wheels', NL.CHORTEN[0], NL.CHORTEN[1], 25.2),
                          ('Kora: the circuit round the hall and chorten', -1.2, 15.0, 21.4),
                          ('Prayer-wheel gallery, two rows', 11.0, -0.1, 20.4),
                          ('Spiral tunnel inside the rock', 13.0, 1.0, 10.0), ('Water wheel', 25.0, -3.0, 8.0),
                          ('Cloud sea, 26 m below the courtyard', -2.0, -24.0, NL.CLOUD_Z + .5)):
        S.label(text, x, y, z, 1)
    return S


def bridge(S, x0, x1, y, z, sag, hw):
    n = 24
    for i in range(n):
        a, b2 = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        u = (i + .5) / n
        zz = z - 4 * sag * u * (1 - u)
        S.box(a, y - hw, zz, b2 - .04, y + hw, zz + .1, 'wood', solid=False, outline=False)
        for side in (-1, 1):
            S.box(a, y + side * hw - .03, zz + 1.0, b2, y + side * hw + .03, zz + 1.06, 'darkwood', solid=False, outline=False)
    for px in (x0, x1):
        for side in (-1, 1):
            S.box(px - .14, y + side * hw - .14, z, px + .14, y + side * hw + .14, z + 1.7, 'darkred', solid=False)



# ---- the shipped layout (for comparison) --------------------------------------------------------------------------------
def build_old():
    S = Scene()
    for x0, y0, x1, y1, z0, z1, c in OLD.ROCK:
        S.box(x0, y0, z0, x1, y1, z1, c)
    for x0, y0, x1, y1, z0, z1 in OLD.SNOWCAPS:
        S.box(x0, y0, z0, x1, y1, z1, 'snow')
    for x0, y0, x1, y1, top in OLD.TERRACE_TOPS:
        S.box(x0, y0, top - .02, x1, y1, top + .01, 'grass', solid=False)
    for (xa, xb, y0, y1, zb) in OLD.FLIGHTS:
        stair_flight(S, xa, xb, y0, y1, zb, OLD.STAIR_BASE, 8, .3, .45)
    for x0, x1, y0, y1, z in OLD.LANDINGS:
        S.box(x0, y0, OLD.STAIR_BASE, x1, y1, z, 'stone', 'wall')
    for k, (cx, cy, w, d, h, top) in enumerate(OLD.HOUSES):
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        S.box(x0, y0, top, x1, y1, top + h, 'white')
        S.box(x0 - .3, y0 - .3, top + h, x1 + .3, y1 + .3, top + h + .45, 'roofred')
    monastery(S, OLD.STABLE)
    b = OLD.BRIDGE
    bridge(S, b['x0'], b['x1'], b['y'], b['z'], b['sag'], 1.0)
    f = OLD.FALL
    S.box(f['x'] - f['w'] / 2, f['y'] - .1, f['z1'], f['x'] + f['w'] / 2, f['y'] + .1, f['z0'], 'water', solid=False, outline=False)
    for x0, y0, z0, x1, y1, z1, sag in OLD.STRINGS:
        S.flagstring(x0, y0, z0, x1, y1, z1, sag)
    # where walkers grow out of nothing and shrink to nothing
    red = '#ff3b30'
    y = b['y']
    S.zones.append([OLD.CARAVAN_X0, y - 1.1, 12.6, OLD.CARAVAN_X0 + 1.6, y + 1.1, 15.0, red])
    S.zones.append([OLD.CARAVAN_X1 - 1.6, y - 1.1, 12.6, OLD.CARAVAN_X1, y + 1.1, 15.0, red])
    p0, p1 = OLD.STAIR_PATH[0], OLD.STAIR_PATH[-1]
    S.zones.append([p0[0] - .2, p0[1] - .8, p0[2], p0[0] + 1.5, p0[1] + .8, p0[2] + 2.0, red])
    S.zones.append([p1[0] - 1.5, p1[1] - .8, p1[2], p1[0] + .2, p1[1] + .8, p1[2] + 2.0, red])
    for text, x, yy, z in (('Caravan grows out of nothing', OLD.CARAVAN_X0 + .8, y, 15.6),
                           ('…and shrinks to nothing at a blank rock face', OLD.CARAVAN_X1 - .8, y, 15.6),
                           ('Shoulder: no way up to the stable', 20.0, -3.0, 13.4),
                           ('Villagers and the pack yak grow here', p0[0], p0[1], p0[2] + 2.4),
                           ('…and shrink here', p1[0], p1[1], p1[2] + 2.4),
                           ('Stable: nothing connects it to the bridge', 16.6, 5.5, 22.0),
                           ('Cloud sea, 16 m below the courtyard', -2.0, -24.0, OLD.CLOUD_Z + .5)):
        S.label(text, x, yy, z, 1)
    return S


# ---- the path network and the timetable (layout 2): wflevels/monastery_village/paths.py ---------------------------
from paths import (EDGES, ADJ, WK, KORA_WAY, BASE_TRIPS, VILL_TRIPS, TRIPS, BY_W, bridge_z, by_walker, dist_to,  # noqa: E402,F401
                   edge_points, edge_pose, plen, pose, route, route_via, timetable, trip, visible_on)


# ---- the shipped timetable (approximate, for the comparison only) ----------------------------------------------------
def old_paths_and_trips():
    edges, trips = [], []
    b = OLD.BRIDGE
    pts = []
    for i in range(41):
        x = OLD.CARAVAN_X0 + (OLD.CARAVAN_X1 - OLD.CARAVAN_X0) * i / 40
        u = max(0.0, min(1.0, (x - b['x0']) / (b['x1'] - b['x0'])))
        pts.append((round(x, 3), b['y'], round(b['z'] + .1 - 4 * b['sag'] * u * (1 - u), 3)))
    edges.append({'a': 'C0', 'b': 'C1', 'kind': 'bridge', 'where': 'crossing the bridge', 'pts': pts, 'len': plen(pts), 'vis': 'v'})
    sp = [tuple(p) for p in OLD.STAIR_PATH]
    edges.append({'a': 'S0', 'b': 'S1', 'kind': 'stair', 'where': 'on the stair', 'pts': sp, 'len': plen(sp), 'vis': 'v'})
    for q in range(4):
        H = 26.0 if q == 0 else 10.0
        for k in range(3):
            T = 900 * q + H + (k + .45) * (900 - H) / 3 - 28
            rev = (3 * q + k) % 2 == 1
            for i, w in enumerate(('CaravanYak0', 'CaravanYak1', 'CaravanYak2', 'Herder')):
                # the shipped caravan moves as one block: each walker is CARAVAN_GAP behind, on the same 56 s clock
                trips.append({'w': w, 'e': [-1 if rev else 1], 't': [round(T + i * 6.0, 2), round(T + i * 6.0 + 56.0 * .68, 2)],
                              'g0': 1.6, 'g1': 1.6, 'endHidden': 1, 'day': 0})
    for m in range(0, 60, 10):
        t0 = m * 60 + 180
        trips.append({'w': 'PackYak', 'e': [2], 't': [t0, t0 + 70], 'g0': 1.5, 'g1': 0, 'day': 1})
        trips.append({'w': 'PackYak', 'e': [-2], 't': [t0 + 95, t0 + 165], 'g0': 0, 'g1': 1.5, 'endHidden': 1, 'day': 1})
    hr = 10
    for i, (period, start, walk, desc) in enumerate(((7, 100, 38, False), (11, 200, 38, True))):
        for mi in range(60):
            mday = hr * 60 + mi
            if mday % period == 0:
                t0 = mi * 60 + start
                if t0 + walk < 3600:
                    trips.append({'w': f'Villager{i}', 'e': [-2 if desc else 2], 't': [t0, t0 + walk], 'g0': 1.5, 'g1': 1.5,
                                  'endHidden': 1, 'day': 1})
    return edges, trips


# ---- checks ----------------------------------------------------------------------------------------------------------
def _bb(poly):
    xs = [q[0] for q in poly]
    ys = [q[1] for q in poly]
    return (min(xs), min(ys), max(xs), max(ys))


def _edge_dist(poly, x, y):
    return min(NL.seg_dist((x, y), poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def _in(poly, bb, x, y, pad=0.0):
    """Is (x, y) inside the outline grown by pad (pad < 0: shrunk by -pad)?"""
    g = max(pad, 0.0)
    if not (bb[0] - g <= x <= bb[2] + g and bb[1] - g <= y <= bb[3] + g):
        return False
    ins = NL.pip(poly, x, y)
    if pad == 0:
        return ins
    if pad > 0:
        return ins or _edge_dist(poly, x, y) <= pad
    return ins and _edge_dist(poly, x, y) >= -pad


class Grid:
    """Items with an xy bounding box ('bb'), bucketed in square cells for nearby lookups."""
    def __init__(self, items, cell=2.0):
        self.c = cell
        self.g = {}
        for it in items:
            bb = it['bb']
            for i in range(int(math.floor(bb[0] / cell)), int(math.floor(bb[2] / cell)) + 1):
                for j in range(int(math.floor(bb[1] / cell)), int(math.floor(bb[3] / cell)) + 1):
                    self.g.setdefault((i, j), []).append(it)

    def near(self, x, y):
        return self.g.get((int(math.floor(x / self.c)), int(math.floor(y / self.c))), [])


def solids_of(S):
    out = []
    for b in S.boxes:
        if b[8] & 1:
            out.append({'poly': rect_xy(b[0], b[1], b[3], b[4]), 'bb': (b[0], b[1], b[3], b[4]), 'z0': b[2], 'z1': b[5], 'src': b[:6]})
    for pr in S.prisms:
        if pr[5] & 1:
            poly = unflat(pr[0])
            out.append({'poly': poly, 'bb': _bb(poly), 'z0': pr[1], 'z1': pr[2], 'src': [round(c, 1) for c in _bb(poly)] + pr[1:3]})
    return out


def wheel_footprint(w, pad=0.0):
    """A prayer wheel's outline (drum and roof): 0.5 m along its gallery, 0.3 m behind the drum's axis to 0.25 m in front."""
    x, y, z, fx, fy = w[:5]
    ux, uy = -fy, fx
    return [(x + ux * a + fx * b, y + uy * a + fy * b)
            for a, b in ((-.25 - pad, -.3 - pad), (.25 + pad, -.3 - pad), (.25 + pad, .25 + pad), (-.25 - pad, .25 + pad))]


def sat_overlap(p1, p2):
    """Do two convex outlines overlap (more than touch)? Separating-axis test."""
    for poly in (p1, p2):
        n = len(poly)
        for i in range(n):
            ex, ey = poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1]
            ax, ay = -ey, ex
            a = [ax * q[0] + ay * q[1] for q in p1]
            b = [ax * q[0] + ay * q[1] for q in p2]
            if max(a) <= min(b) + 1e-6 or max(b) <= min(a) + 1e-6:
                return False
    return True


DANCER_H, DANCER_HEAD, DANCER_CHEST = 2.05, 1.62, 1.25      # town.py dancer(): the hat's tip, the mask's centre, the sleeves
# Share of picture height (at its closest, at its farthest) each must reach. The plan's floor was the dial 10 % and a
# dancer 5 % / 3 %, Will's aim for "mostly closely" a dancer 8 % / 5 %; since the raised pull-back (2026-12-03) the show
# gives the dial 22.2 % and every dancer 8.3 % at least, so the floor is raised to what it achieves. The musicians are
# framed by the :30 shot, unchanged: 8.0 %.
SHOW_MIN = {'dial': (.20, .20), 'dancer': (.08, .08), 'Drummer': (.075, .075), 'Cymbalist': (.075, .075)}
SHOW_SEGMENTS = (('the hour show at 10:00', 10, 0, 0.0, 30.0), ('the hour show at 12:00', 12, 0, 0.0, 30.0),
                 ('the drummers at :30', 10, 30, 0.0, 12.0), ('the solo dance at :45', 10, 45, 0.0, 12.0))


def show_solids(S, extra=()):
    """Everything that can stand between the show camera and the performers: the scene's solid blocks and prisms (rock,
    terraces, houses at Houses 24, the hall, the tower, parapets), every prayer wheel at the maximum Prayer wheels (drum
    and roof, 1.72 m), the flag poles, and any extra solids (the negative control)."""
    sol = [dict(s, src=f'the rock or a building {s["src"]}') for s in solids_of(S)]
    for k, w in enumerate(NL.WHEELS):
        fp = wheel_footprint(w)
        sol.append({'poly': fp, 'bb': _bb(fp), 'z0': w[2], 'z1': w[2] + 1.72,
                    'src': f'prayer wheel {k + 1} ({w[5]}) at ({w[0]:.1f}, {w[1]:.1f})'})
    for x, y, z, hgt in NL.FLAG_POLES:
        fp = rect_xy(x - .07, y - .07, x + .07, y + .07)
        sol.append({'poly': fp, 'bb': _bb(fp), 'z0': z, 'z1': z + hgt, 'src': f'flag pole at ({x}, {y})'})
    return sol + list(extra)


def show_visibility(S, extra=(), back=0.0, segments=SHOW_SEGMENTS, step=0.5):
    """Sightlines and sizes along the hour-show and solo cameras (timeline.py's own camera, every `step` seconds, Prayer
    wheels at the maximum, Houses 24). For each performer out of the hall (each dancer's head and chest, the drummer's
    and the cymbalist's heads) and for the dial centre: does a straight line from the camera reach it without passing
    through a solid, and how tall is it as a share of picture height (vertical field of view 60 degrees)? `back` moves
    the camera that many metres back along its view (the negative control for the size rule)."""
    import timeline as TL
    grid = Grid(show_solids(S, extra), 2.0)
    tan = math.tan(math.radians(30))
    dial = (NL.DIAL['x'], NL.DIAL['y'], NL.DIAL['z'])

    def blocker(a, b, stop):
        L = math.dist(a, b)
        for i in range(1, int((L - stop) / .1) + 1):
            u = i * .1 / L
            p = [a[j] + (b[j] - a[j]) * u for j in range(3)]
            for it in grid.near(p[0], p[1]):
                if it['z0'] < p[2] < it['z1'] and _in(it['poly'], it['bb'], p[0], p[1]):
                    return it['src'], p
        return None

    def in_frame(cam, look, p):
        f = [look[i] - cam[i] for i in range(3)]
        n = math.sqrt(sum(c * c for c in f))
        f = [c / n for c in f]
        r = [f[1], -f[0], 0.0]
        rn = math.hypot(r[0], r[1])
        r = [c / rn for c in r]
        u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
        d = [p[i] - cam[i] for i in range(3)]
        z = sum(d[i] * f[i] for i in range(3))
        return z > 0 and abs(sum(d[i] * r[i] for i in range(3)) / z) <= tan * 16 / 9 and abs(sum(d[i] * u[i] for i in range(3)) / z) <= tan

    blocks, sizes, framed = [], {}, {}
    for seg, hr, mi, s0, s1 in segments:
        s = s0
        while s <= s1 + 1e-9:
            w, cells = TL.frame(hr, mi, s, wheels=NL.PRAYER_WHEELS_MAX, houses=NL.HOUSES_MAX)
            cam = [w['Camera', a] for a in 'xyz']
            look = [w['LookAt', a] for a in 'xyz']
            if back:
                f = [look[i] - cam[i] for i in range(3)]
                n = math.sqrt(sum(c * c for c in f))
                cam = [cam[i] - f[i] / n * back for i in range(3)]
            targets = []
            for k in range(NL.DANCERS):
                on = cells[NL.DANCER_CELL] or (k == 0 and cells[NL.SOLO_CELL])
                if not on:                                          # hidden: not posed (the cost cut's director)
                    continue
                x, y, z = (w[f'Dancer{k}', a] for a in 'xyz')
                if y < NL.HALL[1] - .2:                             # out of the doorway, in the courtyard
                    targets += [(f'Dancer{k}', 'head', (x, y, z + DANCER_HEAD), DANCER_H, .25),
                                (f'Dancer{k}', 'chest', (x, y, z + DANCER_CHEST), DANCER_H, .3)]
            if targets or cells[NL.DRUM_CELL]:
                targets.append(('dial', 'centre', dial, 2 * NL.DIAL['r'], .15))
            for who in ('Drummer', 'Cymbalist'):
                if not cells[NL.DRUM_CELL]:
                    continue
                x, y, z = (w[who, a] for a in 'xyz')
                if y < NL.HALL[1] - .2:
                    targets.append((who, 'head', (x, y, z + 1.55), 1.7, .25))
            for who, part, p, h, stop in targets:
                if part != 'chest':
                    sizes.setdefault(who, []).append((h / (2 * math.dist(cam, p) * tan), seg, s))
                    framed.setdefault(who, []).append(in_frame(cam, look, p))
                b = blocker(cam, p, stop)
                if b:
                    blocks.append((seg, s, f'{who} {part}', b[0], [round(c, 1) for c in b[1]]))
            s += step
    small = []
    for who, v in sizes.items():
        lo, hi = min(x[0] for x in v), max(x[0] for x in v)
        need_hi, need_lo = SHOW_MIN.get(who, SHOW_MIN['dancer'])
        if hi < need_hi or lo < need_lo:
            worst = min(v)
            small.append(f'{who} {lo * 100:.1f}–{hi * 100:.1f} % ({worst[1]} +{worst[2]:.1f} s)')
    return {'blocks': blocks, 'sizes': sizes, 'framed': framed, 'small': small}


def show_visibility_text(r):
    sz = ', '.join(f'{w} {min(x[0] for x in v) * 100:.1f}–{max(x[0] for x in v) * 100:.1f} %' for w, v in r['sizes'].items()
                   if w in ('dial', 'Dancer0', 'Dancer3', 'Drummer'))
    fr = ', '.join(f'{w} {sum(v)}/{len(v)}' for w, v in r['framed'].items() if w in ('dial', 'Dancer0', 'Dancer3'))
    by = {}
    for seg, s, who, src, p in r['blocks']:
        key = ('the prayer wheels of ' + src.split('(')[1].split(')')[0]) if src.startswith('prayer') else src
        by.setdefault(key, []).append((seg, s))
    def when(v):
        segs = {}
        for seg, t in v:
            segs.setdefault(seg, []).append(t)
        return ', '.join(f'{seg} +{min(ts):.1f}–{max(ts):.1f} s' for seg, ts in segs.items())
    blk = '; '.join(f'{src} {len(v)}× ({when(v)})' for src, v in list(by.items())[:4])
    return (f'The dial and the performers are in clear sight of the show cameras and large enough (dial ≥ {SHOW_MIN["dial"][1] * 100:.0f} %, '
            f'each dancer ≥ {SHOW_MIN["dancer"][1] * 100:.0f} % of picture height, drummer and cymbalist ≥ {SHOW_MIN["Drummer"][1] * 100:.1f} %, '
            f'every 0.5 s, Prayer wheels {NL.PRAYER_WHEELS_MAX}, Houses {NL.HOUSES_MAX}): '
            f'sizes {sz}; in frame {fr}'
            + ('' if not r['blocks'] else f'; {len(r["blocks"])} sightlines blocked: {blk}')
            + ('' if not r['small'] else '; too small: ' + ', '.join(r['small'])))


def checks(S):
    out = []
    solids = solids_of(S)
    grid = Grid(solids)
    carves = [{'poly': c[0], 'bb': _bb(c[0]), 'z0': c[1], 'z1': c[2]} for c in S.carve]
    floors = [{'poly': f[0], 'bb': _bb(f[0]), 'z': f[1]} for f in S.floors]

    def support_ok(p):
        if abs(p[1] - NL.BRIDGE['y']) <= NL.BRIDGE['half_w'] and NL.BRIDGE['x0'] - .01 <= p[0] <= NL.BRIDGE['x1'] + .01:
            return abs(p[2] - bridge_z(p[0])) < .12
        for f in floors:
            if abs(p[2] - f['z']) <= .36 and _in(f['poly'], f['bb'], p[0], p[1], .02):
                return True
        best = None
        for it in grid.near(p[0], p[1]):
            if it['z1'] <= p[2] + .36 and _in(it['poly'], it['bb'], p[0], p[1], .02):
                best = it['z1'] if best is None else max(best, it['z1'])
        return best is not None and p[2] - best <= .36

    def blocked(p):
        if any(c['z0'] <= p[2] <= c['z1'] and _in(c['poly'], c['bb'], p[0], p[1]) for c in carves):
            return None
        for it in grid.near(p[0], p[1]):
            if it['z0'] + .04 < p[2] < it['z1'] - .04 and _in(it['poly'], it['bb'], p[0], p[1], -.04):
                return it
        return None

    # 1. every trip starts and ends out of sight, or at a stall / the herder's spot
    rests = {'SS0', 'SS1', 'SS2', 'HSs'}
    all_trips = BASE_TRIPS + [tr for v in VILL_TRIPS for tr in v]       # every trip at every Houses value
    bad = []
    for tr in all_trips:
        for end, ref in (('start', tr['e'][0]), ('end', tr['e'][-1])):
            e = EDGES[abs(ref) - 1]
            at_a = (ref < 0) if end == 'end' else (ref > 0)
            name = e['a'] if at_a else e['b']
            s_ = 0.0 if at_a else e['len']
            pos, _ = edge_pose(e, s_)
            if name not in rests and visible_on(e, s_, pos, WK[tr['w']]):
                bad.append(f"{tr['w']} {end}s in the open at {name}")
    out.append((not bad, 'Every trip begins and ends out of sight (inside a door, the hall, the tunnel) or at a stall: '
                + (f'{len(TRIPS)} trips an hour at the default {NL.HOUSES_DEFAULT} houses, {len(all_trips)} across all 25 Houses values'
                   if not bad else '; '.join(sorted(set(bad))[:4]))))

    # 2./3. visible stretches stand on something and pass through nothing
    used = {}
    for tr in all_trips:
        for ref in tr['e']:
            used.setdefault(abs(ref) - 1, set()).add(tr['w'])
    n_samples, unsupported, hits = 0, [], []
    samples = []          # (point, direction, the largest walker using the edge), for the wheel check below
    for i, ws in used.items():
        e = EDGES[i]
        big = max((WK[w] for w in ws), key=lambda k: k['len'])
        steps = max(2, int(e['len'] / .25))
        for j in range(steps + 1):
            s_ = e['len'] * j / steps
            p, dr = edge_pose(e, s_)
            if not visible_on(e, s_, p, big):
                continue
            n_samples += 1
            samples.append((p, dr, big))
            if not support_ok(p):
                unsupported.append(f"{e['a']}-{e['b']} at ({p[0]:.1f}, {p[1]:.1f}, {p[2]:.2f})")
            probes = [(p[0], p[1], p[2] + .45), (p[0], p[1], p[2] + 1.3)]
            if big['kind'] == 'yak':
                f = .9 * big['scale']
                probes += [(p[0] + dr[0] * f, p[1] + dr[1] * f, p[2] + dr[2] * f + .75),
                           (p[0] - dr[0] * f, p[1] - dr[1] * f, p[2] - dr[2] * f + .75)]
            for pr in probes:
                bx = blocked(pr)
                if bx:
                    hits.append(f"{e['a']}-{e['b']} ({pr[0]:.1f}, {pr[1]:.1f}, {pr[2]:.1f}) in {bx['src']}")
                    break
    out.append((not unsupported, f'Every visible step of every route stands on rock, a terrace, a stair, a floor or the bridge deck: '
                f'{n_samples} samples' + ('' if not unsupported else f'; unsupported: {"; ".join(unsupported[:3])}')))
    out.append((not hits, 'No visible route passes through a wall, a house, a boulder, a parapet or the rock'
                + ('' if not hits else f': {len(hits)} hits, e.g. {"; ".join(hits[:2])}')))

    # 3b. no house is buried in the ground above it
    terrain = [(NL.BAND_POLY[n], z) for n, z, _, _ in NL.BANDS]
    terrain += [(rect_xy(x0, y0, x1, y1), z1) for x0, y0, x1, y1, z0, z1, _ in NL.PILLAR + NL.VILLAGE_ROCK + NL.FAR]

    def buried(houses, terr):
        res = []
        for name, cx, cy, yaw, w, d, z in houses:
            n_in, worst = 0, 0.0
            for i in range(7):
                for j in range(7):
                    x, y = NL.local_xy(cx, cy, yaw, (i / 6 - .5) * w, (j / 6 - .5) * d)
                    hi = [zt for poly, zt in terr if zt > z + .05 and NL.pip(poly, x, y)]
                    if hi:
                        n_in += 1
                        worst = max(worst, max(hi) - z)
            if n_in / 49 > .1:
                res.append(f'{name} ({n_in / 49 * 100:.0f} % of it under ground rising {worst:.1f} m)')
        return res
    sunk = buried([(h[0], h[2], h[3], h[4], h[5], h[6], h[8]) for h in NL.HOUSES + [NL.BYRE]], terrain)
    old_terr = [(rect_xy(x0, y0, x1, y1), z1) for x0, y0, x1, y1, z0, z1, _ in OLD.ROCK]
    old_sunk = buried([(f'house {k}', cx, cy, 0.0, w, d, top) for k, (cx, cy, w, d, h, top) in enumerate(OLD.HOUSES)], old_terr)
    out.append((not sunk, f'Every house stands clear of the ground above it: {len(NL.HOUSES)} houses and the byre'
                + ('' if not sunk else '; buried: ' + ', '.join(sunk)) + f' (the shipped layout buries {len(old_sunk)} of its '
                f'{len(OLD.HOUSES)}: {", ".join(old_sunk)})'))

    # 3c. house sites and wheel slots stand clear of each other and of everything else on the ground
    things = [(h[0], NL.rect_poly(h[2], h[3], h[5], h[6], h[4], .15), h[8]) for h in NL.HOUSES + [NL.BYRE]]
    others = []
    for i, (a, b) in enumerate(zip(NL.STAIR_PATH, NL.STAIR_PATH[1:])):
        na, nb = NL.stair_normal(i), NL.stair_normal(i + 1)
        poly = [(a[0]-na[0]*.82, a[1]-na[1]*.82), (b[0]-nb[0]*.82, b[1]-nb[1]*.82),
                (b[0]+nb[0]*1.25, b[1]+nb[1]*1.25), (a[0]+na[0]*1.25, a[1]+na[1]*1.25)]
        others.append(('stair flight', poly, b[2]))
    others += [('steps', flight_outline(a, b), min(a[2], b[2])) for a, b, ln in NL.LANE_SEGS if NL.is_flight(a, b)]
    others += [('grazing yak', NL.rect_poly(x, y, 2.4 * sc, 2.4 * sc, 0), z) for x, y, z, hd, sc in NL.HERD]
    others += [('flag pole', NL.rect_poly(x, y, .2, .2, 0), z) for x, y, z, hgt in NL.FLAG_POLES]
    others += [('wall', NL.rect_poly(cx, cy, L, .24, hd), z) for cx, cy, z, L, hd in NL.WALLS]
    others += [(kind, NL.rect_poly(x, y, w, d, hd if kind == 'boulder' else 0), z) for kind, x, y, z, w, d, h, hd in NL.DECOR]
    others += [('the chorten', rect_xy(NL.CHORTEN[0] - 1.3, NL.CHORTEN[1] - 1.3, NL.CHORTEN[0] + 1.3, NL.CHORTEN[1] + 1.3), NL.COURT_Z)]
    wheel_fp = [(f'wheel {k + 1}', wheel_footprint(w), w[2], w[5]) for k, w in enumerate(NL.WHEELS)]
    clashes = []
    for i, (n1, f1, z1) in enumerate(things):
        for n2, f2, z2 in things[i + 1:] + others + [(a, b, c) for a, b, c, _ in wheel_fp]:
            if abs(z1 - z2) < 3.0 and sat_overlap(f1, f2):
                clashes.append(f'{n1} and {n2}')
    wclash = []
    wgrid = Grid([{'bb': _bb(f), 'k': k} for k, (n, f, z, run) in enumerate(wheel_fp)], 2.0)
    for n2, f2, z2 in others:
        bb = _bb(f2)
        cand = set()
        for x in (bb[0], bb[2], (bb[0] + bb[2]) / 2):
            for y in (bb[1], bb[3], (bb[1] + bb[3]) / 2):
                cand.update(it['k'] for it in wgrid.near(x, y))
        for k in cand:
            n1, f1, z1, run = wheel_fp[k]
            if run == NL.STAIR_RUN and n2 in ('stair flight', 'landing'):
                continue                                     # the stair's wheels stand on its treads (the top one's roof
                                                             # reaches 7.5 cm over the landing, 1.6 m up; 3e checks walkers)
            if abs(z1 - z2) < 1.0 and sat_overlap(f1, f2):
                wclash.append(f'{n1} and {n2}')
    for k, (n1, f1, z1, r1) in enumerate(wheel_fp):
        for it in wgrid.near(*NL.WHEELS[k][:2]):
            j = it['k']
            if (j > k and wheel_fp[j][3] != r1 and abs(wheel_fp[j][2] - z1) < 1.0
                    and not (r1.endswith(' lower') and wheel_fp[j][3] == r1[:-6] + ' upper'
                             and NL.WHEELS[k][:2] == NL.WHEELS[j][:2])
                    and sat_overlap(f1, wheel_fp[j][1])):
                wclash.append(f'{n1} and {wheel_fp[j][0]}')
    out.append((not clashes, f'All {NL.HOUSES_MAX} house sites and the byre stand clear of each other, the stair, the steps, '
                'the walls, the boulders and shrubs, the flag poles, the grazing yaks and every prayer wheel'
                + ('' if not clashes else ': ' + ', '.join(clashes[:4]))))

    # 3d. the prayer wheels: every slot on the ground, clear of everything, the default ending at the end of a run, or
    # (since the chorten ring went, 2026-12-04) part-way along the one run behind the hall, out of the main views
    off = [k + 1 for k, w in enumerate(NL.WHEELS) if abs(NL.wheel_ground(w) - (w[2] - (.75 if w[5].endswith(' upper') else 0))) > 1e-6]      # the stair's: on their treads
    d0 = NL.PRAYER_WHEELS_DEFAULT
    clean = d0 == 1  # the On setting displays all wheels
    runs = []
    for w in NL.WHEELS:
        if not runs or runs[-1][0] != w[5]:
            runs.append([w[5], 0])
        runs[-1][1] += 1
    ok = len(NL.WHEELS) >= NL.PRAYER_WHEELS_MAX and not off and not wclash and clean
    out.append((ok, f'{len(NL.WHEELS)} prayer-wheel slots for the setting\'s 0–{NL.PRAYER_WHEELS_MAX}, every one on the ground and '
                f'clear of the steps, walls, boulders, poles, grazing yaks, the chorten and the other galleries; the default '
                f'{d0} is the courtyard front row, the stair and the kora as far as {NL.WHEELS[d0 - 1][5]}'
                + ('' if not off else f'; off the ground: {off[:6]}') + ('' if not wclash else '; ' + ', '.join(wclash[:4]))
                + ('' if clean else f'; the default stops part-way along {NL.WHEELS[d0][5]}')))

    # 3e. no walker brushes a prayer wheel
    wg = Grid([{'bb': (w[0] - .3, w[1] - .3, w[0] + .3, w[1] + .3), 'w': w} for w in NL.WHEELS], 1.5)
    closest = (9.0, '')
    for p, dr, big in samples:
        pts = [p]
        if big['kind'] == 'yak':
            f = .8 * big['scale']
            pts += [(p[0] + dr[0] * f, p[1] + dr[1] * f, p[2]), (p[0] - dr[0] * f, p[1] - dr[1] * f, p[2])]
        for q in pts:
            for dx in (-1.5, 0, 1.5):
                for dy in (-1.5, 0, 1.5):
                    for it in wg.near(q[0] + dx, q[1] + dy):
                        w = it['w']
                        if abs(w[2] - q[2]) > 1.2:
                            continue
                        m = math.hypot(q[0] - w[0], q[1] - w[1]) - big['w'] / 2 - NL.WHEEL_R
                        if m < closest[0]:
                            closest = (m, f"{big['label']} at ({q[0]:.1f}, {q[1]:.1f}, {q[2]:.1f})")
    out.append((closest[0] >= .03, f'No walker brushes a prayer wheel: the nearest drum is {closest[0]:.2f} m from a walker\'s side '
                f'({closest[1]}), with all {len(NL.WHEELS)} wheels in place'))

    # 4. no two walkers touch, all hour (yaks as two spheres, people as one)
    def spheres(w, p, dr):
        k = WK[w]
        if k['kind'] == 'yak':
            sc = k['scale']
            return [((p[0] + dr[0] * .62 * sc * a, p[1] + dr[1] * .62 * sc * a, p[2] + .8 * sc), .5 * sc) for a in (1, -1)]
        return [((p[0], p[1], p[2] + .9), .28)]

    def stable_yak(t):
        th = t - 3600 if t > 3500 else t                 # as timeline.py since 2026-12-03: out in the 8 s before the hour,
        gy = sm((th + 8.0) / 8.0) * (1 - sm((th - 17.5) / 6.5))   # back in from 17.5 s, home by 24 s
        x = OLD.YAK_STABLE[0] - 3.2 * gy
        sc = 1.3
        return [((x - .62 * sc, OLD.YAK_STABLE[1], NL.COURT_Z + .8 * sc), .5 * sc), ((x + .62 * sc, OLD.YAK_STABLE[1], NL.COURT_Z + .8 * sc), .5 * sc)]

    worst = (9.0, '')
    vill = {'Villager0', 'Villager1'}
    for n_h in range(NL.HOUSES_MAX + 1):        # every Houses value: the villagers' homes change with it
        by_w = by_walker(BASE_TRIPS + VILL_TRIPS[n_h])
        names = list(by_w)
        t = 0.0
        while t < 3600:
            poses = {w: pose(w, t, by_w) for w in names}
            bodies = {w: spheres(w, *poses[w][:2]) for w in names}
            bodies['StableYak'] = stable_yak(t)
            ks = list(bodies)
            for i in range(len(ks)):
                for j in range(i + 1, len(ks)):
                    if n_h and ks[i] not in vill and ks[j] not in vill:
                        continue    # pairs without a villager are the same at every count: checked at 0
                    pi_, pj_ = poses.get(ks[i]), poses.get(ks[j])
                    if (pi_ and not pi_[2] and not pi_[4]) or (pj_ and not pj_[2] and not pj_[4]):
                        continue    # one of them is at rest out of sight (in the hall, a house, the byre, beyond the gate)
                    for (c1, r1) in bodies[ks[i]]:
                        for (c2, r2) in bodies[ks[j]]:
                            g = math.dist(c1, c2) - r1 - r2
                            if g < worst[0]:
                                worst = (g, f'{ks[i]} and {ks[j]} at {int(t // 60):02d}:{t % 60:04.1f} with {n_h} houses')
            t += .5
    out.append((worst[0] >= .05, f'No two walkers touch at any half second of the hour, at any Houses value 0–{NL.HOUSES_MAX}: '
                f'closest {worst[0]:.2f} m ({worst[1]})'))

    # 5. portals deep enough for the largest walker that uses them
    shallow = []
    for i, ws in used.items():
        e = EDGES[i]
        if e['vis'] == 'door':
            need = max(WK[w]['len'] / 2 + NL.HIDE_PAD for w in ws)
            if e['len'] < need:
                shallow.append(f"{e['a']} ({e['len']:.2f} < {need:.2f})")
        if e['vis'] == 'well':
            need = max(WK[w]['h'] + .1 for w in ws)
            drop = e['pts'][0][2] - e['pts'][-1][2]
            if drop < need:
                shallow.append(f"well ({drop:.2f} < {need:.2f})")
    out.append((not shallow, 'Every doorway and the well are deep enough to swallow the largest walker using them'
                + ('' if not shallow else ': ' + ', '.join(shallow))))

    # 6. nobody crosses the courtyard or walks the kora during a show, and nothing moves in the stable during the hour show
    clash = []
    t = 0.0
    by_all = [by_walker(BASE_TRIPS + VILL_TRIPS[n_h]) for n_h in range(NL.HOUSES_MAX + 1)]
    while t < 3600:
        tq = t % 900
        quarter_show = tq < 30 or tq >= 880
        hour_show = t < 30 or t >= 3580
        for n_h, by_w in enumerate(by_all):
            for w in by_w:
                if n_h and w not in vill:
                    continue
                pos, dr, vis, ei, moving = pose(w, t, by_w)
                kind = EDGES[ei]['kind']
                if quarter_show and moving and kind in ('court', 'kora'):
                    clash.append(f'{w} on the courtyard at {int(t // 60):02d}:{t % 60:02.0f}')
                if hour_show and moving and kind in ('stable', 'well'):
                    clash.append(f'{w} moving in the stable at {int(t // 60):02d}:{t % 60:02.0f}')
        t += 1.0
    out.append((not clash, 'Nobody crosses the courtyard or walks the kora during a show, and the stable is still during the hour show'
                + ('' if not clash else ': ' + '; '.join(clash[:3]))))

    # 7. grades
    worst_flat, worst_tun = 0.0, 0.0
    for e in EDGES:
        for p, q in zip(e['pts'], e['pts'][1:]):
            h = math.hypot(q[0] - p[0], q[1] - p[1])
            if h < 1e-6:
                continue
            g = abs(q[2] - p[2]) / h
            if e['kind'] in ('lane', 'court', 'kora', 'landing', 'ledge', 'stable'):
                worst_flat = max(worst_flat, g)
            if e['kind'] == 'tunnel':
                worst_tun = max(worst_tun, g)
    out.append((worst_flat <= .03 and worst_tun <= .25, f'Lanes, the kora, landings and floors are level (steepest {worst_flat * 100:.1f} %); '
                f'the spiral tunnel climbs at most {worst_tun * 100:.0f} %, inside the 25 % a laden yak can walk'))

    # 8. camera: the dial in the Still view, houses framed, and every Journey stop clear of the rock
    ex, ey, ez, tx, ty, tz = NL.CONCEPT_VIEW
    d = OLD.DIAL
    fwd = (tx - ex, ty - ey, tz - ez)
    fl = math.sqrt(sum(c * c for c in fwd))
    fwd = tuple(c / fl for c in fwd)
    right = (fwd[1], -fwd[0], 0.0)
    rl = math.hypot(*right)
    right = (right[0] / rl, right[1] / rl, 0.0)
    up = (right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0])
    T30 = math.tan(math.radians(30))

    def ndc(p):
        v = (p[0] - ex, p[1] - ey, p[2] - ez)
        depth = sum(v[k] * fwd[k] for k in range(3))
        return (sum(v[k] * right[k] for k in range(3)) / (depth * T30 * 16 / 9), sum(v[k] * up[k] for k in range(3)) / (depth * T30))
    frac = (ndc((d['x'], d['y'], d['z'] + d['r']))[1] - ndc((d['x'], d['y'], d['z'] - d['r']))[1]) / 2
    out.append((frac >= .10, f"The dial is {frac * 100:.1f} % of picture height in the Still view (needs 10 %)"))
    framed = []
    for k, (name, typ, cx, cy, yaw, w, dd, h, z) in enumerate(NL.HOUSES):
        front = [NL.local_xy(cx, cy, yaw, su * w / 2, -dd / 2) + (z + sz,) for su in (-1, 1) for sz in (0.0, h)]
        if sum(1 for p in front if all(abs(c) <= 1 for c in ndc(p))) >= 3:
            framed.append(k + 1)
    at_default = [k for k in framed if k <= NL.HOUSES_DEFAULT]
    out.append((len(at_default) >= 9, f'The Still view frames {len(at_default)} of the default {NL.HOUSES_DEFAULT} houses '
                f'(the concept shows about nine): sites {", ".join(map(str, framed))}'))
    near = []
    for k, stop in enumerate(NL.JOURNEY):
        eye = stop[:3]
        dmin = 99.0
        for it in solids:
            bb = it['bb']
            dx = max(bb[0] - eye[0], 0, eye[0] - bb[2])
            dy = max(bb[1] - eye[1], 0, eye[1] - bb[3])
            dz = max(it['z0'] - eye[2], 0, eye[2] - it['z1'])
            dmin = min(dmin, math.sqrt(dx * dx + dy * dy + dz * dz))
        near.append(dmin)
    out.append((min(near) >= 1.5, 'Every Journey stop is at least 1.5 m from the rock and buildings: '
                + ', '.join(f'{k + 1}: {v:.1f} m' for k, v in enumerate(near))))

    # 9. the props that stand still stand on the ground: every grazing yak with ground at least 2.5 m x its scale all
    # round, every flag pole with 0.5 m, every boulder and shrub with ground under its whole footprint (a grazing yak
    # stood over the void in front of terrace H until 2026-12-03; tests/test_monastery_props_on_ground.py)
    def gap_within(x, y, z, r):
        for i in range(1, max(2, int(r / .1)) + 1):
            for k in range(72):
                px, py = x + r * i / max(2, int(r / .1)) * math.cos(k * math.tau / 72), y + r * i / max(2, int(r / .1)) * math.sin(k * math.tau / 72)
                t = NL.top_z(px, py)
                if t is None or t < z - 1e-6:
                    return True
        return False
    afloat = [f'grazing yak {k + 1} at ({x}, {y})' for k, (x, y, z, hd, sc) in enumerate(NL.HERD)
              if NL.top_z(x, y) != z or gap_within(x, y, z, 2.5 * sc)]
    afloat += [f'flag pole at ({x}, {y})' for x, y, z, hgt in NL.FLAG_POLES if NL.top_z(x, y) != z or gap_within(x, y, z, .5)]
    afloat += [f'{d[0]} at ({d[1]}, {d[2]})' for d in NL.DECOR if not NL.on_ground(d, 0.0)]
    out.append((not afloat, f'Fixed props stand on ground: all {len(NL.HERD)} grazing yaks (2.5 m x scale of ground all round), '
                f'{len(NL.FLAG_POLES)} flag poles (0.5 m) and {len(NL.DECOR)} boulders and shrubs (their whole footprint)'
                + ('' if not afloat else '; off the ground: ' + ', '.join(afloat[:4]))))

    # 10. the hour show and the solos: the dial and the performers in clear sight and large enough (Will, 2026-12-03:
    # "last time the view was too far away AND obstructed by the prayer wheels"; tests/test_monastery_layout.py)
    vis = show_visibility(S)
    out.append((not vis['blocks'] and not vis['small'], show_visibility_text(vis)))
    return out


# ---- output --------------------------------------------------------------------------------------------------------
# The Level Settings form: the fields of wfsource/source/oas/monasterysettings.oas and global_settings.inc, plus the
# proposed Houses slider (the German village's TYPEENTRYINT32(Houses,,0,24,13,...) pattern, here 0-24 with default 14),
# Prayer wheels slider (0-500, default 108, stepping 5 a press with the slider-steps plan) and Cloud sea choice
# (Translucent | Opaque, for evaluation on the device).
SETTINGS_FORM = [
    {'title': 'Cloudgate Gompa', 'fields': [
        {'key': 'Camera motion', 'kind': 'choice', 'options': ['Journey', 'Still'], 'def': 0,
         'help': 'Climb and circle the monastery or hold the front view'},
        {'key': 'Window lights', 'kind': 'bool', 'def': 1, 'help': 'Light the windows at dusk'},
        {'key': 'Snowfall', 'kind': 'choice', 'options': ['Winter months', 'On', 'Off'], 'def': 0,
         'help': 'Falling snow in December to February only or always or never'},
        {'key': 'Houses', 'kind': 'slider', 'min': 0, 'max': NL.HOUSES_MAX, 'def': NL.HOUSES_DEFAULT,
         'help': 'Number of houses in the village; the monastery, the byre and the stair remain'},
        {'key': 'Prayer wheels', 'kind': 'slider', 'min': 0, 'max': NL.PRAYER_WHEELS_MAX, 'def': NL.PRAYER_WHEELS_DEFAULT,
         'stepUp': 5, 'stepDown': 5,       # proposed: docs/plans/2026-12-03-slider-up-down-steps.md
         'help': 'Number of prayer wheels: the courtyard gallery, the chorten and the kora first, then the village lanes'},
        {'key': 'Cloud sea', 'kind': 'choice', 'options': ['Translucent', 'Opaque'], 'def': 0,
         'help': 'Mist the cliff fades into, or a solid sea of cloud'},
    ]},
    {'title': 'Display', 'fields': [
        {'key': 'Show framerate', 'kind': 'bool', 'def': 0, 'help': 'Show the frames per second overlay at the bottom right'},
    ]},
]

def camera_spline(stops, per=20):
    pts = []
    n = len(stops)
    for i in range(n):
        p0, p1, p2, p3 = (stops[(i + k - 1) % n][:3] for k in range(4))
        for j in range(per):
            u = j / per
            pts.append([round(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * u + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * u * u
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * u ** 3), 2) for c in range(3)])
    return pts


def pack(S, edges, trips, journey, cloud_z, herd, stable, cloud=None):
    return {
        'boxes': S.boxes, 'prisms': S.prisms, 'discs': S.discs, 'quads': S.quads, 'labels': S.labels, 'portals': S.portals, 'zones': S.zones,
        'edges': [{'a': e['a'], 'b': e['b'], 'kind': e['kind'], 'where': e['where'], 'vis': e['vis'],
                   'pts': [[round(c, 3) for c in p] for p in e['pts']]} for e in edges],
        'trips': trips, 'journey': [list(s) for s in journey], 'route': camera_spline(journey), 'cloud': cloud_z,
        'cloudLayers': cloud['layers'] if cloud else None, 'cloudFloor': cloud['floor'] if cloud else None,
        'herd': [list(h) for h in herd], 'stable': list(stable),
    }


def main():
    new = build_new()
    old = build_old()
    results = checks(new)
    old_edges, old_trips = old_paths_and_trips()
    data = {
        'col': COL, 'hidePad': NL.HIDE_PAD,
        'walkers': list(WK.values()),
        'peaks': peaks(new),
        'views': {
            'concept': {'eye': NL.CONCEPT_VIEW[:3], 'target': NL.CONCEPT_VIEW[3:], 'fov': 60},
            'bridge': {'eye': NL.BRIDGE_VIEW[:3], 'target': NL.BRIDGE_VIEW[3:], 'fov': 60},
            'top': {'eye': [5, 0.01, 160], 'target': [5, 0, 0], 'ortho': 118},
            'side': {'eye': [8, -200, 8], 'target': [8, 0, 8], 'ortho': 116},
            'xray': {'eye': [37, -17, 15], 'target': [17, 4, 10.5], 'fov': 60, 'mode': 'xray'},
            'stable': {'eye': [22.6, 1.7, 20.7], 'target': [18.0, 8.6, 18.0], 'fov': 60},   # from the stable's south-east corner, over the well
            'village': {'eye': [-48, -48, 19], 'target': [-18, -8, 5], 'fov': 60},
            'kora': {'eye': [32.0, 30.0, 30.5], 'target': [12.0, 13.5, 18.5], 'fov': 60},
            'shipped': {'eye': OLD.FRONT[:3], 'target': OLD.FRONT[3:], 'fov': 60},
        },
        'new': dict(pack(new, EDGES, BASE_TRIPS, NL.JOURNEY, NL.CLOUD_Z, NL.HERD, NL.STABLE,
                         cloud={'layers': [list(l) for l in NL.CLOUD_LAYERS], 'floor': NL.CLOUD_FLOOR}), vtrips=VILL_TRIPS,
                    wheels=[[w[0], w[1], w[2], round(w[3], 3), round(w[4], 3)] for w in NL.WHEELS]),
        'wheels': {'min': 0, 'max': NL.PRAYER_WHEELS_MAX, 'def': NL.PRAYER_WHEELS_DEFAULT, 'r': NL.WHEEL_R},
        'houses': {'min': 0, 'max': NL.HOUSES_MAX, 'def': NL.HOUSES_DEFAULT},
        'settings': SETTINGS_FORM,
        'old': pack(old, *old_paths_and_trips(), OLD.JOURNEY, OLD.CLOUD_Z, OLD.HERD, OLD.STABLE),
        'checks': [{'ok': ok, 'text': text} for ok, text in results],
    }
    del old_edges, old_trips
    js = (HERE / 'gompa3d.js').read_text()
    html = (HERE / 'layout-3d.template.html').read_text()
    html = html.replace('/*DATA*/', 'window.GOMPA = ' + json.dumps(data, separators=(',', ':')) + ';').replace('/*JS*/', js)
    (HERE / 'layout-3d.html').write_text(html)
    (HERE / 'checks.json').write_text(json.dumps(data['checks'], indent=1) + '\n')
    for ok, text in results:
        print(('PASS ' if ok else 'FAIL ') + text)
    print(f"layout-3d.html: {len(html) / 1024:.0f} KB, {len(new.boxes)} blocks and {len(new.prisms)} prisms (layout 2), {len(old.boxes)} (shipped), "
          f"{len(EDGES)} path edges, {len(TRIPS)} trips an hour")
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == '__main__':
    sys.exit(main())
