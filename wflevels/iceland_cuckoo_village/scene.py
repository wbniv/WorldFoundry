"""Model Yule Lads' Cove's grey-box: the bank and its thirteen bays, the clock gable, dial and puffin hatch, thirteen
differently shaped placeholder lads with their props, the lane and its marks, 24 house sites, the ridge, beach,
jetty and boat. Pure Python (no Blender), so the build and the tests can check it.

Every model is (Mesh, origin, visibility cell). A moving actor is modelled about its pivot, facing -y (the camera)
at heading 0, as the director poses it; static scenery is modelled in world coordinates about its origin.
Colours are material keys in materials.COLORS. Grey-box blocks, not final art (plan build step 4).
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'clock_common'))
from clock_mesh import Mesh  # noqa: E402
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402

TAU = math.tau


class Scene:
    def __init__(self):
        self.models = {}

    def mesh(self, name, at=(0, 0, 0), visibility=1):
        m = Mesh(name)
        self.models[name] = (m, tuple(at), visibility)
        return m


# ---- helpers ------------------------------------------------------------------------------------------------------------
def turn(p, c, at=(0.0, 0.0, 0.0)):
    """Point p turned by heading c (revolutions) about z, then moved to `at`."""
    co, si = math.cos(TAU * c), math.sin(TAU * c)
    return (at[0] + p[0] * co - p[1] * si, at[1] + p[0] * si + p[1] * co, at[2] + p[2])


def box(m, x0, y0, z0, x1, y1, z1, color, c=0.0, at=(0.0, 0.0, 0.0)):
    """An outward-wound box, given in a local frame turned by c and moved to `at` (a rigid turn keeps the winding)."""
    first = len(m.vertices)
    m.box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), color)
    for i in range(first, len(m.vertices)):
        m.vertices[i] = turn(m.vertices[i], c, at)


def gable_prism(m, x0, x1, y0, y1, z0, apex, color, c=0.0, at=(0.0, 0.0, 0.0)):
    """A pentagonal end-gabled block: walls to z0, a ridge along y at `apex`."""
    first = len(m.vertices)
    m.prism_xz([(x0, 0.0), (x1, 0.0), (x1, z0), ((x0 + x1) / 2, apex), (x0, z0)], y0, y1, color)
    for i in range(first, len(m.vertices)):
        m.vertices[i] = turn(m.vertices[i], c, at)


def roof(m, x0, x1, y0, y1, z0, apex, color, c=0.0, at=(0.0, 0.0, 0.0), over=0.25, thick=0.3):
    """Two sloping slabs over a gabled block (turf), overhanging by `over`."""
    mid = (x0 + x1) / 2
    first = len(m.vertices)
    for a in (x0 - over, x1 + over):
        dz = (apex - z0) * (over / ((x1 - x0) / 2))
        m.beam((a, z0 - dz), (mid, apex + thick * 0.5), thick, y0 - over, y1 + over, color)
    for i in range(first, len(m.vertices)):
        m.vertices[i] = turn(m.vertices[i], c, at)


def column(m, cx, cy, z0, z1, r, color, sides=8):
    m.column_z(cx, cy, z0, z1, r, color, sides)


def bar(m, p, q, w, color):
    """A square bar of width w from p to q."""
    d = [q[i] - p[i] for i in range(3)]
    length = math.sqrt(sum(c * c for c in d))
    d = [c / length for c in d]
    a = (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0)
    u = [a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]]
    un = math.sqrt(sum(c * c for c in u))
    u = [c / un * w / 2 for c in u]
    v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    corners = [tuple(p[i] + su * u[i] + sv * v[i] for i in range(3)) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = [tuple(c[i] + q[i] - p[i] for i in range(3)) for c in corners]
    m.face(list(reversed(corners)), color)
    m.face(top, color)
    for i in range(4):
        j = (i + 1) % 4
        m.face([corners[i], corners[j], top[j], top[i]], color)


# ---- the land -------------------------------------------------------------------------------------------------------------
def ground(s):
    g = s.mesh('Ground')
    x0, y0, x1, y1 = L.ROOM[0] + 1, L.BEACH[1] - 0.5, L.ROOM[3] - 1, L.RIDGE_Y + 0.5
    nx, ny = 29, 16
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    ys = sorted(set(ys + [L.BEACH[3], 6.0]))
    for j in range(len(ys) - 1):
        for i in range(nx):
            a, b, c_, d = xs[i], xs[i + 1], ys[j], ys[j + 1]
            key = 'sand' if d <= L.BEACH[3] + 1e-6 else 'grass'
            g.face([(a, c_, L.ground_z(a, c_)), (b, c_, L.ground_z(b, c_)), (b, d, L.ground_z(b, d)),
                    (a, d, L.ground_z(a, d))], key)
    # the lane and its thirteen marks (paving stones), level with the bank floor
    lane = s.mesh('Lane')
    xs = [-23.0 + 0.8 * i for i in range(56)]
    for a, b in zip(xs, xs[1:]):
        ya, yb = L.lane_y(a), L.lane_y(b)
        lane.face([(a, ya - 1.5, 0.02), (b, yb - 1.5, 0.02), (b, yb + 1.9, 0.02), (a, ya + 1.9, 0.02)], 'lane')
    for mx, my in L.MARKS:
        lane.face([(mx - 0.35, my - 0.35, 0.03), (mx + 0.35, my - 0.35, 0.03), (mx + 0.35, my + 0.35, 0.03),
                   (mx - 0.35, my + 0.35, 0.03)], 'basalt')
    # the ridge and its cliff at the back, with low volcanic peaks beyond
    r = s.mesh('Ridge')
    box(r, L.ROOM[0] + 1, L.RIDGE_Y, -0.5, L.ROOM[3] - 1, L.ROOM[4] - 1, L.RIDGE_H, 'cliff')
    for cx, w, h in ((-18.0, 14.0, 13.5), (-2.0, 18.0, 15.0), (16.0, 16.0, 13.0)):
        r.prism_xz([(cx - w / 2, L.RIDGE_H - 0.1), (cx + w / 2, L.RIDGE_H - 0.1), (cx + w * 0.1, h), (cx - w * 0.15, h)],
                   23.0, 26.5, 'ridge')
    # the waterfall off the ridge and the stream to the cove
    f = s.mesh('Water')
    fx, fy, fw = L.FALL['x'], L.RIDGE_Y - 0.04, L.FALL['w']
    f.face([(fx - fw / 2, fy, L.ground_z(fx, fy) + 0.02), (fx + fw / 2, fy, L.ground_z(fx, fy) + 0.02),
            (fx + fw / 2, fy, L.RIDGE_H + 0.02), (fx - fw / 2, fy, L.RIDGE_H + 0.02)], 'foam')
    for (ax, ay), (bx, by) in zip(L.STREAM, L.STREAM[1:]):
        d = math.hypot(bx - ax, by - ay)
        ox, oy = -(by - ay) / d * 0.45, (bx - ax) / d * 0.45
        za, zb = L.ground_z(ax, ay) + 0.04, L.ground_z(bx, by) + 0.04
        f.face([(ax - ox, ay - oy, za), (bx - ox, by - oy, zb), (bx + ox, by + oy, zb), (ax + ox, ay + oy, za)], 'stream')
    # the sea (moves: it swells) and the puffin rock on the beach at the headland's tip
    sea = s.mesh('Sea', (0.0, 0.0, L.SEA_Z))
    sea.face([(L.ROOM[0] + 1, L.ROOM[1] + 1, 0), (L.ROOM[3] - 1, L.ROOM[1] + 1, 0), (L.ROOM[3] - 1, L.BEACH[1] + 0.6, 0),
              (L.ROOM[0] + 1, L.BEACH[1] + 0.6, 0)], 'sea')
    rock = s.mesh('Rock')
    lx, ly = L.LEDGE
    for dx, dy, h in ((0, 0, 2.4), (0.9, 0.3, 1.8), (-0.8, 0.5, 1.5), (0.3, -0.8, 2.0)):
        column(rock, lx + dx, ly + dy, -1.0, h, 0.55, 'basalt', 6)
    for k in range(5):                                       # the distant mechanical puffins (placeholders)
        px, py = lx - 0.6 + 0.3 * k, ly - 0.2 + 0.1 * (k % 2)
        box(rock, px - 0.07, py - 0.07, 2.4, px + 0.07, py + 0.07, 2.62, 'black')


def bank(s):
    """The turf bank cut with thirteen bays along the arc; each bay modelled in its own frame (x along the arc,
    y into the bank, the opening at y = 0)."""
    m = s.mesh('Bank')
    half = L.BAY_W / 2
    for k, b in enumerate(L.BAYS):
        at, c = (b['x'], b['y'], 0.0), b['c']
        outer = 1.75 if 0 < k < L.N - 1 else 2.4
        left, right = (-outer if k == 0 else -1.75), (outer if k == L.N - 1 else 1.75)
        lift = 0.01 * (k % 2)                                # neighbours overlap: keep their tops apart
        box(m, left, 0.0, 0.0, -half, L.BANK_D, L.BANK_H + lift, 'basalt', c, at)
        box(m, half, 0.0, 0.0, right, L.BANK_D, L.BANK_H + lift, 'basalt', c, at)
        box(m, -half, 0.0, L.BAY_H, half, L.NICHE_D, L.BANK_H + lift, 'timber', c, at)
        box(m, -half, L.NICHE_D, 0.0, half, L.BANK_D, L.BANK_H + lift, 'niche', c, at)
        box(m, left - 0.05, -0.1, L.BANK_H + lift, right + 0.05, L.BANK_D + 0.1, L.BANK_H + 0.18 + lift, 'turf', c, at)
        for x in (-half - 0.08, half - 0.04):                # the bay's frame posts
            box(m, x, -0.08, 0.0, x + 0.12, 0.04, L.BAY_H, 'timber', c, at)
        box(m, -half, 0.0, 0.0, half, L.NICHE_D, 0.04, 'wood', c, at)   # the bay floor


def gable(s):
    g = s.mesh('Gable')
    cl = L.CLOCK
    x0, x1 = cl['x'] - cl['w'] / 2, cl['x'] + cl['w'] / 2
    y0, y1 = cl['face_y'], cl['face_y'] + cl['d']
    gable_prism(g, x0, x1, y0, y1, cl['h'], L.GABLE_APEX, 'gable')
    roof(g, x0, x1, y0, y1, cl['h'], L.GABLE_APEX, 'turf')
    box(g, -0.2, y0 - 0.3, L.GABLE_APEX + 0.1, 0.2, y1 + 0.3, L.GABLE_APEX + 0.45, 'turf')
    for x in (x0 + 0.15, x1 - 0.45):                         # corner boards
        box(g, x, y0 - 0.06, 0.0, x + 0.3, y0 + 0.02, cl['h'], 'timber')
    # the puffin's burrow: a dark recess behind the hatch, and the grassy shelf it stands on
    h = L.HATCH
    g.quad_y(h['x'] - h['w'] / 2 - 0.05, h['z'] - h['h'] / 2 - 0.02, h['x'] + h['w'] / 2 + 0.05, h['z'] + h['h'] / 2 + 0.05,
             y0 - 0.02, 'oat')                         # light, so the black puffin reads against it
    box(g, h['x'] - 0.65, y0 - 0.8, 0.0, h['x'] + 0.65, y0 + 0.02, L.SHELF_Z, 'turf')
    # the dial: gold ring, cream face, twelve marks, the boss
    d = L.DIAL
    dial = s.mesh('Dial')
    dial.disc_y(d['x'], d['z'], d['r'] + 0.14, d['y'] + 0.02, 'gold', 32)
    dial.disc_y(d['x'], d['z'], d['r'], d['y'], 'dial', 32)
    for i in range(12):
        a = TAU * i / 12
        r = d['r'] * 0.84
        size = 0.13 if i % 3 == 0 else 0.08
        dial.disc_y(d['x'] + r * math.sin(a), d['z'] + r * math.cos(a), size, d['y'] - 0.02, 'dark', 8)
    dial.disc_y(d['x'], d['z'], 0.1, d['y'] - 0.1, 'gold', 10)
    for name, length, width, dy in (('hour_hand', 0.57 * d['r'], 0.18, -0.04), ('minute_hand', 0.81 * d['r'], 0.11, -0.07)):
        m = s.mesh(name, (d['x'], d['y'], d['z']))
        m.prism_xz([(-width / 2, -0.18), (width / 2, -0.18), (width * 0.25, length), (-width * 0.25, length)],
                   dy - 0.025, dy, 'dark')
    # the hatch door, hinged along its top edge
    hatch = s.mesh('Hatch', (h['x'], h['y'], L.HATCH_HINGE_Z))
    box(hatch, -h['w'] / 2, -0.06, -h['h'], h['w'] / 2, 0.0, 0.0, 'gate')
    box(hatch, -0.06, -0.1, -h['h'] * 0.6, 0.06, -0.06, -h['h'] * 0.45, 'gold')
    # the puffin: black back, white front, orange beak and feet; origin at its feet, facing the camera
    p = s.mesh('Puffin', (h['x'], L.PUFFIN_HIDDEN_Y, L.SHELF_Z))
    box(p, -0.08, -0.02, 0.0, -0.02, 0.06, 0.05, 'orange')
    box(p, 0.02, -0.02, 0.0, 0.08, 0.06, 0.05, 'orange')
    box(p, -0.15, -0.12, 0.05, 0.15, 0.16, 0.42, 'black')
    box(p, -0.11, -0.15, 0.08, 0.11, -0.11, 0.36, 'white')
    box(p, -0.12, -0.12, 0.42, 0.12, 0.12, 0.64, 'black')
    box(p, -0.1, -0.135, 0.46, 0.1, -0.11, 0.6, 'white')
    p.prism_xz([(-0.06, 0.47), (0.06, 0.47), (0.04, 0.6), (-0.04, 0.6)], -0.3, -0.12, 'orange')


# ---- the lads ---------------------------------------------------------------------------------------------------------------
def lad_body(m, cast):
    """A grey-box figure, facing -y with its feet at the origin: legs, robe, head and the lad's own hat."""
    h, g = cast['height'], cast['girth']
    leg = h * 0.32
    robe, trim = cast['robe'], cast['trim']
    for sx in (-1, 1):
        box(m, sx * g * 0.55 - 0.06, -0.07, 0.0, sx * g * 0.55 + 0.06, 0.07, leg, 'dark')
    top = h - 0.3
    box(m, -g, -g * 0.7, leg, g, g * 0.7, top, robe)
    box(m, -g - 0.02, -g * 0.7 - 0.02, leg, g + 0.02, g * 0.7 + 0.02, leg + 0.1, trim)   # the hem
    box(m, -0.13, -0.13, top, 0.13, 0.13, top + 0.26, 'skin')
    box(m, -0.11, -0.16, top - 0.1, 0.11, -0.12, top + 0.06, 'wool')                       # the beard
    for sx in (-1, 1):                                                                     # the arms
        box(m, sx * (g + 0.02), -0.08, top - 0.45, sx * (g + 0.12), 0.08, top - 0.02, robe)
    hat = cast['hat']
    z = top + 0.26
    if hat == 'hood':
        box(m, -0.16, -0.12, top + 0.1, 0.16, 0.17, z + 0.06, trim)
        m.prism_xz([(-0.16, z + 0.06), (0.16, z + 0.06), (0.0, z + 0.3)], -0.05, 0.17, trim)
    elif hat == 'cone':
        m.prism_xz([(-0.16, z), (0.16, z), (0.0, z + 0.42)], -0.14, 0.14, trim)
    elif hat == 'pom':
        box(m, -0.15, -0.15, z, 0.15, 0.15, z + 0.12, trim)
        box(m, -0.07, -0.07, z + 0.12, 0.07, 0.07, z + 0.24, 'wool')
    elif hat == 'cap':
        box(m, -0.15, -0.15, z, 0.15, 0.15, z + 0.08, trim)
        box(m, -0.12, -0.3, z, 0.12, -0.15, z + 0.03, trim)
    else:                                                                                  # flat, broad-brimmed
        box(m, -0.3, -0.3, z, 0.3, 0.3, z + 0.04, trim)
        box(m, -0.14, -0.14, z + 0.04, 0.14, 0.14, z + 0.16, trim)
    if cast['n'] == 11:                                                                    # Door Sniffer's long nose
        box(m, -0.04, -0.42, top + 0.12, 0.04, -0.13, top + 0.18, 'skin')
    if cast['n'] == 6:                                                                     # Bowl Licker's bowl
        m.column_z(0.0, -0.45, 0.72, 0.92, 0.2, 'wood', 10)
    if cast['n'] == 8:                                                                     # Skyr Gobbler's tub
        m.column_z(0.0, -0.5, 0.45, 0.8, 0.28, 'wool', 10)


def lad_prop(m, kind):
    """The lad's prop about its pivot (the hand, or the ground beside him), in the body's frame."""
    if kind == 'crook':
        column(m, 0, 0, 0.0, 1.85, 0.03, 'wood', 6)
        bar(m, (0, 0, 1.82), (0, -0.22, 1.95), 0.05, 'wood')
        bar(m, (0, -0.22, 1.95), (0, -0.3, 1.75), 0.05, 'wood')
    elif kind == 'pail':
        m.column_z(0, 0, -0.15, 0.15, 0.18, 'tin', 10)
        bar(m, (-0.18, 0, 0.15), (0, 0, 0.32), 0.03, 'iron')
        bar(m, (0, 0, 0.32), (0.18, 0, 0.15), 0.03, 'iron')
    elif kind == 'pan':
        m.column_z(0, 0, -0.03, 0.03, 0.34, 'iron', 12)
        box(m, 0.3, -0.04, -0.02, 0.75, 0.04, 0.02, 'wood')
    elif kind == 'spoon':
        box(m, -0.03, -0.03, -0.3, 0.03, 0.03, 0.55, 'wood')
        box(m, -0.12, -0.05, 0.55, 0.12, 0.05, 0.85, 'wood')
    elif kind == 'pot':
        m.column_z(0, 0, -0.2, 0.18, 0.3, 'iron', 12)
        box(m, -0.38, -0.03, 0.1, 0.38, 0.03, 0.14, 'iron')
    elif kind == 'bowl lid':
        box(m, -0.22, -0.22, -0.02, 0.22, 0.22, 0.06, 'wood')
        box(m, -0.05, -0.05, 0.06, 0.05, 0.05, 0.14, 'wood')
    elif kind == 'door':
        box(m, 0.0, -0.04, 0.0, 0.6, 0.0, 1.15, 'gate')
        box(m, 0.48, -0.08, 0.5, 0.55, -0.04, 0.58, 'gold')
    elif kind == 'skyr spoon':
        box(m, -0.03, -0.03, -0.1, 0.03, 0.03, 0.6, 'wood')
        box(m, -0.1, -0.1, -0.2, 0.1, 0.1, -0.06, 'wood')
    elif kind == 'sausage pole':
        bar(m, (0, 0.2, 0), (0, -1.3, 0.25), 0.04, 'wood')
        for i in range(4):
            box(m, -0.05, -1.32 + 0.08 * i, 0.0 - 0.06 * i, 0.05, -1.24 + 0.08 * i, 0.12 - 0.06 * i, 'rust')
    elif kind == 'window':
        for x0, z0, x1, z1 in ((-0.3, -0.25, 0.3, -0.19), (-0.3, 0.19, 0.3, 0.25), (-0.3, -0.25, -0.24, 0.25),
                               (0.24, -0.25, 0.3, 0.25), (-0.03, -0.25, 0.03, 0.25)):
            box(m, x0, -0.03, z0, x1, 0.03, z1, 'wood')
    elif kind == 'loaf':
        box(m, -0.18, -0.1, -0.08, 0.18, 0.1, 0.1, 'oat')
    elif kind == 'hook':
        column(m, 0, 0, -0.4, 0.6, 0.025, 'iron', 6)
        bar(m, (0, 0, 0.6), (0, -0.2, 0.72), 0.04, 'iron')
        bar(m, (0, -0.2, 0.72), (0, -0.25, 0.52), 0.04, 'iron')
        box(m, -0.1, -0.33, 0.28, 0.1, -0.17, 0.5, 'oat')
    elif kind == 'candle lantern':
        column(m, 0, 0, -0.4, 0.5, 0.025, 'wood', 6)
        box(m, -0.12, -0.12, 0.5, 0.12, 0.12, 0.82, 'candle')
        box(m, -0.14, -0.14, 0.82, 0.14, 0.14, 0.88, 'iron')
    else:
        raise ValueError(kind)


def lads(s, rest):
    for k, cast in enumerate(L.CAST):
        num = k + 1
        body = s.mesh(f'Lad{num}', tuple(rest[f'Lad{num}', a] for a in 'xyz'))
        lad_body(body, cast)
        prop = s.mesh(f'Prop{num}', tuple(rest[f'Prop{num}', a] for a in 'xyz'))
        lad_prop(prop, cast['prop'])
        for side, (hx, hy), sgn in (('L', L.HINGES[k][0], 1), ('R', L.HINGES[k][1], -1)):
            gate = s.mesh(f'Gate{side}{num}', (hx, hy, 0.0))
            box(gate, 0.0, -0.05, 0.05, sgn * L.GATE_LEAF, 0.0, L.GATE_H, 'gate')
            box(gate, sgn * 0.1, -0.08, L.GATE_H - 0.12, sgn * (L.GATE_LEAF - 0.1), -0.05, L.GATE_H - 0.04, 'timber')


# ---- houses: 24 sites, each its own actor so the Houses count can hide it -----------------------------------------------
def house(m, lit, w, d, h, kind):
    """One house about its centre, its front (the gables) toward -y in its own frame."""
    hw, hd = w / 2, d / 2
    if kind == 'farm':                                         # three gabled ranges side by side
        part = w / 3
        for i in range(3):
            xa = -hw + part * i
            gable_prism(m, xa + 0.05, xa + part - 0.05, -hd, hd, h * 0.55, h, 'tar' if i != 1 else 'wall')
            roof(m, xa + 0.05, xa + part - 0.05, -hd, hd, h * 0.55, h, 'turf', over=0.15, thick=0.25)
            box(lit, xa + part / 2 - 0.25, -hd - 0.04, h * 0.35, xa + part / 2 + 0.25, -hd + 0.01, h * 0.5, 'glow')
        box(m, -hw - 0.3, -hd + 0.3, 0.0, hw + 0.3, hd + 0.3, h * 0.42, 'turf')   # the turf walls
    elif kind == 'church':
        gable_prism(m, -hw, hw, -hd, hd, h * 0.7, h * 1.05, 'church')
        roof(m, -hw, hw, -hd, hd, h * 0.7, h * 1.05, 'tar', over=0.12, thick=0.15)
        box(m, -0.45, -hd - 0.9, 0.0, 0.45, -hd, h * 1.1, 'church')
        m.prism_xz([(-0.5, h * 1.1), (0.5, h * 1.1), (0.0, h * 1.6)], -hd - 0.95, -hd + 0.05, 'tar')
        box(lit, -0.3, -hd - 0.04, h * 0.3, 0.3, -hd + 0.01, h * 0.55, 'glow')
    elif kind == 'shed':                                       # a fish-drying shed: open slats under a roof
        for x in (-hw, hw - 0.15):
            for y in (-hd, hd - 0.15):
                box(m, x, y, 0.0, x + 0.15, y + 0.15, h * 0.7, 'wood')
        for i in range(5):
            box(m, -hw, -hd + d * i / 5, h * 0.55, hw, -hd + d * i / 5 + 0.08, h * 0.6, 'wood')
        m.prism_xz([(-hw - 0.1, h * 0.7), (hw + 0.1, h * 0.7), (0.0, h)], -hd - 0.1, hd + 0.1, 'tar')
        box(lit, -0.2, -hd - 0.02, h * 0.3, 0.2, -hd + 0.02, h * 0.4, 'glow')
    else:                                                      # hut
        gable_prism(m, -hw, hw, -hd, hd, h * 0.6, h, 'wall')
        roof(m, -hw, hw, -hd, hd, h * 0.6, h, 'turf', over=0.2, thick=0.28)
        box(m, -0.3, -hd - 0.04, 0.0, 0.3, -hd + 0.01, h * 0.45, 'timber')                 # the door
        box(lit, hw * 0.45 - 0.2, -hd - 0.04, h * 0.25, hw * 0.45 + 0.2, -hd + 0.01, h * 0.45, 'glow')
    box(m, -hw - 0.1, -hd - 0.1, -1.2, hw + 0.1, hd + 0.1, 0.02, 'basalt')               # the footing, into the slope


def houses(s):
    for i, (cx, cy, w, d, h, deg, kind) in enumerate(L.HOUSES):
        at = (cx, cy, L.ground_z(cx, cy))
        m = s.mesh(f'House{i + 1:02}', at, L.HOUSE_CELL0 + i)
        lit = s.mesh(f'Lit{i + 1:02}', at, L.LIT_CELL0 + i)
        house(m, lit, w, d, h, kind)
        for mesh in (m, lit):
            mesh.vertices[:] = [turn(v, deg / 360.0) for v in mesh.vertices]


# ---- the shore ------------------------------------------------------------------------------------------------------------
def shore(s, rest):
    j = s.mesh('Jetty')
    jt = L.JETTY
    x0, x1 = jt['x'] - jt['w'] / 2, jt['x'] + jt['w'] / 2
    box(j, x0, jt['y0'], L.JETTY_Z - 0.12, x1, jt['y1'] + 0.5, L.JETTY_Z, 'wood')
    for y in range(int(jt['y0']), int(jt['y1']) + 1, 2):
        for x in (x0 + 0.1, x1 - 0.25):
            box(j, x, y, -1.6, x + 0.15, y + 0.15, L.JETTY_Z - 0.1, 'timber')
    b = s.mesh('Boat', (L.BOAT[0], L.BOAT[1], rest['Boat', 'z']))
    box(b, -0.7, -1.6, -0.2, 0.7, 1.4, 0.35, 'boat')
    b.prism_xz([(-0.7, -0.2), (0.7, -0.2), (0.7, 0.35), (-0.7, 0.35)], 1.4, 1.41, 'boat')
    box(b, -0.55, -1.45, 0.2, 0.55, 1.25, 0.36, 'wood')
    column(b, 0, -0.3, 0.3, 2.8, 0.05, 'wood', 6)


def sky(s):
    """A plain sky box inside the room (the grey-box's stand-in for the skydome, plan build step 4), faces inward."""
    m = s.mesh('SkyBox')
    x0, y0, z0, x1, y1, z1 = (c + (0.6 if i < 3 else -0.6) for i, c in enumerate(L.ROOM))
    m.box((x0, y0, z0), (x1, y1, z1), 'skyblue')
    m.faces[:] = [tuple(reversed(f)) for f in m.faces]


def build():
    rest, _ = tl.frame(10, 8, 0)
    s = Scene()
    sky(s)
    ground(s)
    bank(s)
    gable(s)
    lads(s, rest)
    houses(s)
    shore(s, rest)
    return s


MOVERS = ('Lad', 'Prop', 'Gate', 'Hatch', 'Puffin', 'minute_hand', 'hour_hand', 'Lit')


if __name__ == '__main__':
    scene = build()
    tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in scene.models.values())
    print(f'{len(scene.models)} models, {tris} triangles')
    for name, (m, _, _) in sorted(scene.models.items(), key=lambda kv: -len(kv[1][0].faces))[:8]:
        print(f'  {name}: {sum(len(f) - 2 for f in m.faces)} triangles')
