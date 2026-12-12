"""Marigold Plaza (Mexican cuckoo clock village, working name): the plan's layout numbers, one source for the drawings
and the checks. Metres, WF axes (X right, Y depth away from the front camera, Z up).

docs/plans/2026-12-12-mexican-cuckoo-village.md. Run to check the layout and write layout.json:
    python3 layout_data.py
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'howto' / 'cuckoo-clock-village'))
import village_layout_checks as C   # the HOWTO's shared checks

FOOTPRINT = (-25.0, -18.0, 25.0, 22.0)          # 50 x 40, larger than the German village's 38 x 24
HILL_Y0, HILL_SLOPE = 12.0, 1.0                  # the hillside rises from y = 12 at 1 m per m, to 10 m at the back edge


def ground_z(x, y):
    return max(0.0, (y - HILL_Y0) * HILL_SLOPE)


# The clock house: a civic building (no crosses, no church), its portal (arcade) across the front. The dial sits on the
# façade above the portal roof; the Xoloitzcuintli hatch is a lunette above the dial; the day-night disc is under XII.
CLOCK = {'x': 0.0, 'y': 8.5, 'w': 13.0, 'd': 5.0, 'h': 11.0, 'face_y': 6.0, 'dial_z': 7.6, 'dial_r': 1.6,
         'portal_y0': 3.8, 'portal_h': 4.2}
HATCH = {'x': 0.0, 'z': 10.1, 'w': 1.6, 'h': 1.3}                  # the dog's doors, above the dial
DAYNIGHT = {'x': 0.0, 'z': 7.0, 'r': 0.28}                        # sun and moon aperture inside the dial, above VI

# Four resting bays: arches of the portal either side of the central door (the door, x = 0, is not a bay).
PERFORMERS = ['guitarist', 'violinist', 'trumpeter', 'catrina dancer']
BAY_W, BAY_H = 2.0, 3.4
BAYS = [{'n': n, 'who': who, 'x': x, 'y': 4.9, 'w': BAY_W, 'h': BAY_H}
        for n, (who, x) in enumerate(zip(PERFORMERS, (-5.2, -2.6, 2.6, 5.2)), 1)]
DOOR_X = 0.0

# Marks in front of the bays (solos and the start of the hour), then the hour's promenade: an oval loop in front of
# the portal that every performer walks once, in order, before returning to the marks and the bays.
MARKS = [(-4.8, 0.6), (-1.7, -0.4), (1.7, -0.4), (4.8, 0.6)]
LOOP_C, LOOP_RX, LOOP_RY = (0.0, -2.2), 6.0, 2.6
LOOP = [(round(LOOP_C[0] + LOOP_RX * math.sin(2 * math.pi * k / 16), 2),
         round(LOOP_C[1] + LOOP_RY * math.cos(2 * math.pi * k / 16), 2)) for k in range(16)]   # starts at the back, clockwise from above
PLAZA = (-12.5, -7.5, 12.5, 3.3)                 # paved square: the parade and nothing else
FOUNTAIN = {'x': 10.4, 'y': -3.4, 'r': 1.5}      # right of the loop, never between the camera and the dial
OFRENDAS = [(-10.6, -1.0), (-10.9, -4.6)]        # seasonal: ofrenda tables beside the square (Seasonal events)
LAKE = (-25.0, -18.0, -13.5, -5.0)               # region option A (Lake Pátzcuaro); option B swaps it for fields
DOCK = {'x': -15.6, 'y0': -14.5, 'y1': -9.0, 'w': 1.4}
ARCADE = {'x': 18.0, 'y0': -9.0, 'y1': 7.0}      # a stone arcade walk on the right (the kit's arches)
STAIR = [(8.6, 11.6), (9.0, 14.0), (8.4, 16.4), (9.4, 18.6), (10.0, 20.2)]   # the candle-lined stair up the hillside
MIRADOR = {'x': 11.2, 'y': 20.4, 'r': 1.7}       # a lookout and bandstand at the top of the stair
PROMENADE_Y = -12.5                              # foreground route: no houses in front of this line between the lake and x = 25

# 24 house sites in placement order: (cx, cy, w, d, h, rotation deg, kind). The first twelve are the ones the front view
# sees round the square; later sites climb the hillside, line the market street and reach the lake and the corners.
# Whole houses are added or removed in this order, so a change of count never reshuffles the rest.
# Kinds: casa (one-storey plaster house), casona (two storeys, balcony), tienda (shop with its own portal), patio (courtyard house).
HOUSES = [
    (-10.8, 6.6, 4.4, 3.4, 4.6, 4, 'casona'), (10.6, 6.9, 4.4, 3.4, 4.8, -6, 'casona'),
    (-16.0, -1.6, 4.0, 3.0, 3.4, 78, 'tienda'), (15.2, -0.8, 4.0, 3.0, 3.4, -84, 'tienda'),
    (-15.6, 4.2, 3.6, 3.0, 3.2, 70, 'casa'), (14.4, -5.6, 3.6, 3.0, 3.2, -98, 'casa'),
    (-4.6, 14.8, 4.4, 3.4, 4.4, 3, 'casona'), (4.2, 14.2, 3.6, 3.0, 3.4, -5, 'casa'),
    (-11.2, 11.7, 4.8, 4.0, 3.6, 9, 'patio'), (14.8, 10.4, 3.6, 3.0, 3.2, -14, 'casa'),
    (-20.8, 1.0, 4.8, 4.0, 3.4, 84, 'patio'), (22.4, -3.6, 3.6, 3.0, 3.2, -90, 'casa'),
    (-17.4, 9.2, 3.6, 3.0, 3.4, 22, 'casa'), (1.2, 17.6, 3.6, 3.0, 3.4, 2, 'casa'),
    (-8.2, 17.4, 3.6, 3.0, 3.6, -7, 'casa'), (16.6, 16.0, 4.4, 3.4, 4.0, -18, 'casona'),
    (-22.0, 7.4, 3.6, 3.0, 3.2, 63, 'casa'), (22.6, 3.8, 4.0, 3.0, 3.4, -80, 'tienda'),
    (-14.8, 16.0, 4.8, 4.0, 3.4, 15, 'patio'), (21.6, 11.4, 3.6, 3.0, 3.2, -35, 'casa'),
    (-3.6, 20.4, 3.6, 3.0, 3.2, 5, 'casa'), (-20.4, 14.6, 3.6, 3.0, 3.4, 30, 'casa'),
    (18.4, -15.0, 4.8, 4.0, 3.4, -12, 'patio'), (-10.2, -15.6, 3.6, 3.0, 3.2, 8, 'casa'),
]
DEFAULT_HOUSES = 12

# Front view (Still, and the hold before every show). The engine draws every view at 60 degrees vertical (91.5 across at 16:9).
FRONT_EYE = (0.0, -15.5, 6.0)
FRONT_LOOK = (0.0, 6.0, 6.4)

# Journey: a closed route of about four minutes: a foreground route through the districts, then a separate path up the
# hillside stair to the lookout and down the right-hand arcade. Keyframes the director interpolates; the grey-box tunes them.
JOURNEY = [
    ('front', FRONT_EYE),
    ('lakeshore', (-11.5, -11.0, 2.4)),
    ('market street', (-11.0, 0.5, 3.0)),
    ('portal corner', (-7.5, 3.3, 3.2)),
    ('back lane', (-7.5, 11.8, 4.0)),
    ('behind the clock', (0.4, 11.8, 4.4)),
    ('stair foot', (7.6, 11.8, 3.6)),
    ('hillside stair', (8.6, 15.0, 6.8)),
    ('lookout', (13.6, 19.2, 12.2)),
    ('upper lane', (19.8, 19.2, 12.6)),
    ('arcade walk', (19.8, 0.0, 3.0)),
    ('arcade end', (19.8, -9.6, 3.2)),
    ('fountain corner', (12.5, -11.2, 3.6)),
]
CAM_PAD = 0.6                                    # clearance the straight segments keep from every house, the clock house and the lookout

def dial_fraction():
    return C.dial_fraction(FRONT_EYE, (CLOCK['x'], CLOCK['face_y'], CLOCK['dial_z']), CLOCK['dial_r'])


def clock_rect():
    return (CLOCK['x'] - CLOCK['w'] / 2, CLOCK['portal_y0'], CLOCK['x'] + CLOCK['w'] / 2, CLOCK['y'] + CLOCK['d'] / 2)


def stair_rect():
    xs, ys = [p[0] for p in STAIR], [p[1] for p in STAIR]
    return (min(xs) - 1.2, min(ys), max(xs) + 1.2, MIRADOR['y'] + MIRADOR['r'])


def solid_at(p, pad=CAM_PAD):
    """What a camera at p (x, y, z) would be inside: a house (rotated rectangle, up to its roof), the clock house or the lookout."""
    x, y, z = p
    for i, (cx, cy, w, d, h, rot, kind) in enumerate(HOUSES, 1):
        a = math.radians(rot)
        lx = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        ly = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        if abs(lx) < w / 2 + pad and abs(ly) < d / 2 + pad and z < ground_z(cx, cy) + h + 1.6 + pad:
            return f'house {i}'
    x0, y0, x1, y1 = clock_rect()
    if x0 - pad < x < x1 + pad and y0 - pad < y < y1 + pad and z < CLOCK['h'] + 2.4 + pad:
        return 'the clock house'
    if math.dist((x, y), (MIRADOR['x'], MIRADOR['y'])) < MIRADOR['r'] + pad and z < ground_z(MIRADOR['x'], MIRADOR['y']) + 4.0:
        return 'the lookout'
    return ''


def route_problems(step=0.25):
    """Straight segments between Journey keyframes keep clear of solids and the ground (the director's spline and the
    near plane are checked by the build at grey-box time, standard D5; this catches a route drawn through a house)."""
    bad = []
    pts = JOURNEY + [JOURNEY[0]]
    for (na, a), (nb, b) in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) / step))
        for k in range(n + 1):
            p = tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3))
            hit = solid_at(p)
            if hit:
                bad.append(f'Journey {na} to {nb} passes through {hit} near ({p[0]:.1f}, {p[1]:.1f})')
                break
            if p[2] - ground_z(p[0], p[1]) < 1.6:
                bad.append(f'Journey {na} to {nb} within 1.6 m of the ground near ({p[0]:.1f}, {p[1]:.1f})')
                break
    return bad


def checks():
    """Return a list of problems with the layout (empty when it holds together)."""
    bad = []
    if dial_fraction() < 0.10:
        bad.append(f'dial is {dial_fraction() * 100:.1f} % of picture height, want >= 10 %')
    for a, b in zip(BAYS, BAYS[1:]):
        if abs(a['x'] - b['x']) < BAY_W + 0.4:
            bad.append(f"bays {a['n']} and {b['n']} overlap")
    if any(abs(b['x'] - DOOR_X) < BAY_W for b in BAYS):
        bad.append('a bay sits in the central door')
    keep_out = [clock_rect(), PLAZA, LAKE, stair_rect(), (ARCADE['x'] - 1.0, ARCADE['y0'], ARCADE['x'] + 1.0, ARCADE['y1'])]
    bad += C.house_problems(HOUSES, FOOTPRINT, keep_out)
    bad += [f'house {i} on the foreground route' for i, h in enumerate(HOUSES, 1)
            if PROMENADE_Y - 1.5 < h[1] < PROMENADE_Y + 1.5 and h[0] > LAKE[2]]
    bad += C.sight_problems(HOUSES, 2.8, FRONT_EYE[1], CLOCK['face_y'])
    bad += C.mark_problems(MARKS)
    # the promenade loop stays on the square, clear of the fountain and the bays' portal
    for x, y in LOOP:
        if not (PLAZA[0] < x < PLAZA[2] and PLAZA[1] < y < PLAZA[3]):
            bad.append(f'loop point {x, y} leaves the square')
        if math.dist((x, y), (FOUNTAIN['x'], FOUNTAIN['y'])) < FOUNTAIN['r'] + 1.2:
            bad.append(f'loop point {x, y} too near the fountain')
    # the fountain is not in the strip between the front eye and the dial
    if abs(FOUNTAIN['x']) - FOUNTAIN['r'] < 2.8:
        bad.append('the fountain stands in front of the dial')
    # every Journey keyframe is inside the footprint, out of every house, and above the ground
    for name, p in JOURNEY:
        if not (FOOTPRINT[0] < p[0] < FOOTPRINT[2] and FOOTPRINT[1] < p[1] < FOOTPRINT[3]):
            bad.append(f'Journey keyframe {name} outside the footprint')
        if p[2] - ground_z(p[0], p[1]) < 1.6:
            bad.append(f'Journey keyframe {name} only {p[2] - ground_z(p[0], p[1]):.1f} m above the ground')
    bad += route_problems()
    return bad


def as_json():
    return {
        'footprint': FOOTPRINT, 'hill_y0': HILL_Y0, 'hill_slope': HILL_SLOPE, 'clock': CLOCK, 'hatch': HATCH,
        'daynight': DAYNIGHT, 'bays': BAYS, 'door_x': DOOR_X, 'marks': MARKS, 'loop': LOOP, 'plaza': PLAZA,
        'fountain': FOUNTAIN, 'ofrendas': OFRENDAS, 'lake': LAKE, 'dock': DOCK, 'arcade': ARCADE, 'stair': STAIR,
        'mirador': MIRADOR, 'promenade_y': PROMENADE_Y, 'houses': HOUSES, 'default_houses': DEFAULT_HOUSES,
        'front_eye': FRONT_EYE, 'front_look': FRONT_LOOK, 'journey': JOURNEY, 'cam_pad': CAM_PAD, 'dial_fraction': round(dial_fraction(), 4),
    }


if __name__ == '__main__':
    (HERE / 'layout.json').write_text(json.dumps(as_json(), indent=1, ensure_ascii=False) + '\n')
    print(f'layout.json written; dial = {dial_fraction() * 100:.1f} % of picture height from the front eye')
    problems = checks()
    for p in problems:
        print('PROBLEM:', p)
    print('layout holds together' if not problems else f'{len(problems)} problems')
