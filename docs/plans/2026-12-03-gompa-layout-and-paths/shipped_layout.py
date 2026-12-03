# The shipped layout.py of 2026-12-03 (commit 37050e85e), frozen for the mockup's "shipped layout" comparison.
"""Cloudgate Gompa: every number of the place in one module (metres, WF axes: X right, Y away from the front
camera, Z up). timeline.py, director.py, town.py and generate.py all read it.

Plan: docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md.
"""
import math

CLOUD_Z = 2.0

# Rock, as stacked boxes (x0, y0, x1, y1, z0, z1, colour). The village terraces climb on the left, the cliff on
# the right carries the monastery.
ROCK = [
    (-12, -6, 22, 22, -4, 6, 'rock'), (-9, -2.4, 20, 22, 6, 11, 'rockdark'), (-6, 0, 18, 22, 11, 15.2, 'rock'),
    (-0.3, -0.4, 19.5, 22, 15.2, 17.7, 'rockdark'),
    (-32, -6, -12, 16, -4, 5, 'earth'), (-26, 0, -12, 18, 5, 7.4, 'earth'), (-18, -5, -8.5, 18, 7.4, 10.8, 'earth'),
    (14, -3, 26, 18, -4, 12.6, 'rockdark'),          # the shoulder the bridge leaves from
    (36, -2, 50, 16, -4, 12.6, 'rock'), (38, 0, 49, 14, 12.6, 16, 'rockdark'),  # the far cliff
]
SNOWCAPS = [(38.5, 0.5, 48.5, 13.5, 16, 17.0), (-9, -2, 4, 22, 11, 11.2)]
TERRACE_TOPS = [(-32, -6, -12, 16, 5.0), (-26, 0, -12, 18, 7.4), (-18, -5, -8.5, 18, 10.8)]

# The switchback stair: three flights of 8 steps (rise 0.3, tread 0.45) joined by landings.
STAIR_BASE = 6.0
FLIGHTS = [  # x from, x to, y0, y1, z start
    (-8.5, -4.9, -3.6, -2.0, 10.8), (-4.9, -8.5, -2.0, -0.4, 13.2), (-8.5, -4.9, -0.4, 1.2, 15.6)]
LANDINGS = [(-4.9, -3.1, -3.6, -0.4, 13.2), (-10.3, -8.5, -2.0, 1.2, 15.6), (-4.9, -0.3, -0.4, 1.2, 18.0)]

# The courtyard, the hall and the gate tower with the dial.
COURT = (-0.3, -0.4, 19.5, 11.0)
COURT_Z = 18.0
DANCE_C = (7.0, 5.0)
HALL = (-0.3, 11.0, 15.0, 19.0)
TOWER = (2.6, 11.4, 11.4, 17.0)
DIAL = {'x': 7.0, 'y': 11.34, 'z': 29.0, 'r': 3.0}
DOOR = (6.7, 12.0)             # dancers and the drummer wait inside the hall wall and step out of the doorway; the leaves swing open first
DOOR_LEAVES = {'DoorL': (5.65, 10.9, 1), 'DoorR': (7.75, 10.9, -1)}   # hinge x, y, which way the closed leaf extends
DOOR_W, DOOR_H = 1.05, 2.6
STABLE = (14.0, 2.0, 19.2, 9.0)
YAK_STABLE = (17.0, 5.5)
YAK_HEAD_DX, YAK_HEAD_DZ = -1.105, 1.495      # the stable yak's head pivot from its body (heading 0.75, scale 1.3)

HORNS = {'HornL': (3.0, 10.2, 26.3, -1), 'HornR': (11.0, 10.2, 26.3, 1)}   # base x, y, z, which way it points
HORN_LEN, HORN_REST, HORN_OUT = 5.2, .55, 1.0

HOUSES = [  # centre x, y, width, depth, wall height, terrace top
    (-28, -1, 4.2, 3.6, 3.0, 5.0), (-23, 5, 4.2, 3.6, 3.2, 5.0), (-28, 8, 4.0, 3.4, 3.0, 5.0), (-17, 10, 3.8, 3.4, 3.0, 5.0),
    (-22, 6.5, 3.8, 3.4, 3.0, 7.4), (-16, 12, 3.8, 3.4, 3.0, 7.4),
    (-13.5, 8, 3.6, 3.2, 3.0, 10.8), (-13.5, 0, 3.6, 3.2, 3.0, 10.8), (-16, 14, 3.6, 3.2, 3.0, 10.8),
]
LIT_GROUPS = 4

# Yaks on the terraces: (body x, y, terrace top, heading in revolutions, scale)
HERD = [(-27, 12, 5.0, 0.05, 1.0), (-20, 0, 5.0, 0.30, .95), (-24, 11, 7.4, 0.55, 1.0), (-15, 3, 7.4, 0.9, .6),
        (-12, 15, 10.8, 0.15, .7)]
CLOUDS = [(-10, -12, 3.2, 20), (26, -8, 4.0, 15), (6, -18, 2.6, 26)]
YAK_CALL_FIRST, YAK_CALL_GAP, YAK_CALL_LEN = 1.0, 1.4, .8

DANCERS = 6
SNOW_GROUPS = 8
SNOW_TOP, SNOW_FALL = 36.0, 40.0
# The prayer-wheel bases sit on the upper stair landing (x -4.9..-.3,
# y -.4..1.2, z 18), alongside the walking route.
STAIR_WHEELS = [(-4.5 + .75 * i, .7, 18.0) for i in range(5)]
# A longer row along the supported edge of the courtyard, as on monastery
# circumambulation routes. Keep it below the performers' sightline.
COURT_WHEELS = [(.25 + .75 * i, -.05, COURT_Z) for i in range(25)]
WHEELS = STAIR_WHEELS + COURT_WHEELS

# Flags: (x0, y0, z0, x1, y1, z1, sag); flags hang from the cord.
STRINGS = [(2.6, 12.6, 35.2, -17.0, 6.0, 12.0, 1.6), (11.4, 12.6, 35.2, 26.0, 8.0, 20.0, 1.6),
           (-0.3, 11.0, 24.6, -13.0, 4.0, 11.5, 1.2), (15.0, 11.0, 24.6, 30.0, 7.0, 14.4, 1.2),
           (0.0, 10.7, 23.0, 19.5, 10.7, 23.0, .6), (26.0, 6.0, 16.0, 49.0, 6.0, 20.2, 1.2)]
FLAG_PITCH, FLAG_W, FLAG_H = .60, .52, .56
FLAG_COLOURS = ('flagblue', 'flagwhite', 'flagred', 'flaggreen', 'flagyellow')

# Camera: the front view (the performance view and the Still view) and the Journey, a closed route.
FRONT = (7.0, -34.0, 12.0, 7.0, 11.0, 22.0)
# The hour call: the camera pushes in on the stable yak (it stands at x 13.8 after stepping out) while it calls.
YAK_SHOT = (10.0, -4.5, 25.4, 12.8, 5.5, 19.3)
# ... and lands on a closer, low three-quarter view of the head, horns, ruff and bell for the first calls.
YAK_CLOSE = (11.9, 9.2, 20.4, 12.6, 5.5, 19.4)
SHOTS = {15: (7.0, -9.0, 22.5, 7.0, 11.0, 26.0), 30: (7.0, -7.5, 22.0, 7.0, 7.0, 23.0),
         45: (7.0, -8.0, 21.5, 7.0, 6.0, 22.0)}
JOURNEY = [
    FRONT,
    (-24.0, -14.0, 11.0, -15.0, 6.0, 9.0),
    (-14.0, -10.0, 17.0, -2.0, 3.0, 16.0),
    (-14.0, 26.0, 33.0, 6.0, 8.0, 24.0),
    (34.0, 26.0, 31.0, 30.0, 6.0, 14.0),
    (34.0, -12.0, 17.0, 28.0, 6.0, 13.0),
    (22.0, -16.0, 14.0, 7.0, 11.0, 18.0),
]
LAPS_PER_QUARTER = 3
LAP_EASE = .08
HOLD_HOUR, HOLD_QUARTER = 26.0, 10.0
SHOT_LEAD, SHOT_RELEASE = 20.0, 8.0

DAWN, DUSK = 19800.0, 63000.0
LIGHTS = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .05, 0.)),
          ('Ambient', (.30, .32, .42), (.62, .62, .60), (.05, .02, 0.)))
LIT_CELL0 = 200
DANCER_CELL, SOLO_CELL, DRUM_CELL, SNOW_CELL0 = 230, 231, 232, 240
SKY_CELLS = (284, 285, 286)


def dial_fraction():
    eye = FRONT[:3]
    d = math.dist(eye, (DIAL['x'], DIAL['y'], DIAL['z']))
    return 2 * DIAL['r'] / (2 * d * math.tan(math.radians(30)))


# ---- the second pass: things that walk, fly, drift and light up ---------------------------------------------------
# Cells 204 to 229 are the visibility cells of the new movers.
CARAVAN_CELL, PACK_CELL, VILLAGER_CELL0, VULTURE_CELL, SMOKE_CELL, DIALLIT_CELL, LAMP_CELL0 = 204, 205, 206, 208, 209, 210, 211
SPLASH_CELL = 214

# The bridge: its centre, so the whole deck can dip and sway as an actor about it.
BRIDGE = {'x0': 26.0, 'x1': 36.0, 'y': 6.0, 'z': 12.6, 'sag': 1.0}
CARAVAN_YAKS = 3
CARAVAN_GAP = 2.6                 # metres between yaks
CARAVAN_X0, CARAVAN_X1 = 21.5, 38.0   # from the shoulder to the far rock face

# The stair path for the pack yak and the villagers (x, y, z of the feet), up from the terrace to the courtyard.
STAIR_PATH = [(-11.0, -2.8, 10.8), (-8.5, -2.8, 11.1), (-4.9, -2.8, 13.2), (-4.0, -2.8, 13.2), (-4.0, -1.2, 13.2),
              (-4.9, -1.2, 13.5), (-8.5, -1.2, 15.6), (-9.4, -1.2, 15.6), (-9.4, 0.4, 15.6), (-8.5, 0.4, 15.9),
              (-4.9, 0.4, 18.0), (-2.5, 0.4, 18.0)]
VILLAGERS = 2
PERSON_HEM = .42                  # a walker's robe stops here; the legs swing below it
YAK_HIP = .6                      # a yak's hip height at scale 1

# Vultures: orbit centre, radius, height, period in seconds.
VULTURES = [((12.0, 8.0), 17.0, 31.0, 47.0), ((10.0, 6.0), 22.0, 36.0, 61.0)]

# Chimneys (house index, local x offset): smoke rises from them in the mornings and evenings.
CHIMNEYS = [0, 4, 7]
SMOKE_PUFFS = 3

# The waterfall, the water wheel and the summit plume.
FALL = {'x': 21.0, 'y': -3.05, 'z0': 12.6, 'z1': CLOUD_Z, 'w': 1.5}
WATERWHEEL = (23.6, -3.4, 8.6, 1.6)           # x, y, z centre, radius; the axle runs along y
FALL_GROUPS = 3
PLUME = (43.5, 7.0, 17.2)                     # the highest summit's crest

# Washing and bunting: strings with the fin deformer, like the prayer flags. kind 'cloth' (square) or 'pennant' (triangle).
LINES = [  # x0, y0, z0, x1, y1, z1, sag, kind
    (-16.0, 12.0, 14.2, -13.4, 14.6, 14.0, .5, 'cloth'),
    (-27.0, 2.0, 8.0, -22.0, 5.0, 8.6, .5, 'pennant'),
    (-21.0, 9.5, 10.8, -15.0, 10.0, 11.2, .5, 'pennant'),
]
PENNANT_COLOURS = ('flagred', 'flagyellow', 'flagblue', 'flagwhite', 'flaggreen')
LAMPS = [  # butter lamps: x, y, z per flicker group
    [(-8.4, -3.7, 11.9), (-4.4, -3.7, 13.9), (-8.4, -0.5, 15.0)],
    [(-4.2, 1.3, 18.0), (0.8, 0.0, 18.1), (3.0, 0.0, 18.1)],
    [(11.0, 0.2, 18.1), (15.0, 0.2, 18.1), (18.5, 0.2, 18.1)],
]

# Skydome: the dusk layer is a separately painted alpenglow panorama (Codex), laid over the day and night domes.
DUSK_SOURCE = 'gompa-dusk-source.png'
WARM_OPACITY = .85
