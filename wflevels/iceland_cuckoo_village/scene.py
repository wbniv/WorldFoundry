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
import numerals as N  # noqa: E402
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


def surface_z(m, x, y):
    """The height of mesh m's highest face over (x, y): the land as it is drawn, not the curve it was sampled from."""
    best = None
    for face in m.faces:
        v = [m.vertices[i] for i in face]
        for a, b, c in ((v[0], v[k], v[k + 1]) for k in range(1, len(v) - 1)):
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-9:
                continue
            p = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d
            q = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
            if p >= -1e-6 and q >= -1e-6 and p + q <= 1 + 1e-6:
                z = a[2] + p * (b[2] - a[2]) + q * (c[2] - a[2])
                best = z if best is None else max(best, z)
    assert best is not None, f'no ground at {x:.2f}, {y:.2f}'
    return best


# ---- the land -------------------------------------------------------------------------------------------------------------
def ground(s):
    g = s.mesh('Ground')
    x0, y0, x1, y1 = L.ROOM[0] + 1, L.BEACH[1] - 0.5, L.ROOM[3] - 1, L.RIDGE_Y + 0.5
    nx = 29
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]

    def line(y):
        return lambda x: y

    def hill(f):                                               # a row along the hillside's foot, which follows the bays' arc
        return lambda x: L.hill_foot(x)[0] + f * L.hill_foot(x)[1]
    rows = [line(y0), line((y0 + L.BEACH[3]) / 2), line(L.BEACH[3]), line(-5.0)] + [hill(i / 8) for i in range(9)]
    rows += [line(7.5 + (y1 - 7.5) * i / 5) for i in range(6)]
    for j, (near, far) in enumerate(zip(rows, rows[1:])):
        for a, b in zip(xs, xs[1:]):
            g.face([(x, y, L.ground_z(x, y)) for x, y in ((a, near(a)), (b, near(b)), (b, far(b)), (a, far(a)))],
                   'sand' if j < 2 else 'grass')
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
    for cx, w, h in ((-18.0, 14.0, 13.5 + L.HILL), (-2.0, 18.0, 15.0 + L.HILL), (16.0, 16.0, 13.0 + L.HILL)):
        r.prism_xz([(cx - w / 2, L.RIDGE_H - 0.1), (cx + w / 2, L.RIDGE_H - 0.1), (cx + w * 0.1, h), (cx - w * 0.15, h)],
                   23.0 + L.VILLAGE_SETBACK, 26.5 + L.VILLAGE_SETBACK, 'ridge')
    # basalt columns stand along the cliff's foot (hexagonal, of varied heights), leaving the waterfall clear
    x = L.ROOM[0] + 1.5
    k = 0
    while x < L.ROOM[3] - 1.5:
        if abs(x - L.FALL['x']) > L.FALL['w'] / 2 + 0.6:
            h = L.RIDGE_H - 0.4 - 2.6 * ((k * 0.618) % 1.0) ** 2
            column(r, x, L.RIDGE_Y - 0.35 - 0.12 * (k % 3), L.ground_z(x, L.RIDGE_Y - 0.4) - 0.3, h, 0.5, 'basalt', 6)
        x += 0.95
        k += 1
    # the waterfall off the ridge, its plunge pool and the stream to the cove
    f = s.mesh('Water')
    fx, fy, fw = L.FALL['x'], L.RIDGE_Y - 0.04, L.FALL['w']
    f.face([(fx - fw / 2, fy, L.ground_z(fx, fy) + 0.02), (fx + fw / 2, fy, L.ground_z(fx, fy) + 0.02),
            (fx + fw / 2, fy, L.RIDGE_H + 0.02), (fx - fw / 2, fy, L.RIDGE_H + 0.02)], 'foam')
    px0, py0, px1, py1 = L.POOL
    pz = L.ground_z(fx, fy - 1.0) + 0.05                       # the plunge pool's foam
    f.face([(px0, py0, pz), (px1, py0, pz), (px1, py1, pz), (px0, py1, pz)], 'foam')
    edges = [[(x, y, surface_z(g, x, y) + 0.13) for x, y in pair] for pair in L.stream_banks()]
    for (al, ar), (bl, br) in zip(edges, edges[1:]):            # short steps, so the stream lies on the hillside as drawn
        f.face([al, bl, br, ar], 'stream')
    # the sea (moves: it swells) and the puffin rock on the beach at the headland's tip
    sea = s.mesh('Sea', (0.0, 0.0, L.SEA_Z))
    sea.face([(L.ROOM[0] + 1, L.ROOM[1] + 1, 0), (L.ROOM[3] - 1, L.ROOM[1] + 1, 0), (L.ROOM[3] - 1, L.BEACH[1] + 0.6, 0),
              (L.ROOM[0] + 1, L.BEACH[1] + 0.6, 0)], 'sea')
    rock = s.mesh('Rock')
    lx, ly = L.LEDGE
    for dx, dy, h in ((0, 0, 2.4), (0.9, 0.3, 1.8), (-0.8, 0.5, 1.5), (0.3, -0.8, 2.0)):
        column(rock, lx + dx, ly + dy, -1.0, h, 0.55, 'basalt', 6)
    for dx, dy, h in ((-1.6, -0.6, 1.1), (1.5, -0.9, 0.9), (-1.2, 1.2, 1.2), (1.6, 0.9, 0.7), (0.0, 1.5, 1.0)):
        column(rock, lx + dx, ly + dy, -1.0, h, 0.45, 'basalt', 6)
    box(rock, lx - 0.9, ly - 0.55, 2.38, lx + 0.9, ly + 0.55, 2.46, 'grass')        # the ledge the birds stand on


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
        if L.BAY_APEX[k]:
            bay_roof(m, L.BAY_APEX[k] + lift, c, at)


BAY_FRONT = -0.14                                             # the little gable's timber face, in front of the bay's lintel
BAY_WINDOW = (0.42, 0.40)                                     # its window: width, height


def bay_window_z(apex):
    return L.BAY_EAVE + (apex - L.BAY_EAVE) * 0.24


def bay_roof(m, apex, c, at):
    """One bay's gable after the concept art: a timber face with a small window, carved edge boards, a turf roof over it."""
    hw, (w, h), z = L.BAY_ROOF_W, BAY_WINDOW, bay_window_z(apex)
    h = min(h, (apex - L.BAY_EAVE) * 0.45)
    first = len(m.vertices)
    m.prism_xz([(-hw, L.BAY_EAVE), (hw, L.BAY_EAVE), (0.0, apex)], BAY_FRONT, 0.02, 'timber')
    for sx in (-1, 1):
        bar(m, (sx * (hw + 0.04), BAY_FRONT - 0.14, L.BAY_EAVE - 0.02), (0.0, BAY_FRONT - 0.14, apex + 0.04), 0.17, 'wood')
    for i in range(first, len(m.vertices)):
        m.vertices[i] = turn(m.vertices[i], c, at)
    roof(m, -hw, hw, BAY_FRONT - 0.12, L.BANK_D + 0.35, L.BAY_EAVE + 0.1, apex + 0.1, 'turf', c, at, over=0.0, thick=0.26)
    box(m, -w / 2 - 0.06, BAY_FRONT - 0.04, z - 0.06, w / 2 + 0.06, BAY_FRONT + 0.01, z + h + 0.06, 'wood', c, at)
    box(m, -w / 2, BAY_FRONT - 0.06, z, w / 2, BAY_FRONT - 0.03, z + h, 'window', c, at)


def bay_lights(glow):
    """The gables' windows at night: four warm panes each, lit with the lane's lamps."""
    for k, b in enumerate(L.BAYS):
        if L.BAY_APEX[k]:
            apex = L.BAY_APEX[k] + 0.01 * (k % 2)
            (w, h), z = BAY_WINDOW, bay_window_z(apex)
            h = min(h, (apex - L.BAY_EAVE) * 0.45)
            for x in (-w / 4, w / 4):
                for zz in (z + h / 4, z + h * 3 / 4):
                    box(glow, x - w / 4 + 0.02, BAY_FRONT - 0.08, zz - h / 4 + 0.02, x + w / 4 - 0.02, BAY_FRONT - 0.06,
                        zz + h / 4 - 0.02, 'glow', b['c'], (b['x'], b['y'], 0.0))


YULE_WINDOW = (-4.42, -2.88, 4.55, 6.15)                      # x, x, z, z: as tall as the dial beside it allows


def yule_shoe(m, y0):
    """The shoe an Icelandic child leaves on the sill from 11 December: a laced leather boot with a wool cuff and an orange in it,
    dark against a candle-lit pane so that it reads from across the room."""
    wx0, wx1, wz0, wz1 = YULE_WINDOW
    box(m, wx0 + 0.04, y0 - 0.15, wz0 + 0.04, wx1 - 0.04, y0 - 0.13, wz1 - 0.04, 'glow')
    x, z, front, back = wx0 + 0.1, wz0, y0 - 0.56, y0 - 0.20     # the heel's corner; the boot's near and far side

    def part(points, color, grow=0.0):
        m.prism_xz([(x + u, z + v) for u, v in points], front - grow, back + grow, color)
    part([(0.04, 0.0), (0.42, 0.0), (0.42, 0.12), (0.04, 0.12)], 'black', 0.02)                           # the heel
    part([(0.02, 0.10), (0.42, 0.10), (0.80, 0.02), (1.34, 0.02), (1.42, 0.14), (0.02, 0.17)], 'black', 0.02)   # the sole
    part([(0.05, 0.16), (0.74, 0.15), (0.74, 0.66), (0.70, 0.98), (0.02, 0.98)], 'peat')                  # the heel and shaft
    part([(0.74, 0.15), (1.12, 0.14), (1.12, 0.44), (0.74, 0.66)], 'peat')                                # the instep
    part([(1.08, 0.14), (1.38, 0.14), (1.42, 0.24), (1.33, 0.37), (1.08, 0.46)], 'rust', 0.015)           # the toe cap
    part([(-0.04, 0.94), (0.76, 0.94), (0.78, 1.16), (-0.06, 1.16)], 'cream', 0.05)                       # the wool cuff
    for u, v in ((0.60, 0.80), (0.64, 0.64), (0.80, 0.54), (0.94, 0.46)):                                 # the laces
        bar(m, (x + u - 0.13, front - 0.02, z + v - 0.10), (x + u + 0.06, front - 0.02, z + v), 0.045, 'cream')
    m.prism_xz([(x + 0.36 + 0.24 * math.cos(TAU * k / 10), z + 1.24 + 0.24 * math.sin(TAU * k / 10)) for k in range(10)],
               front + 0.04, back - 0.04, 'orange')
    box(m, x + 0.33, front + 0.10, z + 1.45, x + 0.50, back - 0.10, z + 1.52, 'pine')                     # its leaf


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
    # A window and its sill remain year-round; during Yule a candle lights it and the shoe stands on the sill.
    wx0, wx1, wz0, wz1 = YULE_WINDOW
    box(g, wx0 - 0.1, y0 - 0.10, wz0 - 0.1, wx1 + 0.1, y0 - 0.02, wz1 + 0.1, 'timber')
    box(g, wx0, y0 - 0.13, wz0, wx1, y0 - 0.11, wz1, 'window')
    box(g, wx0 - 0.15, y0 - 0.62, wz0 - 0.12, wx1 + 0.25, y0 - 0.04, wz0, 'wood')
    yule_shoe(s.mesh('YuleShoe', visibility=L.YULE_SHOE_CELL), y0)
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
    for i in range(60):                                        # minute ticks round the rim
        a = TAU * i / 60
        r0, r1 = d['r'] * (0.90 if i % 5 else 0.86), d['r'] * 0.96
        bar(dial, (d['x'] + r0 * math.sin(a), d['y'] - 0.02, d['z'] + r0 * math.cos(a)),
            (d['x'] + r1 * math.sin(a), d['y'] - 0.02, d['z'] + r1 * math.cos(a)), 0.05 if i % 5 else 0.08, 'dark')
    # the hour labels: 00-11 or 12-23, one ring of one Numerals style shown at a time (D6, plan "Numerals")
    for ring, late in zip(('DialAM', 'DialPM'), (False, True)):  # Arabic, as shipped
        labels = s.mesh(ring, (0.0, 0.0, 0.0), L.DIAL_CELLS['arabic'][1 if late else 0])
        for i in range(12):
            a = TAU * i / 12
            digits(labels, f'{i + (12 if late else 0):02d}', d['x'] + L.DIAL_LABEL_R * math.sin(a), d['y'] - 0.03,
                   d['z'] + L.DIAL_LABEL_R * math.cos(a), L.DIAL_DIGIT_H)
    for style, stem in (('runes', 'Runes'), ('roman', 'Roman')):
        size = N.SIZES[style]
        halves = (('', False, L.DIAL_CELLS[style]),) if style == 'roman' else (('AM', False, L.DIAL_CELLS[style][0]), ('PM', True, L.DIAL_CELLS[style][1]))
        for half, late, cell in halves:
            labels = s.mesh(stem + half, (0.0, 0.0, 0.0), cell)
            for i, text in enumerate(N.labels(style, late)):
                a = TAU * i / 12
                cx, cz = d['x'] + size['r'] * math.sin(a), d['z'] + size['r'] * math.cos(a)
                for p, q in N.strokes(text, size['h'], size['t'], size['gap']):
                    stroke(labels, (cx + p[0], cz + p[1]), (cx + q[0], cz + q[1]), size['t'] * size['h'], d['y'] - 0.03)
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
    puffin(s.mesh('Puffin', (h['x'], L.PUFFIN_HIDDEN_Y, L.SHELF_Z)), L.PUFFIN_SCALE)


def stroke(m, p, q, w, y):
    """One flat stroke of a rune or a Roman letter from p to q (x, z), w wide, in the plane y facing -y: a single
    front face (two triangles), since the dial is only ever seen from the front."""
    m.face([(x, y, z) for x, z in N.quad(p, q, w)], 'dark')


def digits(m, text, cx, y, cz, h):
    """Upright seven-segment digits facing -y, centred on (cx, cz), h tall (the German village's 24-hour labels): the
    shared dial module's boxes, 1 cm deep."""
    for x0, z0, x1, z1 in N.DN.seven_segment_boxes(text, h):
        box(m, cx + x0, y - 0.01, cz + z0, cx + x1, y, cz + z1, 'dark')


def puffin(p, scale):
    """A puffin about its feet, facing -y: black back and crown, white face and front, a striped orange beak."""
    box(p, -0.09, -0.04, 0.0, -0.02, 0.07, 0.05, 'orange')
    box(p, 0.02, -0.04, 0.0, 0.09, 0.07, 0.05, 'orange')
    box(p, -0.15, -0.12, 0.05, 0.15, 0.17, 0.42, 'black')
    box(p, -0.12, -0.155, 0.07, 0.12, -0.11, 0.37, 'white')
    for sx in (-1, 1):                                                     # folded wings
        box(p, sx * 0.15, -0.06, 0.12, sx * 0.18, 0.15, 0.38, 'black')
    box(p, -0.12, -0.12, 0.42, 0.12, 0.13, 0.64, 'black')
    box(p, -0.11, -0.14, 0.45, 0.11, -0.11, 0.6, 'white')
    for sx in (-1, 1):                                                     # eyes
        box(p, sx * 0.07 - 0.02, -0.15, 0.55, sx * 0.07 + 0.02, -0.135, 0.58, 'black')
    p.prism_xz([(-0.06, 0.46), (0.06, 0.46), (0.045, 0.62), (-0.045, 0.62)], -0.32, -0.12, 'orange')
    p.prism_xz([(-0.062, 0.52), (0.062, 0.52), (0.058, 0.55), (-0.058, 0.55)], -0.24, -0.2, 'gold')
    p.vertices[:] = [tuple(c * scale for c in v) for v in p.vertices]


# ---- the lads ---------------------------------------------------------------------------------------------------------------
# Each lad's own build, so the thirteen differ in silhouette as well as colour: leg length as a share of his height,
# shoulder width against the girth, belly, beard, and a feature or two (plan "Thirteen performers").
BUILD = {
    1: dict(leg=0.44, shoulders=0.9, beard='long'),           # Sheep-Cote Clod: stiff long legs
    2: dict(leg=0.34, shoulders=1.0, beard='short'),
    3: dict(leg=0.22, shoulders=1.15, beard='long'),          # Stubby: short and broad
    4: dict(leg=0.38, shoulders=0.85, beard='point'),         # Spoon Licker: thin and tall
    5: dict(leg=0.30, shoulders=1.0, belly=0.26, beard='short'),   # Pot Licker: a belly like his pot
    6: dict(leg=0.33, shoulders=1.0, beard='long'),
    7: dict(leg=0.34, shoulders=1.25, beard='short'),         # Door Slammer: broad shoulders
    8: dict(leg=0.28, shoulders=1.05, belly=0.3, beard='long'),    # Skyr Gobbler: round
    9: dict(leg=0.36, shoulders=0.95, beard='point'),
    10: dict(leg=0.35, shoulders=1.0, beard='short', eyes=True),   # Window Peeper: big round eyes
    11: dict(leg=0.36, shoulders=0.95, beard='long', nose=True),   # Door Sniffer: long nose
    12: dict(leg=0.33, shoulders=1.0, beard='point', hunch=True),  # Meat Hook: hunched
    13: dict(leg=0.34, shoulders=1.0, beard='long'),
}


def lad_body(m, cast):
    """A figure at unit size, facing -y with its feet at the origin: boots, legs, robe with hem and belt, shoulders and
    arms, head with nose, eyes and beard, and the lad's own hat. lads() scales it to CAST_SCALE."""
    h, g = cast['height'], cast['girth']
    build = BUILD[cast['n']]
    leg = h * build['leg']
    robe, trim = cast['robe'], cast['trim']
    for sx in (-1, 1):
        box(m, sx * g * 0.5 - 0.055, -0.06, 0.07, sx * g * 0.5 + 0.055, 0.06, leg, 'oat' if cast['n'] == 1 else 'dark')
        box(m, sx * g * 0.5 - 0.075, -0.13, 0.0, sx * g * 0.5 + 0.075, 0.08, 0.08, 'black')          # boots
    top = h - 0.3
    sh = g * build['shoulders']
    m.prism_xz([(-g * 1.08, leg), (g * 1.08, leg), (sh, top), (-sh, top)], -g * 0.7, g * 0.7, robe)   # the robe, flaring
    box(m, -g * 1.1, -g * 0.74, leg, g * 1.1, g * 0.74, leg + 0.09, trim)                            # the hem
    waist = leg + (top - leg) * 0.45
    box(m, -g * 1.0, -g * 0.73, waist, g * 1.0, g * 0.73, waist + 0.06, 'dark')                       # the belt
    if build.get('belly'):
        m.sphere((0.0, -g * 0.55, waist + 0.02), build['belly'], robe, segments=8, rings=5)
    hunch = 0.06 if build.get('hunch') else 0.0
    for sx in (-1, 1):                                                                             # arms
        box(m, sx * (sh + 0.01), -0.08 - hunch, top - 0.47, sx * (sh + 0.12), 0.08 - hunch, top - 0.02, robe)
        box(m, sx * (sh + 0.01), -0.1 - hunch, top - 0.55, sx * (sh + 0.12), 0.06 - hunch, top - 0.46, 'skin')
    hy = -hunch * 1.5
    box(m, -0.14, hy - 0.13, top, 0.14, hy + 0.13, top + 0.27, 'skin')                              # head
    box(m, -0.03, hy - 0.2 if not build.get('nose') else hy - 0.42, top + 0.11, 0.03, hy - 0.12, top + 0.17, 'skin')  # nose
    for sx in (-1, 1):
        big = 0.035 if build.get('eyes') else 0.02
        box(m, sx * 0.065 - big, hy - 0.14, top + 0.17 - big / 2, sx * 0.065 + big, hy - 0.125, top + 0.17 + big, 'black')
    beard = build['beard']
    drop = {'long': 0.26, 'short': 0.1, 'point': 0.18}[beard]
    box(m, -0.12, hy - 0.17, top - drop + 0.1, 0.12, hy - 0.11, top + 0.09, 'wool')
    if beard == 'point':
        m.prism_xz([(-0.06, top - drop + 0.1), (0.06, top - drop + 0.1), (0.0, top - drop - 0.05)], hy - 0.17, hy - 0.11, 'wool')
    hat = cast['hat']
    z = top + 0.27
    if hat == 'hood':
        box(m, -0.17, hy - 0.12, top + 0.08, 0.17, hy + 0.18, z + 0.06, trim)
        m.prism_xz([(-0.17, z + 0.06), (0.17, z + 0.06), (0.04, z + 0.34)], hy - 0.04, hy + 0.18, trim)
    elif hat == 'cone':
        m.prism_xz([(-0.17, z), (0.17, z), (0.02, z + 0.48)], hy - 0.15, hy + 0.15, trim)
    elif hat == 'pom':
        box(m, -0.16, hy - 0.16, z, 0.16, hy + 0.16, z + 0.14, trim)
        m.sphere((0.0, hy, z + 0.22), 0.09, 'wool', segments=6, rings=4)
    elif hat == 'cap':
        box(m, -0.16, hy - 0.16, z, 0.16, hy + 0.16, z + 0.09, trim)
        box(m, -0.13, hy - 0.32, z, 0.13, hy - 0.16, z + 0.03, trim)
    else:                                                                                          # flat, broad-brimmed
        box(m, -0.32, hy - 0.32, z, 0.32, hy + 0.32, z + 0.04, trim)
        box(m, -0.15, hy - 0.15, z + 0.04, 0.15, hy + 0.15, z + 0.18, trim)
    if cast['n'] == 6:                                                                             # Bowl Licker's bowl
        m.column_z(0.0, -0.45, 0.72, 0.92, 0.2, 'wood', 10)
    if cast['n'] == 8:                                                                             # Skyr Gobbler's tub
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
        lad_body(body, cast['unit'])
        prop = s.mesh(f'Prop{num}', tuple(rest[f'Prop{num}', a] for a in 'xyz'))
        lad_prop(prop, cast['prop'])
        for m in (body, prop):                       # modelled at unit size, shown at CAST_SCALE (decision 6)
            m.vertices[:] = [tuple(c * L.CAST_SCALE for c in v) for v in m.vertices]
        for side, (hx, hy), sgn in (('L', L.HINGES[k][0], 1), ('R', L.HINGES[k][1], -1)):
            gate = s.mesh(f'Gate{side}{num}', (hx, hy, 0.0))
            box(gate, 0.0, -0.05, 0.05, sgn * L.GATE_LEAF, 0.0, L.GATE_H, 'gate')
            box(gate, sgn * 0.1, -0.08, L.GATE_H - 0.12, sgn * (L.GATE_LEAF - 0.1), -0.05, L.GATE_H - 0.04, 'timber')


# ---- houses: 24 sites, each its own actor so the Houses count can hide it -----------------------------------------------
def window(m, lit, x, z, w, hgt, y):
    """A dark window pane in the house, its glow (shown after dusk) a hair in front, a white frame around it."""
    box(m, x - w / 2, y - 0.03, z, x + w / 2, y + 0.01, z + hgt, 'window')
    box(lit, x - w / 2 + 0.03, y - 0.05, z + 0.03, x + w / 2 - 0.03, y - 0.03, z + hgt - 0.03, 'glow')
    box(m, x - w / 2 - 0.06, y - 0.05, z - 0.08, x + w / 2 + 0.06, y - 0.02, z, 'white')


CHIMNEY_CAP = 0.08         # the dark cap's depth; the basalt stack ends inside it


def chimney(m, x, y, z0, top):
    """A basalt stack under a wider dark cap. The stack stops half-way up the cap: ending it at `top` put its top face
    in the cap's top plane, and the two flickered in the depth buffer (Will, 2026-12-11: "fix flicker on chimney
    tops"; tests/test_iceland_cuckoo_village_faces.py)."""
    box(m, x - 0.18, y - 0.18, z0, x + 0.18, y + 0.18, top - CHIMNEY_CAP / 2, 'basalt')
    box(m, x - 0.22, y - 0.22, top - CHIMNEY_CAP, x + 0.22, y + 0.22, top, 'dark')


def house(m, lit, w, d, h, kind, index):
    """One house about its centre, its front (the gables) toward -y in its own frame. Farms are three gabled ranges
    with timber fronts and turf walls and roofs; huts one gable; fish sheds open slatted racks with fish hanging; the
    church tarred timber with a white-trimmed tower. layout.chimney gives the same chimney tops for the smoke."""
    hw, hd = w / 2, d / 2
    if kind == 'farm':
        part = w / 3
        # A turf farm is a group of connected rooms, not three copies of the
        # same house: stagger their entrances and vary the roof heights.
        fronts = ((.48, 0.0, .24), (.24, 0.0, .48))[index % 2]
        heights = ((.82, 1.0, .91), (.91, 1.0, .82))[index % 2]
        for i in range(3):
            xa = -hw + part * i
            mid = xa + part / 2
            front, room_h = -hd + fronts[i], h * heights[i]
            gable_prism(m, xa + 0.05, xa + part - 0.05, front, hd, room_h * 0.55, room_h, 'tar' if i != 1 else 'gable')
            roof(m, xa + 0.05, xa + part - 0.05, front, hd, room_h * 0.55, room_h, 'turf', over=0.15, thick=0.25)
            for sx in (-1, 1):                                 # white bargeboards up the gable
                bar(m, (mid + sx * (part / 2 - 0.05), front - 0.06, room_h * 0.55), (mid, front - 0.06, room_h + 0.05), 0.08, 'white')
            if i == 1:
                box(m, mid - 0.3, front - 0.04, 0.0, mid + 0.3, front + 0.01, h * 0.42, 'timber')   # the door
            window(m, lit, mid, room_h * 0.58, 0.42, 0.36, front)
        box(m, -hw - 0.3, -hd + 0.3, 0.0, hw + 0.3, hd + 0.3, h * 0.42, 'turf')   # the turf walls
        chimney(m, 0.0, -d * 0.25, h * 0.7, h + 0.55)
    elif kind == 'church':
        gable_prism(m, -hw, hw, -hd, hd, h * 0.7, h * 1.05, 'tar')
        roof(m, -hw, hw, -hd, hd, h * 0.7, h * 1.05, 'tar', over=0.12, thick=0.15)
        box(m, -0.45, -hd - 0.9, 0.0, 0.45, -hd, h * 1.1, 'tar')
        m.prism_xz([(-0.5, h * 1.1), (0.5, h * 1.1), (0.0, h * 1.65)], -hd - 0.95, -hd + 0.05, 'tar')
        box(m, -0.3, -hd - 0.94, 0.0, 0.3, -hd - 0.9, h * 0.55, 'white')                  # the door
        for x in (-hw, hw):                                    # white corner boards
            box(m, x - 0.06, -hd - 0.06, 0.0, x + 0.06, -hd + 0.06, h * 0.7, 'white')
        window(m, lit, 0.0, h * 0.75, 0.3, 0.4, -hd - 0.9)
        for y in (-hd * 0.4, hd * 0.4):
            for x in (-hw, hw):
                box(lit, x - 0.04, y - 0.18, h * 0.35, x + 0.04, y + 0.18, h * 0.6, 'glow')
    elif kind == 'shed':                                       # a fish-drying rack (hjallur): open slats under a roof
        for x in (-hw, hw - 0.15):
            for y in (-hd, hd - 0.15):
                box(m, x, y, 0.0, x + 0.15, y + 0.15, h * 0.7, 'wood')
        for i in range(6):
            box(m, -hw, -hd + d * i / 6, h * 0.45, hw, -hd + d * i / 6 + 0.07, h * 0.5, 'wood')
        for i in range(5):                                     # the fish, hanging in rows
            for j in range(3):
                x, y = -hw + 0.4 + (w - 0.8) * i / 4, -hd + 0.4 + (d - 0.8) * j / 2
                box(m, x - 0.05, y - 0.02, h * 0.18, x + 0.05, y + 0.02, h * 0.45, 'oat')
        m.prism_xz([(-hw - 0.1, h * 0.7), (hw + 0.1, h * 0.7), (0.0, h)], -hd - 0.1, hd + 0.1, 'tar')
        box(lit, -0.15, -hd - 0.02, h * 0.55, 0.15, -hd + 0.02, h * 0.65, 'glow')   # a lantern under the eave
    else:                                                      # hut
        gable_prism(m, -hw, hw, -hd, hd, h * 0.6, h, 'wall')
        roof(m, -hw, hw, -hd, hd, h * 0.6, h, 'turf', over=0.2, thick=0.28)
        for sx in (-1, 1):
            bar(m, (sx * hw, -hd - 0.06, h * 0.6), (0.0, -hd - 0.06, h + 0.05), 0.08, 'white')
        box(m, -0.3, -hd - 0.04, 0.0, 0.3, -hd + 0.01, h * 0.45, 'timber')                 # the door
        window(m, lit, hw * 0.5, h * 0.25, 0.36, 0.32, -hd)
        window(m, lit, 0.0, h * 0.62, 0.3, 0.26, -hd)
        chimney(m, 0.0, -d * 0.25, h * 0.7, h + 0.45)
    box(m, -hw - 0.1, -hd - 0.1, -1.2, hw + 0.1, hd + 0.1, 0.02, 'turf')  # earth into the slope


def houses(s):
    for i, (cx, cy, w, d, h, deg, kind) in enumerate(L.HOUSES):
        at = (cx, cy, L.ground_z(cx, cy))
        m = s.mesh(f'House{i + 1:02}', at, L.HOUSE_CELL0 + i)
        lit = s.mesh(f'Lit{i + 1:02}', at, L.LIT_CELL0 + i)
        house(m, lit, w, d, h, kind, i)
        for mesh in (m, lit):
            mesh.vertices[:] = [turn(v, deg / 360.0) for v in mesh.vertices]
        top = L.chimney(i)
        if top:                                                # its smoke, shown with the house
            for wisp, _ in L.WISPS:
                smoke = s.mesh(f'{wisp}{i + 1:02}', top, L.SMOKE_CELL0 + i)
                # Crossed cards start at the cap; the director lifts, drifts and fades them.
                # The picture's bottom 17 % is empty, so the cards reach below the pivot and the smoke's own tip is at the cap.
                lo, hi = -.37, 1.83
                smoke.face([(-.8, 0, lo), (.8, 0, lo), (.8, 0, hi), (-.8, 0, hi)], 'smoke')
                smoke.face([(0, -.8, lo), (0, .8, lo), (0, .8, hi), (0, -.8, hi)], 'smoke')


# ---- the shore ------------------------------------------------------------------------------------------------------------
def shore(s, rest):
    j = s.mesh('Jetty')
    jt = L.JETTY
    x0, x1 = jt['x'] - jt['w'] / 2, jt['x'] + jt['w'] / 2
    box(j, x0, jt['y0'], L.JETTY_Z - 0.12, x1, jt['y1'] + 0.5, L.JETTY_Z, 'wood')
    for y in range(int(jt['y0']), int(jt['y1']) + 1, 2):
        for x in (x0 + 0.1, x1 - 0.25):
            box(j, x, y, -1.6, x + 0.15, y + 0.15, L.JETTY_Z - 0.1, 'timber')
    for x, y in LAMPS:                                         # lamp posts by the lane's ends and the jetty head
        column(j, x, y, L.ground_z(x, y) - 0.2, L.ground_z(x, y) + 2.3, 0.06, 'dark', 6)
        box(j, x - 0.2, y - 0.2, L.ground_z(x, y) + 2.3, x + 0.2, y + 0.2, L.ground_z(x, y) + 2.36, 'dark')
    glow = s.mesh('LampGlow', (0.0, 0.0, 0.0), L.LAMP_CELL)
    for x, y in LAMPS:
        box(glow, x - 0.14, y - 0.14, L.ground_z(x, y) + 2.0, x + 0.14, y + 0.14, L.ground_z(x, y) + 2.3, 'glow')
    bay_lights(glow)
    b = s.mesh('Boat', (L.BOAT[0], L.BOAT[1], rest['Boat', 'z']))
    box(b, -0.7, -1.6, -0.2, 0.7, 1.4, 0.35, 'boat')
    b.prism_xz([(-0.7, -0.2), (0.7, -0.2), (0.0, 0.35)], 1.4, 2.1, 'boat')               # the bow
    box(b, -0.72, -1.62, 0.3, 0.72, 1.42, 0.38, 'white')                                 # the gunwale stripe
    box(b, -0.55, -1.45, 0.2, 0.55, 1.25, 0.36, 'wood')
    box(b, -0.45, -1.2, 0.36, 0.45, -0.3, 1.05, 'white')                                 # the wheelhouse
    box(b, -0.5, -1.25, 1.05, 0.5, -0.25, 1.12, 'boat')
    column(b, 0, 0.4, 0.3, 2.8, 0.05, 'wood', 6)


LAMPS = [(-22.6, -2.8), (21.0, -6.6), (6.6, -8.4), (8.4, -8.4)]


def life(s, rest):
    """The moving scenery between shows: foam lines, the waterfall's streaks, grass groups, the ledge's mechanical
    puffins. (Smoke is with the houses, the boat with the shore.)"""
    for i in range(L.WAVES_N):
        wv = s.mesh(f'Wave{i}', (0.0, rest[f'Wave{i}', 'y'], rest[f'Wave{i}', 'z']), L.SURF_CELL)
        x = L.ROOM[0] + 2.0 + i * 1.3
        k = 0
        while x < L.ROOM[3] - 2.0:
            length = 1.0 + 2.4 * ((k * 0.618 + i * 0.3) % 1.0)
            off = 0.25 * (((k * 0.37 + i * 0.5) % 1.0) - 0.5)
            wv.face([(x, off - 0.05, 0.0), (x + length, off - 0.07, 0.0), (x + length, off + 0.05, 0.0),
                     (x, off + 0.07, 0.0)], 'foam')
            x += length + 0.6 + 1.6 * ((k * 0.414) % 1.0)
            k += 1
    fs = s.mesh('FallStreaks', (L.FALL['x'], L.RIDGE_Y - 0.12, rest['FallStreaks', 'z']), L.FALL_CELL)
    for k in range(10):
        z = -k * L.FALL_STEP
        for x0 in (-0.85, -0.25, 0.35):
            fs.face([(x0, 0.0, z - 0.3), (x0 + 0.45, 0.0, z - 0.3), (x0 + 0.45, 0.0, z), (x0, 0.0, z)], 'white')
    for i, (gx, gy) in enumerate(L.GRASS):
        g = s.mesh(f'Grass{i}', (gx, gy, L.ground_z(gx, gy)), L.GRASS_CELL)
        for j in range(7):
            a = TAU * (j / 7 + 0.1 * i)
            r, hgt = 0.35 + 0.1 * (j % 3), 0.55 + 0.18 * ((j * 3) % 4)
            bx, by = r * math.cos(a) * 0.4, r * math.sin(a) * 0.4
            g.face([(bx - 0.06 * math.sin(a), by + 0.06 * math.cos(a), 0.0),
                    (bx + 0.06 * math.sin(a), by - 0.06 * math.cos(a), 0.0),
                    (bx * 2.2, by * 2.2, hgt)], 'grass' if j % 2 else 'turf')
    lx, ly = L.LEDGE
    for i in range(L.LEDGE_BIRDS):
        puffin(s.mesh(f'LedgePuffin{i}', (lx - 0.6 + 0.3 * i, ly - 0.15 + 0.12 * (i % 2), 2.46), L.BIRDS_CELL), 0.75)


def build():
    rest, _ = tl.frame(10, 8, 0)
    s = Scene()
    ground(s)
    bank(s)
    gable(s)
    lads(s, rest)
    houses(s)
    shore(s, rest)
    life(s, rest)
    return s


MOVERS = ('Lad', 'Prop', 'Gate', 'Hatch', 'Puffin', 'minute_hand', 'hour_hand', 'Lit', 'Wave', 'FallStreaks', 'Grass',
          'LedgePuffin', 'Smoke', 'LampGlow')


if __name__ == '__main__':
    scene = build()
    tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in scene.models.values())
    print(f'{len(scene.models)} models, {tris} triangles')
    for name, (m, _, _) in sorted(scene.models.items(), key=lambda kv: -len(kv[1][0].faces))[:8]:
        print(f'  {name}: {sum(len(f) - 2 for f in m.faces)} triangles')
