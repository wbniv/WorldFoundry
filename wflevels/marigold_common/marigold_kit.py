"""Marigold kit: the parts both villages are built from, as plain data (no bpy), dressed in Codex's texture maps
(marigold_materials.py). Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, "Models and texture maps" (Phase 4).

Nothing here knows which village it is building. What both share comes from the layout module passed as D
(layout_data.py, or layout_data_island.py, which imports the same numbers); what differs comes as an argument: a house
site, a stair's points, a lookout, a dock, and the village's ground_z(x, y). Each function returns a Mesh in world
coordinates; Scene.add gives it its origin.
"""
from __future__ import annotations

import math

import marigold_cast as cast
import marigold_clock as CK
from marigold_clock import DN
from marigold_mesh import Mesh, box, disc, gable_roof, prism, turn


# ---- doors and windows ------------------------------------------------------------------------------------------------
# The doors-windows picture, in its own pixels (1254 a side): what is cut out of each quarter, as bands that follow the
# stonework, so the wall behind shows its own plaster. x0, x1, y0, y1; `at` is the point that stands on the wall's point,
# and PX the pixels a metre.
SHEET = 1254
OPENINGS = {
    'door': dict(at=(315, 600), px=268, bands=[(95, 533, 33, 82), (76, 555, 82, 165), (95, 545, 165, 530), (70, 560, 530, 600)]),
    'window': dict(at=(941, 306), px=360, bands=[(764, 1117, 37, 86), (740, 1142, 86, 480), (727, 1156, 480, 520),
                                                 (762, 820, 520, 576), (1065, 1120, 520, 576)]),
    'shop': dict(at=(938, 930), px=262, bands=[(720, 1156, 820, 1120), (705, 1171, 1120, 1145), (745, 805, 1145, 1202), (1072, 1132, 1145, 1202)]),
}
PANES = (824, 1060, 86, 480)                                # the window's glass and railing; its lit twin is LIT away
LIT = (-627, 626)
AWNING = ((718, 668), (1162, 668), (1201, 838), (677, 838))
PROUD = 0.035                                               # how far a picture stands off its wall (the HOWTO's least gap is 3 cm)


def opening(m, wall, kind, x, z, size=1.0, lit=None):
    """A door, window or shop window on a wall. `wall(along, out, up)` places a point; (x, z) is the door's sill or the
    window's centre. With `lit`, the lit panes go into that mesh, to be shown over the unlit ones at night."""
    o = OPENINGS[kind]
    (ax, ay), px = o['at'], o['px'] / size

    def put(mesh, quad, out, shift=(0, 0), key='doors-windows'):
        mesh.poly([wall(x + (a - ax) / px, d, z + (ay - b) / px) for (a, b), d in zip(quad, out)], key,
                  [((a + shift[0]) / SHEET, (b + shift[1]) / SHEET) for a, b in quad])
    for x0, x1, y0, y1 in o['bands']:
        put(m, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)], [PROUD] * 4)
    if kind == 'shop':                                      # the awning leans out over the lane
        a, b, c, d = AWNING
        put(m, [d, c, b, a], [0.45, 0.45, PROUD + .02, PROUD + .02])
    if lit is not None and kind == 'window':
        x0, x1, y0, y1 = PANES
        put(lit, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)], [PROUD + .03] * 4, LIT, 'lit-windows')


def arches(m, along, y, thick, piers, side, spring, top, key='stone-cantera', steps=6):
    """Round arches between square piers, and the wall over them up to `top`. `along(u, v, z)` places a point: u along
    the arcade, v through it. piers: their centres along u; side: a pier's width."""
    for a, b in zip(piers, piers[1:]):
        x0, x1 = a + side / 2, b - side / 2
        c, r = (x0 + x1) / 2, (x1 - x0) / 2
        rise = min(r, top - spring - 0.12)
        arc = [(c - r * math.cos(math.pi * k / steps), spring + rise * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
        for v, flip in ((y, False), (y + thick, True)):
            for (ua, za), (ub, zb) in zip(arc, arc[1:]):
                quad = [(ua, v, za), (ub, v, zb), (ub, v, top), (ua, v, top)]
                quad = quad[::-1] if flip else quad
                m.poly([along(*q) for q in quad], key, origin=along(a, v, 0))
        for (ua, za), (ub, zb) in zip(arc, arc[1:]):         # the arch's underside
            m.poly([along(ua, y + thick, za), along(ub, y + thick, zb), along(ub, y, zb), along(ua, y, za)], key)
    for c in piers:                                          # the wall over each pier
        for v, flip in ((y, False), (y + thick, True)):
            quad = [(c - side / 2, v, spring), (c + side / 2, v, spring), (c + side / 2, v, top), (c - side / 2, v, top)]
            m.poly([along(*q) for q in (quad[::-1] if flip else quad)], key, origin=along(c, v, 0))


PIERS, PIER = (-6.2, -3.9, -1.3, 1.3, 3.9, 6.2), 0.5      # the clock house's portal: each pier's x, and its side


def low_ground(ground_z, cx, cy, w, d, rot):
    """The lowest ground under a turned w x d footprint (its corners)."""
    P = turn(cx, cy, rot)
    pts = [P(sx * w / 2, sy * d / 2, 0) for sx in (-1, 1) for sy in (-1, 1)]
    return min(ground_z(x, y) for x, y, _ in pts)


def clock_house(D):
    """The civic clock house: terracotta walls with stone corners, a tiled gable roof, two turquoise lantern cupolas (no
    crosses), the portal (six piers, five arches, a tiled roof), the door, the windows, and the hour animal's niche behind
    the hatch with its stone frame. The dial, the hatch's doors, the bays and the figures are their own models."""
    C, H = D.CLOCK, D.HATCH
    m = Mesh()
    x, y0, w, d, h = C['x'], C['face_y'], C['w'], C['d'], C['h']
    cy, wall = y0 + d / 2, 'plaster-terracotta'
    box(m, x, cy, 0, w, d, h, 0, wall, front=False, top=False)
    niche(m, D)
    gable_roof(m, x, cy, h, w, d, 2.4, 0, 'roof-tiles', wall, 'timber')
    for sx in (-1, 1):
        box(m, x + sx * (w / 2 - 0.21), y0 - 0.03, 0, 0.46, 0.2, h, 0, 'stone-cantera', top=False, back=False)
        cupola(m, x + sx * 5.4, y0 + 1.0, h)
    front = lambda a, out, z: (x + a, y0 - out, z)  # noqa: E731
    opening(m, front, 'door', 0, 0, 1.3)
    back = lambda a, out, z: (x - a, y0 + d + out, z)  # noqa: E731
    for a in (-4.3, 4.3):
        opening(m, front, 'window', a, 7.5, 1.25)
        for z in (2.4, 7.5):
            opening(m, back, 'window', a, z, 1.25)
    opening(m, back, 'door', 0, 0, 1.2)
    for sx in (-1, 1):                                       # the hatch's frame
        box(m, H['x'] + sx * (H['w'] / 2 + 0.09), y0 - 0.02, H['z'] - H['h'] / 2, 0.16, 0.06, H['h'] + 0.16, 0, 'stone-cantera', back=False)
    box(m, H['x'], y0 - 0.02, H['z'] + H['h'] / 2, H['w'], 0.06, 0.16, 0, 'stone-cantera', back=False)
    # the portal
    py, eaves = C['portal_y0'], C['portal_h'] - 0.4
    for px in PIERS:
        box(m, px, py + 0.3, 0, PIER, PIER, SPRING, 0, 'stone-cantera', top=False)
        box(m, px, py + 0.3, SPRING - 0.16, PIER + 0.14, PIER + 0.14, 0.16, 0, 'stone-cantera')       # the capital
        box(m, px, py + 0.3, 0, PIER + 0.14, PIER + 0.14, 0.3, 0, 'stone-cantera')
    arches(m, lambda u, v, z: (u, v, z), py + 0.3 - PIER / 2, PIER, PIERS, PIER, SPRING, eaves)
    hw, high = w / 2 - 0.05, C['portal_h'] + 0.45
    lean_to(m, [(x - hw, py - 0.25, eaves), (x + hw, py - 0.25, eaves), (x + hw, y0, high), (x - hw, y0, high)])
    for sx in (-1, 1):                                       # the roof's triangular ends
        tri = [(x + sx * (hw - 0.02), py + 0.05, eaves), (x + sx * (hw - 0.02), y0, eaves), (x + sx * (hw - 0.02), y0, high - 0.05)]
        m.poly(tri if sx > 0 else [tri[1], tri[0], tri[2]], wall)
    return m


SPRING = 2.75                    # where the clock house's arches spring from their piers


def lean_to(m, quad):
    """A one-slope tiled roof: its eaves edge first, left to right from in front, then its high edge; timber beneath."""
    m.poly(quad, 'roof-tiles')
    a, b, c, d = quad
    m.poly([b, a, d, c], 'timber')
    low = [(x, y, z - 0.14) for x, y, z in (a, b)]           # the eaves board
    m.poly([low[0], low[1], b, a], 'timber')


def dome(m, cx, cy, z0, r, h, n, key, rings=3):
    """A dome: n sides, its picture once round every second side."""
    at = lambda k, j: (cx + r * math.cos(math.pi / 2 * j / rings) * math.cos(math.tau * k / n),  # noqa: E731
                       cy + r * math.cos(math.pi / 2 * j / rings) * math.sin(math.tau * k / n), z0 + h * math.sin(math.pi / 2 * j / rings))
    for k in range(n):
        for j in range(rings):
            m.poly([at(k, j), at(k + 1, j), at(k + 1, j + 1), at(k, j + 1)][:3 if j == rings - 1 else 4], key)


def cupola(m, cx, cy, z0):
    """A lantern with a tiled turquoise dome and a gold ball."""
    box(m, cx, cy, z0, 1.9, 1.9, 0.5, 0, 'stone-cantera')
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(m, cx + sx * 0.66, cy + sy * 0.66, z0 + 0.5, 0.34, 0.34, 1.3, 0, 'plaster-ochre', top=False)
    box(m, cx, cy, z0 + 1.8, 1.9, 1.9, 0.25, 0, 'stone-cantera')
    m.poly([(cx - .95, cy + .95, z0 + 1.8), (cx + .95, cy + .95, z0 + 1.8), (cx + .95, cy - .95, z0 + 1.8), (cx - .95, cy - .95, z0 + 1.8)], 'timber')
    dome(m, cx, cy, z0 + 2.05, 0.88, 0.95, 10, 'plaster-turquoise')
    dome(m, cx, cy, z0 + 2.98, 0.13, 0.26, 6, 'gold', 2)


def niche(m, D):
    """The facade's front face with the hatch's opening cut in it, the niche behind, and the sill. The face is four
    pieces that meet corner to corner, so no seam can show sky."""
    C, H = D.CLOCK, D.HATCH
    y, back = C['face_y'], C['face_y'] + CK.NICHE_DEPTH
    wall = [(C['x'] - C['w'] / 2, 0), (C['x'] + C['w'] / 2, 0), (C['x'] + C['w'] / 2, C['h']), (C['x'] - C['w'] / 2, C['h'])]
    x0, x1, z0, z1 = H['x'] - H['w'] / 2, H['x'] + H['w'] / 2, H['z'] - H['h'] / 2, H['z'] + H['h'] / 2
    hole = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for k in range(4):
        a, b, c, d = wall[k], wall[(k + 1) % 4], hole[(k + 1) % 4], hole[k]
        m.poly([(p[0], y, p[1]) for p in (a, b, c, d)], 'plaster-terracotta', origin=(wall[0][0], y, 0))
        m.poly([(d[0], y, d[1]), (c[0], y, c[1]), (c[0], back, c[1]), (d[0], back, d[1])], 'niche')    # floor, sides, top
    m.poly([(x, back, z) for x, z in hole], 'niche')
    box(m, H['x'], y - 0.22, z0 - 0.1, H['w'] + 0.3, 0.44, 0.1, 0, 'stone-cantera')


# The dial's layers, metres before the facade, each at least 3 cm before the last (the HOWTO's least gap).
FACE, MARKS, SYMBOL, HOUR_Y, MINUTE_Y, BOSS_Y = 0.10, 0.13, 0.16, 0.21, 0.27, 0.30


def dial(D):
    """The dial: Codex's painted face, its cream field stretched a little so the numerals have room inside the flowers,
    with sixty minute ticks. The gold edge is the picture's own."""
    C = D.CLOCK
    m = Mesh()
    rings, n = [(0.0, 0.0), (CK.FIELD * C['dial_r'], FIELD_UV), (CK.EDGE, 0.497)], 40
    for (r0, t0), (r1, t1) in zip(rings, rings[1:]):
        for k in range(n):
            a, b = math.tau * k / n, math.tau * (k + 1) / n
            quad = [(r1, t1, a), (r1, t1, b), (r0, t0, b), (r0, t0, a)][:4 if r0 else 3]
            m.poly([(C['x'] + r * math.cos(q), C['face_y'] - FACE, C['dial_z'] + r * math.sin(q)) for r, _, q in quad], 'dial-face',
                   [(.5 + t * math.cos(q), .5 - t * math.sin(q)) for _, t, q in quad])
    for i in range(60):
        a = math.tau * i / 60
        r0, r1, w = C['dial_r'] * CK.TICK_R0, C['dial_r'] * CK.TICK_R1, 0.03 if i % 5 else 0.07
        flat(m, D, DN.quad((r0 * math.sin(a), r0 * math.cos(a)), (r1 * math.sin(a), r1 * math.cos(a)), w), MARKS, 'ink')
    return m


FIELD_UV = 0.350                 # where the picture's cream field ends, a fraction of its width from the centre


def flat(m, D, pts, before, key):
    """One face on the dial: points (x, z) from its centre, counter-clockwise seen from the square."""
    C = D.CLOCK
    m.poly([(C['x'] + x, C['face_y'] - before, C['dial_z'] + z) for x, z in pts], key)


def numerals(D, style, late=False):
    """One ring of hour labels as flat strokes: Roman I-XII, or Arabic 00-11 or 12-23 in seven segments."""
    size = CK.SIZES[style]
    m = Mesh()
    for i, text in enumerate(DN.labels(style, late)):
        a = math.tau * i / 12
        cx, cz = size['r'] * math.sin(a), size['r'] * math.cos(a)
        if style == 'roman':
            for p, q in DN.strokes(text, size['h'], size['t'], size['gap']):
                flat(m, D, [(cx + x, cz + z) for x, z in DN.quad(p, q, size['t'] * size['h'])], MARKS, 'ink')
            continue
        # the segments overlap at a digit's corners: draw the shape they cover once
        boxes = DN.seven_segment_boxes(text, size['h'])
        xs, zs = sorted({round(b[k], 6) for b in boxes for k in (0, 2)}), sorted({round(b[k], 6) for b in boxes for k in (1, 3)})
        for x0, x1 in zip(xs, xs[1:]):
            run = None
            for z0, z1 in [*zip(zs, zs[1:]), (None, None)]:
                inside = z0 is not None and any(b[0] < (x0 + x1) / 2 < b[2] and b[1] < (z0 + z1) / 2 < b[3] for b in boxes)
                if inside:
                    run = (run[0] if run else z0, z1)
                elif run:
                    flat(m, D, [(cx + x0, cz + run[0]), (cx + x1, cz + run[0]), (cx + x1, cz + run[1]), (cx + x0, cz + run[1])],
                         MARKS, 'ink')
                    run = None
    return m


DISCS = {'sun': (.248, .724, .2), 'moon': (.7485, .724, .199)}      # the two medallions in the clock-parts picture: centre, radius


def aperture(D, which):
    """The day-night aperture above VI: Codex's sun or moon."""
    C, A = D.CLOCK, D.DAYNIGHT
    u, v, t = DISCS[which]
    n = 20
    m = Mesh()
    ring = [math.tau * k / n for k in range(n)]
    m.poly([(A['x'] + A['r'] * math.cos(q), C['face_y'] - SYMBOL, A['z'] + A['r'] * math.sin(q)) for q in ring], 'clock-parts',
           [(u + t * math.cos(q), v - t * math.sin(q)) for q in ring])
    return m


def hand(D, which):
    """A hand pointing at XII, turned about the dial's centre (`dial_pivot`). The minute hand is in front, with the boss."""
    C = D.CLOCK
    length, w, before = (CK.HOUR_HAND, 0.17, HOUR_Y) if which == 'hour' else (CK.MINUTE_HAND, 0.11, MINUTE_Y)
    length *= C['dial_r']
    m = Mesh()
    pts = [(-w / 2, -0.2), (w / 2, -0.2), (w / 2, length * 0.72), (0, length), (-w / 2, length * 0.72)]
    flat(m, D, pts, before, 'ink')
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):                       # its 3 cm of thickness
        x, y, z = C['x'], C['face_y'] - before, C['dial_z']
        m.poly([(x + ax, y, z + az), (x + ax, y + 0.03, z + az), (x + bx, y + 0.03, z + bz), (x + bx, y, z + bz)], 'ink')
    if which == 'minute':
        disc(m, C['x'], C['face_y'] - BOSS_Y, C['dial_z'], CK.BOSS_R, 12, 'gold')
    return m


def dial_pivot(D):
    return (D.CLOCK['x'], D.CLOCK['face_y'], D.CLOCK['dial_z'])


HINGE_Y = -0.02                  # the doors' front, proud of the wall by this much


def hatch_door(D, side):
    """One leaf of the hatch, shut, hinged on its outer edge (`hatch_hinge`): brown outside, gold inside. It sits in
    the opening: 3 cm before the wall, the lane beside the clock house saw past it into the niche (cast1)."""
    H, y = D.HATCH, D.CLOCK['face_y']
    x0, x1 = (H['x'] - H['w'] / 2, H['x'] - 0.005) if side == 'left' else (H['x'] + 0.005, H['x'] + H['w'] / 2)
    z0, z1, y0, y1 = H['z'] - H['h'] / 2 + 0.01, H['z'] + H['h'] / 2, y + HINGE_Y, y + HINGE_Y + 0.06
    m = Mesh()
    box(m, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0, 0, 'timber', back=False)
    m.poly([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'gold')
    return m


def hatch_hinge(D, side):
    H = D.HATCH
    return (H['x'] + (-1 if side == 'left' else 1) * H['w'] / 2, D.CLOCK['face_y'] + HINGE_Y, H['z'] - H['h'] / 2)


def xolo(D, part):
    """The Xoloitzcuintli (marigold_cast.xolo) where it stands when called: the body, or the head, which nods."""
    return cast.placed(cast.xolo(part, CK.XOLO_NECK), xolo_pivot(D, 'body'))


def xolo_pivot(D, part):
    """Where the part stands when the dog is out: the body's feet, or the head's neck."""
    c = CK.Clock(D)
    x, y, z = D.HATCH['x'], c.face + CK.XOLO_READY, c.floor
    return (x, y, z) if part == 'body' else (x, y + CK.XOLO_NECK[0], z + CK.XOLO_NECK[1])


def add_clock(s, D):
    """The whole clock, every moving part on its pivot."""
    s.add('ClockHouse', clock_house(D))
    s.add('Dial', dial(D))
    s.add('DialRoman', numerals(D, 'roman'), CK.RING_CELLS['roman'][0])
    for name, late in (('DialArabicEarly', False), ('DialArabicLate', True)):
        s.add(name, numerals(D, 'arabic', late), CK.RING_CELLS['arabic'][int(late)])
    s.add('DialSun', aperture(D, 'sun'), CK.SUN_CELL)
    s.add('DialMoon', aperture(D, 'moon'), CK.MOON_CELL)
    s.add('DialHourHand', hand(D, 'hour'), pivot=dial_pivot(D))
    s.add('DialMinuteHand', hand(D, 'minute'), pivot=dial_pivot(D))
    for name, side in (('HatchL', 'left'), ('HatchR', 'right')):
        s.add(name, hatch_door(D, side), pivot=hatch_hinge(D, side))
    for name, part in (('XoloBody', 'body'), ('XoloHead', 'head')):
        s.add(name, xolo(D, part), pivot=xolo_pivot(D, part))


def bays(D):
    """The four resting bays: a cobalt panel on the wall behind each arch, so a resting figure stands out."""
    m = Mesh()
    for b in D.BAYS:
        box(m, b['x'], b['y'] + 1.07, 0, b['w'] - 0.3, 0.06, b['h'] - 0.2, 0, 'plaster-cobalt', back=False)
    return m


def performer_pivot(b):
    """Where a performer stands in its arch between shows, midway between the piers it walks out through: its feet,
    and the centre of its turns."""
    left = max(x for x in PIERS if x < b['x'])
    right = min(x for x in PIERS if x > b['x'])
    return (left + right) / 2, b['y'] - 0.1, 0.0


def performer(b):
    """The bay's performer (marigold_cast.PERFORMERS), rigged, at rest in its arch."""
    return cast.placed(cast.PERFORMERS[b['who']](), performer_pivot(b))


def add_performers(s, D):
    """The four performers, each on its feet in its bay, so the director can walk and turn it."""
    for b in D.BAYS:
        s.add(f'Performer{b["n"]}', performer(b), pivot=performer_pivot(b))


# Wall and dado plasters by turn, so neighbours in the placement order differ.
PAINT = (('plaster-ochre', 'plaster-terracotta'), ('plaster-rose', 'plaster-cobalt'), ('plaster-turquoise', 'plaster-terracotta'),
         ('plaster-cobalt', 'plaster-ochre'), ('plaster-terracotta', 'plaster-turquoise'), ('plaster-rose', 'plaster-ochre'),
         ('plaster-turquoise', 'plaster-cobalt'), ('plaster-ochre', 'plaster-rose'))
DADO = 0.7                       # the painted band at a wall's foot


def house(site, ground_z, paint=0, lit=None, back=True):
    """One house site (cx, cy, w, d, h, rotation, kind): plaster walls with a painted dado, standing on a plinth down to
    the lowest ground under it; eaves at the site's ground plus its height, a tiled gable roof; its door, windows and, on
    a tienda, its shop window, on the front (local -y), and windows at the back. `lit` collects the lit panes."""
    cx, cy, w, d, h, rot, kind = site
    m = Mesh()
    P = turn(cx, cy, rot)
    ground = ground_z(cx, cy)
    low, band, top = low_ground(ground_z, cx, cy, w, d, rot) - 0.3, ground + DADO, ground + h
    upper, lower = PAINT[paint % len(PAINT)]
    box(m, cx, cy, low, w, d, band - low, rot, lower, top=False)
    box(m, cx, cy, band, w, d, top - band, rot, upper, top=False)
    gable_roof(m, cx, cy, top, w, d, min(1.6, d * 0.45), rot, 'roof-tiles', upper, 'timber')
    front = lambda a, out, z: P(a, -d / 2 - out, ground + z)  # noqa: E731
    rear = lambda a, out, z: P(-a, d / 2 + out, ground + z)  # noqa: E731
    k = w / 3.6
    if w < 3:                                                # the island's small houses
        opening(m, front, 'door', 0, 0, 0.82, lit)
        for wall in (rear, lambda a, out, z: P(-w / 2 - out, -a, ground + z), lambda a, out, z: P(w / 2 + out, a, ground + z)):
            opening(m, wall, 'window', 0, 1.45, 0.66, lit)
    elif kind == 'casona':                                   # two storeys
        opening(m, front, 'door', -1.1, 0, 0.9, lit)
        for a, z in ((1.05, 1.35), (-1.1, h - 0.85), (1.05, h - 0.85)):
            opening(m, front, 'window', a, z, 0.84, lit)
    elif kind == 'tienda':
        opening(m, front, 'door', -0.95, 0, 0.86, lit)
        opening(m, front, 'shop', 0.72, 1.35, 0.86, lit)
    elif kind == 'patio':
        opening(m, front, 'door', 0, 0, 1.0, lit)
        for a in (-1.65, 1.65):
            opening(m, front, 'window', a, 1.7, 0.95, lit)
    else:
        opening(m, front, 'door', -0.72 * k, 0, 0.92, lit)
        opening(m, front, 'window', 0.92 * k, 1.65, 0.88, lit)
    if back and w >= 3:
        opening(m, rear, 'window', 0.8 if paint % 2 else -0.8, 1.7, 0.9, lit)
    return m


def portals(D):
    """The frontages' arcades: stone piers and round arches along each side of the square, and the tiled roof from them
    back to the shops."""
    m = Mesh()
    for q in D.PORTALS:
        side = 1 if q['side'] == 'west' else -1              # which way the square is
        n = max(2, round((q['y1'] - q['y0'] - 0.45) / 2.0))
        piers = [q['y0'] + 0.3 + (q['y1'] - q['y0'] - 0.6) * k / n for k in range(n + 1)]
        # u runs along the arcade so that the face toward the square is the arches' front
        along = (lambda u, v, z, s=side, x=q['x']: (x - s * v, s * u, z))
        us = sorted(side * y for y in piers)
        for u in us:
            x, y, _ = along(u, 0, 0)
            box(m, x, y, 0, 0.42, 0.42, 2.15, 0, 'stone-cantera', top=False)
            box(m, x, y, 2.05, 0.54, 0.54, 0.12, 0, 'stone-cantera')
        arches(m, along, -0.21, 0.42, us, 0.42, 2.15, 3.05, steps=5)
        a, b = us[0] - 0.35, us[-1] + 0.35
        lean_to(m, [along(a, -0.5, 3.02), along(b, -0.5, 3.02), along(b, 1.3, 3.42), along(a, 1.3, 3.42)])
    return m


BASIN_WALL, BASIN_WATER, BOWL_Z = 0.22, 0.44, 1.5


def fountain(D):
    """The stone fountain: a basin with a broad rim, a pillar and a bowl. Its water is `fountain_water`'s."""
    F = D.FOUNTAIN
    m = Mesh()
    x, y, r, n = F['x'], F['y'], F['r'], 16
    tube(m, x, y, r, 0, 0.6, n)
    ring(m, x, y, r - BASIN_WALL, r, 0.6, n)
    tube(m, x, y, r - BASIN_WALL, 0.1, 0.6, n, inside=True)
    tube(m, x, y, 0.3, 0, 0.7, 8, r1=0.2)
    tube(m, x, y, 0.2, 0.7, BOWL_Z - 0.3, 8)
    tube(m, x, y, 0.2, BOWL_Z - 0.3, BOWL_Z, 12, r1=0.78)
    ring(m, x, y, 0.64, 0.78, BOWL_Z, 12)
    tube(m, x, y, 0.64, BOWL_Z - 0.12, BOWL_Z, 12, inside=True)
    return m


def tube(m, cx, cy, r, z0, z1, n, key='stone-cantera', inside=False, r1=None):
    """A round wall, seen from outside or inside; r1 is its radius at the top."""
    r1 = r if r1 is None else r1
    for k in range(n):
        a, b = math.tau * k / n, math.tau * (k + 1) / n
        quad = [(cx + r * math.cos(a), cy + r * math.sin(a), z0), (cx + r * math.cos(b), cy + r * math.sin(b), z0),
                (cx + r1 * math.cos(b), cy + r1 * math.sin(b), z1), (cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1)]
        m.poly(quad[::-1] if inside else quad, key)


def ring(m, cx, cy, r0, r1, z, n, key='stone-cantera'):
    for k in range(n):
        a, b = math.tau * k / n, math.tau * (k + 1) / n
        m.poly([(cx + r0 * math.cos(a), cy + r0 * math.sin(a), z), (cx + r1 * math.cos(a), cy + r1 * math.sin(a), z),
                (cx + r1 * math.cos(b), cy + r1 * math.sin(b), z), (cx + r0 * math.cos(b), cy + r0 * math.sin(b), z)], key)


STEP_RISE = 0.3


def stair(points, ground_z):
    """The candle stair as steps 1.8 m wide: each flight cut into steps of at most STEP_RISE, each step a block from
    below the ground to 5 cm over the ground at its upper edge (flat steps on the flat, where the stair starts)."""
    m = Mesh()
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        rise = ground_z(bx, by) - ground_z(ax, ay)
        n = max(3, math.ceil(rise / STEP_RISE))
        run = math.dist((ax, ay), (bx, by))
        rot = math.degrees(math.atan2(by - ay, bx - ax))
        for j in range(n):
            u0, u1 = j / n, (j + 1) / n
            x, y = ax + (bx - ax) * (u0 + u1) / 2, ay + (by - ay) * (u0 + u1) / 2
            lo = min(ground_z(ax + (bx - ax) * u0, ay + (by - ay) * u0), ground_z(x, y)) - 0.3
            hi = ground_z(ax + (bx - ax) * u1, ay + (by - ay) * u1) + 0.05
            box(m, x, y, lo, run / n + 0.02, 1.8, hi - lo, rot, 'stone-cantera')
    return m


def lookout(M, ground_z):
    """A lookout (mirador: x, y, r): an eight-sided stone platform down to the lowest ground under it, six posts and a
    tiled roof with a small gold ball."""
    mz = ground_z(M['x'], M['y'])
    low = low_ground(ground_z, M['x'], M['y'], 2 * M['r'], 2 * M['r'], 0) - 0.3
    m = Mesh()
    prism(m, M['x'], M['y'], low, M['r'], mz + 0.5 - low, 8, 'stone-cantera')
    for k in range(6):
        a = k * math.pi / 3
        box(m, M['x'] + 1.1 * math.cos(a), M['y'] + 1.1 * math.sin(a), mz + 0.5, 0.18, 0.18, 2.6, 0, 'plaster-ochre', top=False)
    x, y, z, r = M['x'], M['y'], mz + 3.1, M['r'] + 0.25
    for k in range(8):
        a, b = math.tau * k / 8, math.tau * (k + 1) / 8
        p, q, tip = (x + r * math.cos(a), y + r * math.sin(a), z), (x + r * math.cos(b), y + r * math.sin(b), z), (x, y, z + 1.0)
        m.poly([p, q, tip], 'roof-tiles')
        m.poly([q, p, tip], 'timber')
    dome(m, x, y, z + 0.95, 0.12, 0.24, 6, 'gold', 2)
    return m


def dock(K):
    """A dock along y (x, y0, y1, w)."""
    m = Mesh()
    box(m, K['x'], (K['y0'] + K['y1']) / 2, 0.15, K['w'], K['y1'] - K['y0'], 0.15, 0, 'timber')
    return m


def canoe(m, x, y, heading, size, z):
    """A dugout canoe (length, width): its keel under the water at z, pointed at both ends."""
    l, w = size['l'] / 2, size['w'] / 2
    P = turn(x, y, heading)
    rim = [(-l, 0, .34), (-l * .55, -w, .2), (l * .55, -w, .2), (l, 0, .34), (l * .55, w, .2), (-l * .55, w, .2)]
    keel = [(-l * .7, 0, -.15), (-l * .5, -w * .45, -.15), (l * .5, -w * .45, -.15), (l * .7, 0, -.15), (l * .5, w * .45, -.15), (-l * .5, w * .45, -.15)]
    for k in range(6):
        a, b, c, d = rim[k], rim[(k + 1) % 6], keel[(k + 1) % 6], keel[k]
        hull = [P(d[0], d[1], z + d[2]), P(c[0], c[1], z + c[2]), P(b[0], b[1], z + b[2]), P(a[0], a[1], z + a[2])]
        m.poly(hull, 'timber')
        m.poly([P(q[0] * .96, q[1] * .9, z + max(q[2] - .02, .05)) for q in (a, b, c, d)], 'timber')     # inside, over the water
    m.poly([P(a * .96, b * .9, z + .05) for a, b, _ in keel], 'timber')
    for s in (-.35, .35):
        box(m, *P(s * l, 0, 0)[:2], z + .17, .16, w * 1.8, .03, heading, 'timber')


def island(D, water_z):
    """Version A's island landmark (layout_data.ISLAND): a grassy mound behind a stone bank, three casas and the landing.
    No cemetery, no vigil, no portraits."""
    I = D.ISLAND
    m = Mesh()
    x, y, r, top, n = I['x'], I['y'], I['r'], I['mound'], 14
    wobble = lambda k: 1 + .035 * math.sin(k * 2.4)  # noqa: E731
    at = lambda q, k, z: (x + q * wobble(k % n) * math.cos(math.tau * k / n), y + q * wobble(k % n) * math.sin(math.tau * k / n), z)  # noqa: E731
    for k in range(n):
        m.poly([at(r, k, water_z - .2), at(r, k + 1, water_z - .2), at(r * .96, k + 1, top - .15), at(r * .96, k, top - .15)], 'stone-cantera')
        m.poly([at(r * .96, k, top - .15), at(r * .96, k + 1, top - .15), at(r * .8, k + 1, top), at(r * .8, k, top)], 'hill-grass')
        m.poly([at(r * .8, k, top), at(r * .8, k + 1, top), (x, y, top)], 'earth')
    J = I['jetty']
    a = math.radians(J['angle'])
    c = r + J['len'] / 2 - .1
    box(m, x + c * math.cos(a), y + c * math.sin(a), water_z - .25, J['len'] + .2, J['w'], .45, J['angle'], 'timber')
    for j in range(3):                                       # three steps up the bank
        q = r + .05 - .3 * j
        box(m, x + q * math.cos(a), y + q * math.sin(a), water_z, .34, J['w'], .2 + .25 * (j + 1), J['angle'], 'stone-cantera')
    return m


def pine(m, x, y, z, h):
    """A pine: a trunk and two cones."""
    for k in range(4):
        a, b = math.tau * k / 4, math.tau * (k + 1) / 4
        m.poly([(x + .09 * h * .3 * math.cos(a), y + .027 * h * math.sin(a), z - .3), (x + .027 * h * math.cos(b), y + .027 * h * math.sin(b), z - .3), (x, y, z + .5 * h)], 'trunk')
    for z0, r, tall in ((.18, .25, .5), (.48, .17, .52)):
        for k in range(6):
            a, b = math.tau * k / 6, math.tau * (k + 1) / 6
            m.poly([(x + r * h * math.cos(a), y + r * h * math.sin(a), z + z0 * h), (x + r * h * math.cos(b), y + r * h * math.sin(b), z + z0 * h),
                    (x, y, z + (z0 + tall) * h)], 'pine')
