"""Yule Lads' Cove (Icelandic cuckoo clock village): the plan's layout numbers, one source for the drawings and the
checks. Metres, WF axes (X right, Y depth away from the front camera, Z up).

docs/plans/2026-12-02-icelandic-cuckoo-village.md. Run to check the layout and write layout.json:
    python3 layout_data.py
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'howto' / 'cuckoo-clock-village'))
import village_layout_checks as C   # the HOWTO's shared checks

FOOTPRINT = (-24.0, -16.0, 24.0, 20.0)          # 48 x 36
RIDGE_H = 9.0                                    # the volcanic ridge and cliff at the back, from RIDGE_Y
RIDGE_Y = 17.0

# Thirteen bays in a shallow arc: a bowl that hugs the procession lane, ends nearer the camera than the middle.
N_BAYS = 13
BAY_PITCH = 3.2
BAY_W, BAY_H = 2.4, 2.6


def bay_y(x):
    return 3.0 - 0.0105 * x * x


BAYS = [{'n': k + 1, 'x': round((k - 6) * BAY_PITCH, 2), 'y': round(bay_y((k - 6) * BAY_PITCH), 2), 'w': BAY_W, 'h': BAY_H}
        for k in range(N_BAYS)]
LANE_SETBACK = 3.2                               # the 13 marks sit this far in front of their bays
MARKS = [(b['x'], round(b['y'] - LANE_SETBACK, 2)) for b in BAYS]

# The central farmhouse: the clock gable. Its front face is at y = 5.5, behind bay 7, rising over the bank.
CLOCK = {'x': 0.0, 'y': 8.0, 'w': 9.0, 'd': 5.0, 'h': 8.2, 'face_y': 5.5, 'dial_z': 6.6, 'dial_r': 1.5}
BURROW = {'x': 3.4, 'z': 4.7}                    # the puffin hatch in the turf below and right of the dial

# Shore, jetty, stream, waterfall, headland (puffin ledge).
BEACH = (-24.0, -12.0, 24.0, -8.0)               # black basalt sand
SEA = (-24.0, -16.0, 24.0, -12.0)
JETTY = {'x': 7.5, 'y0': -14.0, 'y1': -8.0, 'w': 1.6}
BOAT = (9.6, -12.0)
FALL = {'x': 20.2, 'y': 16.8, 'w': 2.0}          # waterfall off the ridge, stream running to the cove
STREAM = [(20.2, 16.8), (19.6, 9.0), (19.9, 5.0), (18.6, 0.0), (19.6, -5.0), (20.5, -9.0)]
HEADLAND = (-24.0, -8.0, -13.0, 2.0)             # grassy, with the distant ledge of mechanical puffins
LEDGE = (-19.0, -4.0)

# 24 turf-house sites in placement order: (cx, cy, w, d, h, rotation deg, kind). The first 13 are the ones the front view
# sees; later sites go on higher terraces, the headland and the shore. Whole houses are added or removed in this order, so
# a change of count never reshuffles the rest. Kinds: farm (three-gabled turf farm), hut, shed (fish drying), church.
HOUSES = [
    (-9.8, 6.8, 4.6, 3.2, 3.4, 6, 'farm'), (9.6, 7.4, 4.6, 3.2, 3.4, -8, 'farm'),
    (-16.0, 5.6, 4.6, 3.2, 3.2, 14, 'farm'), (15.8, 5.0, 4.6, 3.2, 3.2, -13, 'farm'),
    (-6.4, 12.3, 3.4, 2.6, 3.0, -4, 'hut'), (7.2, 12.9, 4.6, 3.2, 3.6, 9, 'farm'),
    (-21.5, 4.0, 3.4, 2.6, 3.0, 24, 'hut'), (22.2, 6.0, 3.4, 2.6, 3.0, -20, 'hut'),
    (-13.0, 10.8, 4.6, 3.2, 3.6, 10, 'farm'), (13.8, 9.6, 3.4, 2.6, 3.2, -15, 'hut'),
    (-2.8, 15.0, 3.4, 2.6, 3.4, 3, 'hut'), (-18.0, 9.2, 3.4, 2.6, 3.2, 18, 'hut'),
    (17.0, 11.4, 3.4, 2.6, 3.2, -8, 'hut'),
    (-21.5, 12.8, 4.6, 3.2, 3.4, 30, 'farm'), (3.6, 15.4, 3.4, 2.6, 3.6, -5, 'hut'),
    (12.0, 14.0, 3.4, 2.6, 3.4, 12, 'hut'), (-10.0, 15.0, 4.6, 3.2, 3.4, -9, 'farm'),
    (-22.0, -2.0, 3.4, 2.6, 2.8, 38, 'hut'), (-14.5, -6.2, 3.2, 2.4, 2.6, 12, 'shed'),
    (16.6, -5.8, 3.2, 2.4, 2.6, -6, 'shed'), (-16.8, 13.8, 3.4, 2.6, 3.2, 8, 'hut'),
    (22.2, 11.0, 2.6, 2.6, 3.6, 0, 'church'), (13.5, -7.2, 3.2, 2.4, 2.6, 5, 'shed'),
    (4.8, -9.6, 3.2, 2.4, 2.6, 4, 'shed'),
]
DEFAULT_HOUSES = 13

# Front view (Still, and the hold before every show). The engine draws every view at 60 degrees vertical (91.5 across at 16:9).
FRONT_EYE = (0.0, -17.5, 8.0)
FRONT_LOOK = (0.0, 5.5, 5.0)

# Journey: a closed, level route of about four minutes (keyframes the director interpolates; the grey-box tunes them).
JOURNEY = [
    ('front', (0.0, -17.5, 8.0)),
    ('gables', (-14.0, -4.0, 4.6)),
    ('behind', (-4.0, 16.0, 12.5)),
    ('waterfall', (17.0, 0.0, 3.4)),
    ('cove', (8.0, -13.0, 1.8)),
    ('puffin headland', (-18.0, -9.0, 3.6)),
]

PUFFIN_LEDGE_BIRDS = 5


def dial_fraction():
    return C.dial_fraction(FRONT_EYE, (CLOCK['x'], CLOCK['face_y'], CLOCK['dial_z']), CLOCK['dial_r'])


def checks():
    """Return a list of problems with the layout (empty when it holds together)."""
    bad = []
    if dial_fraction() < 0.10:
        bad.append(f'dial is {dial_fraction() * 100:.1f} % of picture height, want >= 10 %')
    for a, b in zip(BAYS, BAYS[1:]):
        if math.dist((a['x'], a['y']), (b['x'], b['y'])) < BAY_W + 0.4:
            bad.append(f"bays {a['n']} and {b['n']} overlap")
    gable = (CLOCK['x'] - CLOCK['w'] / 2, CLOCK['face_y'], CLOCK['x'] + CLOCK['w'] / 2, CLOCK['face_y'] + CLOCK['d'])
    bank = (-21.0, -9.0, 21.0, 0.0)            # the bank, bays and procession lane across the middle (sheds may stand on the beach)
    bad += C.house_problems([h for h in HOUSES], FOOTPRINT, [gable])
    bad += [f'house {i} in the bank or lane' for i, h in enumerate(HOUSES, 1)
            if h[6] != 'shed' and abs(h[0]) < 21 and h[1] < bay_y(h[0]) + 2.5 and h[1] > -9]
    bad += C.sight_problems(HOUSES, 2.8, -9.0, CLOCK['face_y'])
    bad += C.mark_problems(MARKS)
    return bad


def as_json():
    return {
        'footprint': FOOTPRINT, 'bays': BAYS, 'marks': MARKS, 'clock': CLOCK, 'burrow': BURROW, 'beach': BEACH,
        'sea': SEA, 'jetty': JETTY, 'boat': BOAT, 'fall': FALL, 'stream': STREAM, 'headland': HEADLAND, 'ledge': LEDGE,
        'houses': HOUSES, 'default_houses': DEFAULT_HOUSES, 'front_eye': FRONT_EYE, 'front_look': FRONT_LOOK,
        'journey': JOURNEY, 'ridge_h': RIDGE_H, 'ridge_y': RIDGE_Y,
    }


if __name__ == '__main__':
    (HERE / 'layout.json').write_text(json.dumps(as_json(), indent=1) + '\n')
    print(f'layout.json written; dial = {dial_fraction() * 100:.1f} % of picture height from the front eye')
    problems = checks()
    for p in problems:
        print('PROBLEM:', p)
    print('layout holds together' if not problems else f'{len(problems)} problems')
