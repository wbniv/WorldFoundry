"""Model Lantern Bridge: the water town, its clock gable and bays, and the troupe, as plain Python meshes.

Pure Python (no Blender), so the build can check winding and budgets. Every model is (Mesh, origin, visibility
cell); a moving actor is modelled about its pivot, facing -y (the camera) at heading 0, as the director poses
it. Colours are atlas keys, except for the willow spray UV strips. Original procedural assets.
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'clock_common'))
WATER_MODULE = HERE.parents[1] / 'docs/howto/cuckoo-clock-village/water'
if str(WATER_MODULE) not in sys.path:
    sys.path.insert(0, str(WATER_MODULE))
from clock_mesh import Mesh, face_normal  # noqa: E402
import layout as L  # noqa: E402
import water as W  # noqa: E402  the shared water module (docs/howto/cuckoo-clock-village/water.md)

TAU = math.tau


class Town:
    def __init__(self):
        self.models = {}

    def mesh(self, name, at=(0, 0, 0), visibility=1):
        m = Mesh(name)
        self.models[name] = (m, tuple(at), visibility)
        return m


# ---- helpers ------------------------------------------------------------------------------------------------------
def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def face_out(m, pts, color, out):
    """Add a planar face, wound so its normal points along `out`."""
    pts = list(pts)
    if dot(face_normal(pts), out) < 0:
        pts.reverse()
    m.face(pts, color)


def prism(m, base, offset, color, top_color=None):
    """A closed prism: a planar convex polygon `base` swept by `offset`, every face wound outward."""
    top = [tuple(p[i] + offset[i] for i in range(3)) for p in base]
    centre = [sum(p[i] for p in base + top) / (2 * len(base)) for i in range(3)]
    face_out(m, base, color, tuple(-o for o in offset))
    face_out(m, top, top_color or color, offset)
    n = len(base)
    for i in range(n):
        j = (i + 1) % n
        quad = [base[i], base[j], top[j], top[i]]
        mid = [sum(p[k] for p in quad) / 4 for k in range(3)]
        face_out(m, quad, color, tuple(mid[k] - centre[k] for k in range(3)))


def box(m, x0, y0, z0, x1, y1, z1, color):
    m.box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), color)


def bar(m, p, q, w, color):
    """A square bar of width w between two points."""
    d = [q[i] - p[i] for i in range(3)]
    length = math.sqrt(dot(d, d))
    d = [c / length for c in d]
    a = (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0)
    u = [a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]]
    un = math.sqrt(dot(u, u))
    u = [c / un * w / 2 for c in u]
    v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    base = [tuple(p[i] + su * u[i] + sv * v[i] for i in range(3)) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    prism(m, base, tuple(q[i] - p[i] for i in range(3)), color)


def ellipsoid(m, centre, size, color, segments=10, rings=6):
    first = len(m.vertices)
    m.sphere((0, 0, 0), 1, color, segments=segments, rings=rings)
    for i in range(first, len(m.vertices)):
        m.vertices[i] = tuple(centre[j] + v * size[j] for j, v in enumerate(m.vertices[i]))


def column(m, cx, cy, z0, z1, r, color, sides=10):
    m.column_z(cx, cy, z0, z1, r, color, sides)


def quad_up(m, x0, y0, x1, y1, z, color, cell=None):
    """An upward face; with `cell`, a grid of cells that size, so the material's pattern repeats at its scale."""
    nx = max(1, round((x1 - x0) / cell)) if cell else 1
    ny = max(1, round((y1 - y0) / cell)) if cell else 1
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            c, d = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            m.face([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], color)


# ---- the town -----------------------------------------------------------------------------------------------------
def ground(t):
    g = t.mesh('Ground')
    # Every land block's own top lies 5 cm under the paving drawn on it: layers a centimetre apart flickered on the
    # device, whose depth buffer cannot separate them at 25 m.
    box(g, -24, -16, -1.8, 24, -12, -0.05, 'quay')                              # the near bank
    quad_up(g, -24, -16, 24, -12.3, 0.006, 'quay', 2.0)
    x0, y0, x1, y1 = L.BASIN
    box(g, -24, -6, -1.8, x0, 18, -0.05, 'pave')
    box(g, x0, y1, -1.8, 24, 18, -0.05, 'pave')
    quad_up(g, x0 + 0.3, y1, 24, 18, 0.006, 'pave', 2.0)
    sx0, sy0, sx1, sy1 = L.SQUARE
    quad_up(g, sx0, sy0, sx1, sy1 + 1.8, 0.012, 'square', 1.6)                      # the performance square's paving
    for xa, xb in ((-24, sx0), (sx1, x0)):
        quad_up(g, xa, -6, xb, 18, 0.006, 'pave', 2.0)
    quad_up(g, sx0, sy1 + 1.8, sx1, 18, 0.006, 'pave', 2.0)
    for xa, xb in ((-24, x0),):                                                 # coping along the far quay
        box(g, xa, -6.0, -0.05, xb, -5.7, 0.14, 'stone')
    box(g, -24, -12.3, -0.05, 24, -12.0, 0.14, 'stone')
    box(g, x0, y1 - 0.3, -0.05, 24, y1, 0.14, 'stone')
    box(g, x0, y1, -0.05, x0 + 0.3, -6, 0.14, 'stone')
    # steps down to the water at the near bank, either side of the bridge
    for x in (-14.0, -3.0):
        for i in range(5):
            box(g, x, -12.0 - 0.0, -0.25 * (i + 1), x + 2.0, -12.0 + 0.35 * (i + 1), -0.25 * i, 'stone')
    # One convex face, as the Dutch village's single water board: ~1000 abutting 2 m / 3 m quads left hairline seams
    # on the device. Land stands above it, so it shows only where the canal, basin and lake are open.
    W.water_disc(t.mesh('Water'), 33.0, L.WATER_Z)
    g2 = t.mesh('WaterGlints')
    for i in range(46):
        x = -23 + (i * 7.31) % 46
        y = -11.6 + (i * 2.17) % 5.4
        quad_up(g2, x, y, x + 1.2 + (i % 3) * .5, y + 0.05, L.WATER_Z + 0.03, 'ripple')


def back_wall(t):
    w = t.mesh('BackWall')
    y0, y1 = L.WALL_Y0, L.WALL_Y1
    gx0, gx1 = L.GABLE['x0'], L.GABLE['x1']

    def solid(xa, xb, z0):
        """Wall from xa to xb above z0: up to the gable's eave inside the gable, the side walls' height outside."""
        for a, b, top in ((xa, min(xb, gx0), L.WALL_H), (max(xa, gx0), min(xb, gx1), L.GABLE['eave']),
                          (max(xa, gx1), xb, L.WALL_H)):
            if b > a + 1e-6:
                box(w, a, y0, z0, b, y1, top, 'white')

    # Start the piers on top of the stone. Extending plaster down to the
    # paving puts it on the same plane as the stone inside every opening.
    plinth_top = 0.35
    x = -10.0
    for name, cx, bw, bh in sorted(L.BAYS, key=lambda b: b[1]):
        a, b = cx - bw / 2, cx + bw / 2
        solid(x, a, plinth_top)                                                 # the pier before the bay
        solid(a, b, bh)                                                         # above the opening
        box(w, a, y1, 0, b, y1 + 0.2, bh, 'red')                               # the bay's lacquered back
        for xx in (a, b - 0.12):                                                # red frame posts and lintel
            box(w, xx, y0 - 0.06, 0, xx + 0.12, y0 + 0.1, bh, 'red')
        box(w, a - 0.04, y0 - 0.06, bh - 0.12, b + 0.04, y0 + 0.1, bh + 0.05, 'red')
        box(w, a + 0.2, y0 - 0.07, bh + 0.15, b - 0.2, y0 + 0.02, bh + 0.32, 'gold')
        x = b
    solid(x, 10.0, plinth_top)
    edges = [-10.0] + [e for _, cx, bw, _ in sorted(L.BAYS, key=lambda b: b[1]) for e in (cx - bw / 2, cx + bw / 2)] + [10.0]
    for a, b in zip(edges[0::2], edges[1::2]):                                  # the plinth, between the openings
        box(w, a, y0 - 0.04, 0, b, y1 + 0.02, plinth_top, 'stone')
    # the eave over the side walls, dark tiles with upturned ends
    for xa, xb in ((-10.4, gx0 + 0.04), (gx1 - 0.04, 10.4)):
        prism(w, [(xa, y0 - 0.75, L.WALL_H - 0.05), (xa, y1 + 0.3, L.WALL_H + 0.65), (xa, y1 + 0.3, L.WALL_H - 0.05)],
              (xb - xa, 0, 0), 'tile')
        end = xa if xa < 0 else xb
        bar(w, (end, y0 - 0.7, L.WALL_H), (end + (-0.35 if xa < 0 else 0.35), y0 - 0.85, L.WALL_H + 0.3), 0.16, 'ridge')
    # the gable: solid behind the dragon bay, a pentagon face, the dial, a tiled roof
    g = L.GABLE
    box(w, -3.0, y1 + 0.2, 0, 3.0, g['y1'], L.BAYS[2][3], 'white')
    box(w, g['x0'], y1, L.BAYS[2][3], g['x1'], g['y1'], g['eave'], 'white')
    prism(w, [(g['x0'], g['y0'], g['eave']), (g['x1'], g['y0'], g['eave']), (0, g['y0'], g['apex'])],
          (0, g['y1'] - g['y0'], 0), 'white')
    for s in (-1, 1):
        bar(w, (s * (g['x1'] + 0.7), g['y0'] - 0.5, g['eave'] - 0.35), (0, g['y0'] - 0.5, g['apex'] + 0.2), 0.3, 'tile')
        prism(w, [(s * (g['x1'] + 0.7), g['y0'] - 0.5, g['eave'] - 0.45), (0, g['y0'] - 0.5, g['apex'] + 0.1),
                  (0, g['y0'] - 0.5, g['apex'] + 0.35), (s * (g['x1'] + 0.7), g['y0'] - 0.5, g['eave'] - 0.2)],
              (0, g['y1'] - g['y0'] + 1.0, 0), 'tile')
        bar(w, (s * (g['x1'] + 0.7), g['y0'] - 0.5, g['eave'] - 0.32), (s * (g['x1'] + 1.15), g['y0'] - 0.75, g['eave']),
            0.2, 'ridge')
    box(w, -0.2, g['y0'] - 0.54, g['apex'] + 0.2, 0.2, g['y1'] + 0.54, g['apex'] + 0.5, 'ridge')
    # a little tiled hood over the dial, and a balcony rail under it
    box(w, -2.6, g['y0'] - 0.25, 5.9, 2.6, g['y0'], 6.05, 'red')
    for i in range(14):
        box(w, -2.5 + i * 0.38, g['y0'] - 0.24, 5.4, -2.45 + i * 0.38, g['y0'] - 0.18, 5.9, 'red')
    d = L.DIAL
    dial = t.mesh('Dial')
    dial.disc_y(d['x'], d['z'], d['r'] + 0.16, d['y'] + 0.06, 'gold', 32)
    dial.disc_y(d['x'], d['z'], d['r'], d['y'] + 0.03, 'cream', 32)
    for i in range(12):
        a = TAU * i / 12
        r = d['r'] * 0.84
        s = 0.11 if i % 3 == 0 else 0.07
        dial.disc_y(d['x'] + r * math.sin(a), d['z'] + r * math.cos(a), s, d['y'], 'dark', 8)
    dial.disc_y(d['x'], d['z'], 0.09, d['y'] - 0.1, 'gold', 10)


def hands(t):
    d = L.DIAL
    for name, length, width, dy in (('hour_hand', 0.82, 0.13, -0.03), ('minute_hand', 1.18, 0.08, -0.06)):
        m = t.mesh(name, (d['x'], d['y'], d['z']))
        prism(m, [(-width / 2, dy, -0.16), (width / 2, dy, -0.16), (width * 0.25, dy, length), (-width * 0.25, dy, length)],
              (0, -0.025, 0), 'dark')


def house(m, lit, cx, cy, w, d, h, index):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    box(m, x0, y0, 0, x1, y1, h, 'white')
    box(m, x0 - 0.02, y0 - 0.02, 0, x1 + 0.02, y1 + 0.02, 0.45, 'stone')
    along_x = w >= d
    rise = 0.42 * (d if along_x else w)
    over = 0.45
    # The tile slab's underside lies on the gable's own slope, carried out to the eave: it used to start 0.2 m under
    # the wall top with a shallower pitch, so it floated above the wall (0.16 m at the eave) and the sky showed.
    slope = rise / ((d if along_x else w) / 2)
    drop = slope * over                       # how far the slope falls over the overhang
    thick = 0.23
    if along_x:
        prism(m, [(x0, y0, h), (x0, y1, h), (x0, cy, h + rise)], (w, 0, 0), 'wallshade')
        for s in (-1, 1):
            edge = y0 - over if s < 0 else y1 + over
            prism(m, [(x0 - over, edge, h - drop), (x0 - over, cy, h + rise), (x0 - over, cy, h + rise + thick),
                      (x0 - over, edge, h - drop + thick)], (w + 2 * over, 0, 0), 'tile')
            for xe in (x0 - over, x1 + over):
                bar(m, (xe, edge, h - drop + 0.1), (xe + (-0.3 if xe < cx else 0.3), edge + s * 0.2, h - drop + 0.42), 0.14, 'ridge')
        box(m, x0 - over, cy - 0.12, h + rise + 0.1, x1 + over, cy + 0.12, h + rise + 0.36, 'ridge')
    else:
        prism(m, [(x0, y0, h), (x1, y0, h), (cx, y0, h + rise)], (0, d, 0), 'wallshade')
        for s in (-1, 1):
            edge = x0 - over if s < 0 else x1 + over
            prism(m, [(edge, y0 - over, h - drop), (cx, y0 - over, h + rise), (cx, y0 - over, h + rise + thick),
                      (edge, y0 - over, h - drop + thick)], (0, d + 2 * over, 0), 'tile')
            for ye in (y0 - over, y1 + over):
                bar(m, (edge, ye, h - drop + 0.1), (edge + s * 0.2, ye + (-0.3 if ye < cy else 0.3), h - drop + 0.42), 0.14, 'ridge')
        box(m, cx - 0.12, y0 - over, h + rise + 0.1, cx + 0.12, y1 + over, h + rise + 0.36, 'ridge')
    # windows and a door on the faces the routes see: lattice panes, lit copies just outside them
    faces = [('y', y0, -1), ('y', y1, 1), ('x', x0, -1), ('x', x1, 1)]
    for axis, at, s in faces:
        span = (x0, x1) if axis == 'y' else (y0, y1)
        n = max(1, int((span[1] - span[0]) // 1.9))
        for k in range(n):
            c = span[0] + (k + 0.5) * (span[1] - span[0]) / n
            for z0, z1, key in ((1.0, 2.0, 'lattice'), (h - 1.7, h - 0.8, 'lattice')):
                if key == 'lattice' and z0 < 1.2 and k == n // 2 and axis == 'y' and s < 0:
                    pts = [(c - 0.45, 0.0), (c + 0.45, 0.0), (c + 0.45, 2.1), (c - 0.45, 2.1)]
                    key = 'darkwood'
                else:
                    pts = [(c - 0.38, z0), (c + 0.38, z0), (c + 0.38, z1), (c - 0.38, z1)]
                # The plinth stands 0.02 m proud of the wall: a door in that plane fought it (Will, 2026-12-02: "all of
                # the doors are flickering at the bottom"). Doors at 0.05 m, panes at 0.02, lit panes at 0.07.
                for off, mesh, colour in ((0.05 if key == 'darkwood' else 0.02, m, key), (0.07, lit, 'glow')):
                    if colour == 'glow' and key == 'darkwood':
                        continue
                    if axis == 'y':
                        quad = [(u, at + s * off, z) for u, z in pts]
                        face_out(mesh, quad, colour, (0, s, 0))
                    else:
                        quad = [(at + s * off, u, z) for u, z in pts]
                        face_out(mesh, quad, colour, (s, 0, 0))


def houses(t):
    groups = {}
    for i in range(L.LIT_GROUPS):
        groups[i] = t.mesh(f'LitWindows{i}', visibility=L.LIT_CELL0 + i)
    parts = {'HousesWest': t.mesh('HousesWest'), 'HousesBack': t.mesh('HousesBack'), 'HousesEast': t.mesh('HousesEast')}
    for i, (cx, cy, w, d, h) in enumerate(L.HOUSES):
        part = parts['HousesWest' if cx < -9 else 'HousesEast' if cx > 9 else 'HousesBack']
        house(part, groups[i % L.LIT_GROUPS], cx, cy, w, d, h, i)


def bridge(t):
    b = L.BRIDGE
    m = t.mesh('Bridge')
    x0, x1 = b['x'] - b['w'] / 2, b['x'] + b['w'] / 2
    cy = (b['y0'] + b['y1']) / 2
    half = (b['y1'] - b['y0']) / 2
    radius, spring = b['arch_r'], b['arch_cz']
    rise = spring + radius + b['deck']

    def deck(y):
        return rise * (1 - ((y - cy) / half) ** 2)

    # The soffit, projecting arch stones and spandrels meet on the same radial
    # cuts. Only the outside skin is drawn, with no partitions between spans.
    def arc(r, angle):
        return cy + r * math.sin(angle), spring + r * math.cos(angle)

    rim = radius + .34
    lip = .07
    cuts = [math.pi * (i / 24 - .5) for i in range(25)]
    for i, (a, b_angle) in enumerate(zip(cuts, cuts[1:])):
        ia, ib = arc(radius, a), arc(radius, b_angle)
        oa, ob = arc(rim, a), arc(rim, b_angle)
        m.face([(x0-lip, *ia), (x0-lip, *ib), (x1+lip, *ib), (x1+lip, *ia)], 'quay')
        for x, sign in ((x0, -1), (x1, 1)):
            edge = x + sign * lip
            stone = 'limestone' if i % 4 in (0, 3) else 'ashlar'
            face_out(m, [(edge, *p) for p in (ia, ib, ob, oa)], stone, (sign, 0, 0))
            face_out(m, [(edge, *oa), (edge, *ob), (x, *ob), (x, *oa)], 'ashlar', (0, 0, 1))
            face_out(m, [(x, *oa), (x, *ob), (x, ob[0], deck(ob[0])),
                         (x, oa[0], deck(oa[0]))], 'stone', (sign, 0, 0))

    for sign in (-1, 1):
        end, shoulder = cy + sign * half, cy + sign * rim
        jamb = cy + sign * radius
        for x, side in ((x0, -1), (x1, 1)):
            edge = x + side * lip
            face_out(m, [(edge, jamb, spring), (edge, shoulder, spring),
                         (edge, shoulder, -1.8), (edge, jamb, -1.8)], 'ashlar', (side, 0, 0))
            face_out(m, [(x, shoulder, spring), (edge, shoulder, spring),
                         (edge, shoulder, -1.8), (x, shoulder, -1.8)], 'quay', (0, sign, 0))
            for j in range(4):
                ya = shoulder + (end - shoulder) * j / 4
                yb = shoulder + (end - shoulder) * (j + 1) / 4
                face_out(m, [(x, ya, -1.8), (x, yb, -1.8), (x, yb, deck(yb)),
                             (x, ya, deck(ya))], 'stone', (side, 0, 0))
        face_out(m, [(x0-lip, jamb, -1.8), (x1+lip, jamb, -1.8), (x1+lip, jamb, spring),
                     (x0-lip, jamb, spring)], 'quay', (0, -sign, 0))

    # A continuous walking surface and two swept handrails with bevelled shoulders.
    ys = [cy + half * (i / 12 - 1) for i in range(25)]
    profile = [(-.13, .39), (.13, .39), (.13, .50), (.08, .55), (-.08, .55), (-.13, .50)]
    # Reuse every spandrel vertex on the deck edge to avoid daylight through the joint.
    deck_ys = ([cy - half + (half - rim) * i / 4 for i in range(4)] +
               [arc(rim, a)[0] for a in cuts] +
               [cy + rim + (half - rim) * i / 4 for i in range(1, 5)])
    for ya, yb in zip(deck_ys, deck_ys[1:]):
        m.face([(x0, ya, deck(ya)), (x1, ya, deck(ya)),
                (x1, yb, deck(yb)), (x0, yb, deck(yb))], 'walkway')
    for x in (x0 + .1, x1 - .1):
        sections = [[(x + dx, y, deck(y) + h) for dx, h in profile] for y in ys]
        m.face(sections[0], 'ashlar')
        m.face(sections[-1][::-1], 'ashlar')
        for near, far in zip(sections, sections[1:]):
            for k in range(len(profile)):
                m.face([near[k-1], far[k-1], far[k], near[k]], 'ashlar' if k in (1, 2, 0) else 'limestone')
        for i, y in enumerate(ys[::2]):
            # Lean the ends of each upright with the deck so no corners poke through the cap.
            width = .095 if i in (0, 6, 12) else .072
            y = min(ys[-1] - .18, max(ys[0] + .18, y))
            foot = [(x + dx, y + dy, deck(y + dy) - .04)
                    for dx, dy in ((-width, -width), (width, -width), (width, width), (-width, width))]
            for k in range(4):
                p, q = foot[k-1], foot[k]
                m.face([p, q, (*q[:2], q[2] + .47), (*p[:2], p[2] + .47)], 'ashlar')
    for x, y, reach in L.LANTERN_POSTS:
        top = deck(y) + .55
        box(m, x - .08, y - .08, top - .04, x + .08, y + .08, 3.75, 'darkwood')
        box(m, x - .05, min(y, y + reach) - .05, 3.62, x + .05, max(y, y + reach) + .05, 3.72, 'darkwood')


def pool(t):
    p = L.POOL
    m = t.mesh('Pool')
    h, s, rw = p['rim_h'], p['size'] / 2, p['rim_w']
    x, y = p['x'], p['y']
    box(m, x - s, y - s, 0, x + s, y - s + rw, h, 'stone')
    box(m, x - s, y + s - rw, 0, x + s, y + s, h, 'stone')
    box(m, x - s, y - s + rw, 0, x - s + rw, y + s - rw, h, 'stone')
    box(m, x + s - rw, y - s + rw, 0, x + s, y + s - rw, h, 'stone')
    quad_up(m, x - s + rw, y - s + rw, x + s - rw, y + s - rw, p['water_z'], 'poolwater')
    for name, hinge, sign in (('LidL', x - s, 1), ('LidR', x + s, -1)):
        lid = t.mesh(name, (hinge, y, h))
        box(lid, 0, -s, 0, sign * s, s, 0.07, 'darkwood')
        for k in range(4):
            box(lid, 0, -s + 0.3 + k * 0.5, 0.07, sign * (s - 0.05), -s + 0.36 + k * 0.5, 0.1, 'brass')
    carp = t.mesh('Carp', (x, y, L.CARP_HIDDEN_Z))
    ellipsoid(carp, (0, 0, 0), (0.42, 0.13, 0.19), 'orange', 12, 7)
    prism(carp, [(-0.38, -0.02, 0), (-0.72, -0.02, 0.24), (-0.66, -0.02, 0), (-0.72, -0.02, -0.24)], (0, 0.04, 0), 'gold')
    prism(carp, [(-0.15, -0.015, 0.15), (0.12, -0.015, 0.17), (-0.05, -0.015, 0.32)], (0, 0.03, 0), 'gold')
    for sy in (-1, 1):
        ellipsoid(carp, (0.3, sy * 0.1, 0.05), (0.035, 0.02, 0.035), 'black', 6, 4)
        bar(carp, (0.38, sy * 0.06, -0.06), (0.5, sy * 0.16, -0.16), 0.015, 'gold')


def _limb(mesh, nodes, sides, wood):
    """Taper the wood through successive horizontal rings along a rising limb."""
    rings = [[(x + radius * math.cos(TAU * k / sides), y + radius * math.sin(TAU * k / sides), z)
              for k in range(sides)] for x, y, z, radius in nodes]
    for bottom, top in zip(rings, rings[1:]):
        for k in range(sides):
            mesh.face([bottom[k-1], bottom[k], top[k], top[k-1]], wood)
    mesh.face(rings[-1], wood)


def _spray(mesh, start, angle, reach, width, drop, tile):
    """An arch at the shoulder trails into a hanging tip. Keep the UV rows in this order."""
    x, y, z = start
    dx, dy = math.cos(angle), math.sin(angle)
    rows = []
    # Distance from the limb, fraction of the drop and texture row from the stem.
    for distance, fall, v in ((0, 0, .005), (.49, .085, .13), (.82, .24, .29),
                              (1, .55, .57), (1.08, 1, .995)):
        cx, cy = x + reach * distance * dx, y + reach * distance * dy
        edge = [(cx - side * width * dy, cy + side * width * dx, z - drop * fall)
                for side in (-.5, .5)]
        rows.append((edge, v))
    for (top, v0), (bottom, v1) in zip(rows, rows[1:]):
        mesh.face([top[0], bottom[0], bottom[1], top[1]], (tile, v0, v1))


def willow(t, tree):
    x, y, scale, heading = L.WILLOWS[tree]
    cell = L.WILLOW_CELL0 + tree
    c, s = scale * math.cos(heading), scale * math.sin(heading)

    def orient(u, v, z):
        return (c*u - s*v, s*u + c*v, scale*z)

    trunk = t.mesh(f'WillowTrunk{tree}', (x, y, 0), cell)
    _limb(trunk, [(0, 0, 0, .46), (-.06, 0, .48, .31), (-.38, -.14, 2.45, .24),
                  (-.18, -.32, 3.55, .19), (0, -.4, 4.65, .14), (-.12, -.44, 5.84, .035)], 9, 'bark')
    dx, dy, height = orient(0, -.4, 5.3)
    crown = (x + dx, y + dy, height)
    for g, name in enumerate(L.willow_groups(tree)):
        leaves = t.mesh(name, crown, cell)
        for j in range(3):
            # Offset each fork in height and azimuth to leave windows onto the canal.
            k = 3 * j + g
            a = TAU * k / 9 + .12 * math.sin(4 * k)
            dx, dy = math.cos(a), math.sin(a)
            r = 1.04 + .27 * math.sin(5 * k)
            h = .31 * math.cos(3 * k) + .11 * j
            _limb(trunk, [(-.18, -.32, 3.48 + .08*k, .12),
                          (.66*r*dx, -.4 + .66*r*dy, 4.67 + h, .086),
                          (r*dx, -.4 + r*dy, 5.3 + h, .033)], 5, 'twig')
            tip = (r*dx, r*dy, h)
            for i, offset in enumerate((-.94, -.34, .28, 1.03)):
                drop = 2.95 + .95 * math.sin(2.4*k + 4*i) + .28*i
                _spray(leaves, tip, a + offset, .86 + .19 * math.cos(i + k),
                       .67 + .13 * math.sin(k + 2*i), drop, (i + k) % 4)
            # Shorter shoots spread from the leader over the limb ends.
            _spray(leaves, (-.12, -.04, .56 + .07 * math.cos(k)), a, 1.21, 1.17, 1.56 + .22 * math.sin(k), k % 4)
            _spray(leaves, tip, a + .15, 1.16, 1.15, 1.54, (k + 1) % 4)
        leaves.vertices = [orient(*v) for v in leaves.vertices]
    trunk.vertices = [orient(*v) for v in trunk.vertices]


def jetty_and_boat(t):
    m = t.mesh('Jetty')
    for y0 in range(-9, -1):
        box(m, 18.4, y0 + 0.04, -0.62, 19.4, y0 + 0.96, -0.5, 'wood')
    for y in (-9.4, -6.5, -3.5, -1.7):
        for xx in (18.45, 19.25):
            box(m, xx, y, -1.6, xx + 0.12, y + 0.12, -0.2, 'darkwood')
    boat = t.mesh('Boat', (L.BOAT_EAST, L.BOAT_Y, L.WATER_Z))
    hull = [(-1.75, 0), (-1.3, -0.55), (1.3, -0.55), (1.85, 0), (1.3, 0.55), (-1.3, 0.55)]
    prism(boat, [(x, y, -0.15) for x, y in hull], (0, 0, 0.45), 'wood', 'darkwood')
    for x in (-0.7, 0.0, 0.7):
        bar(boat, (x, -0.5, 0.3), (x, -0.42, 1.05), 0.06, 'darkwood')
        bar(boat, (x, 0.5, 0.3), (x, 0.42, 1.05), 0.06, 'darkwood')
    prism(boat, [(-0.85, -0.55, 0.95), (-0.85, 0, 1.25), (-0.85, 0.55, 0.95)], (1.7, 0, 0), 'canopy')
    figure(boat, (-1.35, 0, 0.3), 'blue', 'pants', hat='straw', scale=0.85)
    bar(boat, (-1.25, -0.25, 1.1), (-0.4, -0.6, -0.9), 0.05, 'wood')


def lanterns(t):
    for i, (x, y, z) in enumerate(L.LANTERNS):
        m = t.mesh(f'Lantern{i}', (x, y, z))
        box(m, -0.015, -0.015, -0.12, 0.015, 0.015, 0, 'dark')
        column(m, 0, 0, -0.2, -0.12, 0.12, 'gold', 8)
        ellipsoid(m, (0, 0, -0.42), (0.23, 0.23, 0.25), 'red', 10, 6)
        column(m, 0, 0, -0.72, -0.64, 0.12, 'gold', 8)
        bar(m, (0, 0, -0.72), (0, 0, -0.95), 0.05, 'gold')
        lit = t.mesh(f'LanternLit{i}', (x, y, z), L.LANTERN_CELL)
        ellipsoid(lit, (0, 0, -0.42), (0.245, 0.245, 0.265), 'glow', 10, 6)
    r = t.mesh('LanternReflections', visibility=L.LANTERN_CELL)
    for x, y, z in L.LANTERNS[6:]:
        for k in range(5):
            w = 0.5 - k * 0.07
            yy = y - 2.6 + k * 0.42
            quad_up(r, x - w / 2, yy, x + w / 2, yy + 0.16, L.WATER_Z + 0.07, 'reflect')
    for cx, cy, w, d, h in L.HOUSES:
        if cy - d / 2 < -3.5:                                     # houses near the canal mirror their windows
            for k in range(int(w // 1.9)):
                xx = cx - w / 2 + (k + 0.5) * w / int(w // 1.9)
                for j in range(3):
                    quad_up(r, xx - 0.3 + j * .05, -6.6 - j * 0.5, xx + 0.3 - j * .05, -6.5 - j * 0.5, L.WATER_Z + 0.07, 'reflect')


# ---- the troupe ---------------------------------------------------------------------------------------------------
def figure(m, at, robe, trim, hat=None, scale=1.0, arms=True):
    """A carved toy figure facing -y, feet at `at`."""
    x, y, z = at
    s = scale

    def b(x0, y0, z0, x1, y1, z1, c):
        box(m, x + x0 * s, y + y0 * s, z + z0 * s, x + x1 * s, y + y1 * s, z + z1 * s, c)

    b(-0.2, -0.13, 0, -0.04, 0.1, 0.12, 'dark')
    b(0.04, -0.13, 0, 0.2, 0.1, 0.12, 'dark')
    prism(m, [(x - 0.25 * s, y - 0.17 * s, z + 0.1 * s), (x + 0.25 * s, y - 0.17 * s, z + 0.1 * s),
              (x + 0.25 * s, y + 0.15 * s, z + 0.1 * s), (x - 0.25 * s, y + 0.15 * s, z + 0.1 * s)], (0, 0, 0.85 * s), robe)
    b(-0.21, -0.14, 0.95, 0.21, 0.12, 1.32, robe)
    b(-0.22, -0.15, 0.88, 0.22, 0.13, 0.97, trim)
    if arms:
        b(-0.31, -0.08, 0.72, -0.2, 0.06, 1.3, robe)
        b(0.2, -0.08, 0.72, 0.31, 0.06, 1.3, robe)
    ellipsoid(m, (x, y, z + 1.47 * s), (0.15 * s, 0.14 * s, 0.16 * s), 'skin', 9, 6)
    ellipsoid(m, (x, y + 0.03 * s, z + 1.54 * s), (0.155 * s, 0.14 * s, 0.11 * s), 'black', 9, 5)
    for sx in (-1, 1):
        b(sx * 0.07 - 0.02, -0.15, 1.47, sx * 0.07 + 0.02, -0.13, 1.51, 'black')
    if hat == 'straw':
        prism(m, [(x + 0.38 * s * math.cos(TAU * k / 10), y + 0.38 * s * math.sin(TAU * k / 10), z + 1.6 * s) for k in range(10)],
              (0, 0, 0.04 * s), 'gold')
        prism(m, [(x - 0.12 * s, y - 0.12 * s, z + 1.64 * s), (x + 0.12 * s, y - 0.12 * s, z + 1.64 * s),
                  (x, y + 0.1 * s, z + 1.64 * s)], (0, 0, 0.14 * s), 'gold')
    elif hat == 'cap':
        ellipsoid(m, (x, y, z + 1.62 * s), (0.13 * s, 0.13 * s, 0.07 * s), trim, 8, 4)


def troupe(t):
    rest, _ = __import__('timeline').frame(10, 8, 0)

    def at(name):
        return rest.get((name, 'x'), 0.0), rest.get((name, 'y'), 0.0), rest.get((name, 'z'), 0.0)

    # the pearl bearer and the pearl on its pole
    m = t.mesh('PearlBearer', at('PearlBearer'))
    figure(m, (0, 0, 0), 'blue', 'gold', hat='cap')
    p = t.mesh('PearlPole', at('PearlPole'))
    bar(p, (0, 0, -0.35), (0, 0, 1.25), 0.05, 'red')
    ellipsoid(p, (0, 0, 1.45), (0.22, 0.22, 0.22), 'pearl', 12, 8)
    for k in range(6):
        a = TAU * k / 6
        bar(p, (0, 0, 1.3), (0.3 * math.cos(a), 0.3 * math.sin(a), 1.62), 0.025, 'red')
    # the dragon: a head and four body pieces, each on its pole, and their carriers
    for k in range(L.DRAGON_SEGMENTS):
        d = t.mesh(f'Dragon{k}', at(f'Dragon{k}'))
        bar(d, (0, 0, -1.05), (0, 0, -0.2), 0.06, 'darkwood')
        if k == 0:
            box(d, -0.3, -0.35, -0.24, 0.3, 0.45, 0.26, 'green')                 # the head, snout toward -y
            box(d, -0.24, -0.78, -0.12, 0.24, -0.35, 0.18, 'green')
            box(d, -0.22, -0.8, -0.26, 0.22, -0.35, -0.12, 'red')                 # the open jaw
            box(d, -0.26, -0.82, 0.18, 0.26, -0.5, 0.24, 'gold')
            for sx in (-1, 1):
                ellipsoid(d, (sx * 0.2, -0.38, 0.2), (0.09, 0.07, 0.09), 'white', 8, 5)
                ellipsoid(d, (sx * 0.22, -0.43, 0.21), (0.045, 0.04, 0.045), 'black', 6, 4)
                bar(d, (sx * 0.15, 0.05, 0.25), (sx * 0.32, 0.45, 0.7), 0.06, 'gold')        # horns
                bar(d, (sx * 0.24, -0.72, 0.0), (sx * 0.6, -0.95, -0.15), 0.025, 'gold')      # whiskers
                box(d, sx * 0.3, -0.2, -0.2, sx * 0.4, 0.4, 0.18, 'fringe')                    # mane
            box(d, -0.08, -0.3, 0.26, 0.08, 0.5, 0.42, 'red')
        else:
            r = 0.27 if k < 4 else 0.22
            d.cylinder_y(0, 0, r, -0.56, 0.56, 'green', 10)
            box(d, -r * 0.7, -0.56, -r - 0.02, r * 0.7, 0.56, -r * 0.4, 'gold')
            for j in range(3):
                yj = -0.38 + j * 0.38
                prism(d, [(-0.03, yj - 0.12, r - 0.02), (-0.03, yj + 0.12, r - 0.02), (-0.03, yj + 0.08, r + 0.2)],
                      (0.06, 0, 0), 'red')
            for sx in (-1, 1):
                box(d, sx * r - 0.02, -0.5, -0.05, sx * (r + 0.05), 0.5, 0.05, 'fringe')
            if k == L.DRAGON_SEGMENTS - 1:
                prism(d, [(-0.03, 0.5, 0.0), (-0.03, 1.05, 0.35), (-0.03, 1.0, -0.2)], (0.06, 0, 0), 'gold')
        c = t.mesh(f'Carrier{k}', at(f'Carrier{k}'))
        # each carrier walks on the inner side of its pole, so the team clears the bay's posts going in and out
        figure(c, (-0.32, 0.05, 0), 'yellow', 'red', arms=False)
        bar(c, (-0.18, 0.0, 1.25), (-0.04, 0.0, 1.0), 0.09, 'yellow')
        bar(c, (-0.46, 0.0, 1.25), (-0.08, -0.05, 1.12), 0.09, 'yellow')
    # the lions: a two-person costume body and a head that nods and shakes
    for act, body, trim in (('LionL', 'lionred', 'liongold'), ('LionR', 'liongold', 'lionred')):
        m = t.mesh(act, at(act))
        box(m, -0.45, -0.85, 0.58, 0.45, 0.85, 1.12, body)
        box(m, -0.47, -0.87, 0.48, 0.47, 0.87, 0.62, 'fringe')
        box(m, -0.12, -0.8, 1.12, 0.12, 0.85, 1.22, trim)
        for sy in (-0.55, 0.55):
            for sx in (-0.22, 0.22):
                box(m, sx - 0.11, sy - 0.11, 0.1, sx + 0.11, sy + 0.11, 0.55, 'pants')
                box(m, sx - 0.12, sy - 0.15, 0, sx + 0.12, sy + 0.12, 0.1, 'black')
        prism(m, [(-0.05, 0.85, 0.9), (-0.05, 1.25, 1.15), (-0.05, 1.2, 0.75)], (0.1, 0, 0), 'fringe')
        h = t.mesh(act + 'Head', at(act + 'Head'))
        box(h, -0.4, -0.5, -0.3, 0.4, 0.12, 0.42, body)
        box(h, -0.36, -0.53, -0.05, 0.36, -0.49, 0.38, trim)
        box(h, -0.3, -0.56, -0.3, 0.3, -0.45, -0.1, 'red')
        box(h, -0.26, -0.57, -0.27, 0.26, -0.5, -0.13, 'black')
        for sx in (-1, 1):
            ellipsoid(h, (sx * 0.18, -0.55, 0.22), (0.11, 0.06, 0.1), 'white', 8, 5)
            ellipsoid(h, (sx * 0.18, -0.6, 0.22), (0.05, 0.03, 0.05), 'black', 6, 4)
            prism(h, [(sx * 0.3, -0.1, 0.42), (sx * 0.42, 0.05, 0.42), (sx * 0.38, -0.05, 0.62)], (0, 0.06, 0), trim)
            box(h, sx * 0.4 - 0.06, -0.5, -0.3, sx * 0.4 + 0.06, 0.1, 0.4, 'fringe')
        bar(h, (0, -0.35, 0.42), (0, -0.45, 0.72), 0.1, 'gold')
        ellipsoid(h, (0, -0.47, 0.75), (0.07, 0.07, 0.07), 'red', 6, 4)
        box(h, -0.42, -0.5, 0.42, 0.42, 0.12, 0.5, 'fringe')
    # the drummer, its drum, and the sticks that strike it
    m = t.mesh('Drummer', at('Drummer'))
    figure(m, (0, 0, 0), 'plum', 'gold', hat='cap', arms=False)
    m.column_z(0, -0.5, 0.62, 1.02, 0.3, 'red', 14)
    m.column_z(0, -0.5, 1.02, 1.04, 0.3, 'cream', 14)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        bar(m, (0.27 * math.cos(a), -0.5 + 0.27 * math.sin(a), 0), (0.25 * math.cos(a), -0.5 + 0.25 * math.sin(a), 0.65), 0.04, 'darkwood')
    s = t.mesh('Sticks', at('Sticks'))
    for sx in (-1, 1):
        bar(s, (sx * 0.22, 0, 0), (sx * 0.16, -0.22, 0.08), 0.1, 'plum')
        bar(s, (sx * 0.16, -0.22, 0.08), (sx * 0.12, -0.4, 0.25), 0.035, 'wood')
        ellipsoid(s, (sx * 0.12, -0.4, 0.25), (0.04, 0.04, 0.04), 'red', 6, 4)


def build():
    t = Town()
    ground(t)
    back_wall(t)
    hands(t)
    houses(t)
    bridge(t)
    pool(t)
    for tree in range(len(L.WILLOWS)):
        willow(t, tree)
    jetty_and_boat(t)
    lanterns(t)
    troupe(t)
    return t


if __name__ == '__main__':
    town = build()
    tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in town.models.values())
    print(f'{len(town.models)} models, {tris} triangles')
    for name, (m, _, _) in sorted(town.models.items(), key=lambda kv: -len(kv[1][0].faces))[:8]:
        print(f'  {name}: {sum(len(f) - 2 for f in m.faces)} triangles')
