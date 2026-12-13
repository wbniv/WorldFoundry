"""Marigold Plaza, version B: the whole village on an island in the lake. The second layout of the two versions that share
one kit (docs/plans/2026-12-12-mexican-cuckoo-village.md, "Two versions, one kit"). Metres, WF axes (X right, Y depth
away from the front camera, Z up).

Everything the two versions share is imported from version A's layout_data.py, never copied: the clock house, dial,
hatch, day-night aperture, the four bays and performers, the marks, the promenade loop, the square, the fountain, the
ofrendas, the portal frontages and their six tiendas (sites 3 to 8), the two casonas beside the clock house (sites 1
and 2), the papel picado strings, the front eye and look, the Houses default, the lookout's size and the canoe. So the
held view, the dial's 12.9 %, the show's routes and its timing are version A's to the centimetre; what B changes is the
ground (an island in open water, its hill behind the clock house and its east hillside), the house sites from 9 on,
the stairs, lanes, docks and boats, and the Journey.

    python3 layout_data_island.py      # checks the layout, writes layout_island.json
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout_data as A                       # version A: the shared numbers and the shared checks
C = A.C                                      # the HOWTO's village_layout_checks

# ---- shared with version A, by reference ------------------------------------------------------------------------------
CLOCK, HATCH, DAYNIGHT, BAYS, DOOR_X = A.CLOCK, A.HATCH, A.DAYNIGHT, A.BAYS, A.DOOR_X
MARKS, LOOP, LOOP_C, LOOP_RX, LOOP_RY = A.MARKS, A.LOOP, A.LOOP_C, A.LOOP_RX, A.LOOP_RY
PLAZA, FOUNTAIN, OFRENDAS, PORTALS = A.PLAZA, A.FOUNTAIN, A.OFRENDAS, A.PORTALS
PAPEL_PICADO, FLAG_SIZE, CANOE = A.PAPEL_PICADO, A.FLAG_SIZE, A.CANOE
FRONT_EYE, FRONT_LOOK, CAM_PAD, DEFAULT_HOUSES = A.FRONT_EYE, A.FRONT_LOOK, A.CAM_PAD, A.DEFAULT_HOUSES
SHARED_SITES = 8                              # sites 1 to 8 (the casonas by the clock house, the six tiendas) are A's

# ---- the island -------------------------------------------------------------------------------------------------------
# The square stays at z = 0 and the lake lies 1.2 m below it: a stone quay (malecón) runs along the front of the square,
# and the front eye, 6 m over the square, is 7.2 m over the water, as a boat arriving would see the village. The shore is
# a superellipse round (0, 9), fuller in the north than the south, with the quay as a straight stone edge in front.
WATER_Z = -1.2
SHORE = {'cx': 0.0, 'cy': 11.0, 'rx': 32.0, 'ry_s': 22.0, 'ry_n': 27.0, 'n': 2.6, 'band': 0.06}
QUAY = (-15.0, -11.0, 15.0, PLAZA[1])         # the malecón, 3.5 m deep in front of the square
# The hill: a cone behind the clock house, its top at the summit lookout, and version A's east hillside (rising from
# x = 18 at 1.2 m a metre, A.HILL_X0 and A.HILL_SLOPE) capped at 10.5 m where it meets the east shore. Neither reaches
# the square, the clock house or the frontages, so they stand on the flat as in A.
SUMMIT = {'x': -18.0, 'y': 27.0, 'ax': 26.0, 'ay': 15.0, 'h': 20.0}
EAST_CAP = 10.5
FOOTPRINT = (-SHORE['rx'], QUAY[1], SHORE['rx'], SHORE['cy'] + SHORE['ry_n'])   # the land's bounding box: 64 x 49
GRID = {'x0': -41.0, 'y0': -21.0, 'x1': 41.0, 'y1': 45.0, 'step': 2.0}  # heightfield for the 3D pages; the quay's edges on grid lines


def shore_e(x, y):
    """The superellipse's value: below 1 on the island, 1 on the shore line (the quay aside)."""
    S = SHORE
    ry = S['ry_n'] if y >= S['cy'] else S['ry_s']
    return (abs((x - S['cx']) / S['rx']) ** S['n'] + abs((y - S['cy']) / ry) ** S['n']) ** (1 / S['n'])


def in_quay(x, y):
    return QUAY[0] <= x <= QUAY[2] and QUAY[1] <= y <= QUAY[3]


def on_land(x, y):
    return in_quay(x, y) or shore_e(x, y) < 1.0


def hill_z(x, y):
    S = SUMMIT
    e = math.hypot((x - S['x']) / S['ax'], (y - S['y']) / S['ay'])
    return max(S['h'] * (1 - e) if e < 1 else 0.0, min(EAST_CAP, max(0.0, (x - A.HILL_X0) * A.HILL_SLOPE)))


def ground_z(x, y):
    """The land's height, falling to the lake bed over the last stretch of shore; the quay is a stone edge at 0."""
    if in_quay(x, y):
        return 0.0
    e = shore_e(x, y)
    bed = WATER_Z - 0.6
    if e >= 1.0:
        return bed
    z = hill_z(x, y)
    t = (1.0 - e) / SHORE['band']
    if t < 1.0:
        s = t * t * (3 - 2 * t)
        z = bed + (z - bed) * s
    return z


def eye_floor(x, y):
    """What a camera must clear: the ground, or the water's surface."""
    return max(ground_z(x, y), WATER_Z)


# ---- the lookouts, stairs, lanes, docks and boats ------------------------------------------------------------------------
# Two lookouts, the same kit piece as A's (A.MIRADOR's size): one on the east hillside above the frontage, which sees the
# square, the loop and the dial (the Phase 0 lesson, question 13), and one at the summit, which sees the whole lake round
# the island and the roofs; the clock house hides the square from it, as it did from A's first lookout. The summit carries
# no statue or monument (Janitzio's summit monument is not copied).
MIRADOR_E = {'name': 'the east lookout', 'x': 23.4, 'y': -0.4, 'r': A.MIRADOR['r']}
MIRADOR_S = {'name': 'the summit lookout', 'x': SUMMIT['x'], 'y': SUMMIT['y'], 'r': A.MIRADOR['r']}
MIRADORS = [MIRADOR_E, MIRADOR_S]
# Candle-lined stairs, 2 m wide, as A's: (name, points). The east stair climbs from the quay's east end to the east
# lookout (A's stair, on the island); the summit stair zigzags up from the back lane behind the clock house.
STAIRS = [
    ('east stair', [(15.0, -9.6), (18.8, -8.8), (20.4, -6.4), (21.8, -3.4), (22.8, -1.8)]),
    ('summit stair', [(-8.6, 12.8), (-11.0, 16.2), (-8.4, 19.0), (-12.0, 21.6), (-13.4, 24.6), (-16.4, 26.0)]),
]
# Lanes: unpaved stepped paths the houses keep off (each 1.6 m wide), drawn on the plan; the Journey uses some of them.
LANES = [
    ('west lane', [(-15.5, -9.0), (-20.2, -6.0), (-20.2, 4.0), (-18.6, 11.0), (-12.0, 12.6)]),
    ('back lane', [(-12.0, 12.6), (-7.6, 12.3), (7.6, 12.3), (12.0, 12.6)]),
    ('east lane', [(12.0, 12.6), (19.6, 10.0), (20.6, 3.0), (22.0, 0.6)]),
    ('north lane', [(12.0, 12.6), (10.4, 19.6), (4.0, 23.0), (-2.0, 29.0), (-6.4, 33.4)]),
]
# Docks: (name, x0, y0, x1, y1), plank decks 0.5 m over the water. The landing (embarcadero) off the quay, west of the
# front eye's line, and the harbour dock on the west shore.
DOCK_Z = WATER_Z + 0.5
DOCKS = [('landing', -8.0, -17.0, -6.2, -11.0), ('harbour dock', -26.6, -8.7, -19.8, -7.3)]
# Canoes (x, y, heading deg), A's canoe kit piece: two at the landing, two at the harbour dock, one drifting off the east
# cliff and one under the north shore.
BOATS = [(-4.8, -14.8, 88.0), (-9.6, -16.0, 95.0), (-24.4, -10.0, 4.0), (-25.6, -5.8, -4.0), (24.0, -12.4, 28.0),
         (-12.0, 39.2, 160.0)]

# ---- house sites in placement order --------------------------------------------------------------------------------------
# 1 to 8 are A's (the casonas either side of the clock house and the six tiendas of the portal frontages). 9 to 16 climb
# the hill either side of and above the clock house, the picture the held view adds over A; then the west harbour, the
# east hillside, the upper terraces and the north shore. Each house is turned along its contour (its long side
# tangent to the hill), so the roofs step up the slope. (cx, cy, w, d, h, rotation deg, kind), as in A.


def _contour_rot(x, y):
    """A rotation that lays a house's long side along the hill's contour at (x, y)."""
    S = SUMMIT
    gx, gy = (x - S['x']) / S['ax'] ** 2, (y - S['y']) / S['ay'] ** 2
    if x > A.HILL_X0 and hill_z(x, y) == min(EAST_CAP, (x - A.HILL_X0) * A.HILL_SLOPE):
        gx, gy = 1.0, 0.0
    return round(math.degrees(math.atan2(gy, gx)) - 90.0, 0)


_SITES = [   # (cx, cy, w, d, h, kind); rotation from the contour
    (-14.2, 16.8, 3.6, 3.0, 3.6, 'casa'), (5.6, 15.6, 3.6, 3.0, 3.4, 'casa'),
    (-3.0, 16.8, 3.6, 3.0, 3.4, 'casa'), (14.8, 16.2, 3.6, 3.0, 3.2, 'casa'),
    (-4.2, 21.6, 3.6, 3.0, 3.6, 'casa'), (2.0, 18.6, 4.4, 3.4, 4.0, 'casona'),
    (-17.4, 20.4, 3.2, 2.8, 3.0, 'casa'), (-7.4, 27.6, 3.6, 3.0, 3.2, 'casa'),
    (-24.4, 1.0, 4.8, 4.0, 3.4, 'patio'), (-24.6, 8.6, 3.6, 3.0, 3.2, 'casa'),
    (-27.6, 11.0, 3.2, 2.8, 3.0, 'casa'), (-27.8, 4.8, 3.2, 2.8, 3.0, 'casa'),
    (25.2, 2.8, 3.6, 3.0, 3.2, 'casa'), (24.6, 9.4, 3.6, 3.0, 3.2, 'casa'),
    (27.6, 14.8, 3.2, 2.8, 3.0, 'casa'), (28.4, 7.2, 3.2, 2.8, 3.0, 'casa'),
    (13.6, 21.4, 3.6, 3.0, 3.2, 'casa'), (-22.6, 16.4, 3.6, 3.0, 3.4, 'casa'),
    (9.0, 29.4, 4.8, 4.0, 3.4, 'patio'), (-12.4, 30.6, 3.2, 2.8, 3.0, 'casa'),
    (-23.8, 23.2, 3.6, 3.0, 3.2, 'casa'), (21.4, 19.6, 3.6, 3.0, 3.2, 'casa'),
    (1.6, 31.6, 3.2, 2.8, 3.0, 'casa'), (17.6, 28.6, 3.2, 2.8, 3.0, 'casa'),
    (6.0, 34.6, 3.2, 2.8, 3.0, 'casa'), (12.4, 33.6, 3.2, 2.8, 3.0, 'casa'),
    (-27.0, 18.4, 3.2, 2.8, 3.0, 'casa'),
]
HOUSES = list(A.HOUSES[:SHARED_SITES]) + [(x, y, w, d, h, _contour_rot(x, y), kind) for x, y, w, d, h, kind in _SITES]

# ---- cameras --------------------------------------------------------------------------------------------------------------
# Journey: a closed tour of about four minutes, the same pace as A: from the front (over the water, as a boat sees the
# village) along the landing and the west harbour, up the west lane and the back lane behind the clock house, up the
# summit stair to the summit lookout over the whole lake, down the east lane, to the east lookout over the square, and
# down the east stair to the quay. It glides to the front before each quarter and holds, as A does.
JOURNEY = [
    ('front', FRONT_EYE),
    ('landing', (-13.0, -17.6, 2.6)),
    ('harbour', (-20.2, -10.4, 2.2)),
    ('west lane', (-20.2, 4.0, 3.2)),
    ('west corner', (-17.6, 11.2, 3.6)),
    ('back lane', (-4.0, 12.3, 4.2)),
    ('summit stair', (-10.6, 18.8, 10.2)),
    ('summit', (-15.2, 24.4, 18.8)),
    ('north lane', (1.6, 25.4, 7.6)),
    ('north-east', (16.6, 25.0, 3.4)),
    ('east lane', (19.8, 8.0, 5.0)),
    ('east lookout', (21.2, -2.6, 9.6)),
    ('east stair', (20.0, -7.0, 5.0)),
    ('quay east', (14.0, -9.6, 3.0)),
]
REVIEW_VIEWS = {
    'performance': {'title': 'the held performance view (Still), version B', 'eye': FRONT_EYE, 'look': FRONT_LOOK, 'wire': True,
                    'check': 'Check: as version A (dial, hatch, arches, loop), and the island rising behind the clock house with the lake at both edges.'},
    'landing': {'title': 'Journey keyframe: the landing, from the water', 'eye': JOURNEY[1][1], 'look': (2.0, 2.0, 2.6), 'wire': False,
                'check': 'Check: the quay, the landing and its canoes, the square and the clock house over the water; nothing at the near plane.'},
    'oblique': {'title': 'high oblique of the whole island', 'eye': (-40.0, -46.0, 40.0), 'look': (0.0, 9.0, 3.0), 'wire': True,
                'check': 'Check: every house at the maximum, the terraces, both stairs and lookouts, docks and boats, open water all round.'},
    'stair': {'title': 'Journey keyframe: the back lane, looking up the summit stair', 'eye': JOURNEY[5][1], 'look': (-14.0, 24.0, 14.0),
              'wire': False, 'check': 'Check: the stair zigzagging up between the houses to the summit lookout; the back lane clear of the clock house.'},
}
# What the Journey stops look at, for the sight checks: the east lookout must see the show, as A's does.
EAST_LOOK = (-1.0, -2.0, 2.0)


def solids():
    """B's world for the shared solid_at: its houses on its ground, and its two lookouts."""
    return A.world(HOUSES, ground_z, MIRADORS)


WORLD = solids()


def lane_rects(width=1.6, piece=1.5):
    """Keep-out rectangles for the stairs (2 m wide) and lanes (1.6 m), each segment cut into pieces of at most `piece`
    metres so a diagonal lane keeps out only its own strip, and the lookouts' circles."""
    out = []
    for w, paths in ((1.0 + 0.2, STAIRS), (width / 2, LANES)):
        for _name, pts in paths:
            for a, b in zip(pts, pts[1:]):
                n = max(1, math.ceil(math.dist(a, b) / piece))
                for k in range(n):
                    p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
                    q = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
                    out.append((min(p[0], q[0]) - w, min(p[1], q[1]) - w, max(p[0], q[0]) + w, max(p[1], q[1]) + w))
    return out + [(m['x'] - m['r'], m['y'] - m['r'], m['x'] + m['r'], m['y'] + m['r']) for m in MIRADORS]


def corners(h):
    cx, cy, w, d, _h, rot, _k = h
    a = math.radians(rot)
    return [(cx + sx * w / 2 * math.cos(a) - sy * d / 2 * math.sin(a), cy + sx * w / 2 * math.sin(a) + sy * d / 2 * math.cos(a))
            for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1))]


def square_seen(eye, step=0.5):
    """The share of the square (a grid at a performer's torso, 1 m up) and of the loop's 16 points the eye sees, and
    whether it sees the dial's face (Phase 0's lookout comparison, on B's world)."""
    pts = [(PLAZA[0] + step * (i + .5), PLAZA[1] + step * (j + .5), 1.0)
           for i in range(int((PLAZA[2] - PLAZA[0]) / step)) for j in range(int((PLAZA[3] - PLAZA[1]) / step))]
    seen = sum(A.sight_clear(eye, p, world=WORLD, ground=eye_floor) for p in pts)
    loop = sum(A.sight_clear(eye, (x, y, 1.0), world=WORLD, ground=eye_floor) for x, y in LOOP)
    dial = (CLOCK['x'], CLOCK['face_y'] - 0.2, CLOCK['dial_z'])
    faces = eye[1] < CLOCK['face_y'] and A.sight_clear(eye, dial, world=WORLD, ground=eye_floor, skip=('the clock house',))
    return seen / len(pts), loop, faces


def checks():
    """Problems with version B's layout (empty when it holds together)."""
    bad = []
    if A.dial_fraction() < 0.10:
        bad.append(f'dial is {A.dial_fraction() * 100:.1f} % of picture height, want >= 10 %')
    if HOUSES[:SHARED_SITES] != A.HOUSES[:SHARED_SITES]:
        bad.append("sites 1 to 8 are no longer version A's")
    keep_out = [A.clock_rect(), PLAZA, QUAY] + lane_rects() + [(q['x'] - 0.4, q['y0'], q['x'] + 0.4, q['y1']) for q in PORTALS]
    keep_out += [(x0, y0, x1, y1) for _n, x0, y0, x1, y1 in DOCKS]
    bad += C.house_problems(HOUSES, FOOTPRINT, keep_out)
    bad += C.sight_problems(HOUSES, 2.8, FRONT_EYE[1], CLOCK['face_y'])
    bad += C.mark_problems(MARKS)
    # every house stands on the island, 0.8 m inside the shore, and on no steeper ground than a terrace can take
    for i, h in enumerate(HOUSES, 1):
        cs = corners(h)
        if not all(on_land(x, y) and (in_quay(x, y) or shore_e(x, y) < 1.0 - SHORE['band'] * 0.4) for x, y in cs):
            bad.append(f'house {i} stands in the water or on the shore')
        rise = max(ground_z(x, y) for x, y in cs) - min(ground_z(x, y) for x, y in cs)
        if rise > 4.5:
            bad.append(f'house {i} spans {rise:.1f} m of slope (a terrace takes 4.5 m at most)')
    # the square, the clock house and the frontages stand on the flat, as in A
    for x, y in [(PLAZA[0], PLAZA[1]), (PLAZA[2], PLAZA[3]), (-17.4, -5.0), (17.4, 6.6)] + [corner for corner in
                 [(A.clock_rect()[0], A.clock_rect()[3]), (A.clock_rect()[2], A.clock_rect()[3])]]:
        if abs(ground_z(x, y)) > 1e-6:
            bad.append(f'the ground at ({x}, {y}) is not flat (z = {ground_z(x, y):.2f})')
    # the lookouts stand on land
    for m in MIRADORS:
        if not all(on_land(m['x'] + m['r'] * math.cos(a), m['y'] + m['r'] * math.sin(a)) for a in [k * math.pi / 4 for k in range(8)]):
            bad.append(f"{m['name']} overhangs the water")
    # docks reach from the shore into the water; boats float clear of the land, the docks and each other
    for name, x0, y0, x1, y1 in DOCKS:
        cells = [(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * j / 8) for i in range(9) for j in range(9)]
        if not any(ground_z(x, y) > WATER_Z for x, y in cells):
            bad.append(f'the {name} does not reach the shore')
        if sum(ground_z(x, y) <= WATER_Z for x, y in cells) < len(cells) / 2:
            bad.append(f'the {name} is mostly on land')
    pts = []
    for j, (bx, by, hd) in enumerate(BOATS, 1):
        a = math.radians(hd)
        for s in (-1, -0.5, 0, 0.5, 1):
            ex, ey = bx + s * CANOE['l'] / 2 * math.cos(a), by + s * CANOE['l'] / 2 * math.sin(a)
            if ground_z(ex, ey) > WATER_Z - 0.2:
                bad.append(f'canoe {j} is aground')
                break
            if any(x0 - 0.2 < ex < x1 + 0.2 and y0 - 0.2 < ey < y1 + 0.2 for _n, x0, y0, x1, y1 in DOCKS):
                bad.append(f'canoe {j} lies on a dock')
                break
        pts.append((bx, by))
    bad += [f'canoes {i + 1} and {j + 1} touch' for i in range(len(pts)) for j in range(i + 1, len(pts))
            if math.dist(pts[i], pts[j]) < CANOE['l'] * 0.6]
    # the Journey: keyframes clear of solids, 1.6 m over the ground or the water, inside the lake's room
    for name, p in JOURNEY:
        if p[2] - eye_floor(p[0], p[1]) < 1.6:
            bad.append(f'Journey keyframe {name} only {p[2] - eye_floor(p[0], p[1]):.1f} m above the ground or water')
        hit = A.solid_at(p, world=WORLD)
        if hit:
            bad.append(f'Journey keyframe {name} is inside {hit}')
    bad += A.route_problems(journey=JOURNEY, world=WORLD, ground=eye_floor)
    bad += A.string_problems(journey=JOURNEY, world=WORLD)
    # the east lookout sees the show, as A's does
    frac, loop, dial = square_seen(dict(JOURNEY)['east lookout'])
    if frac < 0.7 or loop < 14 or not dial:
        bad.append(f'the east lookout sees {frac * 100:.0f} % of the square, {loop} of 16 loop points, dial {"seen" if dial else "hidden"}')
    return bad


def heightfield():
    """The ground on a grid for the drawings: heights and a tone per cell (water, quay, square, ground, hill)."""
    G = GRID
    nx, ny = int((G['x1'] - G['x0']) / G['step']), int((G['y1'] - G['y0']) / G['step'])
    z = [[round(ground_z(G['x0'] + i * G['step'], G['y0'] + j * G['step']), 2) for i in range(nx + 1)] for j in range(ny + 1)]
    tones = []
    for j in range(ny):
        row = ''
        for i in range(nx):
            x, y = G['x0'] + (i + .5) * G['step'], G['y0'] + (j + .5) * G['step']
            gz = ground_z(x, y)
            row += ('q' if in_quay(x, y) else 'p' if PLAZA[0] < x < PLAZA[2] and PLAZA[1] < y < PLAZA[3] else
                    'w' if gz < WATER_Z + 0.05 else 's' if gz < 0.0 else 'h' if gz > 0.5 else 'g')
        tones.append(row)
    return {'x0': G['x0'], 'y0': G['y0'], 'step': G['step'], 'nx': nx, 'ny': ny, 'z': z, 'tone': tones}


def length():
    pts = [p for _n, p in JOURNEY] + [JOURNEY[0][1]]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def as_json():
    d = A.as_json()
    for k in ('hill_x0', 'hill_slope', 'lake', 'dock', 'stair', 'mirador', 'promenade_y', 'island', 'island_houses',
              'island_candles', 'island_views'):
        d.pop(k, None)
    d.update({
        'version': 'B', 'footprint': FOOTPRINT, 'water_z': WATER_Z, 'shore': SHORE, 'quay': QUAY, 'summit': SUMMIT,
        'ground': heightfield(), 'houses': HOUSES, 'stairs': STAIRS, 'lanes': LANES, 'miradors': MIRADORS,
        'docks': DOCKS, 'dock_z': DOCK_Z, 'boats': BOATS, 'journey': JOURNEY, 'review_views': REVIEW_VIEWS,
        'house_base': [round(ground_z(h[0], h[1]), 2) for h in HOUSES],
        'house_low': [round(min(ground_z(x, y) for x, y in corners(h)), 2) for h in HOUSES],
    })
    return d


if __name__ == '__main__':
    (HERE / 'layout_island.json').write_text(json.dumps(as_json(), separators=(',', ':'), ensure_ascii=False) + '\n')
    frac, loop, dial = square_seen(dict(JOURNEY)['east lookout'])
    print(f'layout_island.json written; dial = {A.dial_fraction() * 100:.1f} % of picture height from the front eye; '
          f'{len(HOUSES)} sites; Journey {length():.0f} m; east lookout sees {frac * 100:.0f} % of the square, '
          f'{loop} of 16 loop points, dial {"seen" if dial else "hidden"}')
    problems = checks()
    for p in problems:
        print('PROBLEM:', p)
    print('layout holds together' if not problems else f'{len(problems)} problems')
