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
    'cream': '#f6f1e2', 'water': '#9cc8ea', 'glow': '#f2b84a',
}


def sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ---- scene: placeholder geometry plus the volumes the checks need ---------------------------------------------------
class Scene:
    def __init__(self):
        self.boxes = []        # [x0, y0, z0, x1, y1, z1, top colour, side colour, flags, house]  flags: 1 solid, 2 no outline;
        #                        house: 0, or the site number (1-24) of the house it belongs to (the Houses setting)
        self.grp = 0           # the house group new geometry goes into
        self.discs = []        # [x, y, z, r, colour, n]: a disc facing -Y (the dial)
        self.quads = []        # [[12 floats], colour]
        self.carve = []        # openings walkers may pass through (doorways, the well, the gatehouse passage)
        self.floors = []       # floors inside openings, for the support check: (x0, y0, x1, y1, z)
        self.labels = []       # [text, x, y, z, size]
        self.portals = []      # [x0, y0, z0, x1, y1, z1, name]
        self.zones = []        # [x0, y0, z0, x1, y1, z1, colour]: translucent marker volumes (the shipped layout)

    def box(self, x0, y0, z0, x1, y1, z1, top, side=None, solid=True, outline=True):
        self.boxes.append([round(v, 3) for v in (x0, y0, z0, x1, y1, z1)] + [top, side or top, (1 if solid else 0) | (0 if outline else 2),
                                                                           self.grp])

    def recess(self, x0, y0, z0, x1, y1, z1, name=None, carve_pad=0.0):
        """A dark opening: drawn black, not solid, and carved out for the checks."""
        self.box(x0, y0, z0, x1, y1, z1, 'black', solid=False, outline=False)
        self.carve.append((x0 - carve_pad, y0 - carve_pad, z0 - 0.05, x1 + carve_pad, y1 + carve_pad, z1))
        self.floors.append((x0, y0, x1, y1, z0))
        if name:
            self.portals.append([x0, y0, z0, x1, y1, z1, name, self.grp])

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


def house(S, name, cx, cy, w, d, h, z, door='S', walls='white', roof='roofred', windows=True):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    S.box(x0, y0, z, x1, y1, z + h, walls)
    S.box(x0 - .02, y0 - .02, z + h - .55, x1 + .02, y1 + .02, z + h - .1, 'darkred', solid=False, outline=False)
    S.box(x0 - .3, y0 - .3, z + h, x1 + .3, y1 + .3, z + h + .35, roof)
    if door == 'S':
        S.recess(cx - .45, y0 - .04, z, cx + .45, y0 + 1.3, z + 1.9, name)
        if windows:
            for dx in (-w * .3, w * .3):
                S.box(cx + dx - .25, y0 - .05, z + h * .55, cx + dx + .25, y0, z + h * .55 + .55, 'glow', solid=False, outline=False)
            if h > 3.2:                                 # an upper window on the taller houses
                S.box(cx - .25, y0 - .05, z + h - 1.15, cx + .25, y0, z + h - .7, 'glow', solid=False, outline=False)
    elif door == 'B':                                   # the byre: a wide door, deep enough for the whole pack yak
        S.recess(cx - .7, y0 - .04, z, cx + .7, y0 + 2.6, z + 2.0, name)
    S.label(name, cx, y0, z + h + .9, 0)


def stair_flight(S, xa, xb, y0, y1, zb, base, steps, rise, tread, parapet=True):
    d = 1 if xb > xa else -1
    for i in range(steps):
        a, b2 = xa + d * tread * i, xa + d * tread * (i + 1)
        top = zb + rise * (i + 1)
        S.box(min(a, b2), y0, base, max(a, b2), y1, top, 'stone', 'wall')
        if parapet:
            S.box(min(a, b2), y0 - .14, top, max(a, b2), y0, top + .75, 'white', solid=True, outline=False)


def step_flight(S, x0, x1, ya, yb, za, zb):
    n = max(1, round((za - zb) / 0.32))
    rise, tread = (za - zb) / n, abs(yb - ya) / n
    for i in range(n):
        y_hi, y_lo = ya - tread * i, ya - tread * (i + 1)
        S.box(x0, y_lo, zb, x1, y_hi, za - rise * (i + 1), 'stone', 'wall')


def monastery(S, stable, wheel_row_to=None):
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
    for name, x0, y0, x1, y1, top in NL.TERRACES:
        S.box(x0, y0, NL.BASE, x1, y1, top, 'grass', 'wall')
    for (xa, xb, y0, y1, zb) in NL.FLIGHTS:
        stair_flight(S, xa, xb, y0, y1, zb, NL.STAIR_BASE, NL.STAIR_STEPS, NL.STAIR_RISE, NL.STAIR_TREAD)
    for k, (x0, x1, y0, y1, z) in enumerate(NL.LANDINGS):
        S.box(x0, y0, NL.STAIR_BASE, x1, y1, z + .001, 'stone', 'wall')
        if k:
            S.box(x0, y0 - .14, z, x1, y0, z + .75, 'white', outline=False)
    for f in NL.STEP_FLIGHTS:
        step_flight(S, *f)
    for k, h in enumerate(NL.HOUSES):
        S.grp = k + 1
        house(S, *h)
    S.grp = 0
    name, cx, cy, w, d, h, z = NL.BYRE
    house(S, name, cx, cy, w, d, h, z, door='B', walls='darkwood', roof='wood', windows=False)
    for x, y, z, hgt in NL.FLAG_POLES:
        S.box(x - .07, y - .07, z, x + .07, y + .07, z + hgt, 'darkwood', solid=False, outline=False)
    monastery(S, NL.STABLE)
    # the hall's west door, the stable's stalls and the well
    hx, hy = NL.HALL_WEST_DOOR
    S.recess(hx - 1.0, hy - .04, NL.COURT_Z, hx + 1.0, hy + 2.6, NL.COURT_Z + 2.6, 'Hall west door')
    for sx in (20.3, 21.7):
        S.box(sx - .05, 7.6, NL.COURT_Z, sx + .05, 9.6, NL.COURT_Z + 1.2, 'darkwood')
    wx0, wy0, wx1, wy1, wz0, wz1 = NL.WELL
    S.box(wx0, wy0, wz1 - .02, wx1, wy1, wz1 + .025, 'black', solid=False, outline=False)
    S.carve.append((wx0, wy0, wz0 - .05, wx1, wy1, wz1 + .1))
    S.carve.append((19.0, -0.4, wz0 - .05, 23.0, wy0 + .1, wz0 + 2.0))    # the passage at the well's foot, into the tunnel
    S.portals.append([wx0, wy0, wz1, wx1, wy1, wz1 + .05, 'Stable well'])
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
                          ('Switchback stair, 4 flights', -9.0, -5.4, 17.0), ('Village terraces T1–T5', -30.0, -16.0, 9.0),
                          ('Byre: the pack yak', NL.BYRE[1], NL.BYRE[2] - 1.6, 11.6), ('Hall west door', NL.HALL_WEST_DOOR[0], NL.HALL_WEST_DOOR[1], 21.6),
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


def bridge_z(x):
    b = NL.BRIDGE
    u = (x - b['x0']) / (b['x1'] - b['x0'])
    return b['z'] + .1 - 4 * b['sag'] * u * (1 - u)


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


# ---- the path network and the timetable (layout 2) ----------------------------------------------------------------
def edge_points(a, b, kind, pts):
    if pts:
        return [tuple(p) for p in pts]
    pa, pb = NL.N[a], NL.N[b]
    if kind == 'bridge':
        out = []
        for i in range(25):
            u = i / 24
            x = pa[0] + (pb[0] - pa[0]) * u
            out.append((x, pa[1], bridge_z(x)))
        out[0] = pa
        out[-1] = pb
        return out
    return [pa, pb]


def plen(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


EDGES = []
for (a, b, kind, where, pts) in NL.E:
    P = edge_points(a, b, kind, pts)
    vis = 'h' if kind == 'tunnel' else ('door' if kind == 'door' else ('well' if kind == 'well' else 'v'))
    EDGES.append({'a': a, 'b': b, 'kind': kind, 'where': where, 'pts': P, 'len': plen(P), 'vis': vis})

ADJ = {}
for i, e in enumerate(EDGES):
    ADJ.setdefault(e['a'], []).append((i, False, e['b']))
    ADJ.setdefault(e['b'], []).append((i, True, e['a']))


def route(src, dst):
    """Shortest route on the network: a list of (edge index, reversed)."""
    best = {src: 0.0}
    prev = {}
    q = [(0.0, src)]
    while q:
        d, u = heapq.heappop(q)
        if u == dst:
            break
        if d > best.get(u, 1e18):
            continue
        for i, rev, v in ADJ.get(u, []):
            nd = d + EDGES[i]['len']
            if nd < best.get(v, 1e18):
                best[v] = nd
                prev[v] = (u, i, rev)
                heapq.heappush(q, (nd, v))
    if dst not in prev and dst != src:
        raise SystemExit(f'no route {src} -> {dst}')
    out = []
    v = dst
    while v != src:
        u, i, rev = prev[v]
        out.append((i, rev))
        v = u
    return out[::-1]


WK = {w[0]: {'id': w[0], 'kind': w[1], 'scale': w[2], 'col': w[3], 'label': w[4],
             'len': NL.KINDS[w[1]][0] * w[2], 'w': NL.KINDS[w[1]][1] * w[2], 'h': NL.KINDS[w[1]][2] * w[2]} for w in NL.WALKERS}


def trip(w, legs, t0, speed=None, day=False, steady=False):
    """A walker's timed trip along a route: {'w', 'e': [signed 1-based edge ids], 't': [times at edge boundaries]}.
    steady: one pace throughout (the caravan, so its spacing never closes up on a climb)."""
    v = speed or NL.SPEED[WK[w]['kind']]
    ts = [t0]
    ids = []
    for i, rev in legs:
        e = EDGES[i]
        ts.append(ts[-1] + e['len'] / (v * (1.0 if steady else NL.SLOW.get(e['kind'], 1.0))))
        ids.append(-(i + 1) if rev else i + 1)
    return {'w': w, 'e': ids, 't': [round(t, 3) for t in ts], 'day': 1 if day else 0}


def dist_to(legs, name):
    """Distance along a route until it reaches node `name`."""
    acc = 0.0
    for i, rev in legs:
        e = EDGES[i]
        acc += e['len']
        if (e['a'] if rev else e['b']) == name:
            return acc
    return acc


def timetable(n_houses=NL.HOUSES_DEFAULT, villagers=True, others=True):
    """The hour's trips with n_houses houses: the caravan and the pack yak (others) and the villagers (villagers)."""
    trips = []
    v = NL.SPEED['yak']
    gap_t = NL.CARAVAN_GAP / v
    for q in range(4):
        base = 900.0 * q
        for k, tq in enumerate(NL.CROSSINGS):
            n = 3 * q + k
            inbound = n % 2 == 0
            T = base + tq
            if not others:
                continue
            if inbound:
                order = [('CaravanYak0', 'SS0'), ('CaravanYak1', 'SS1'), ('CaravanYak2', 'SS2'), ('Herder', 'HSs')]
                for j, (w, dst) in enumerate(order):
                    trips.append(trip(w, route('BEY', dst), T + j * gap_t, speed=v, steady=True))
            else:
                order = [('CaravanYak2', 'SS2'), ('CaravanYak1', 'SS1'), ('CaravanYak0', 'SS0'), ('Herder', 'HSs')]
                legs = {src: route(src, 'BEY') for _, src in order}
                to_well = {src: dist_to(l, 'WLt') for src, l in legs.items()}
                far = max(to_well.values())
                for j, (w, src) in enumerate(order):     # staggered so they reach the well, where the routes join, a gap apart
                    trips.append(trip(w, legs[src], T + j * gap_t + (far - to_well[src]) / v, speed=v, steady=True))
        if villagers and n_houses:
            t_up, picks_up = NL.VILLAGER_UP
            trips.append(trip('Villager0', route(NL.HOUSES[picks_up[q] % n_houses][0] + 'i', 'HDi'), base + t_up, day=True))
            t_dn, picks_dn = NL.VILLAGER_DOWN
            trips.append(trip('Villager1', route('HDi', NL.HOUSES[picks_dn[q] % n_houses][0] + 'i'), base + t_dn, day=True))
        if not others:
            continue
        t_pk, rest = NL.PACK
        up = trip('PackYak', route('BYi', 'HDi'), base + t_pk, day=True)
        trips.append(up)
        trips.append(trip('PackYak', route('HDi', 'BYi'), up['t'][-1] + rest, day=True))
    return trips


BASE_TRIPS = timetable(villagers=False)                                  # the caravan and the pack yak: the same at any count
VILL_TRIPS = [timetable(n, others=False) for n in range(NL.HOUSES_MAX + 1)]   # the villagers, for each Houses value 0-24
TRIPS = BASE_TRIPS + VILL_TRIPS[NL.HOUSES_DEFAULT]


def edge_pose(e, s):
    """Point and unit direction at distance s from the edge's first point."""
    pts = e['pts']
    s = max(0.0, min(e['len'], s))
    acc = 0.0
    for p, q in zip(pts, pts[1:]):
        d = math.dist(p, q)
        if acc + d >= s or q is pts[-1]:
            u = 0.0 if d == 0 else (s - acc) / d
            pos = tuple(p[k] + (q[k] - p[k]) * u for k in range(3))
            dr = tuple((q[k] - p[k]) / (d or 1) for k in range(3))
            return pos, dr
        acc += d
    return pts[-1], (1, 0, 0)


def visible_on(e, s, pos, wk):
    if e['vis'] == 'h':
        return False
    if e['vis'] == 'door':
        return s < wk['len'] / 2 + NL.HIDE_PAD
    if e['vis'] == 'well':
        return e['pts'][0][2] - pos[2] < wk['h'] + .1
    return True


def by_walker(trips):
    out = {}
    for tr in sorted(trips, key=lambda r: r['t'][0]):
        out.setdefault(tr['w'], []).append(tr)
    return out


BY_W = by_walker(TRIPS)


def pose(w, t, by_w=None):
    """(position, direction, visible, edge index, moving) of walker w at second t of the hour (hourly periodic)."""
    trips = (by_w or BY_W)[w]
    cur = None
    for tr in trips:
        if tr['t'][0] <= t:
            cur = tr
    if cur is None:
        cur = trips[-1]
    if cur['t'][0] <= t < cur['t'][-1]:
        ts = cur['t']
        k = max(i for i in range(len(ts) - 1) if ts[i] <= t)
        ref = cur['e'][k]
        e = EDGES[abs(ref) - 1]
        frac = (t - ts[k]) / (ts[k + 1] - ts[k])
        s = e['len'] * (1 - frac if ref < 0 else frac)
        pos, dr = edge_pose(e, s)
        if ref < 0:
            dr = tuple(-c for c in dr)
        return pos, dr, visible_on(e, s, pos, WK[w]), abs(ref) - 1, True
    ref = cur['e'][-1]
    e = EDGES[abs(ref) - 1]
    s = 0.0 if ref < 0 else e['len']
    pos, dr = edge_pose(e, s - 1e-3 if ref > 0 else 1e-3)
    if ref < 0:
        dr = tuple(-c for c in dr)
    return pos, dr, visible_on(e, s, pos, WK[w]), abs(ref) - 1, False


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
def inside(p, bx, pad=0.0):
    return bx[0] - pad <= p[0] <= bx[3] + pad and bx[1] - pad <= p[1] <= bx[4] + pad and bx[2] - pad <= p[2] <= bx[5] + pad


def checks(S):
    out = []
    solids = [b for b in S.boxes if b[8] & 1]
    carves = [(c[0], c[1], c[2], c[3], c[4], c[5]) for c in S.carve]

    def support_ok(p):
        if abs(p[1] - NL.BRIDGE['y']) <= NL.BRIDGE['half_w'] and NL.BRIDGE['x0'] - .01 <= p[0] <= NL.BRIDGE['x1'] + .01:
            return abs(p[2] - bridge_z(p[0])) < .12
        best = None
        for f in S.floors:
            if f[0] - .02 <= p[0] <= f[2] + .02 and f[1] - .02 <= p[1] <= f[3] + .02 and abs(p[2] - f[4]) <= .36:
                return True
        for bx in solids:
            if bx[0] - .02 <= p[0] <= bx[3] + .02 and bx[1] - .02 <= p[1] <= bx[4] + .02 and bx[5] <= p[2] + .36:
                best = bx[5] if best is None else max(best, bx[5])
        return best is not None and p[2] - best <= .36

    def blocked(p):
        if any(inside(p, c) for c in carves):
            return None
        for bx in solids:
            if bx[0] + .04 < p[0] < bx[3] - .04 and bx[1] + .04 < p[1] < bx[4] - .04 and bx[2] + .04 < p[2] < bx[5] - .04:
                return bx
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
            s = 0.0 if at_a else e['len']
            pos, _ = edge_pose(e, s)
            if name not in rests and visible_on(e, s, pos, WK[tr['w']]):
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
    for i, ws in used.items():
        e = EDGES[i]
        big = max((WK[w] for w in ws), key=lambda k: k['len'])
        steps = max(2, int(e['len'] / .25))
        for j in range(steps + 1):
            s = e['len'] * j / steps
            p, dr = edge_pose(e, s)
            if not visible_on(e, s, p, big):
                continue
            n_samples += 1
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
                    hits.append(f"{e['a']}-{e['b']} ({pr[0]:.1f}, {pr[1]:.1f}, {pr[2]:.1f}) in box {bx[:6]}")
                    break
    out.append((not unsupported, f'Every visible step of every route stands on rock, a stair, a floor or the bridge deck: '
                f'{n_samples} samples' + ('' if not unsupported else f'; unsupported: {"; ".join(unsupported[:3])}')))
    out.append((not hits, 'No visible route passes through a wall, a house, a parapet or the rock'
                + ('' if not hits else f': {len(hits)} hits, e.g. {"; ".join(hits[:2])}')))

    # 3b. no house is buried in the terrace above it
    def buried(houses, blocks):
        out_ = []
        for name, cx, cy, w, d, h, z in houses:
            x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
            for bx in blocks:
                ox = min(x1, bx[2]) - max(x0, bx[0])
                oy = min(y1, bx[3]) - max(y0, bx[1])
                if ox > 0 and oy > 0 and ox * oy > .1 * w * d and bx[5] > z + .05:
                    out_.append(f'{name} ({ox * oy / (w * d) * 100:.0f} % of it under a block rising {bx[5] - z:.1f} m)')
                    break
        return out_
    blocks = [(x0, y0, x1, y1, z0, z1) for x0, y0, x1, y1, z0, z1, _ in NL.PILLAR + NL.FAR]
    blocks += [(x0, y0, x1, y1, NL.BASE, top) for _, x0, y0, x1, y1, top in NL.TERRACES]
    sunk = buried(NL.HOUSES + [NL.BYRE], blocks)
    old_blocks = [(x0, y0, x1, y1, z0, z1) for x0, y0, x1, y1, z0, z1, _ in OLD.ROCK]
    old_sunk = buried([(f'house {k}', cx, cy, w, d, h, top) for k, (cx, cy, w, d, h, top) in enumerate(OLD.HOUSES)], old_blocks)
    out.append((not sunk, f'Every house stands clear of the terrace above it: {len(NL.HOUSES)} houses and the byre'
                + ('' if not sunk else '; buried: ' + ', '.join(sunk)) + f' (the shipped layout buries {len(old_sunk)} of its '
                f'{len(OLD.HOUSES)}: {", ".join(old_sunk)})'))

    # 3c. house sites stand clear of each other, the byre, the stair, the step flights and the grazing herd
    def fp(cx, cy, w, d, pad=0.0):
        return (cx - w / 2 - pad, cy - d / 2 - pad, cx + w / 2 + pad, cy + d / 2 + pad)
    def overlap(a, b):
        return min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-6
    things = [(h[0], fp(h[1], h[2], h[3], h[4], .15), h[6]) for h in NL.HOUSES + [NL.BYRE]]
    others = [('stair flight', (min(xa, xb), y0, max(xa, xb), y1), zb) for xa, xb, y0, y1, zb in NL.FLIGHTS]
    others += [('landing', (x0, y0, x1, y1), z) for x0, x1, y0, y1, z in NL.LANDINGS]
    others += [('step flight', (x0, min(ya, yb), x1, max(ya, yb)), zb) for x0, x1, ya, yb, za, zb in NL.STEP_FLIGHTS]
    others += [('grazing yak', fp(x, y, 2.4 * s, 2.4 * s), z) for x, y, z, hd, s in NL.HERD]
    others += [('flag pole', fp(x, y, .2, .2), z) for x, y, z, hgt in NL.FLAG_POLES]
    clashes = []
    for i, (n1, f1, z1) in enumerate(things):
        for n2, f2, z2 in things[i + 1:] + others:
            if overlap(f1, f2) and abs(z1 - z2) < 3.0:
                clashes.append(f'{n1} and {n2}')
    out.append((not clashes, f'All {NL.HOUSES_MAX} house sites and the byre stand clear of each other, the stair, the step '
                'flights, the flag poles and the grazing yaks' + ('' if not clashes else ': ' + ', '.join(clashes[:4]))))

    # 4. no two walkers touch, all hour (yaks as two spheres, people as one)
    def spheres(w, p, dr):
        k = WK[w]
        if k['kind'] == 'yak':
            s = k['scale']
            return [((p[0] + dr[0] * .62 * s * a, p[1] + dr[1] * .62 * s * a, p[2] + .8 * s), .5 * s) for a in (1, -1)]
        return [((p[0], p[1], p[2] + .9), .28)]

    def stable_yak(t):
        gy = sm((t - .4) / 2.6) * (1 - sm((t - 19) / 3.5)) if t < 30 else 0.0
        x = OLD.YAK_STABLE[0] - 3.2 * gy
        s = 1.3
        return [((x - .62 * s, OLD.YAK_STABLE[1], NL.COURT_Z + .8 * s), .5 * s), ((x + .62 * s, OLD.YAK_STABLE[1], NL.COURT_Z + .8 * s), .5 * s)]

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

    # 6. nobody crosses the courtyard during a show, and nothing moves in the stable during the hour show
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
            if quarter_show and moving and kind == 'court':
                clash.append(f'{w} on the courtyard at {int(t // 60):02d}:{t % 60:02.0f}')
            if hour_show and moving and kind in ('stable', 'well'):
                clash.append(f'{w} moving in the stable at {int(t // 60):02d}:{t % 60:02.0f}')
        t += 1.0
    out.append((not clash, 'Nobody crosses the courtyard during a show, and the stable is still during the hour show'
                + ('' if not clash else ': ' + '; '.join(clash[:3]))))

    # 7. grades
    worst_flat, worst_tun = 0.0, 0.0
    for e in EDGES:
        for p, q in zip(e['pts'], e['pts'][1:]):
            h = math.hypot(q[0] - p[0], q[1] - p[1])
            if h < 1e-6:
                continue
            g = abs(q[2] - p[2]) / h
            if e['kind'] in ('lane', 'court', 'landing', 'ledge', 'stable'):
                worst_flat = max(worst_flat, g)
            if e['kind'] == 'tunnel':
                worst_tun = max(worst_tun, g)
    out.append((worst_flat <= .03 and worst_tun <= .25, f'Lanes, landings and floors are level (steepest {worst_flat * 100:.1f} %); '
                f'the spiral tunnel climbs at most {worst_tun * 100:.0f} %, inside the 25 % a laden yak can walk'))

    # 8. camera: the dial in the Still view, and every Journey stop clear of the rock
    ex, ey, ez, tx, ty, tz = NL.CONCEPT_VIEW
    d = OLD.DIAL
    fwd = (tx - ex, ty - ey, tz - ez)
    fl = math.sqrt(sum(c * c for c in fwd))
    fwd = tuple(c / fl for c in fwd)

    def ndc_y(p):
        v = (p[0] - ex, p[1] - ey, p[2] - ez)
        depth = sum(v[k] * fwd[k] for k in range(3))
        right = (fwd[1], -fwd[0], 0.0)
        rl = math.hypot(*right)
        right = (right[0] / rl, right[1] / rl, 0.0)
        up = (right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0])
        return sum(v[k] * up[k] for k in range(3)) / (depth * math.tan(math.radians(30)))
    frac = (ndc_y((d['x'], d['y'], d['z'] + d['r'])) - ndc_y((d['x'], d['y'], d['z'] - d['r']))) / 2
    out.append((frac >= .10, f"The dial is {frac * 100:.1f} % of picture height in the Still view (needs 10 %)"))

    def ndc_x(p):
        v = (p[0] - ex, p[1] - ey, p[2] - ez)
        depth = sum(v[k] * fwd[k] for k in range(3))
        right = (fwd[1], -fwd[0], 0.0)
        rl = math.hypot(*right)
        return (v[0] * right[0] / rl + v[1] * right[1] / rl) / (depth * math.tan(math.radians(30)) * 16 / 9)
    framed = []
    for k, (name, cx, cy, w, dd, h, z) in enumerate(NL.HOUSES):
        front = [(cx + sx * w / 2, cy - dd / 2, z + sz) for sx in (-1, 1) for sz in (0.0, h)]
        inside_ = sum(1 for p in front if abs(ndc_x(p)) <= 1 and abs(ndc_y(p)) <= 1)
        if inside_ >= 3:
            framed.append(k + 1)
    at_default = [k for k in framed if k <= NL.HOUSES_DEFAULT]
    out.append((len(at_default) >= 9, f'The Still view frames {len(at_default)} houses at the default {NL.HOUSES_DEFAULT} '
                f'(the concept shows about nine): sites {", ".join(map(str, framed))}'))
    near = []
    for k, stop in enumerate(NL.JOURNEY):
        eye = stop[:3]
        dmin = 99.0
        for bx in solids:
            dx = max(bx[0] - eye[0], 0, eye[0] - bx[3])
            dy = max(bx[1] - eye[1], 0, eye[1] - bx[4])
            dz = max(bx[2] - eye[2], 0, eye[2] - bx[5])
            dmin = min(dmin, math.sqrt(dx * dx + dy * dy + dz * dz))
        near.append(dmin)
    out.append((min(near) >= 1.5, 'Every Journey stop is at least 1.5 m from the rock and buildings: '
                + ', '.join(f'{k + 1}: {v:.1f} m' for k, v in enumerate(near))))
    return out


# ---- output --------------------------------------------------------------------------------------------------------
# The Level Settings form: the fields of wfsource/source/oas/monasterysettings.oas and global_settings.inc, plus the
# proposed Houses slider (the German village's TYPEENTRYINT32(Houses,,0,24,13,...) pattern, here 0-24 with default 14).
SETTINGS_FORM = [
    {'title': 'Cloudgate Gompa', 'fields': [
        {'key': 'Camera motion', 'kind': 'choice', 'options': ['Journey', 'Still'], 'def': 0,
         'help': 'Climb and circle the monastery or hold the front view'},
        {'key': 'Window lights', 'kind': 'bool', 'def': 1, 'help': 'Light the windows at dusk'},
        {'key': 'Snowfall', 'kind': 'choice', 'options': ['Winter months', 'On', 'Off'], 'def': 0,
         'help': 'Falling snow in December to February only or always or never'},
        {'key': 'Houses', 'kind': 'slider', 'min': 0, 'max': NL.HOUSES_MAX, 'def': NL.HOUSES_DEFAULT,
         'help': 'Number of houses in the village; the monastery, the byre and the stair remain'},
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
        'boxes': S.boxes, 'discs': S.discs, 'quads': S.quads, 'labels': S.labels, 'portals': S.portals, 'zones': S.zones,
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
            'village': {'eye': [-44, -46, 17], 'target': [-16, -8, 6], 'fov': 60},
            'shipped': {'eye': OLD.FRONT[:3], 'target': OLD.FRONT[3:], 'fov': 60},
        },
        'new': dict(pack(new, EDGES, BASE_TRIPS, NL.JOURNEY, NL.CLOUD_Z, NL.HERD, NL.STABLE,
                         cloud={'layers': [list(l) for l in NL.CLOUD_LAYERS], 'floor': NL.CLOUD_FLOOR}), vtrips=VILL_TRIPS),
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
    print(f"layout-3d.html: {len(html) / 1024:.0f} KB, {len(new.boxes)} blocks (layout 2), {len(old.boxes)} (shipped), "
          f"{len(EDGES)} path edges, {len(TRIPS)} trips an hour")
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == '__main__':
    sys.exit(main())
