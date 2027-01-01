"""Marigold kit: the parts both villages are built from, as plain data (no bpy). Grey-box blocks today; Phases 2 to 5
of docs/plans/2026-12-12-mexican-cuckoo-village.md dress them here, once for both.

Nothing here knows which village it is building. What both share comes from the layout module passed as D
(layout_data.py, or layout_data_island.py, which imports the same numbers); what differs comes as an argument: a house
site, a stair's points, a lookout, a dock, and the village's ground_z(x, y). Each function returns a Mesh in world
coordinates; Scene.add gives it its origin.
"""
from __future__ import annotations

import math

import marigold_clock as CK
from marigold_clock import DN
from marigold_mesh import Mesh, box, disc, gable_roof, prism, turn


def low_ground(ground_z, cx, cy, w, d, rot):
    """The lowest ground under a turned w x d footprint (its corners)."""
    P = turn(cx, cy, rot)
    pts = [P(sx * w / 2, sy * d / 2, 0) for sx in (-1, 1) for sy in (-1, 1)]
    return min(ground_z(x, y) for x, y, _ in pts)


def clock_house(D):
    """The civic clock house: a block with a gable roof, two lantern cupolas (no crosses), the portal's roof slab and
    six piers, and the hour animal's niche behind the hatch with its sill. The dial, the hatch's doors, the bays and
    the figures are their own models."""
    C = D.CLOCK
    m = Mesh()
    cy = C['face_y'] + C['d'] / 2
    box(m, C['x'], cy, 0, C['w'], C['d'], C['h'], 0, 'clock', front=False)
    niche(m, D)
    gable_roof(m, C['x'], cy, C['h'], C['w'], C['d'], 2.4, 0, 'roof', 'clock')
    hw, y0 = C['w'] / 2 + 0.3, C['face_y']
    m.poly([(C['x'] - hw, y0, C['h']), (C['x'] + hw, y0, C['h']), (C['x'] + hw, y0 - 0.3, C['h']),
            (C['x'] - hw, y0 - 0.3, C['h'])], 'roof')          # under the front eaves: the sky showed through them
    for sx in (-5.4, 5.4):
        box(m, sx, C['face_y'] + 1.0, C['h'], 1.8, 1.8, 2.2, 0, 'plaster')
        prism(m, sx, C['face_y'] + 1.0, C['h'] + 2.2, 1.05, 0.8, 8, 'roof')
    pd = C['face_y'] - C['portal_y0']
    box(m, C['x'], C['portal_y0'] + pd / 2, C['portal_h'] - 0.4, C['w'] - 0.6, pd, 0.4, 0, 'roof')
    for px in (-6.2, -3.9, -1.3, 1.3, 3.9, 6.2):
        box(m, px, C['portal_y0'] + 0.3, 0, 0.5, 0.5, C['portal_h'] - 0.4, 0, 'stone')
    return m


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
        m.poly([(p[0], y, p[1]) for p in (a, b, c, d)], 'clock')
        m.poly([(d[0], y, d[1]), (c[0], y, c[1]), (c[0], back, c[1]), (d[0], back, d[1])], 'niche')    # floor, sides, top
    m.poly([(x, back, z) for x, z in hole], 'niche')
    box(m, H['x'], y - 0.22, z0 - 0.1, H['w'] + 0.3, 0.44, 0.1, 0, 'stone')


# The dial's layers, metres before the facade, each at least 3 cm before the last (the HOWTO's least gap).
RIM, FACE, MARKS, SYMBOL, HOUR_Y, MINUTE_Y, BOSS_Y = 0.06, 0.10, 0.13, 0.16, 0.21, 0.27, 0.30


def dial(D):
    """The gold rim and the blank face (radius 1.6 m at 7.6 m up), with sixty minute ticks."""
    C = D.CLOCK
    m = Mesh()
    disc(m, C['x'], C['face_y'] - RIM, C['dial_z'], C['dial_r'] + 0.12, 32, 'gold')
    disc(m, C['x'], C['face_y'] - FACE, C['dial_z'], C['dial_r'], 32, 'dial')
    for i in range(60):
        a = math.tau * i / 60
        r0, r1, w = C['dial_r'] * CK.TICK_R0, C['dial_r'] * CK.TICK_R1, 0.035 if i % 5 else 0.08
        flat(m, D, DN.quad((r0 * math.sin(a), r0 * math.cos(a)), (r1 * math.sin(a), r1 * math.cos(a)), w), MARKS, 'ink')
    return m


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


def aperture(D, which):
    """The day-night aperture above VI: a sun on a light sky, or a crescent moon on a dark one."""
    C, A = D.CLOCK, D.DAYNIGHT
    y, r = C['face_y'], A['r']
    m = Mesh()
    disc(m, A['x'], y - MARKS, A['z'], r, 16, 'day' if which == 'sun' else 'night')

    def put(pts, key):
        m.poly([(A['x'] + x, y - SYMBOL, A['z'] + z) for x, z in pts], key)
    if which == 'sun':
        disc(m, A['x'], y - SYMBOL, A['z'], r * 0.5, 12, 'sun')
        for k in range(8):
            a = math.tau * k / 8
            p = lambda q, b: (r * q * math.sin(a + b), r * q * math.cos(a + b))  # noqa: E731
            put([p(0.58, 0.22), p(0.92, 0), p(0.58, -0.22)], 'sun')
        return m
    # the crescent: the strip between a circle's left side and a flatter arc through the same two tips
    edge = [(0.12 * r - 0.72 * r * math.sin(math.pi * k / 10), 0.72 * r * math.cos(math.pi * k / 10)) for k in range(11)]
    inner = [(0.12 * r - 0.30 * r * math.sin(math.pi * k / 10), z) for k, (_, z) in enumerate(edge)]
    for k in range(10):
        put([edge[k], edge[k + 1], inner[k + 1], inner[k]], 'moon')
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
    box(m, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0, 0, 'hatch', back=False)
    m.poly([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'gold')
    return m


def hatch_hinge(D, side):
    H = D.HATCH
    return (H['x'] + (-1 if side == 'left' else 1) * H['w'] / 2, D.CLOCK['face_y'] + HINGE_Y, H['z'] - H['h'] / 2)


def xolo(D, part):
    """The Xoloitzcuintli as blocks, 1.2 m to its ear tips, facing the square: the body with its marigold garland, or the
    head, which nods about the neck. Phase 3 models it. Built where it stands when called (`xolo_pivot`)."""
    x, y, z = xolo_pivot(D, 'body')
    m = Mesh()

    def b(cx, cy, z0, w, d, h, key='xolo'):
        box(m, x + cx, y + cy, z + z0, w, d, h, 0, key)
    if part == 'body':
        for sx in (-0.17, 0.17):
            b(sx, -0.08, 0, 0.14, 0.16, 0.30)
            b(sx, 0.30, 0, 0.14, 0.16, 0.30)
        b(0, 0.10, 0.30, 0.52, 0.66, 0.32)
        b(0, -0.05, 0.62, 0.24, 0.24, 0.16)
        prism(m, x, y - 0.05, z + 0.60, 0.29, 0.10, 10, 'marigold')
        return m
    b(0, -0.06, 0.76, 0.40, 0.34, 0.27)
    b(0, -0.34, 0.78, 0.19, 0.24, 0.14)
    b(0, -0.47, 0.85, 0.09, 0.04, 0.06, 'ink')
    for sx in (-1, 1):
        b(sx * 0.11, -0.235, 0.92, 0.07, 0.02, 0.06, 'moon')                     # eyes
        ear = [(sx * 0.06, -0.10), (sx * 0.21, -0.10), (sx * 0.21, 0.0), (sx * 0.06, 0.0)][::sx]
        tip = (x + sx * 0.17, y - 0.06, z + 1.24)
        for (ax, ay), (bx, by) in zip(ear, ear[1:] + ear[:1]):
            m.poly([(x + ax, y + ay, z + 1.02), (x + bx, y + by, z + 1.02), tip], 'xolo')
    return m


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


def house(site, ground_z):
    """One house site (cx, cy, w, d, h, rotation, kind): a block standing on a plinth down to the lowest ground under it, eaves at the
    site's ground plus its height, and a gable roof."""
    cx, cy, w, d, h, rot, kind = site
    m = Mesh()
    z0 = low_ground(ground_z, cx, cy, w, d, rot) - 0.3
    top = ground_z(cx, cy) + h
    tone = 'plaster2' if kind == 'tienda' else 'plaster'
    box(m, cx, cy, z0, w, d, top - z0, rot, tone, top=False)
    gable_roof(m, cx, cy, top, w, d, min(1.6, d * 0.45), rot, 'roof', tone)
    return m


def portals(D):
    m = Mesh()
    for q in D.PORTALS:
        y = q['y0'] + 0.4
        while y < q['y1']:
            box(m, q['x'], y, 0, 0.45, 0.45, 3.0, 0, 'stone')
            y += 2.0
        box(m, q['x'] + (-1.0 if q['side'] == 'west' else 1.0), (q['y0'] + q['y1']) / 2, 3.0, 2.4,
            q['y1'] - q['y0'], 0.3, 0, 'roof')
    return m


def fountain(D):
    F = D.FOUNTAIN
    m = Mesh()
    prism(m, F['x'], F['y'], 0, F['r'], 0.6, 12, 'stone')
    prism(m, F['x'], F['y'], 0, 0.25, 1.6, 6, 'stone')
    prism(m, F['x'], F['y'], 1.6, 0.8, 0.15, 10, 'stone')
    return m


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
            box(m, x, y, lo, run / n + 0.02, 1.8, hi - lo, rot, 'stone')
    return m


def lookout(M, ground_z):
    """A lookout (mirador: x, y, r): an eight-sided platform down to the lowest ground under it,
    six posts and a roof with a small lantern (scene3d.js's)."""
    mz = ground_z(M['x'], M['y'])
    low = low_ground(ground_z, M['x'], M['y'], 2 * M['r'], 2 * M['r'], 0) - 0.3
    m = Mesh()
    prism(m, M['x'], M['y'], low, M['r'], mz + 0.5 - low, 8, 'stone')
    for k in range(6):
        a = k * math.pi / 3
        box(m, M['x'] + 1.3 * math.cos(a), M['y'] + 1.3 * math.sin(a), mz + 0.5, 0.2, 0.2, 2.6, 0, 'stone')
    prism(m, M['x'], M['y'], mz + 3.1, M['r'] + 0.2, 0.2, 8, 'roof')
    prism(m, M['x'], M['y'], mz + 3.3, 0.9, 0.7, 8, 'roof')
    return m


def dock(K):
    """A dock along y (x, y0, y1, w)."""
    m = Mesh()
    box(m, K['x'], (K['y0'] + K['y1']) / 2, 0.15, K['w'], K['y1'] - K['y0'], 0.15, 0, 'timber')
    return m
