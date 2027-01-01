"""Marigold Plaza grey-box: the level's layout. The numbers of record come from the plan's layout_data.py (imported,
never copied); this module adds only what the level needs on top of them: the room, the camera's look points and
timing, and the Phase 1 backdrop trial.

Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Shape and camera" and "Implementation phases" (Phase 1).
Axes are WF's: X right, Y depth (away from the front camera), Z up. Metres.
"""
from __future__ import annotations

import math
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
    'lakeshore': (-14.0, -2.0, 1.5),             # along the shore to the dock and the west frontage (Phase 0's lake view)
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
    ('clock house east', 'east side', (7.45, 9.8, 3.85), (7.6, 0.0, 2.5)),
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

# Desktop overrides, written through the debug bridge (set_mailbox), zero on the device. VIEW_MAILBOX: 0 the level's
# own camera (the Journey), 1 Still (the front view), 2 + k the k-th review view in REVIEW's order. BACKDROP_MAILBOX:
# the index into BACKDROPS (below). Scratch cells sit at 600 and up (marigold_forth.CELL0), below these.
# NUMERALS_MAILBOX: 0 Roman (the default), 1 Arabic 24-hour, as the Numerals setting will have them (Phase 6).
VIEW_MAILBOX, BACKDROP_MAILBOX, NUMERALS_MAILBOX = 690, 691, 692

# ---- the Phase 1 backdrop trial (a note for Will, not a decision) -----------------------------------------------------
# The held view lost the painting's hillside behind the clock house when the hillside moved east (question 13). Two
# stand-ins are built behind the north edge, both outside the footprint so no house moves, and both hidden by default:
#   ridge  a low far ridge: a flat apron from the north edge, then a crest at y = RIDGE_Y, 9.5 to 14.5 m high
#   slope  a gentle slope rising from the north edge at SLOPE_GRADE, meeting the east hillside
# BACKDROP_MAILBOX picks one (desktop captures); the level's default is 'none', the layout of record.
BACKDROPS = ('none', 'ridge', 'slope')
BACKDROP_CELLS = {'ridge': 720, 'slope': 721}    # visibility mailboxes the director writes
RIDGE_Y, RIDGE_FOOT_Y, RIDGE_BACK_Y = 40.0, 30.0, 49.0
RIDGE_X = (-47.0, 47.0)
SLOPE_GRADE = 0.3                                # 0.3 m a metre: 8.1 m high at the room's north edge
SLOPE_X = (-47.0, D.FOOTPRINT[2])
NORTH = D.FOOTPRINT[3]                           # y = 22: the footprint's north edge


def ridge_crest(x):
    """Crest height of the ridge at x: a gentle swell between 9.5 and 14.5 m, highest north-west of the clock house."""
    return 12.0 + 2.5 * math.cos(2 * math.pi * (x + 9.0) / 46.0)


def slope_z(x, y):
    """The slope's height: rising north from the footprint's edge, and never below the east hillside's plane."""
    return max(SLOPE_GRADE * (y - NORTH), (x - D.HILL_X0) * D.HILL_SLOPE, 0.0)


def dial_fraction():
    return D.dial_fraction()
