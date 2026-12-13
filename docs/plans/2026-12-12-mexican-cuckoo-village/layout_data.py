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
# The hillside is east of the square (Will, 2026-12-12, open question 13: the alternative): it rises from x = 18 at
# 1.2 m a metre, to 8.4 m at the east edge, with the candle stair climbing from the fountain corner to a lookout above
# the east frontage, which sees the square, the promenade and the dial. The first proposal (the hillside behind the
# clock house, from y = 12) is kept only as the Phase 0 comparison variant, BEHIND below.
HILL_X0, HILL_SLOPE = 18.0, 1.2


def ground_z(x, y):
    return max(0.0, (x - HILL_X0) * HILL_SLOPE)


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
# The square's side frontages are deliberate rows (Will, 2026-12-12: "some places rows are appropriate"): a Mexican plaza
# is framed by portales, a continuous arcade in front of a row of shops, as round Plaza Vasco de Quiroga in Pátzcuaro.
# Each frontage is three tiendas sharing one portal of stone piers. Everything else stays scattered. The checks' row
# test measures rows across the view (one y), so these rows along y pass it unchanged and rows_max keeps its default.
PORTALS = [{'side': 'west', 'x': -13.4, 'y0': -5.0, 'y1': 6.6}, {'side': 'east', 'x': 13.4, 'y0': -6.4, 'y1': 5.0}]
FRONTAGE_W = [(-15.6, y) for y in (0.8, 4.7, -3.1)]     # placement order: middle, north, south
FRONTAGE_E = [(15.8, y) for y in (-0.7, -4.6, 3.2)]
STAIR = [(16.6, -11.4), (18.6, -10.6), (20.4, -9.8), (21.9, -9.0)]   # the candle-lined stair up the east hillside
MIRADOR = {'x': 23.2, 'y': -6.9, 'r': 1.4}       # a lookout and bandstand at the top of the stair, above the east frontage
# The comparison variant (Phase 0, question 13): the first proposal's hillside behind the clock house. The Phase 0
# spike levels and their cast1 probe were built from it (wflevels/mexican_cuckoo_village/spikes/scene.py, MCV_LAYOUT).
BEHIND = {'hill_y0': 12.0, 'hill_slope': 1.0,
          'stair': [(8.6, 11.6), (9.0, 14.0), (8.4, 16.4), (9.4, 18.6), (10.0, 20.2)],
          'mirador': {'x': 11.2, 'y': 20.4, 'r': 1.7}, 'lookout_eye': (13.6, 19.2, 12.2)}


def ground_z_behind(x, y):
    return max(0.0, (y - BEHIND['hill_y0']) * BEHIND['hill_slope'])
# Papel picado: cloth on strings, built the way Cloudgate Gompa builds its prayer flags (docs/investigations/
# 2026-12-02-prayer-flag-spike.md; docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md): one coarse mesh per string
# (each flag 1 x 2 quads, a pennant one triangle), one actor and one fin-deform call per string, never an actor per flag.
# The deformer bends in the mesh's local Y, so each string is authored along its local X and the actor turned to the
# string's heading. Over the square the strings run front to back along its sides, never across the strip between the
# front eye and the dial (D3); one hangs along the portal roof edge, under the dial. Strings across the market street
# and the back lane were tried and dropped: string_problems() found them running through the frontage tiendas, a patio
# house and the Journey. (name, end a, end b, sag, kind, set)
# set: 'all' all year; 'fiesta' all year except the Independence window, when 'independence' (pennants) replaces it.
PAPEL_PICADO = [
    ('PapelW1', (-8.0, -7.2, 5.0), (-8.0, 3.0, 5.0), .5, 'cloth', 'all'),
    ('PapelE1', (8.0, 3.0, 5.0), (8.0, -7.2, 5.0), .5, 'cloth', 'all'),
    ('PapelW2', (-11.0, -7.2, 5.4), (-11.0, 3.0, 5.4), .5, 'cloth', 'fiesta'),
    ('PapelE2', (11.0, 3.0, 5.4), (11.0, -7.2, 5.4), .5, 'cloth', 'fiesta'),
    ('BuntingW', (-11.0, -7.2, 5.4), (-11.0, 3.0, 5.4), .5, 'pennant', 'independence'),
    ('BuntingE', (11.0, 3.0, 5.4), (11.0, -7.2, 5.4), .5, 'pennant', 'independence'),
    ('PapelPortal', (-6.3, 3.6, 4.9), (6.3, 3.6, 4.9), .3, 'cloth', 'all'),
]
# Flags: papel picado 0.36 x 0.45 m, pennants 0.30 x 0.36 m; widths and heights +-6 %, lean +-3 deg, each gap 4 % to 30 %
# of the narrower flag (Gompa's jitter, with the 30 % Will authorised for its baked spacing), all seeded. A string carries
# round(length / (width x 1.17)) flags (1.17: the flag plus the mean gap). FLUTTER: how far a tip may swing (the
# deformer's amplitude is clamped at 0.25).
FLAG_SIZE = {'cloth': (.36, .45), 'pennant': (.30, .36)}
FLUTTER = .25
STRING_SEED = 20261212


def string_length(a, b):
    return math.dist(a, b)


def flag_count(a, b, kind):
    return max(3, round(string_length(a, b) / (FLAG_SIZE[kind][0] * 1.17)))


PROMENADE_Y = -12.5                              # foreground route: no houses in front of this line between the lake and x = 25

# 35 house sites in placement order (no fixed count: this is what the footprint holds with the square, lanes, stair
# and Journey clear and the foreground under the front view empty; judged by the grey-box at maximum settings): (cx, cy, w, d, h, rotation deg, kind). The first twelve are the ones the front view
# sees round the square (the two clock-side casonas and the six frontage tiendas first; the first 12 frame the front view); later sites climb the hillside,
# fill the back streets and reach the corners.
# Whole houses are added or removed in this order, so a change of count never reshuffles the rest.
# Kinds: casa (one-storey plaster house), casona (two storeys, balcony), tienda (shop with its own portal), patio (courtyard house).
HOUSES = [
    (-10.8, 6.6, 4.4, 3.4, 4.6, 4, 'casona'), (10.6, 6.9, 4.4, 3.4, 4.8, -6, 'casona'),
    (*FRONTAGE_W[0], 3.6, 3.0, 3.6, 90, 'tienda'), (*FRONTAGE_E[0], 3.6, 3.0, 3.6, -90, 'tienda'),
    (*FRONTAGE_W[1], 3.6, 3.0, 3.8, 90, 'tienda'), (*FRONTAGE_E[1], 3.6, 3.0, 3.4, -90, 'tienda'),
    (*FRONTAGE_W[2], 3.6, 3.0, 3.4, 90, 'tienda'), (*FRONTAGE_E[2], 3.6, 3.0, 3.8, -90, 'tienda'),
    (-4.6, 14.8, 4.4, 3.4, 4.4, 3, 'casona'), (4.2, 14.2, 3.6, 3.0, 3.4, -5, 'casa'),
    (-11.2, 11.7, 4.8, 4.0, 3.6, 9, 'patio'), (14.8, 10.4, 3.6, 3.0, 3.2, -14, 'casa'),
    (-20.8, 1.0, 4.8, 4.0, 3.4, 84, 'patio'), (22.4, -3.6, 3.6, 3.0, 3.2, -90, 'casa'),
    (-17.4, 9.2, 3.6, 3.0, 3.4, 22, 'casa'), (1.2, 17.6, 3.6, 3.0, 3.4, 2, 'casa'),
    (-8.2, 17.4, 3.6, 3.0, 3.6, -7, 'casa'), (16.6, 16.0, 4.4, 3.4, 4.0, -18, 'casona'),
    (-22.0, 7.4, 3.6, 3.0, 3.2, 63, 'casa'), (22.6, 3.8, 4.0, 3.0, 3.4, -80, 'casa'),
    (-14.8, 16.0, 4.8, 4.0, 3.4, 15, 'patio'), (21.6, 11.4, 3.6, 3.0, 3.2, -35, 'casa'),
    (-3.6, 20.4, 3.6, 3.0, 3.2, 5, 'casa'), (18.4, -15.0, 4.8, 4.0, 3.4, -12, 'patio'),
    (-22.1, 13.0, 4.8, 4.0, 3.4, 61, 'patio'), (-19.9, 19.9, 4.4, 3.4, 4.2, -63, 'casona'),
    (18.5, 7.9, 3.6, 3.0, 3.2, -82, 'casa'), (23.5, 0.0, 3.2, 2.8, 3.0, 66, 'casa'),
    (4.8, 21.4, 3.6, 3.0, 3.2, 16, 'casa'), (23.2, 19.1, 3.6, 3.0, 3.2, -103, 'casa'),
    (22.8, 15.2, 3.2, 2.8, 3.0, 35, 'casa'), (-9.9, 21.5, 3.2, 2.8, 3.0, 34, 'casa'),
    (-23.5, -3.5, 3.2, 2.8, 3.0, 97, 'casa'), (22.8, -16.4, 3.6, 3.0, 3.2, -35, 'casa'),
    (12.8, 14.5, 3.2, 2.8, 3.0, 78, 'casa'),
]
DEFAULT_HOUSES = 18                               # about half; the maximum is every site, len(HOUSES)

# Front view (Still, and the hold before every show). The engine draws every view at 60 degrees vertical (91.5 across at 16:9).
FRONT_EYE = (0.0, -15.5, 6.0)
FRONT_LOOK = (0.0, 6.0, 6.4)

# Journey: a closed route of about four minutes: a foreground route through the districts and round the back of the clock
# house, down its east side and across the east of the square, then the separate hillside path: up the east hill lane to
# the lookout over the square and down past the candle stair to the fountain corner. Keyframes the director
# interpolates; the grey-box tunes them (Phase 1).
JOURNEY = [
    ('front', FRONT_EYE),
    ('lakeshore', (-11.5, -11.0, 2.4)),
    ('market street', (-11.0, 0.5, 3.0)),
    ('portal corner', (-7.5, 3.3, 3.2)),
    ('back lane', (-7.5, 11.8, 4.0)),
    ('behind the clock', (0.4, 11.8, 4.4)),
    ('clock house east', (7.6, 11.8, 4.0)),
    ('east lane', (7.3, 3.4, 3.4)),
    ('square east', (13.4, -7.4, 3.0)),
    ('portal end', (18.3, -7.6, 3.4)),
    ('hill lane', (20.0, -1.5, 5.8)),
    ('hill turn', (20.0, -5.5, 5.8)),
    ('lookout', (21.4, -8.6, 9.1)),
    ('fountain corner', (12.5, -11.2, 3.6)),
]
# Review cameras for the plan's 3D grey-box and wireframe pages (Will, 2026-12-12: 2 to 4 angles at maximum settings, each
# answering a different question). The performance view and the two keyframes are the level's own cameras; the oblique is
# a review camera outside the footprint, never used by the level.
REVIEW_VIEWS = {
    'performance': {'title': 'the held performance view (Still)', 'eye': FRONT_EYE, 'look': FRONT_LOOK, 'wire': True,
                    'check': 'Check: the dial at least 10 % of frame height, the hatch, the four arches and the promenade loop all clear.'},
    'market-street': {'title': 'Journey keyframe: market street', 'eye': (-11.0, 0.5, 3.0), 'look': (10.0, -2.5, 2.4), 'wire': False,
                      'check': 'Check: the west portal frontage reads as a continuous arcade, the square and fountain beyond, nothing at the near plane.'},
    'oblique': {'title': 'high oblique of the whole footprint', 'eye': (-31.0, -36.0, 30.0), 'look': (0.0, 3.0, 1.0), 'wire': True,
                'check': 'Check: every house at the maximum count, scattered, the frontages, stair and lookout, no gaps at the footprint edge.'},
    'hillside': {'title': 'Journey keyframe: the lookout on the east hillside', 'eye': (21.4, -8.6, 9.1), 'look': (-1.0, -2.0, 2.0), 'wire': False,
                 'check': 'Check: the square, the promenade loop and the dial from the lookout above the east frontage (question 13, decided: the hillside east of the square).'},
}
CAM_PAD = 0.6                                    # clearance the straight segments keep from every house, the clock house and the lookout

def dial_fraction():
    return C.dial_fraction(FRONT_EYE, (CLOCK['x'], CLOCK['face_y'], CLOCK['dial_z']), CLOCK['dial_r'])


def clock_rect():
    return (CLOCK['x'] - CLOCK['w'] / 2, CLOCK['portal_y0'], CLOCK['x'] + CLOCK['w'] / 2, CLOCK['y'] + CLOCK['d'] / 2)


def stair_rects():
    """Keep-out rectangles for the stair (2 m wide, one a flight) and the lookout's circle."""
    out = [(min(a[0], b[0]) - 1.2, min(a[1], b[1]) - 1.2, max(a[0], b[0]) + 1.2, max(a[1], b[1]) + 1.2)
           for a, b in zip(STAIR, STAIR[1:])]
    M = MIRADOR
    return out + [(M['x'] - M['r'], M['y'] - M['r'], M['x'] + M['r'], M['y'] + M['r'])]


def stair_rect():
    """The stair (2 m wide) and the lookout's circle, as one bounding rectangle."""
    xs, ys, M = [p[0] for p in STAIR], [p[1] for p in STAIR], MIRADOR
    return (min(min(xs) - 1.2, M['x'] - M['r']), min(min(ys) - 1.2, M['y'] - M['r']),
            max(max(xs) + 1.2, M['x'] + M['r']), max(max(ys) + 1.2, M['y'] + M['r']))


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


def string_problems(step=0.2):
    """Gompa's portal-clearance lesson (2026-12-05 review, item 4), as a check: each string's flags, hanging their height
    plus FLUTTER below the cord, clear every house, the clock house and the lookout between the anchors; clear the
    Journey camera's straight segments by CAM_PAD; and keep 0.3 m over the performers' heads (2.6 m) above the square."""
    bad = []
    route = JOURNEY + [JOURNEY[0]]
    for name, a, b, sag, kind, _set in PAPEL_PICADO:
        drop = FLAG_SIZE[kind][1] + FLUTTER
        n = max(2, int(string_length(a, b) / step))
        for k in range(n + 1):
            u = k / n
            p = [a[i] + (b[i] - a[i]) * u for i in range(3)]
            p[2] -= sag * 4 * u * (1 - u)
            low = (p[0], p[1], p[2] - drop)
            if .04 < u < .96:
                hit = solid_at(tuple(p), pad=0) or solid_at(low, pad=0)
                if hit:
                    bad.append(f'{name} runs through {hit} near ({p[0]:.1f}, {p[1]:.1f})')
                    break
            if PLAZA[0] < p[0] < PLAZA[2] and PLAZA[1] < p[1] < PLAZA[3] and low[2] < 2.6 + .3:
                bad.append(f'{name} hangs to {low[2]:.1f} m over the square, into the performers')
                break
            for (na, ca), (nb, cb) in zip(route, route[1:]):
                m = max(1, int(math.dist(ca, cb) / .25))
                if any(math.dist((ca[0] + (cb[0] - ca[0]) * j / m, ca[1] + (cb[1] - ca[1]) * j / m), p[:2]) < CAM_PAD and
                       low[2] - CAM_PAD < ca[2] + (cb[2] - ca[2]) * j / m < p[2] + CAM_PAD for j in range(m + 1)):
                    bad.append(f'{name} is in the Journey from {na} to {nb}')
                    break
            else:
                continue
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
    keep_out = [clock_rect(), PLAZA, LAKE] + stair_rects() + [(q['x'] - 0.4, q['y0'], q['x'] + 0.4, q['y1']) for q in PORTALS]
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
    bad += string_problems()
    return bad


def as_json():
    return {
        'footprint': FOOTPRINT, 'hill_x0': HILL_X0, 'hill_slope': HILL_SLOPE, 'clock': CLOCK, 'hatch': HATCH,
        'daynight': DAYNIGHT, 'bays': BAYS, 'door_x': DOOR_X, 'marks': MARKS, 'loop': LOOP, 'plaza': PLAZA,
        'fountain': FOUNTAIN, 'ofrendas': OFRENDAS, 'lake': LAKE, 'dock': DOCK, 'portals': PORTALS, 'stair': STAIR,
        'mirador': MIRADOR, 'promenade_y': PROMENADE_Y, 'papel_picado': PAPEL_PICADO, 'flag_size': FLAG_SIZE,
        'flag_counts': {s_[0]: flag_count(s_[1], s_[2], s_[4]) for s_ in PAPEL_PICADO}, 'houses': HOUSES, 'default_houses': DEFAULT_HOUSES,
        'front_eye': FRONT_EYE, 'front_look': FRONT_LOOK, 'journey': JOURNEY, 'cam_pad': CAM_PAD, 'review_views': REVIEW_VIEWS, 'dial_fraction': round(dial_fraction(), 4),
    }


if __name__ == '__main__':
    (HERE / 'layout.json').write_text(json.dumps(as_json(), indent=1, ensure_ascii=False) + '\n')
    print(f'layout.json written; dial = {dial_fraction() * 100:.1f} % of picture height from the front eye')
    problems = checks()
    for p in problems:
        print('PROBLEM:', p)
    print('layout holds together' if not problems else f'{len(problems)} problems')
