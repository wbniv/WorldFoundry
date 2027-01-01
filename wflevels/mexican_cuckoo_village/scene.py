"""Marigold Plaza grey-box scene as plain data (no bpy): flat-coloured blocks on the plan's layout of record.

    import scene
    s = scene.build()            # s.models: name -> (Mesh, origin, visibility mailbox)

What Phase 1 builds (plan, "Implementation phases", row 1): the ground with the square, the lake and the east
hillside; the clock house with its portal and lantern cupolas, and its clock (Phase 2: dial, numeral rings, hands,
day-night aperture, hatch and the block Xoloitzcuintli, all marigold_kit.add_clock's); the four performer
bays as boxes, each with a stand-in figure; every house site at the maximum (35) as a block with a gable roof; the two
portal frontages; the fountain, the candle stair, the lookout and the dock as blocks; and the Phase 1 backdrop trial
(layout.BACKDROPS), hidden by default. No textures. The shapes follow the plan's grey-box views
(docs/plans/2026-12-12-mexican-cuckoo-village/scene3d.js) so engine captures read beside them, with two changes:
houses and the lookout on the hillside stand on a plinth down to the lowest ground under them (scene3d floats their
downhill side), and the stair is built as steps.

The parts are the shared kit's (wflevels/marigold_common/marigold_kit.py); this module adds what is this village's own:
its ground and the backdrop trial, and which parts stand where.

Every model's vertices are relative to its origin, the centre of its footprint at its lowest point, so each mesh
rests on local z = 0 (CLAUDE.md, "Mesh origin"). Faces are wound counter-clockwise seen from outside.
"""
from __future__ import annotations

import layout as L
import marigold_kit as K
from marigold_mesh import Mesh, Scene, cells

D = L.D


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
            gx, gy = cells(x0, x1), cells(y0, y1)
            for a, b in zip(gx, gx[1:]):
                for c, d in zip(gy, gy[1:]):
                    m.poly([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], 'ground')
    gx, gy = cells(hill[0], hill[2]), cells(hill[1], hill[3])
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
        gx, gy = cells(rect[0], rect[2]), cells(rect[1], rect[3])
        for a, b in zip(gx, gx[1:]):
            for c, d in zip(gy, gy[1:]):
                m.poly([(a, c, h), (b, c, h), (b, d, h), (a, d, h)], key)
    return m


def backdrop_ridge():
    """Backdrop trial 'ridge': a flat apron from the north edge, then a ridge with an undulating crest."""
    m = Mesh()
    xs = cells(*L.RIDGE_X)
    for a, b in zip(xs, xs[1:]):
        ha, hb = L.ridge_crest(a), L.ridge_crest(b)
        m.poly([(a, L.NORTH, 0), (b, L.NORTH, 0), (b, L.RIDGE_FOOT_Y, 0), (a, L.RIDGE_FOOT_Y, 0)], 'ridge')
        m.poly([(a, L.RIDGE_FOOT_Y, 0), (b, L.RIDGE_FOOT_Y, 0), (b, L.RIDGE_Y, hb), (a, L.RIDGE_Y, ha)], 'ridge')
        m.poly([(a, L.RIDGE_Y, ha), (b, L.RIDGE_Y, hb), (b, L.RIDGE_BACK_Y, 0), (a, L.RIDGE_BACK_Y, 0)], 'ridge')
    return m


def backdrop_slope():
    """Backdrop trial 'slope': the ground rising north from the footprint's edge, meeting the east hillside."""
    m = Mesh()
    xs, ys = cells(*L.SLOPE_X), cells(L.NORTH, L.RIDGE_BACK_Y)
    z = L.slope_z
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m.poly([(a, c, z(a, c)), (b, c, z(b, c)), (b, d, z(b, d)), (a, d, z(a, d))], 'slope')
    return m


def build(houses=L.MAX_HOUSES):
    s = Scene()
    s.add('Ground', ground())
    K.add_clock(s, D)
    s.add('Bays', K.bays(D))
    for b in D.BAYS:
        s.add(f'Performer{b["n"]}', K.performer(b))
    for i in range(houses):
        s.add(f'House{i + 1:02}', K.house(L.HOUSES[i], L.ground_z))
    s.add('Portals', K.portals(D))
    s.add('Fountain', K.fountain(D))
    s.add('Stair', K.stair(D.STAIR, L.ground_z))
    s.add('Lookout', K.lookout(D.MIRADOR, L.ground_z))
    s.add('Dock', K.dock(D.DOCK))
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
