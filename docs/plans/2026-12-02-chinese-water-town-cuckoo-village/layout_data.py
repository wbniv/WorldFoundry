"""Lantern Bridge (Chinese water-town cuckoo clock): the plan's layout numbers, one source for the drawings, the live 3D
mockups and the Codex concept prompts. Metres, WF axes (X right, Y depth away from the front camera, Z up).

docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md. Run to write layout.json beside itself:
    python3 layout_data.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

FOOTPRINT = (-24.0, -16.0, 24.0, 18.0)          # 48 x 34

CANAL = {'y0': -12.0, 'y1': -6.0, 'water_z': -1.2}           # the foreground canal, full width
BASIN = (10.5, -12.0, 24.0, -1.5)                            # it broadens at the right: willow and boat landing
QUAY_Z = 0.0                                                 # far bank, square and lanes
NEAR_BANK = (-24.0, -16.0, 24.0, -12.0)                      # the walk on the camera side

SQUARE = (-10.0, -6.0, 10.0, 6.0)                            # the clear waterfront performance square
CLOCK = {'x': 0.0, 'y': 8.5, 'w': 8.0, 'd': 5.0, 'h': 10.5, 'dial_z': 8.2, 'dial_r': 1.4}

# The four performance units' bays in the back wall of the square (y = 6), left to right. Each is a recessed opening
# the unit stands in between shows; the dragon folds along a long low bay under the dial.
BAYS = [
    {'unit': 'lion_left',  'label': 'Lion (left)',   'x': -8.0, 'w': 2.6, 'h': 2.8},
    {'unit': 'pearl',      'label': 'Pearl bearer',  'x': -4.6, 'w': 1.8, 'h': 2.8},
    {'unit': 'dragon',     'label': 'Dragon team',   'x': 0.0,  'w': 6.0, 'h': 2.4},
    {'unit': 'drummer',    'label': 'Drummer',       'x': 4.6,  'w': 1.8, 'h': 2.8},
    {'unit': 'lion_right', 'label': 'Lion (right)',  'x': 8.0,  'w': 2.6, 'h': 2.8},
]
BAY_Y = 6.0

CARP_HATCH = {'x': 7.0, 'y': -3.5, 'w': 2.2, 'd': 2.2}       # a small stone-rimmed pool with lids, front right of the square

BRIDGE = {'x': -8.5, 'y0': -13.0, 'y1': -5.0, 'w': 3.4, 'arch_h': 3.0}   # at the square's left corner, in the front view
WILLOW = (12.8, -3.6)
LANDING = (16.0, -7.0)

# Houses: white walls, dark tile roofs with upturned ends. (cx, cy, w, d, h) around the square, none in front of it.
HOUSES = [
    (-20.5, -2.0, 6.0, 5.0, 4.6), (-20.0, 5.0, 7.0, 5.5, 5.2), (-19.5, 12.5, 7.5, 6.0, 4.8),
    (-13.5, 1.0, 5.0, 6.0, 4.4), (-13.0, 9.0, 5.5, 5.0, 5.6), (-12.0, 15.5, 6.0, 5.0, 4.6),
    (-7.0, 12.0, 6.0, 6.0, 5.0), (7.0, 12.0, 6.0, 6.0, 5.0),
    (12.5, 1.5, 5.0, 6.0, 4.6), (13.0, 9.0, 5.5, 5.0, 5.4), (12.0, 15.5, 6.0, 5.0, 4.8),
    (19.5, 5.0, 7.0, 6.0, 5.0), (20.0, 12.5, 7.0, 6.0, 4.6),
    (0.0, 15.5, 7.0, 4.0, 4.4),
]

# Front view (Still, and the hold before every show). The engine draws every view at 60 degrees vertical (91.5 across
# at 16:9); the dial (2.8 m) fills >= 10 % of the picture height only within 24 m. From the near bank, 23 m. Anything
# 8 m in front of the eye is in frame only within about 8 m of centre, which places the bridge, willow and landing.
FRONT_EYE = (0.0, -17.0, 8.5)
FRONT_LOOK = (0.0, 1.0, 2.6)

# Journey: a closed, level route of about four minutes (keyframes the director interpolates; grey-box tunes them).
JOURNEY = [
    ('front', (0.0, -17.0, 8.5)),
    ('bridge', (-8.5, -9.0, 5.8)),
    ('lane', (-16.5, 8.5, 3.2)),
    ('roofs', (0.0, 24.0, 15.0)),
    ('willow', (17.5, -2.0, 3.5)),
    ('canal', (6.0, -14.5, 1.6)),
]

# The hour show (plan "Cast and show"): marks on the square.
LION_MARKS = [(-7.0, 0.5), (7.0, 0.5)]
DRUMMER_MARK = (4.6, 3.6)
DRAGON_PATH = [(-6.0, 3.0), (-3.0, -1.5), (0.0, 2.5), (3.0, -1.5), (6.0, 2.0)]   # a shallow S the pearl leads
DRAGON_SEGMENTS = 5
DRAGON_POLE = 1.6


def as_json():
    return {
        'footprint': FOOTPRINT, 'canal': CANAL, 'basin': BASIN, 'near_bank': NEAR_BANK, 'square': SQUARE, 'clock': CLOCK,
        'bays': BAYS, 'bay_y': BAY_Y, 'carp_hatch': CARP_HATCH, 'bridge': BRIDGE, 'willow': WILLOW, 'landing': LANDING,
        'houses': HOUSES, 'front_eye': FRONT_EYE, 'front_look': FRONT_LOOK, 'journey': JOURNEY,
        'lion_marks': LION_MARKS, 'drummer_mark': DRUMMER_MARK, 'dragon_path': DRAGON_PATH,
        'dragon_segments': DRAGON_SEGMENTS, 'dragon_pole': DRAGON_POLE,
    }


def dial_fraction():
    """The dial's share of the picture height from the front eye (60 degrees vertical)."""
    d = math.dist(FRONT_EYE, (CLOCK['x'], CLOCK['y'] - CLOCK['d'] / 2, CLOCK['dial_z']))
    return 2 * CLOCK['dial_r'] / (2 * d * math.tan(math.radians(30)))


if __name__ == '__main__':
    (HERE / 'layout.json').write_text(json.dumps(as_json(), indent=1) + '\n')
    print(f'layout.json written; dial = {dial_fraction() * 100:.1f} % of picture height from the front eye')
