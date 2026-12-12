"""Marigold Plaza Phase 0 spikes: the grey-box scene as plain data (no bpy), from the plan's layout_data.py.

Builds what the spikes need and nothing more: the big tiled surfaces with the real Codex maps (plaza cobbles, earth
ground, hillside grass, lake, plaster walls, tile roofs, cantera stone), every house site at the maximum (35), the clock
house and portal frontages as boxes, the five all-year papel picado strings on the fin deformer (authored along local X,
the actor turned to the string's heading), candle clusters with two flame shapes and glow halos, and marigold mounds.

    import scene as S
    parts = S.parts()          # [Part]: name, vertices, faces, uvs (one per vertex of each face), material key, group, ...

Tiled surfaces are cut at every 2 m repeat boundary (Gompa's texture_geometry.fragments), because the atlas cannot
wrap one image: each fragment maps onto one copy of its map. The plan: docs/plans/2026-12-12-mexican-cuckoo-village.md,
"Implementation phases" (Phase 0 results). Axes are WF's: X right, Y away from the front camera, Z up. Metres.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = ROOT / 'docs/plans/2026-12-12-mexican-cuckoo-village'
SRC = HERE.parent / 'textures' / 'src'
sys.path[:0] = [str(PLAN), str(ROOT / 'docs/howto/cuckoo-clock-village/cloth'), str(ROOT / 'wflevels/monastery_village')]
import layout_data as D            # noqa: E402  the plan's numbers (one source with the drawings and checks)
import cloth_strings as CS         # noqa: E402  the HOWTO's string builder
from texture_geometry import fragments   # noqa: E402  Gompa's repeat-boundary splitter (imported, not copied)

REPEAT = 2.0                       # one copy of a tiling map every 2 m (the plan's texel-density estimate)
PLASTERS = ('plaster-terracotta', 'plaster-ochre', 'plaster-cobalt', 'plaster-rose', 'plaster-turquoise')
# The maps the spikes use, and the cell each is cooked into. TILE is the tiling maps' edge: 256 in the plan's starting
# 2048 x 2048 page, 512 in the 2048 x 4096 page (the larger page doubles the minification: the mipmap spike's worst case).
TILE = int(os.environ.get('MCV_TILE', '512'))
TILING = ('cobbles', 'earth', 'hill-grass', 'water', 'roof-tiles', 'stone-cantera', 'marigold-mass') + PLASTERS
CELL = {**{k: (TILE, TILE) for k in TILING}, 'papel-picado-strip': (1024, 128), 'candles': (512, 512)}
STRINGS_ALL_YEAR = ('PapelW1', 'PapelE1', 'PapelW2', 'PapelE2', 'PapelPortal')

# Open question 13: the proposed layout (the hillside behind the clock house, rising from y = 12) or the alternative
# with the hillside moved to one side of the square: here the east side, rising from x = 18 at 1.2 m a metre, with the
# stair climbing from the fountain corner to a lookout above the east frontage. MCV_LAYOUT=alt selects it.
LAYOUT = os.environ.get('MCV_LAYOUT', 'proposed')
ALT_HILL_X0, ALT_SLOPE = 18.0, 1.2
ALT_STAIR = [(16.6, -11.4), (18.6, -10.6), (20.4, -9.8), (21.9, -9.0)]
ALT_MIRADOR = {'x': 23.2, 'y': -6.9, 'r': 1.4}
LOOKOUT = {'proposed': (tuple(D.REVIEW_VIEWS['hillside']['eye']), tuple(D.REVIEW_VIEWS['hillside']['look'])),
           'alt': ((21.4, -8.6, (21.4 - ALT_HILL_X0) * ALT_SLOPE + 5.0), (-1.0, -2.0, 2.0))}   # 5 m over the ground, as proposed


def ground_z(x, y):
    return max(0.0, (x - ALT_HILL_X0) * ALT_SLOPE) if LAYOUT == 'alt' else D.ground_z(x, y)


def stair():
    return ALT_STAIR if LAYOUT == 'alt' else D.STAIR


def mirador():
    return ALT_MIRADOR if LAYOUT == 'alt' else D.MIRADOR


def hill_rect():
    fx0, fy0, fx1, fy1 = D.FOOTPRINT
    return (ALT_HILL_X0, fy0, fx1, fy1) if LAYOUT == 'alt' else (fx0, D.HILL_Y0, fx1, fy1)


# Visibility groups: each is one live switch in the spike's director (a visibility mailbox).
GROUPS = {'world': 1, 'strings': 700, 'candles': 701, 'halos': 702, 'marigolds': 703, 'flameA': 704, 'flameB': 705}


@dataclass
class Part:
    name: str
    material: str                   # a map name (CELL), or 'flame', 'halo' (cells of the candles sheet)
    group: str
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    uvs: list = field(default_factory=list)      # one (u, v) per vertex
    location: tuple = (0.0, 0.0, 0.0)            # the actor's place; vertices are relative to it
    yaw: float = 0.0                             # the actor's turn about Z, radians (WF Euler C)
    string: object = None                        # the ClothString, for papel picado

    def add(self, poly, uv):
        base = len(self.vertices)
        self.vertices += [tuple(p) for p in poly]
        self.uvs += [tuple(t) for t in uv]
        self.faces.append(tuple(range(base, base + len(poly))))

    def add_tiled(self, poly, axes, repeat=REPEAT):
        for p, uv in fragments(poly, axes, repeat):
            self.add(p, uv)

    def triangles(self):
        return sum(len(f) - 2 for f in self.faces)


def _rect(x0, y0, x1, y1, z):
    return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]       # counter-clockwise from above: faces up


def ground():
    """Earth on the flat (everything but the square, the lake and the hillside), the hillside's dry grass, the cobbled
    square 2 cm up and the lake 5 cm down, so no two of them share a plane. The flat is cut into the cells of a grid
    made from every rectangle's edges, so the same code serves both layouts."""
    fx0, fy0, fx1, fy1 = D.FOOTPRINT
    rects = {'square': D.PLAZA, 'lake': D.LAKE, 'hill': hill_rect()}
    xs = sorted({fx0, fx1, *[r[0] for r in rects.values()], *[r[2] for r in rects.values()]})
    ys = sorted({fy0, fy1, *[r[1] for r in rects.values()], *[r[3] for r in rects.values()]})
    earth = Part('Earth', 'earth', 'world')
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if not any(r[0] <= cx <= r[2] and r[1] <= cy <= r[3] for r in rects.values()):
                earth.add_tiled(_rect(x0, y0, x1, y1, 0.0), (0, 1))
    hill = Part('Hill', 'hill-grass', 'world')
    hx0, hy0, hx1, hy1 = hill_rect()
    hill.add_tiled([(hx0, hy0, ground_z(hx0, hy0)), (hx1, hy0, ground_z(hx1, hy0)), (hx1, hy1, ground_z(hx1, hy1)),
                    (hx0, hy1, ground_z(hx0, hy1))], (0, 1))
    square = Part('Square', 'cobbles', 'world')
    square.add_tiled(_rect(*D.PLAZA, .02), (0, 1))
    lake = Part('Lake', 'water', 'world')
    lake.add_tiled(_rect(*D.LAKE, -.05), (0, 1))
    return [earth, hill, square, lake]


def _box(part, roofpart, cx, cy, w, d, h, rot_deg, z0=0.0, roof=True):
    """Walls (tiled on their own along-wall and up axes) and a gable roof along local X, turned by rot_deg."""
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))

    def world(p):
        return (cx + p[0] * c - p[1] * s, cy + p[0] * s + p[1] * c, z0 + p[2])
    hw, hd = w / 2, d / 2
    walls = [  # (corners in local space, wound outward), axes for tiling in local space
        ([(-hw, -hd, 0), (hw, -hd, 0), (hw, -hd, h), (-hw, -hd, h)], (0, 2)),
        ([(hw, hd, 0), (-hw, hd, 0), (-hw, hd, h), (hw, hd, h)], (0, 2)),
        ([(hw, -hd, 0), (hw, hd, 0), (hw, hd, h), (hw, -hd, h)], (1, 2)),
        ([(-hw, hd, 0), (-hw, -hd, 0), (-hw, -hd, h), (-hw, hd, h)], (1, 2)),
    ]
    for poly, axes in walls:
        for p, uv in fragments(poly, axes, REPEAT):
            part.add([world(q) for q in p], uv)
    if not roof:
        return
    ridge, eave = h + .45 * d, .3
    for side in (-1, 1):                                               # the two slopes, eaves overhanging 0.3 m
        poly = [(-hw - eave, side * (hd + eave), h - .15), (hw + eave, side * (hd + eave), h - .15), (hw + eave, 0, ridge),
                (-hw - eave, 0, ridge)]
        if side > 0:
            poly = poly[::-1]
        for p, uv in fragments(poly, (0, 1), REPEAT):
            roofpart.add([world(q) for q in p], uv)
    for side in (-1, 1):                                               # gable ends
        x = side * hw
        tri = [(x, -hd, h), (x, hd, h), (x, 0, ridge)] if side > 0 else [(x, hd, h), (x, -hd, h), (x, 0, ridge)]
        part.add([world(q) for q in tri], [(0, 0), (1, 0), (.5, .45 * d / REPEAT)])


def buildings(count=len(D.HOUSES)):
    """Every house site up to `count`, five plasters in turn; the clock house; the two portal frontages; the stair and
    the lookout. One Part per plaster colour and one for all roofs keep the draw count like a kit's."""
    walls = {k: Part('Walls-' + k.split('-')[1], k, 'world') for k in PLASTERS}
    roofs = Part('Roofs', 'roof-tiles', 'world')
    stone = Part('Stone', 'stone-cantera', 'world')
    for i, (cx, cy, w, d, h, rot, kind) in enumerate(D.HOUSES[:count]):
        z0 = ground_z(cx, cy)
        _box(walls[PLASTERS[i % 5]], roofs, cx, cy, w, d, h, rot, z0)
    C = D.CLOCK
    _box(walls['plaster-terracotta'], roofs, C['x'], C['y'], C['w'], C['d'], C['h'], 0)
    for P in D.PORTALS:                                                # piers and a lean-to roof
        side = -1 if P['side'] == 'west' else 1
        for k in range(5):
            y = P['y0'] + (P['y1'] - P['y0']) * k / 4
            _box(stone, roofs, P['x'], y, .45, .45, 3.0, 0, roof=False)
        x0, x1 = (P['x'] - .4, P['x'] - side * 2.4) if side < 0 else (P['x'] - side * 2.4, P['x'] + .4)
        lo, hi = (x0, x1) if x0 < x1 else (x1, x0)
        for p, uv in fragments([(lo, P['y0'] - .4, 3.2), (hi, P['y0'] - .4, 3.2), (hi, P['y1'] + .4, 3.2),
                                (lo, P['y1'] + .4, 3.2)], (0, 1), REPEAT):
            roofs.add(p, uv)
    for (x0, y0), (x1, y1) in zip(stair(), stair()[1:]):              # the stair as a stone ramp 2 m wide
        nx, ny = -(y1 - y0), x1 - x0
        n = math.hypot(nx, ny)
        nx, ny = nx / n, ny / n
        z0, z1 = ground_z(x0, y0) + .06, ground_z(x1, y1) + .06
        poly = [(x0 + nx, y0 + ny, z0), (x0 - nx, y0 - ny, z0), (x1 - nx, y1 - ny, z1), (x1 + nx, y1 + ny, z1)]
        for p, uv in fragments(poly, (0, 1), REPEAT):
            stone.add(p, uv)
    M = mirador()
    zg = ground_z(M['x'], M['y'])
    _box(stone, roofs, M['x'], M['y'], 2 * M['r'], 2 * M['r'], 3.0, 0, z0=zg)
    return list(walls.values()) + [roofs, stone]


def strings():
    """The five all-year papel picado strings. Each is authored along its local +X from the actor at end a, so the
    deformer's ripple (mesh Y) runs across the cord; the actor turns to the cord's heading."""
    out = []
    w, h = D.FLAG_SIZE['cloth']
    for i, (name, a, b, sag, kind, set_) in enumerate(D.PAPEL_PICADO):
        if name not in STRINGS_ALL_YEAR:
            continue
        length = math.dist(a[:2], b[:2])
        heading = math.atan2(b[1] - a[1], b[0] - a[0])
        s = CS.build_string(name, (0, 0, 0), (length, 0, b[2] - a[2]), sag, shape='cloth', width=w, height=h,
                            seed=f'{D.STRING_SEED}:papel:{i}', designs=8, design_offset=3 * i)
        assert not CS.gap_problems(s), CS.gap_problems(s)
        p = Part(name, 'papel-picado-strip', 'strings', list(s.vertices), [tuple(f) for f in s.faces], list(s.uvs),
                 location=tuple(a), yaw=heading, string=s)
        out.append(p)
    return out


def candle_sites():
    """Sixty candles in fifteen clusters of four: both sides of the stair, the lookout, the frontage sills facing the
    square, the clock-house portal's piers and the square's corners. The plan's count (about 60), not its exact
    places, which Phase 5 decides."""
    sites = []
    for (x0, y0), (x1, y1) in zip(stair(), stair()[1:]):
        for t in (.25, .75):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for side in (-1.1, 1.1):
                sites.append((x + side, y, ground_z(x, y) + .06))
    sites = sites[:6]
    M = mirador()
    sites += [(M['x'] + dx, M['y'] + dy, ground_z(M['x'], M['y']) + .9) for dx, dy in ((-1.6, -1.6), (1.6, -1.6))]
    sites += [(-12.9, y, .9) for y in (-2.0, 2.4)] + [(12.9, y, .9) for y in (-3.0, 1.6)]   # under the portales
    sites += [(-6.5, 3.4, .5), (6.5, 3.4, .5), (-12.0, -7.0, .3)]                         # clock-house piers, a corner
    assert len(sites) == 15, len(sites)
    return sites


def candles(eye=D.FRONT_EYE):
    """Per cluster: four candle bodies (opaque, cell 0), flame shape A (cell 1) and B (cell 2) on their own actors, and
    one halo card (cell 3, translucent) facing the front eye. The candles sheet is 2 x 2; v counts from the top."""
    cell = {'body': (0, 0), 'flameA': (1, 0), 'flameB': (0, 1), 'halo': (1, 1)}

    def uv_quad(key):
        cu, cv = cell[key]
        u0, v0, u1, v1 = (cu + .04) / 2, (cv + .04) / 2, (cu + .96) / 2, (cv + .96) / 2
        return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]        # bottom-left, bottom-right, top-right, top-left
    out = []
    for n, (x, y, z) in enumerate(candle_sites()):              # one mesh per cluster and per role, as the plan has it
        bodies = Part(f'Candles{n:02}', 'candles', 'candles')
        flames = {k: Part(f'Flame{k[-1]}{n:02}', 'flame', k) for k in ('flameA', 'flameB')}
        halos = Part(f'Halo{n:02}', 'halo', 'halos')
        out += [bodies, flames['flameA'], flames['flameB'], halos]
        yaw = math.atan2(eye[0] - x, -(eye[1] - y))             # card faces the eye: its normal points at it
        c, s = math.cos(yaw), math.sin(yaw)
        for k in range(4):
            ox, oy = (k % 2 - .5) * .22, (k // 2 - .5) * .22
            bx, by, hgt = x + ox, y + oy, .16 + .05 * (k % 3)
            for r in (0, math.pi / 2):                          # each body: two crossed cards
                cr, sr = math.cos(r) * .045, math.sin(r) * .045
                quad = [(bx - cr, by - sr, z), (bx + cr, by + sr, z), (bx + cr, by + sr, z + hgt), (bx - cr, by - sr, z + hgt)]
                bodies.add(quad, uv_quad('body'))
            for key, part in flames.items():
                fw, fh = .06, .11 if key == 'flameA' else .095
                quad = [(bx - c * fw, by - s * fw, z + hgt), (bx + c * fw, by + s * fw, z + hgt),
                        (bx + c * fw, by + s * fw, z + hgt + fh), (bx - c * fw, by - s * fw, z + hgt + fh)]
                part.add(quad, uv_quad(key))
        r = .42
        quad = [(x - c * r, y - s * r, z + .2 - r * .8), (x + c * r, y + s * r, z + .2 - r * .8),
                (x + c * r, y + s * r, z + .2 + r * .8), (x - c * r, y - s * r, z + .2 + r * .8)]
        halos.add(quad, uv_quad('halo'))
    return out


MOUNDS = [(-11.6, -6.6), (-9.0, -6.6), (8.4, -6.6), (13.0, -7.2), (-6.4, 3.6), (6.4, 3.6), (-12.0, 2.6), (12.0, 3.0),
          (7.4, 12.6), (10.6, 15.6), (9.0, 19.0), (-2.0, -7.2)]        # scene3d.js's eight, and four up the stair


def marigolds():
    """Twelve opaque mounds (the plan: about 12, 40 triangles each): an eight-sided dome, tiled with marigold-mass."""
    part = Part('Marigolds', 'marigold-mass', 'marigolds')
    for (x, y) in MOUNDS:
        z = ground_z(x, y) + .02
        ring = [(x + .7 * math.cos(k * math.pi / 4), y + .5 * math.sin(k * math.pi / 4)) for k in range(8)]
        mid = [(x + .4 * math.cos(k * math.pi / 4), y + .28 * math.sin(k * math.pi / 4)) for k in range(8)]
        for k in range(8):
            a, b, ma, mb = ring[k], ring[(k + 1) % 8], mid[k], mid[(k + 1) % 8]
            part.add([(*a, z), (*b, z), (*mb, z + .35), (*ma, z + .35)], [(0, 0), (1, 0), (1, .5), (0, .5)])
            part.add([(*ma, z + .35), (*mb, z + .35), (x, y, z + .5)], [(0, .5), (1, .5), (.5, 1)])
    return [part]


def parts(houses=len(D.HOUSES)):
    return ground() + buildings(houses) + strings() + candles() + marigolds()


def summary(ps=None):
    ps = ps or parts()
    by = {}
    for p in ps:
        t = by.setdefault(p.group, [0, 0])
        t[0] += 1
        t[1] += p.triangles()
    return by


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    ps = parts()
    for g, (n, t) in summary(ps).items():
        print(f'{g:10s} {n:3d} parts {t:6d} triangles')
    print(f'total {sum(p.triangles() for p in ps)} triangles (single-sided count)')
