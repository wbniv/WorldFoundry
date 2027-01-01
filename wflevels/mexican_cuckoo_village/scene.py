"""Marigold Plaza as plain data (no bpy), in Codex's texture maps, on the plan's layout of record.

    import scene
    s = scene.build()            # s.models: name -> (Mesh, origin, visibility mailbox)

The parts are the shared kit's (wflevels/marigold_common/marigold_kit.py); this module adds what is this village's own:
its ground (the square, the lanes, the hillside, the shore and the land beyond the footprint), and which parts stand
where. Every house is its own model on its own visibility cell, so the Houses setting shows them in the plan's order.

Every model's vertices are relative to its origin, the centre of its footprint at its lowest point, so each mesh
rests on local z = 0 (CLAUDE.md, "Mesh origin"). Faces are wound counter-clockwise seen from outside.
"""
from __future__ import annotations

import math

import layout as L
import marigold_dressing as DR
import marigold_kit as K
import marigold_life as LIFE
from marigold_mesh import Mesh, Scene

D = L.D


def level(m, x0, y0, x1, y1, z, key):
    if x1 - x0 > 1e-6 and y1 - y0 > 1e-6:
        m.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], key)


def ground():
    """Earth on the flat, dry grass on the east hillside, the cobbled square 2 cm up with a stone kerb, and the bank down
    to the lake. The earth is cut away under the square (Phase 0's z-fight check: no two flat layers within 3 cm)."""
    m = Mesh()
    fx0, fy0, fx1, fy1 = L.FOOTPRINT
    hx, P, (_, _, sx, sy) = D.HILL_X0, D.PLAZA, D.LAKE
    for x0, y0, x1, y1 in ((fx0, sy, sx, fy1), (sx, fy0, P[0], fy1), (P[0], fy0, P[2], P[1]), (P[0], P[3], P[2], fy1), (P[2], fy0, hx, fy1)):
        level(m, x0, y0, x1, y1, 0, 'earth')
    z = L.ground_z
    m.poly([(hx, fy0, 0), (fx1, fy0, z(fx1, fy0)), (fx1, fy1, z(fx1, fy1)), (hx, fy1, 0)], 'hill-grass')
    level(m, *P, .02, 'cobbles')
    for a, b in (((P[0], P[1]), (P[2], P[1])), ((P[2], P[3]), (P[0], P[3])), ((P[2], P[1]), (P[2], P[3])), ((P[0], P[3]), (P[0], P[1]))):
        K.box(m, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -.02, math.dist(a, b) + .3, .3, .1,
              math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 'stone-cantera')
    # the bank: an uneven strip from the land's edge down into the water
    edge = [(sx, fy0 + k * (sy - fy0) / 9) for k in range(9)] + [(sx - k * (sx - fx0) / 8, sy) for k in range(9)]
    def foot(k):
        x, y = edge[k]
        out = .5 + .3 * math.sin(k * 2.1)
        return (x - (out if k <= 9 else 0), y - (out if k >= 9 else 0), L.WATER_Z - .2)
    for k in range(len(edge) - 1):
        m.poly([(*edge[k], 0), (*edge[k + 1], 0), foot(k + 1), foot(k)], 'earth')
    return m


def land():
    """What lies outside the footprint (layout.land_z), to the room's edge: grass, in triangles on a grid that meets the
    footprint's own corners."""
    m = Mesh()
    fx0, fy0, fx1, fy1 = L.FOOTPRINT
    xs = [-L.EDGE, -40, -37, -33, -29, fx0, -19, D.LAKE[2], -7, 0, 6, 12, D.HILL_X0, fx1, 28, 31, 34, 37, 42, L.EDGE]
    ys = [-L.EDGE, -33, -29, -25, -21, fy0, -12, D.LAKE[3], 1, 8, 15, fy1, 26, 30, 34, 38, 41, 45, L.EDGE]
    z = L.land_z
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            inside = fx0 <= x0 and x1 <= fx1 and fy0 <= y0 and y1 <= fy1
            lake = x1 <= D.LAKE[2] and y1 <= D.LAKE[3]
            c = [(x0, y0, z(x0, y0)), (x1, y0, z(x1, y0)), (x1, y1, z(x1, y1)), (x0, y1, z(x0, y1))]
            if inside or lake or max(p[2] for p in c) < L.WATER_Z:
                continue
            if c[0][2] + c[2][2] > c[1][2] + c[3][2]:       # split along the higher diagonal: no notches in the crest
                tris = ((c[0], c[1], c[2]), (c[0], c[2], c[3]))
            else:
                tris = ((c[0], c[1], c[3]), (c[1], c[2], c[3]))
            for t in tris:
                m.poly(t, 'hill-grass')
    # the shore south of the lake's corner, where the land ends at the water
    x = D.LAKE[2]
    for y0, y1 in ((-29, -25), (-25, -21), (-21, fy0)):
        m.poly([(x, y0, z(x, y0)), (x, y1, z(x, y1)), (x - .7, y1, -.3), (x - .7, y0, -.3 + min(0, z(x, y0)))], 'hill-grass')
    y = D.LAKE[3]
    for x0, x1 in ((-33, -29), (-29, fx0)):
        m.poly([(x1, y, z(x1, y)), (x0, y, z(x0, y)), (x0, y - .7, -.3 + min(0, z(x0, y))), (x1, y - .7, -.3)], 'hill-grass')
    return m


def lake():
    """The lake, and the water round the village's south and west: one level sheet under the land's edges."""
    m = Mesh()
    E, (_, _, x, y) = L.EDGE, D.LAKE
    level(m, -E, -E, x, y, L.WATER_Z, 'water')
    level(m, -E, y, -28, E, L.WATER_Z, 'water')
    level(m, x, -E, E, -24, L.WATER_Z, 'water')
    return m


def pines():
    m = Mesh()
    for x, y, h in L.PINES:
        K.pine(m, x, y, L.land_z(x, y), h)
    return m


def canoes(boats):
    m = Mesh()
    for x, y, heading in boats:
        K.canoe(m, x, y, heading, D.CANOE, L.WATER_Z)
    return m


def dressing(s):
    """What moves or can be switched off (marigold_dressing.py), each on the cell marigold_life.py writes."""
    F = D.FOUNTAIN
    for name, mesh, at, heading, which in DR.strings(D):
        cell = {'all': LIFE.PAPER_CELL, 'fiesta': LIFE.FIESTA_CELL, 'independence': LIFE.BUNTING_CELL}[which]
        s.add(name, mesh, cell, pivot=at, turned=heading)
    wax, flames, glow = DR.candles(L.CANDLES)
    s.add('Candles', wax)
    for k, pair in enumerate(flames):
        for j, mesh in enumerate(pair):
            s.add(f'Flames{k + 1}{"AB"[j]}', mesh, LIFE.FLAME_CELLS[k][j])
    s.add('CandleGlow', glow, LIFE.GLOW_CELL)
    s.add('MarigoldsNear', DR.beds(L.BEDS_NEAR, L.ground_z), LIFE.NEAR_CELL)
    s.add('MarigoldsFar', DR.beds(L.BEDS_FAR, L.ground_z), LIFE.FAR_CELL)
    s.add('FountainWater', DR.basin_water(D))
    sheet, drops = DR.falling(D)
    s.add('FountainSheet', sheet, LIFE.FALLS_CELL)
    for k, mesh in enumerate(drops):
        s.add(f'FountainDrops{k + 1}', mesh, LIFE.FALLS_CELL, pivot=(F['x'], F['y'], 0.0))
    x0, y0, x1, y1 = D.LAKE
    s.add('LakeGlints', DR.glints((x0 - 2, y0 - 1, x1 - .9, y1 - .9), L.WATER_Z + .035), pivot=(0.0, 0.0, 0.0))
    s.add('Ofrendas', DR.ofrendas(D, L.PETALS, L.ground_z), LIFE.MUERTOS_CELL)
    s.add('Posadas', DR.posadas(D), LIFE.POSADAS_CELL)


def build(houses=L.MAX_HOUSES):
    s = Scene()
    for name, mesh in (('Ground', ground()), ('Land', land()), ('Lake', lake()), ('Pines', pines())):
        s.add(name, mesh)
    K.add_clock(s, D)
    s.add('Bays', K.bays(D))
    K.add_performers(s, D)
    for i in range(houses):
        lit = Mesh()
        s.add(f'House{i + 1:02}', K.house(L.HOUSES[i], L.ground_z, i, lit), LIFE.HOUSE_CELL + i)
        if lit.faces:
            s.add(f'Lit{i + 1:02}', lit, LIFE.LIT_CELL + i)
    s.add('Portals', K.portals(D))
    s.add('Fountain', K.fountain(D))
    s.add('Stair', K.stair(D.STAIR, L.ground_z))
    s.add('Lookout', K.lookout(D.MIRADOR, L.ground_z))
    s.add('Dock', K.dock(D.DOCK))
    s.add('Island', K.island(D, L.WATER_Z))
    for k, site in enumerate(D.ISLAND_HOUSES):
        s.add(f'IslandHouse{k + 1}', K.house(site, lambda x, y: D.ISLAND['mound'], 2 * k + 1))
    s.add('Canoes', canoes(D.BOATS[:2]))
    s.add(L.DRIFT[0], canoes(D.BOATS[2:]), pivot=(*D.BOATS[2][:2], L.WATER_Z))
    dressing(s)
    return s


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    s = build()
    tris = {n: m.triangles() for n, (m, *_) in s.models.items()}
    for name, count in tris.items():
        print(f'{name:16} {count}')
    print(f'{len(tris)} models, {sum(tris.values())} triangles')
