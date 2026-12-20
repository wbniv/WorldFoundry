"""Lantern Bridge: every number of the place, the troupe's marks and the camera route, in one module.

Metres, WF axes (X right, Y depth away from the front camera, Z up). The plan's bundle
(docs/plans/2026-12-02-chinese-water-town-cuckoo-village/layout_data.py) drew the first version; the grey box
moved the pearl bearer and drummer bays out to x = +-5 so the dragon's loop clears them, opened a 3 m lane
on the left for the Journey, and narrowed the boat basin to the right of the willow.

timeline.py (the reference model), director.py (the zForth director), town.py (the geometry) and
generate.py (the Blender export) all read this file.
"""
import math

FOOTPRINT = (-24.0, -16.0, 24.0, 18.0)          # 48 x 34

WATER_Z = -1.2
QUAY_Z = 0.0
CANAL = (-24.0, -12.0, 24.0, -6.0)              # x0, y0, x1, y1: the foreground canal, full width
BASIN = (14.5, -12.0, 24.0, -1.5)               # where it broadens at the right, beyond the willow
SQUARE = (-10.0, -6.0, 10.0, 6.0)

# The back wall of the square and its five bays. Every unit stands at BAY_STAND between shows.
WALL_Y0, WALL_Y1, WALL_H = 6.0, 7.8, 4.2
BAY_STAND = 6.9
BAYS = [  # name, centre x, width, height
    ('lion_left', -8.0, 2.6, 2.8),
    ('drummer', -5.0, 1.8, 2.8),
    ('dragon', 0.0, 6.0, 2.4),
    ('pearl', 5.0, 1.8, 2.8),
    ('lion_right', 8.0, 2.6, 2.8),
]

# The clock gable rises from the middle of the back wall; the dial is on its face.
GABLE = {'x0': -4.0, 'x1': 4.0, 'y0': 6.0, 'y1': 11.0, 'eave': 9.9, 'apex': 11.8}
DIAL = {'x': 0.0, 'y': 5.93, 'z': 8.2, 'r': 1.4}

POOL = {'x': 7.0, 'y': -3.5, 'size': 2.2, 'rim_h': 0.35, 'rim_w': 0.25, 'water_z': 0.15}   # raised; the carp hides below it

BRIDGE = {'x': -8.5, 'y0': -13.0, 'y1': -5.0, 'w': 3.4, 'arch_r': 2.6, 'arch_cz': -1.0, 'deck': 0.5}
# Live Trees slider reveals these sites in order. Each trunk and its three
# swaying groups share one visibility cell. Positions are the trunk bases.
WILLOWS = (  # x, y, scale, heading in radians
    (12.8, -3.6, 1.0, 0.0),      # landing
    (-12.7, -4.2, .78, .7),      # west of the bridge
    (17.6, .05, .65, 2.85),       # basin
    (-19.8, -14.2, .92, 1.8),    # near bank, west
    (19.5, -14.1, .88, -.5),     # near bank, east
    (-6.5, 17.1, .72, 2.9),      # behind the western roofs
)
WILLOW_CELL0 = 230


def willow_groups(tree):
    return tuple(f'Willow{tree * 3 + group}' for group in range(3))


LANDING = (16.0, -6.0)

# Houses: (centre x, centre y, width, depth, wall height). White walls, dark tile roofs, the ridge along the
# longer side. None stands in front of the square; the 4 m lane at x = -17 is clear from the quay to the back.
HOUSES = [
    (-21.5, -2.0, 5.0, 5.0, 4.6), (-21.5, 5.0, 5.0, 5.5, 5.2), (-21.5, 12.5, 5.0, 6.0, 4.8),
    (-12.5, 1.0, 5.0, 6.0, 4.4), (-12.5, 9.0, 5.0, 5.0, 5.6), (-12.0, 15.5, 6.0, 4.0, 4.6),
    (-7.0, 12.5, 5.6, 5.0, 5.0), (7.0, 12.5, 5.6, 5.0, 5.0),
    (12.5, 1.5, 5.0, 5.4, 4.6), (13.0, 9.0, 5.5, 5.0, 5.4), (12.0, 15.5, 6.0, 4.0, 4.8),
    (19.5, 5.0, 7.0, 5.6, 5.0), (20.0, 12.5, 7.0, 6.0, 4.6),
    (0.0, 15.0, 7.0, 4.0, 4.4),
]
LIT_GROUPS = 8                 # lit-window meshes, each with its own visibility cell and dusk stagger

# Lanterns: red paper lanterns, each given by the point it hangs from (it swings about it): under the back wall's
# eave between the bays, and from the arms of the two posts on the bridge's parapets.
LANTERNS = [(-9.6, 5.7, 4.05), (-6.3, 5.7, 4.05), (-3.55, 5.7, 4.05), (3.55, 5.7, 4.05), (6.3, 5.7, 4.05),
            (9.6, 5.7, 4.05), (-10.1, -8.4, 3.55), (-6.9, -9.6, 3.55)]
LANTERN_POSTS = [(-10.1, -9.0, 0.6), (-6.9, -9.0, -0.6)]       # x, y, arm reach along y

# ---- the troupe ------------------------------------------------------------------------------------------------
HOME = {'lion_left': (-8.0, BAY_STAND), 'drummer': (-5.0, BAY_STAND), 'pearl': (5.0, BAY_STAND),
        'lion_right': (8.0, BAY_STAND)}
LION_MARKS = {'lion_left': (-7.4, 1.0), 'lion_right': (7.4, 1.0)}
PRE_HOME_Y = 4.6              # where a lion or the drummer turns back to face the camera before backing in
DRUMMER_MARK = (-5.4, 3.2)          # straight out of its bay, so the drum clears the posts both ways
SOLO_STEP = {'pearl': 2.2, 'lion': 2.4, 'drummer': 2.0}

# The dragon's closed loop, traversed from its head's home at the right end of the dragon bay. It leaves and enters
# the bay on straight lines at x = +-2.4, inside the 6 m opening (Will, 2026-12-02: the first loop "entered thru a
# wall, missed the door by a little": its turns crossed the wall face at x = +-3.9). Below the wall an S-bend steps
# out to x = +-4, then a shallow S of three half circles runs westward across the square, and the loop comes home
# along the bay. Each piece is ('arc', centre x, centre y, radius, start angle, signed sweep) or
# ('line', x0, y0, x1, y1); angles in radians from +x, sweep negative for a right (clockwise) turn.
DRAGON_SEGMENTS = 5            # the head and four body pieces, each on a pole with its carrier
DRAGON_SPACING = 1.2           # metres along the loop between pole points
DRAGON_Z = 1.75                # the body's centre at rest; the poles top out below the bay lintel (2.4 m)
DRAGON_HOME_Y = 7.2            # deep in its bay
BAY_TURN = 0.7                 # the turns inside the bay
DOOR_X = 2.3                   # the straights through the opening
JOG = 0.85                     # the S-bend below the wall
WAVE_X = 4.0
WAVE_Y = 1.0
WAVE_R = 2 * WAVE_X / 6
HEAD_HOME = (DOOR_X - BAY_TURN, DRAGON_HOME_Y)
_y_jog = DRAGON_HOME_Y - BAY_TURN - 0.8              # where the straight through the opening ends
PATH = [
    ('arc', HEAD_HOME[0], DRAGON_HOME_Y - BAY_TURN, BAY_TURN, math.pi / 2, -math.pi / 2),
    ('line', DOOR_X, DRAGON_HOME_Y - BAY_TURN, DOOR_X, _y_jog),
    ('arc', DOOR_X + JOG, _y_jog, JOG, math.pi, math.pi / 2),
    ('arc', DOOR_X + JOG, _y_jog - 2 * JOG, JOG, math.pi / 2, -math.pi / 2),
    ('line', WAVE_X, _y_jog - 2 * JOG, WAVE_X, WAVE_Y),
    ('arc', WAVE_X - WAVE_R, WAVE_Y, WAVE_R, 0.0, -math.pi),
    ('arc', WAVE_X - 3 * WAVE_R, WAVE_Y, WAVE_R, 0.0, math.pi),
    ('arc', WAVE_X - 5 * WAVE_R, WAVE_Y, WAVE_R, 0.0, -math.pi),
    ('line', -WAVE_X, WAVE_Y, -WAVE_X, _y_jog - 2 * JOG),
    ('arc', -DOOR_X - JOG, _y_jog - 2 * JOG, JOG, math.pi, -math.pi / 2),
    ('arc', -DOOR_X - JOG, _y_jog, JOG, -math.pi / 2, math.pi / 2),
    ('line', -DOOR_X, _y_jog, -DOOR_X, DRAGON_HOME_Y - BAY_TURN),
    ('arc', -HEAD_HOME[0], DRAGON_HOME_Y - BAY_TURN, BAY_TURN, math.pi, -math.pi / 2),
    ('line', -HEAD_HOME[0], DRAGON_HOME_Y, HEAD_HOME[0], DRAGON_HOME_Y),
]
PEARL_STEP = (5.0, 5.0)        # the pearl bearer steps out of its bay to here before it joins the loop, and after
PEARL_LEAD = 2.4               # the pearl bearer walks this far ahead of the dragon's head

# ---- the hour animal ----------------------------------------------------------------------------------------------
CARP_HIDDEN_Z = -0.75
CARP_READY_Z = -0.2
CARP_APEX = 1.6
CALL_FIRST, CALL_GAP, LEAP_LEN = 1.0, 1.4, 0.8

# ---- the camera ------------------------------------------------------------------------------------------------
# The front view: the engine draws every view at 60 degrees vertical, 91.5 across at 16:9; from here the 2.8 m
# dial fills 10.5 % of the picture height.
FRONT = (0.0, -17.0, 8.5, 0.0, 1.0, 2.6)       # eye x, y, z, look x, y, z
# Journey keyframes, a closed route: front, over the bridge, along the left lane, out over the lake behind,
# high behind the roofs, round the eastern houses, the willow and the basin, low along the canal. Each pairs an eye with a
# point to look at; leg durations follow the eye's travel (director.knots), so the speed is even.
JOURNEY = [
    FRONT,
    (-8.6, -10.8, 5.2, -5.0, 0.0, 1.2),         # over the bridge
    (-15.8, -8.0, 3.8, -17.0, 4.0, 2.6),        # the mouth of the lane, over the canal
    (-17.0, 2.0, 3.0, -17.0, 10.0, 2.6),        # along the lane
    (-17.0, 12.5, 3.6, -16.0, 20.0, 3.4),
    (-17.0, 22.0, 8.5, -6.0, 12.0, 3.0),        # out past its end, over the lake, climbing
    (-8.0, 25.0, 12.0, 0.0, 9.0, 4.5),          # high behind the roofs: the dial is out of sight
    (6.0, 25.0, 13.0, 0.0, 6.0, 5.0),
    (25.5, 14.0, 10.0, 12.0, 3.0, 2.5),         # round the outside of the eastern houses
    (25.5, 0.5, 5.0, 13.0, -4.0, 1.5),
    (20.5, -2.5, 3.8, 12.0, -7.0, 1.2),         # past the willow, over the landing
    (7.0, -14.6, 1.8, -4.0, -7.5, 0.8),         # low along the near bank
]
LAPS_PER_QUARTER = 4
LAP_EASE = 0.08                # the first and last 8 % of each lap slow to a stop at the front view
HOLD_HOUR, HOLD_QUARTER = 24.0, 8.0

# ---- the boat ---------------------------------------------------------------------------------------------------
BOAT_Y = -9.0
BOAT_EAST, BOAT_WEST = 16.0, -21.0
BOAT_PERIOD = 600.0            # one round trip every ten minutes: moored, west under the bridge, turn, back

# ---- day and night (HOWTO "Day and night recipe") ---------------------------------------------------------------
DAWN, DUSK = 19800.0, 63000.0                  # 05:30 and 17:30, each fading over an hour
LIGHTS = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .05, 0.)),
          ('Ambient', (.30, .32, .42), (.62, .62, .60), (.05, .02, 0.)))

# ---- global user mailboxes the director writes ------------------------------------------------------------------
LIT_CELL0 = 200                # lit windows, 200..207
LANTERN_CELL = 220             # the lantern glows and their reflections
SKY_CELLS = (284, 285, 286)    # night, day and twilight domes


def path_length():
    total = 0.0
    for p in PATH:
        total += abs(p[3] * p[5]) if p[0] == 'arc' else math.dist(p[1:3], p[3:5])
    return total


def dial_fraction():
    eye = FRONT[:3]
    d = math.dist(eye, (DIAL['x'], DIAL['y'], DIAL['z']))
    return 2 * DIAL['r'] / (2 * d * math.tan(math.radians(30)))
