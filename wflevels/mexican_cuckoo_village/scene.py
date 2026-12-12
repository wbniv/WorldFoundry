"""Marigold Plaza grey-box scene as plain data (no bpy): flat-coloured blocks on the plan's layout of record.

    import scene
    s = scene.build()            # s.models: name -> (Mesh, origin, visibility mailbox)

What Phase 1 builds (plan, "Implementation phases", row 1): the ground with the square, the lake and the east
hillside; the clock house with its portal, lantern cupolas, dial, day-night aperture and hatch; the four performer
bays as boxes, each with a stand-in figure; every house site at the maximum (35) as a block with a gable roof; the two
portal frontages; the fountain, the candle stair, the lookout and the dock as blocks; and the Phase 1 backdrop trial
(layout.BACKDROPS), hidden by default. No textures, no animation. The shapes follow the plan's grey-box views
(docs/plans/2026-12-12-mexican-cuckoo-village/scene3d.js) so engine captures read beside them, with two changes:
houses and the lookout on the hillside stand on a plinth down to the lowest ground under them (scene3d floats their
downhill side), and the stair is built as steps.

Every model's vertices are relative to its origin, the centre of its footprint at its lowest point, so each mesh
rests on local z = 0 (CLAUDE.md, "Mesh origin"). Faces are wound counter-clockwise seen from outside.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math

import layout as L

D = L.D


@dataclass
class Mesh:
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    colors: list = field(default_factory=list)      # one palette key per face

    def poly(self, pts, key):
        """A convex polygon, wound counter-clockwise seen from its front, as a triangle fan."""
        base = len(self.vertices)
        pts = [tuple(float(c) for c in p) for p in pts]
        self.vertices += pts
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
            cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            if math.hypot(*cross) < 1e-9:              # degenerate (a side face where the hillside meets the flat)
                continue
            self.faces.append((base, base + i, base + i + 1))
            self.colors.append(key)

    def triangles(self):
        return len(self.faces)


@dataclass
class Scene:
    models: dict = field(default_factory=dict)      # name -> (Mesh, origin, visibility mailbox)

    def add(self, name, mesh, cell=1):
        """Store mesh with its origin at its footprint's centre and lowest point (base at local z = 0)."""
        xs, ys, zs = zip(*mesh.vertices)
        origin = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs))
        mesh.vertices = [(x - origin[0], y - origin[1], z - origin[2]) for x, y, z in mesh.vertices]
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


def gable_roof(m, cx, cy, z0, w, d, rh, rot, key, end_key=None):
    """Ridge along local x, eaves overhanging 0.3 m; the gable ends in end_key (the walls' tone)."""
    P = _turn(cx, cy, rot)
    o = 0.3
    x0, x1, y0, y1, zr = -w / 2 - o, w / 2 + o, -d / 2 - o, d / 2 + o, z0 + rh
    m.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, 0, zr), P(x0, 0, zr)], key)
    m.poly([P(x1, y1, z0), P(x0, y1, z0), P(x0, 0, zr), P(x1, 0, zr)], key)
    m.poly([P(-w / 2, d / 2, z0), P(-w / 2, -d / 2, z0), P(-w / 2, 0, zr)], end_key or key)
    m.poly([P(w / 2, -d / 2, z0), P(w / 2, d / 2, z0), P(w / 2, 0, zr)], end_key or key)


def prism(m, cx, cy, z0, r, h, n, key):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
        p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        m.poly([(*p0, z0), (*p1, z0), (*p1, z0 + h), (*p0, z0 + h)], key)
        m.poly([(cx, cy, z0 + h), (*p0, z0 + h), (*p1, z0 + h)], key)


def disc(m, cx, cy, cz, r, n, key):
    """A vertical disc facing -Y (toward the front camera)."""
    m.poly([(cx + r * math.cos(2 * math.pi * k / n), cy, cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)], key)


def low_ground(cx, cy, w, d, rot):
    """The lowest ground under a turned w x d footprint (its corners; the ground is planar on each side of x = 18)."""
    P = _turn(cx, cy, rot)
    pts = [P(sx * w / 2, sy * d / 2, 0) for sx in (-1, 1) for sy in (-1, 1)]
    return min(L.ground_z(x, y) for x, y, _ in pts)


# ---- the parts ------------------------------------------------------------------------------------------------------------
CELL = 4.0                       # ground faces are cut into cells of at most 4 m


def _cells(x0, x1):
    n = max(1, math.ceil((x1 - x0) / CELL - 1e-9))
    return [x0 + (x1 - x0) * k / n for k in range(n + 1)]


def ground():
    """Earth on the flat, the east hillside's slope with its three side faces, the square 2 cm up and the lake 5 cm
    down, the earth cut away under both (Phase 0's z-fight check: no two flat layers within 3 cm)."""
    m = Mesh()
    fx0, fy0, fx1, fy1 = L.FOOTPRINT
    hill = (D.HILL_X0, fy0, fx1, fy1)
    rects = [D.PLAZA, D.LAKE, hill]
    xs = sorted({fx0, fx1, *[r[0] for r in rects], *[r[2] for r in rects]})
    ys = sorted({fy0, fy1, *[r[1] for r in rects], *[r[3] for r in rects]})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if any(r[0] <= cx <= r[2] and r[1] <= cy <= r[3] for r in rects):
                continue
            gx, gy = _cells(x0, x1), _cells(y0, y1)
            for a, b in zip(gx, gx[1:]):
                for c, d in zip(gy, gy[1:]):
                    m.poly([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], 'ground')
    gx, gy = _cells(hill[0], hill[2]), _cells(hill[1], hill[3])
    z = L.ground_z
    for a, b in zip(gx, gx[1:]):
        for c, d in zip(gy, gy[1:]):
            m.poly([(a, c, z(a, c)), (b, c, z(b, c)), (b, d, z(b, d)), (a, d, z(a, d))], 'hill')
        # south and north faces of the hillside under its surface, so the oblique view sees no gap
        m.poly([(a, fy0, 0), (b, fy0, 0), (b, fy0, z(b, fy0)), (a, fy0, z(a, fy0))], 'hill')
        m.poly([(b, fy1, 0), (a, fy1, 0), (a, fy1, z(a, fy1)), (b, fy1, z(b, fy1))], 'hill')
    for c, d in zip(gy, gy[1:]):                                       # the east face
        m.poly([(fx1, c, 0), (fx1, d, 0), (fx1, d, z(fx1, d)), (fx1, c, z(fx1, c))], 'hill')
    for rect, h, key in ((D.PLAZA, .02, 'pave'), (D.LAKE, -.05, 'water')):
        gx, gy = _cells(rect[0], rect[2]), _cells(rect[1], rect[3])
        for a, b in zip(gx, gx[1:]):
            for c, d in zip(gy, gy[1:]):
                m.poly([(a, c, h), (b, c, h), (b, d, h), (a, d, h)], key)
    return m


def clock_house():
    """The civic clock house: a block with a gable roof, two lantern cupolas (no crosses), the portal's roof slab and
    six piers. The dial, the hatch, the bays and the figures are their own models."""
    C = D.CLOCK
    m = Mesh()
    cy = C['face_y'] + C['d'] / 2
    box(m, C['x'], cy, 0, C['w'], C['d'], C['h'], 0, 'clock')
    gable_roof(m, C['x'], cy, C['h'], C['w'], C['d'], 2.4, 0, 'roof', 'clock')
    for sx in (-5.4, 5.4):
        box(m, sx, C['face_y'] + 1.0, C['h'], 1.8, 1.8, 2.2, 0, 'plaster')
        prism(m, sx, C['face_y'] + 1.0, C['h'] + 2.2, 1.05, 0.8, 8, 'roof')
    pd = C['face_y'] - C['portal_y0']
    box(m, C['x'], C['portal_y0'] + pd / 2, C['portal_h'] - 0.4, C['w'] - 0.6, pd, 0.4, 0, 'roof')
    for px in (-6.2, -3.9, -1.3, 1.3, 3.9, 6.2):
        box(m, px, C['portal_y0'] + 0.3, 0, 0.5, 0.5, C['portal_h'] - 0.4, 0, 'stone')
    return m


def dial():
    """The gold rim, the blank face (radius 1.6 m at 7.6 m up) and the day-night aperture; hands are Phase 2."""
    C, A = D.CLOCK, D.DAYNIGHT
    m = Mesh()
    disc(m, C['x'], C['face_y'] - 0.06, C['dial_z'], C['dial_r'] + 0.12, 32, 'gold')
    disc(m, C['x'], C['face_y'] - 0.10, C['dial_z'], C['dial_r'], 32, 'dial')
    disc(m, A['x'], C['face_y'] - 0.13, A['z'], A['r'], 16, 'aperture')
    return m


def hatch():
    C, H = D.CLOCK, D.HATCH
    m = Mesh()
    box(m, H['x'], C['face_y'] - 0.05, H['z'] - H['h'] / 2, H['w'], 0.1, H['h'], 0, 'hatch')
    return m


def bays():
    """The four resting bays: a dark recess panel in each arch of the portal."""
    m = Mesh()
    for b in D.BAYS:
        box(m, b['x'], b['y'] + 0.55, 0, b['w'], 0.1, b['h'], 0, 'bay')
    return m


def performer(b):
    """A stand-in at 1.5x scale (about 2.6 m to the hat): body, skull, hat brim or the catrina's skirt."""
    m = Mesh()
    box(m, b['x'], b['y'] - 0.1, 0, 0.55, 0.4, 1.95, 0, 'figure')
    box(m, b['x'], b['y'] - 0.1, 1.95, 0.42, 0.42, 0.42, 0, 'bone')
    if b['who'] == 'catrina dancer':
        prism(m, b['x'], b['y'] - 0.1, 0, 0.8, 1.2, 10, 'figure')
    else:
        box(m, b['x'], b['y'] - 0.1, 2.37, 1.1, 1.1, 0.08, 0, 'figure')
    return m


def house(i):
    """House site i (0-based): a block standing on a plinth down to the lowest ground under it, eaves at the
    site's ground plus its height, and a gable roof."""
    cx, cy, w, d, h, rot, kind = L.HOUSES[i]
    m = Mesh()
    z0 = low_ground(cx, cy, w, d, rot) - 0.3
    top = L.ground_z(cx, cy) + h
    tone = 'plaster2' if kind == 'tienda' else 'plaster'
    box(m, cx, cy, z0, w, d, top - z0, rot, tone, top=False)
    gable_roof(m, cx, cy, top, w, d, min(1.6, d * 0.45), rot, 'roof', tone)
    return m


def portals():
    m = Mesh()
    for q in D.PORTALS:
        y = q['y0'] + 0.4
        while y < q['y1']:
            box(m, q['x'], y, 0, 0.45, 0.45, 3.0, 0, 'stone')
            y += 2.0
        box(m, q['x'] + (-1.0 if q['side'] == 'west' else 1.0), (q['y0'] + q['y1']) / 2, 3.0, 2.4,
            q['y1'] - q['y0'], 0.3, 0, 'roof')
    return m


def fountain():
    F = D.FOUNTAIN
    m = Mesh()
    prism(m, F['x'], F['y'], 0, F['r'], 0.6, 12, 'stone')
    prism(m, F['x'], F['y'], 0, 0.25, 1.6, 6, 'stone')
    prism(m, F['x'], F['y'], 1.6, 0.8, 0.15, 10, 'stone')
    return m


STEP_RISE = 0.3


def stair():
    """The candle stair as steps 1.8 m wide: each flight cut into steps of at most STEP_RISE, each step a block from
    below the ground to 5 cm over the ground at its upper edge (flat steps on the flat, where the stair starts)."""
    m = Mesh()
    for (ax, ay), (bx, by) in zip(D.STAIR, D.STAIR[1:]):
        rise = L.ground_z(bx, by) - L.ground_z(ax, ay)
        n = max(3, math.ceil(rise / STEP_RISE))
        run = math.dist((ax, ay), (bx, by))
        rot = math.degrees(math.atan2(by - ay, bx - ax))
        for j in range(n):
            u0, u1 = j / n, (j + 1) / n
            x, y = ax + (bx - ax) * (u0 + u1) / 2, ay + (by - ay) * (u0 + u1) / 2
            lo = min(L.ground_z(ax + (bx - ax) * u0, ay + (by - ay) * u0), L.ground_z(x, y)) - 0.3
            hi = L.ground_z(ax + (bx - ax) * u1, ay + (by - ay) * u1) + 0.05
            box(m, x, y, lo, run / n + 0.02, 1.8, hi - lo, rot, 'stone')
    return m


def lookout():
    """The lookout (mirador) above the east frontage: an eight-sided platform down to the lowest ground under it,
    six posts and a roof with a small lantern (scene3d.js's)."""
    M = D.MIRADOR
    mz = L.ground_z(M['x'], M['y'])
    low = L.ground_z(M['x'] - M['r'], M['y']) - 0.3
    m = Mesh()
    prism(m, M['x'], M['y'], low, M['r'], mz + 0.5 - low, 8, 'stone')
    for k in range(6):
        a = k * math.pi / 3
        box(m, M['x'] + 1.3 * math.cos(a), M['y'] + 1.3 * math.sin(a), mz + 0.5, 0.2, 0.2, 2.6, 0, 'stone')
    prism(m, M['x'], M['y'], mz + 3.1, M['r'] + 0.2, 0.2, 8, 'roof')
    prism(m, M['x'], M['y'], mz + 3.3, 0.9, 0.7, 8, 'roof')
    return m


def dock():
    K = D.DOCK
    m = Mesh()
    box(m, K['x'], (K['y0'] + K['y1']) / 2, 0.15, K['w'], K['y1'] - K['y0'], 0.15, 0, 'timber')
    return m


def backdrop_ridge():
    """Backdrop trial 'ridge': a flat apron from the north edge, then a ridge with an undulating crest."""
    m = Mesh()
    xs = _cells(*L.RIDGE_X)
    for a, b in zip(xs, xs[1:]):
        ha, hb = L.ridge_crest(a), L.ridge_crest(b)
        m.poly([(a, L.NORTH, 0), (b, L.NORTH, 0), (b, L.RIDGE_FOOT_Y, 0), (a, L.RIDGE_FOOT_Y, 0)], 'ridge')
        m.poly([(a, L.RIDGE_FOOT_Y, 0), (b, L.RIDGE_FOOT_Y, 0), (b, L.RIDGE_Y, hb), (a, L.RIDGE_Y, ha)], 'ridge')
        m.poly([(a, L.RIDGE_Y, ha), (b, L.RIDGE_Y, hb), (b, L.RIDGE_BACK_Y, 0), (a, L.RIDGE_BACK_Y, 0)], 'ridge')
    return m


def backdrop_slope():
    """Backdrop trial 'slope': the ground rising north from the footprint's edge, meeting the east hillside."""
    m = Mesh()
    xs, ys = _cells(*L.SLOPE_X), _cells(L.NORTH, L.RIDGE_BACK_Y)
    z = L.slope_z
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m.poly([(a, c, z(a, c)), (b, c, z(b, c)), (b, d, z(b, d)), (a, d, z(a, d))], 'slope')
    return m


def build(houses=L.MAX_HOUSES):
    s = Scene()
    s.add('Ground', ground())
    s.add('ClockHouse', clock_house())
    s.add('Dial', dial())
    s.add('Hatch', hatch())
    s.add('Bays', bays())
    for b in D.BAYS:
        s.add(f'Performer{b["n"]}', performer(b))
    for i in range(houses):
        s.add(f'House{i + 1:02}', house(i))
    s.add('Portals', portals())
    s.add('Fountain', fountain())
    s.add('Stair', stair())
    s.add('Lookout', lookout())
    s.add('Dock', dock())
    s.add('BackdropRidge', backdrop_ridge(), L.BACKDROP_CELLS['ridge'])
    s.add('BackdropSlope', backdrop_slope(), L.BACKDROP_CELLS['slope'])
    return s


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    s = build()
    tris = {n: m.triangles() for n, (m, _, _) in s.models.items()}
    back = sum(t for n, t in tris.items() if n.startswith('Backdrop'))
    print(f'{len(tris)} models, {sum(tris.values()) - back} triangles without the backdrop trial ({back} in it)')
