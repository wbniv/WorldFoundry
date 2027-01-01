"""Marigold Plaza: the level's layout. The numbers of record come from the plan's layout_data.py (imported,
never copied); this module adds only what the level needs on top of them: the room, the camera's look points and
timing, and the land round the village.

Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Shape and camera" and "Implementation phases" (Phase 1).
Axes are WF's: X right, Y depth (away from the front camera), Z up. Metres.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN = ROOT / 'docs/plans/2026-12-12-mexican-cuckoo-village'
COMMON = ROOT / 'wflevels/marigold_common'        # the kit both Marigold villages share
sys.path[:0] = [str(PLAN), str(COMMON)]
import layout_data as D  # noqa: E402  the plan's numbers (one source with the drawings and the checks)

LEVEL = 'mexican_cuckoo_village'

# The room holds every actor and every camera position, the review cameras included (the oblique eye is at
# (-31, -36, 30)), and the backdrop trial behind the north edge. Every actor stays inside it, parked or not
# (docs/level-design-troubleshooting.md#parked-actor-outside-room).
ROOM = (-48.0, -48.0, -6.0, 48.0, 50.0, 42.0)

ground_z = D.ground_z
FOOTPRINT = D.FOOTPRINT
HOUSES = D.HOUSES
MAX_HOUSES = len(D.HOUSES)                       # Phase 1 builds every site: the maximum (35)

# ---- the camera -------------------------------------------------------------------------------------------------------
FOV_V = 60.0
HITHER = 0.12
YON = 160.0
FRONT = (*D.FRONT_EYE, *D.FRONT_LOOK)            # eye x, y, z, look x, y, z: Still, and the hold before every show

# The plan gives the Journey's 14 eye keyframes (layout_data.JOURNEY); the grey-box adds where each one looks. The
# market street and the lookout look where the plan's review views do, so those engine captures come off the Journey.
LOOKS = {
    'front': D.FRONT_LOOK,
    'lakeshore': D.ISLAND_VIEWS['lakeshore']['look'],   # west over the water to the island
    'market street': D.REVIEW_VIEWS['market-street']['look'],   # under the west portal, across the square
    'portal corner': (2.0, 7.0, 4.0),            # the clock house's portal and dial, from its west corner
    'back lane': (6.0, 13.0, 3.0),               # along the back lane, east
    'behind the clock': (10.0, 12.0, 3.0),       # on along the back of the clock house
    'clock house east': (11.0, 4.0, 2.5),        # round the corner, down the east side toward the square
    'east lane': (8.0, -8.0, 2.0),               # along the east of the square under its strings
    'square east': (22.0, -8.0, 4.0),            # toward the portal's south end and the stair
    'portal end': (20.0, 0.0, 6.0),              # up the east hill lane
    'hill lane': (20.0, -8.0, 7.0),              # on up the lane, south, toward the lookout
    'hill turn': (4.0, -4.0, 3.0),               # turning to the square
    'lookout': D.REVIEW_VIEWS['hillside']['look'],   # the square, the promenade loop and the dial
    'fountain corner': (2.0, 0.0, 4.0),          # the square and the clock house, before the glide to the front
}
assert [name for name, _ in D.JOURNEY] == list(LOOKS), 'layout_data.JOURNEY changed: update LOOKS'
# In-between points the clearance gate needed (Yule Lads' Cove's precedent), each after the plan stop it follows. The
# plan checks straight segments between its 14 stops; the director's spline rounds every corner, and with the plan's
# stops alone it came within 0.25 m of the clock house's west wall (portal corner to back lane), 0.40 m of house 9 and
# 0.51 m of house 10 (the back lane), and 0.54 m of the east portal's south pier. These points keep the spline in the
# west alley (x -8.0 to -7.1 under the casona's eaves), along the back lane, round the clock house's north-east
# corner and west of the east portal's end. The plan's 14 stops are unchanged.
VIA = [
    ('portal corner', 'west alley', (-7.55, 5.6, 3.4), (-7.0, 14.0, 4.0)),
    ('west alley', 'west alley north', (-7.55, 10.2, 3.8), (-2.0, 12.6, 3.6)),
    ('behind the clock', 'behind the clock east', (5.8, 11.8, 4.15), (12.0, 11.8, 3.6)),
    ('clock house east', 'east side', (7.52, 9.8, 3.85), (7.6, 0.0, 2.5)),
    ('east lane', 'square east approach', (11.8, -7.2, 3.0), (22.0, -8.0, 4.0)),
]
JOURNEY_NAMES = [name for name, _ in D.JOURNEY]
JOURNEY = [(*eye, *LOOKS[name]) for name, eye in D.JOURNEY]
for _after, _name, _eye, _look in VIA:
    _i = JOURNEY_NAMES.index(_after) + 1
    JOURNEY_NAMES.insert(_i, _name)
    JOURNEY.insert(_i, (*_eye, *_look))
STOPS = [name for name, _ in D.JOURNEY]          # the plan's 14 stops, in JOURNEY_NAMES among the in-between points
assert JOURNEY[0] == FRONT
LAPS_PER_QUARTER = 4             # about four minutes a lap (HOWTO D4): (900 - hold) / 4 is 219 to 222 s
LAP_EASE = 0.08                  # the first and last 8 % of each lap slow to a stop at the front view
HOLD_HOUR, HOLD_QUARTER = 24.0, 14.0  # the show's lengths (marigold_troupe.py): the camera holds the front view through them

# The plan's four grey-box review views (layout_data.REVIEW_VIEWS), as poses. The oblique is a review camera outside
# the footprint, never used by the level's own cameras.
REVIEW = {key: (*v['eye'], *v['look']) for key, v in D.REVIEW_VIEWS.items()}
REVIEW['island'] = (*D.ISLAND_VIEWS['lakeshore']['eye'], *D.ISLAND_VIEWS['lakeshore']['look'])

# Desktop overrides, written through the debug bridge (set_mailbox), zero on the device. VIEW_MAILBOX: 0 the level's
# own camera (the Journey), 1 Still (the front view), 2 + k the k-th review view in REVIEW's order. Scratch cells sit at 600 and up (marigold_forth.CELL0), below these.
VIEW_MAILBOX = 690

# ---- the land round the village ----------------------------------------------------------------------------------------
# Outside the footprint: a far ridge with pines behind the north lanes (Phase 1's trial chose it over a gentle slope), the
# east hillside rising on to a crest, a shore to the south and the west, and the lake round those two sides.
WATER_Z = -0.05
EDGE = 48.0                                      # the land's and the water's outer edge (the room's)
NORTH = FOOTPRINT[3]


def sm(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ridge_crest(x):
    """Crest height of the ridge at x: a gentle swell between 9.5 and 14.5 m, highest north-west of the clock house,
    running down to the lake at its west end."""
    return (12.0 + 2.5 * math.cos(2 * math.pi * (x + 9.0) / 46.0)) * sm((x + 46) / 16)


def land_z(x, y):
    """The ground's height anywhere: the plan's ground_z inside the footprint, and the land above round it."""
    x0, y0, x1, y1 = FOOTPRINT
    hill = ground_z(x, y) if x <= x1 else 8.4 + 5.6 * sm((x - x1) / 12) - 15.0 * sm((x - 36) / 12)
    north = ridge_crest(x) * (sm((y - y1) / 19) - sm((y - 41) / 8)) if y > y1 else 0.0
    shore = max(sm((y0 - y - 3) / 8), sm((x0 - x - 4) / 8))
    fade = (1 - sm((y0 - y) / 11)) * (1 - 0.9 * sm((y - y1) / 26))
    z = max(hill * fade, north)
    return z - 0.9 * shore if z < 1.0 else z


PINES = []                                       # (x, y, height): on the ridge and the east crest, fixed by a seed
_rng = random.Random(20261212)
for _ in range(400):
    _x, _y = _rng.uniform(-36, 46), _rng.uniform(24, 41)
    if _rng.random() < .35:
        _x, _y = _rng.uniform(28, 37), _rng.uniform(-14, 24)
    if len(PINES) < 46 and land_z(_x, _y) > 1.2 and all(math.dist((_x, _y), q[:2]) > 2.2 for q in PINES):
        PINES.append((round(_x, 2), round(_y, 2), round(_rng.uniform(2.6, 4.6), 2)))


# ---- the sky: Codex's panorama, turned so that the volcano stands right of the clock house from the front ---------------
SKY = {'radius': 60.0, 'height': 44.0, 'horizon_v': 0.735, 'roll': 0.235}

# ---- candles, marigolds and the petal path (Phase 5) ------------------------------------------------------------------


def _candle_sites():
    """Clusters at (x, y, z): both sides of the stair, the lookout, the arcades' piers, the clock house's outer piers, and
    the island's doors and landing (from the plan's ISLAND_CANDLES)."""
    out = []
    for (x0, y0), (x1, y1) in zip(D.STAIR, D.STAIR[1:]):
        n = math.dist((x0, y0), (x1, y1))
        for side in (-1, 1):
            x, y = (x0 + x1) / 2 - side * 1.15 * (y1 - y0) / n, (y0 + y1) / 2 + side * 1.15 * (x1 - x0) / n
            out.append((x, y, ground_z(x, y)))
    M = D.MIRADOR
    out += [(M['x'] - .95, M['y'] + sy * .75, ground_z(M['x'], M['y']) + .5) for sy in (-1, 1)]
    out += [(x, y, 0.0) for x in (-12.95, 12.95) for y in (-3.4, 2.4)]
    out += [(x, 3.55, 0.0) for x in (-6.85, 6.85)]
    I, C = D.ISLAND, D.ISLAND_CANDLES
    for k in range(3):                                           # one cluster a house, in the middle of its door's four
        four = C[4 * k:4 * k + 2]
        out.append((sum(p[0] for p in four) / 2, sum(p[1] for p in four) / 2, I['mound']))
    a = math.radians(I['jetty']['angle'])
    c = I['r'] + I['jetty']['len'] - .25
    out.append((I['x'] + c * math.cos(a) - .28 * math.sin(a), I['y'] + c * math.sin(a) + .28 * math.cos(a), .15))
    return [tuple(round(v, 3) for v in p) for p in out]


CANDLES = _candle_sites()
# Marigold beds (x, y, half width, half depth): those Reduced keeps, seen from the front, and the rest.
BEDS_NEAR = [(-7.5, 3.0, .6, .45), (7.5, 3.0, .6, .45), (-11.6, 2.6, .7, .5), (11.6, 2.6, .7, .5)]
BEDS_FAR = [(-11.6, -6.6, .7, .5), (-9.0, -6.9, .7, .5), (8.4, -6.9, .7, .5), (11.5, -6.9, .7, .5), (-2.0, -7.0, .8, .5),
            (17.0, -12.9, .7, .5), (19.0, -12.3, .7, .5), (20.9, -11.5, .7, .5)]
PETALS = [D.STAIR[0], (12.9, -8.4), (11.9, -6.0), (4.0, -5.6), (-4.0, -5.4), (-8.9, -4.4), (-9.4, -2.8)]
DRIFT = ('CanoeDrift', D.BOATS[2][0])            # the canoe south of the island drifts to and fro


def dial_fraction():
    return D.dial_fraction()
