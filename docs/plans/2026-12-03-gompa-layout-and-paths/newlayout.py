"""Cloudgate Gompa, layout 2: every number of the proposed layout, its path network, its portals and its walkers'
timetable (metres, WF axes: X right/east, Y away from the front camera/north, Z up).

The monastery top (courtyard, hall, gate tower, dial, doors, horns, dance ring, the stable yak's home) is unchanged
and imported from wflevels/monastery_village/layout.py. Everything beneath it, the bridge, the tunnel, the village and
the paths are new. build_mockup.py turns this module into the 3D placeholder-block mockup and checks every route.

Plan: docs/plans/2026-12-03-gompa-layout-and-paths.md
"""
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'wflevels' / 'monastery_village'))
import layout as OLD  # noqa: E402  (the shipped layout: the monastery top is reused, the rest is replaced)

TAU = 2 * math.pi

CLOUD_Z = -8.0          # was 2.0: the cliff now drops 26 m from the courtyard into the cloud, as in the concept art
BASE = CLOUD_Z - 7.0    # every rock block runs down past the cloud floor
CLOUD_LAYERS = ((CLOUD_Z, .42), (CLOUD_Z - 2.5, .42))   # translucent mist layers (z, opacity): clouds are not opaque,
CLOUD_FLOOR = CLOUD_Z - 6.0                              # so the rock fades into them; an opaque floor ends the view
COURT_Z = OLD.COURT_Z   # 18.0, unchanged
COURT, HALL, TOWER, DIAL, DOOR, DANCE_C = OLD.COURT, OLD.HALL, OLD.TOWER, OLD.DIAL, OLD.DOOR, OLD.DANCE_C
YAK_STABLE = OLD.YAK_STABLE                     # (17.0, 5.5): the stable yak's home, unchanged
STABLE = (14.0, 1.0, 23.5, 10.0)                # was (14, 2, 19.2, 9): deeper, to hold the caravan's stalls and the well

# ---- the rock ---------------------------------------------------------------------------------------------------
# (x0, y0, x1, y1, z0, z1, colour). The pillar carries the monastery; the village terraces step down to the south and
# west of it; the far pinnacle carries the other end of the bridge.
PILLAR = [
    (-2.0, -0.6, 24.0, 22.0, BASE, COURT_Z, 'rock'),          # the monastery pillar: the courtyard is its top
    (-4.5, -3.0, 26.5, 24.0, BASE, CLOUD_Z - 2.0, 'rockdark'),  # its foot spreads out in the mist
    (0.5, -2.2, 5.0, -0.6, BASE, 10.5, 'rockdark'),           # buttresses and crags down the front face, so it reads as
    (6.5, -2.6, 11.5, -0.6, BASE, 14.8, 'rock'),              # fluted rock rather than one slab
    (13.0, -2.0, 17.0, -0.6, BASE, 7.5, 'rockdark'),
    (18.5, -2.4, 22.8, -0.6, BASE, 12.5, 'rock'),
    (-2.0, -1.5, 1.2, -0.6, BASE, 16.2, 'rock'),
    (3.0, -3.8, 7.6, -2.0, BASE, 3.5, 'rock'),
    (9.8, -3.6, 15.0, -2.4, BASE, 1.0, 'rockdark'),
    (15.6, -4.2, 20.2, -2.2, BASE, -2.5, 'rock'),
    (21.0, -3.0, 24.0, -2.2, BASE, 6.0, 'rockdark'),
    (11.6, -1.4, 13.0, -0.6, 2.0, 17.2, 'rockdark'),
    (-3.0, 22.0, 25.0, 28.0, BASE, 12.0, 'rockdark'),         # a lower step behind the hall
    (24.0, -2.5, 28.0, 5.0, BASE, 4.0, 'rockdark'),           # the east ledge: gatehouse, bridge head, water wheel
    (-8.0, 1.0, -2.0, 16.0, 8.0, 16.5, 'rock'),               # the shoulder between the stair and the pillar
]
TERRACES = [  # name, x0, y0, x1, y1, top: stone-faced terraces stepping down toward the camera (south) and west, so
    #           the village fills the lower left of the Still view as in the concept art; T5 is a higher row behind
    ('T5', -38.0, -2.6, -9.0, 8.0, 10.5),
    ('T4', -40.0, -8.0, -2.0, 1.0, 8.0),       # the stair terrace: the stair foot, the byre, the start of every lane
    ('T3', -40.0, -13.0, -1.0, -8.0, 5.5),     # T3 and T2 stop short of the pillar, leaving the cliff foot clear as in
    ('T2', -40.0, -18.0, 1.0, -13.0, 3.0),     # the concept (the village keeps to the left third of the Still view)
    ('T1', -42.0, -23.0, -6.0, -18.0, 0.5),
]
FAR = [
    (48.5, -9.0, 58.0, 8.0, BASE, 11.0, 'rock'),              # the far pinnacle
    (50.0, -7.5, 56.5, 6.0, 11.0, 13.5, 'rockdark'),
    (45.0, -1.5, 48.5, 2.5, BASE, 4.0, 'rockdark'),           # the ledge the bridge lands on
]
SNOWCAPS = [(50.0, -7.5, 56.5, 6.0, 13.5, 14.1), (-8.0, 1.0, -2.0, 16.0, 16.5, 16.7)]

# ---- the switchback stair: village terrace T4 (z 8) to the courtyard (z 18) -----------------------------------
STAIR_BASE = 8.0
STAIR_STEPS, STAIR_RISE, STAIR_TREAD = 8, 0.3125, 0.45     # each flight climbs 2.5 m over 3.6 m
FLIGHTS = [  # x from, x to, y0, y1, z at the bottom
    (-11.0, -7.4, -5.4, -3.8, 8.0),
    (-7.4, -11.0, -3.8, -2.2, 10.5),
    (-11.0, -7.4, -2.2, -0.6, 13.0),
    (-5.6, -2.0, -0.6, 1.0, 15.5),
]
LANDINGS = [  # x0, x1, y0, y1, z
    (-13.0, -11.0, -5.4, -3.8, 8.0),
    (-7.4, -5.6, -5.4, -2.2, 10.5),
    (-12.8, -11.0, -3.8, -0.6, 13.0),
    (-7.4, -5.6, -2.2, 1.0, 15.5),
]

# ---- the village ----------------------------------------------------------------------------------------------------
# Each terrace row has a lane along its front and its houses behind it, doors facing south onto the lane (toward the
# camera). ROWS: floor z, lane y, house centre y.
ROWS = {
    'T5': (10.5, -1.1, 2.0),
    'T4': (8.0, -6.8, -4.2),
    'T3': (5.5, -12.3, -10.0),
    'T2': (3.0, -17.3, -15.0),
    'T1': (0.5, -22.3, -20.0),
}
HOUSE_W, HOUSE_D = 3.6, 3.2
HOUSE_H = (3.0, 3.4, 3.0, 3.7)       # wall heights, by site number, for a little variety
# The 24 house sites in their placement order: the Houses setting shows the first N, so changing it adds or removes the
# next complete house and never reshuffles the rest. Sites 1-14 are the ones the Still view sees, most important first
# (those on T5 partly, over the T4 roofs); 15-24 fill the terraces out of frame (to the west and on T1), seen on the Journey.
SITE_ORDER = [('T3', -6.0), ('T2', -1.5), ('T4', -17.8), ('T3', -11.0), ('T5', -14.0), ('T2', -6.0), ('T3', -16.0),
              ('T5', -19.0), ('T2', -11.0), ('T4', -28.0), ('T3', -21.0), ('T5', -24.0), ('T2', -16.0), ('T5', -29.0),
              ('T1', -13.5), ('T4', -33.0), ('T3', -26.0), ('T2', -21.0), ('T1', -18.5), ('T5', -34.0), ('T4', -38.0),
              ('T3', -31.0), ('T2', -26.0), ('T1', -23.5)]
HOUSES_MAX = len(SITE_ORDER)        # 24: the Houses setting's range is 0-24 (to be confirmed on device, as for the German village)
HOUSES_DEFAULT = 14                 # every site the Still view sees
# Houses: (name, centre x, y, width, depth, wall height, floor z), in placement order.
HOUSES = [(f'H{k + 1}', x, ROWS[r][2], HOUSE_W, HOUSE_D, HOUSE_H[k % 4], ROWS[r][0]) for k, (r, x) in enumerate(SITE_ORDER)]
HOUSE_ROW = {f'H{k + 1}': r for k, (r, _) in enumerate(SITE_ORDER)}
BYRE = ('Byre', -23.0, -4.2, 3.6, 3.2, 2.6, 8.0)       # the pack yak's shed on the stair terrace; always there, not a house
HERD = [(-4.5, -7.0, 8.0, .25, 1.0), (-2.6, -10.3, 5.5, .52, .75), (-36.8, 5.6, 10.5, .05, 1.0),
        (-29.0, -20.2, 0.5, .62, 1.0), (-36.5, -15.3, 3.0, .20, .7)]   # grazing in place: x, y, z, heading (rev), scale
STEP_FLIGHTS = [  # stepped lanes between terraces: x0, x1, y at the top, y at the bottom (south), z top, z bottom
    (-8.95, -8.05, -8.0, -11.6, 8.0, 5.5),       # T4 down to T3, between houses 4 and 1
    (-8.95, -8.05, -13.0, -16.6, 5.5, 3.0),      # T3 down to T2, between houses 6 and 10
    (-8.95, -8.05, -18.0, -21.6, 3.0, 0.5),      # T2 down to T1
    (-20.85, -19.95, -2.6, -6.2, 10.5, 8.0),     # T5 down to T4, between the byre and house 3
]
FLAG_POLES = [(-13.8, -7.4, 8.0, 4.2), (-36.6, -2.2, 10.5, 4.0), (0.6, -17.6, 3.0, 4.0)]   # x, y, foot z, height

# ---- the trade road: far gate, bridge, gatehouse, the tunnel inside the pillar, the stable --------------------
BRIDGE = {'x0': 27.0, 'x1': 45.0, 'y': 0.5, 'z': 4.0, 'sag': 1.0, 'half_w': 0.8}   # along X, as the shipped bridge
GATEHOUSE = (24.0, -1.7, 26.4, 2.7, 4.0, 7.4)       # x0, y0, x1, y1, z0, z1; its door faces east onto the bridge
FAR_GATE = (46.0, -1.0, 47.2, 2.0, 4.0, 7.6)        # a gateway on the far ledge, in front of the far tunnel mouth
SPIRAL = {'cx': 18.0, 'cy': 4.0, 'r': 3.0, 'z0': 4.0, 'z1': 15.4, 'turns': 2.5, 'a0': -0.25, 'dir': -1}   # a0 in rev; dir -1: clockwise,
#   so the climb carries on in the direction the caravan entered (west) and leaves heading east, with no hairpin
WELL = (21.0, 1.5, 22.6, 5.5, 16.0, COURT_Z)        # the stair well in the stable floor: bottom at the south end
STALLS = [(19.0, 8.5), (20.4, 8.5), (21.8, 8.5)]    # the caravan's stalls along the stable's north wall, heads north
HERDER_SPOT = (20.2, 3.0)
HALL_WEST_DOOR = (0.6, HALL[1])                      # villagers and the pack yak go in and out of the hall here

# ---- the path network ---------------------------------------------------------------------------------------------
# Nodes are feet positions. Edges are (a, b, kind, where); a portal edge runs from the opening (a) to a point inside
# (b), and the walker is switched off only once it is fully inside (see VISIBILITY). Hidden edges are never seen.
N = {}


def node(name, x, y, z):
    N[name] = (x, y, z)
    return name


E = []        # (a, b, kind, where, points or None)


def edge(a, b, kind, where, pts=None):
    E.append((a, b, kind, where, pts))


# the stair: foot, four flights and three landings, the top landing and the courtyard's west edge
node('SF', -12.5, -4.6, 8.0)
fl = FLIGHTS
node('F1a', -11.0, -4.6, 8.0); node('F1b', -7.4, -4.6, 10.5)
node('L1a', -6.5, -4.6, 10.5); node('L1b', -6.5, -3.0, 10.5)
node('F2a', -7.4, -3.0, 10.5); node('F2b', -11.0, -3.0, 13.0)
node('L2a', -11.9, -3.0, 13.0); node('L2b', -11.9, -1.4, 13.0)
node('F3a', -11.0, -1.4, 13.0); node('F3b', -7.4, -1.4, 15.5)
node('L3a', -6.5, -1.4, 15.5); node('L3b', -6.5, 0.2, 15.5)
node('F4a', -5.6, 0.2, 15.5); node('F4b', -2.0, 0.2, 18.0)
node('TL', -1.2, 0.2, 18.0); node('TL2', -1.0, 1.6, 18.0)
node('CW', 0.6, 1.6, 18.0); node('CN', 0.6, 10.4, 18.0)
node('HDo', HALL_WEST_DOOR[0], HALL_WEST_DOOR[1], 18.0); node('HDi', HALL_WEST_DOOR[0], HALL_WEST_DOOR[1] + 1.4, 18.0)
for a, b, kind in (('SF', 'F1a', 'landing'), ('F1a', 'F1b', 'stair'), ('F1b', 'L1a', 'landing'), ('L1a', 'L1b', 'landing'),
                   ('L1b', 'F2a', 'landing'), ('F2a', 'F2b', 'stair'), ('F2b', 'L2a', 'landing'), ('L2a', 'L2b', 'landing'),
                   ('L2b', 'F3a', 'landing'), ('F3a', 'F3b', 'stair'), ('F3b', 'L3a', 'landing'), ('L3a', 'L3b', 'landing'),
                   ('L3b', 'F4a', 'landing'), ('F4a', 'F4b', 'stair'), ('F4b', 'TL', 'court'), ('TL', 'TL2', 'court'),
                   ('TL2', 'CW', 'court'), ('CW', 'CN', 'court'), ('CN', 'HDo', 'court')):
    edge(a, b, kind, 'on the stair' if kind in ('stair', 'landing') else 'on the courtyard')
edge('HDo', 'HDi', 'door', 'in the hall (hidden)')

# the village lanes: one along the front of each terrace row, joined by the step flights and to the stair foot
LANE_X = {   # the x extent of each row's lane
    'T5': (-35.5, -13.4), 'T4': (-39.0, -8.5), 'T3': (-32.0, -4.0), 'T2': (-32.0, 0.0), 'T1': (-30.0, -8.5),
}
_lane_stops = {r: {LANE_X[r][0], LANE_X[r][1]} for r in ROWS}
for (x0, x1, ya, yb, za, zb) in STEP_FLIGHTS:
    xm = round((x0 + x1) / 2, 2)
    for r, (z, _, _) in ROWS.items():
        if abs(z - za) < .01 or abs(z - zb) < .01:
            _lane_stops[r].add(xm)
for name, x, y, w, d, h, z in HOUSES:
    _lane_stops[HOUSE_ROW[name]].add(x)
_lane_stops['T4'].update({-12.5, BYRE[1]})


def lane_node(r, x):
    return f'{r}x{x:g}'


for r, xs in _lane_stops.items():
    z, ly, _ = ROWS[r]
    xs = sorted(xs)
    for x in xs:
        node(lane_node(r, x), x, ly, z)
    for xa, xb in zip(xs, xs[1:]):
        edge(lane_node(r, xa), lane_node(r, xb), 'lane', 'in the village')
edge('SF', lane_node('T4', -12.5), 'lane', 'in the village')
for k, (x0, x1, ya, yb, za, zb) in enumerate(STEP_FLIGHTS):
    xm = round((x0 + x1) / 2, 2)
    up = next(r for r, v in ROWS.items() if abs(v[0] - za) < .01)
    dn = next(r for r, v in ROWS.items() if abs(v[0] - zb) < .01)
    top, bot = node(f'SFt{k}', xm, ya, za), node(f'SFb{k}', xm, yb, zb)
    edge(lane_node(up, xm), top, 'lane', 'in the village')
    edge(top, bot, 'steps', 'in the village')
    edge(bot, lane_node(dn, xm), 'lane', 'in the village')


def house_door(name, cx, cy, d, z, row, depth=1.2):
    """The door of a house (or the byre) on the south face, a branch from the lane to it, and a door edge inside."""
    door = node(name + 'o', cx, cy - d / 2, z)
    inside = node(name + 'i', cx, cy - d / 2 + depth, z)
    edge(lane_node(row, cx), door, 'lane', 'in the village')
    edge(door, inside, 'door', 'at home (hidden)' if name != 'BY' else 'in the byre (hidden)')


for name, x, y, w, d, h, z in HOUSES:
    house_door(name, x, y, d, z, HOUSE_ROW[name])
house_door('BY', BYRE[1], BYRE[2], BYRE[4], BYRE[6], 'T4', depth=2.0)

# the trade road (inbound direction): beyond the far gate, over the bridge, in at the gatehouse, up the spiral tunnel,
# out of the well into the stable
b = BRIDGE
node('BEY', 56.0, b['y'], 4.0)                     # on the road beyond the far tunnel (hidden)
node('FTi', 51.0, b['y'], 4.0)                     # inside the far tunnel
node('FTo', 48.5, b['y'], 4.0)                     # the far tunnel mouth
node('BRe', b['x1'], b['y'], 4.0)
node('BRw', b['x0'], b['y'], 4.0)
node('GHo', GATEHOUSE[2], b['y'], 4.0)             # the gatehouse door
node('GHi', 23.0, b['y'], 4.0)                     # inside, at the foot of the tunnel


def spiral_points():
    s = SPIRAL
    n = int(24 * s['turns'])
    pts = []
    for i in range(n + 1):
        u = i / n
        a = TAU * (s['a0'] + s['dir'] * s['turns'] * u)
        pts.append((s['cx'] + s['r'] * math.cos(a), s['cy'] + s['r'] * math.sin(a), s['z0'] + (s['z1'] - s['z0']) * u))
    return pts


SP = spiral_points()
node('SP0', *SP[0]); node('SP1', *SP[-1])
node('WLb', 21.8, WELL[1], WELL[4])                # the well's foot (z 16)
node('WLt', 21.8, WELL[3], WELL[5])                # the well's lip, in the stable floor (z 18)
node('ST0', 21.8, 6.6, COURT_Z)                    # the stable corridor
edge('BEY', 'FTi', 'tunnel', 'beyond the far gate (hidden)')
edge('FTo', 'FTi', 'door', 'beyond the far gate (hidden)')
edge('FTo', 'BRe', 'ledge', 'at the far gate')
edge('BRe', 'BRw', 'bridge', 'on the gorge bridge')
edge('BRw', 'GHo', 'ledge', 'at the gatehouse')
edge('GHo', 'GHi', 'door', 'in the tunnel (hidden)')
edge('GHi', 'SP0', 'tunnel', 'in the tunnel (hidden)')
edge('SP0', 'SP1', 'tunnel', 'in the tunnel (hidden)', SP)
edge('SP1', 'WLb', 'tunnel', 'in the tunnel (hidden)', [SP[-1], (19.4, 7.0, 15.6), (19.4, 0.4, 15.9), (20.0, -0.1, 15.95), (21.2, -0.1, 16.0), (21.8, 0.5, 16.0), N['WLb']])
edge('WLt', 'WLb', 'well', 'in the tunnel (hidden)')
edge('WLt', 'ST0', 'stable', 'in the stable')
for k, (sx, sy) in enumerate(STALLS):
    node(f'SC{k}', sx, 6.6, COURT_Z)
    node(f'SS{k}', sx, sy, COURT_Z)
edge('ST0', 'SC1', 'stable', 'in the stable')          # stall 2 is straight ahead of the well: ST0 is its corridor point
edge('SC1', 'SC0', 'stable', 'in the stable')
for k in range(2):
    edge(f'SC{k}', f'SS{k}', 'stable', 'in the stable')
edge('ST0', 'SS2', 'stable', 'in the stable')
node('HSw', 20.2, 6.0, COURT_Z); node('HSs', HERDER_SPOT[0], HERDER_SPOT[1], COURT_Z)
edge('WLt', 'HSw', 'stable', 'in the stable')
edge('HSw', 'HSs', 'stable', 'in the stable')

# ---- who walks where, and when -------------------------------------------------------------------------------------
# Walker sizes (metres, at scale 1): length along the heading, width, height. The hide rule uses them.
KINDS = {'yak': (2.3, 1.0, 1.6), 'person': (0.5, 0.5, 1.75)}
SPEED = {'yak': 0.8, 'person': 1.0}
SLOW = {'stair': 0.55, 'steps': 0.55, 'well': 0.6, 'tunnel': 0.85}     # speed factor on climbing edges
WALKERS = [  # id, kind, scale, colour, label
    ('CaravanYak0', 'yak', 1.0, 'yakload', 'Caravan yak 1'),
    ('CaravanYak1', 'yak', .95, 'yakload', 'Caravan yak 2'),
    ('CaravanYak2', 'yak', .90, 'yakload', 'Caravan yak 3'),
    ('Herder', 'person', 1.0, 'herder', 'Herder'),
    ('PackYak', 'yak', .9, 'yakload', 'Pack yak'),
    ('Villager0', 'person', 1.0, 'villager', 'Villager going up'),
    ('Villager1', 'person', 1.0, 'villager2', 'Villager coming down'),
]
CARAVAN_GAP = 3.0                     # metres between caravan walkers (along the route)
CROSSINGS = (60.0, 350.0, 640.0)      # seconds into each quarter: three crossings a quarter (one every five minutes)
#   crossing n of the hour (n = 3 * quarter + k) is inbound when n is even, so the caravan is away during the hour show
#   (n = 11 outbound) and in its stalls at :15 and :45.
VILLAGER_UP = (120.0, [0, 5, 3, 9])     # start time in the quarter; per quarter, the site (index) it leaves, taken
VILLAGER_DOWN = (640.0, [6, 1, 8, 2])   # modulo the Houses setting, so it is always a house that is there (none at 0)
PACK = (330.0, 60.0)                  # starts up from the byre at this time in the quarter; stays inside the hall this long
SHOW_WINDOWS = ((-20.0, 26.0), (880.0, 900.0))       # quarter seconds when nothing may cross the courtyard (lead + show)

# Visibility: a walker is drawn unless it is on a hidden edge, or far enough along a portal edge:
#   door:  hidden once its centre is (length / 2 + 0.3) m inside the opening, so the whole body is in the dark recess;
#   well:  hidden once its top is 0.1 m below the floor it went down from.
HIDE_PAD = 0.3

# ---- the camera ---------------------------------------------------------------------------------------------------
CONCEPT_VIEW = (12.0, -36.2, 18.0, 4.8, 7.9, 12.6)       # the Still view and Journey stop 1 (eye, target): fitted to the
#   concept painting (dial, courtyard corners, bridge ends; 5 % rms): 18 m up, 7° down, turned 9° west; dial 11.7 % tall
SHOW_VIEW = OLD.FRONT                                     # the hour show keeps its front view and push-ins
BRIDGE_VIEW = (47.0, -21.0, 10.0, 14.0, 4.0, 16.0)        # the concept's bridge view, as near as the layout allows: the
#   caravan on the bridge heading for the gatehouse, the monastery and dial above, the village to the left. (The concept
#   looks straight along the bridge at the dial; here the dial faces south and the bridge runs east-west, so the view is
#   taken from the south-east, where both the caravan and the dial read.)
JOURNEY = [  # eye x, y, z, target x, y, z: a closed loop, three laps a quarter
    CONCEPT_VIEW,
    (-36.0, -32.0, 3.0, -20.0, -6.0, 4.0),                # 2 low along the village terraces
    (-24.0, -15.0, 12.5, -6.0, -1.0, 14.0),               # 3 climbing beside the stair
    (-12.0, 30.0, 33.0, 8.0, 8.0, 22.0),                  # 4 high behind the roofs
    (32.0, 24.0, 22.0, 24.0, 3.0, 9.0),                   # 5 over the stable, down toward the gorge
    BRIDGE_VIEW,                                          # 6 the far ledge, back along the bridge (meets the caravan)
    (26.0, -24.0, 9.0, 8.0, 6.0, 14.0),                   # 7 round the front of the pillar, back to stop 1
]

# ---- flags (for the look only) -------------------------------------------------------------------------------------
STRINGS = [  # x0, y0, z0, x1, y1, z1, sag
    (2.6, 12.6, 35.2, -13.8, -7.4, 12.2, 2.0),            # tower to the pole at the stair foot
    (11.4, 12.6, 35.2, 53.0, -1.0, 14.0, 2.4),            # tower to the far pinnacle
    (-0.3, 11.0, 24.6, -36.6, -2.2, 14.5, 2.6),           # hall roof to the pole at the west end of T5
    (-13.8, -7.4, 12.2, 0.6, -17.6, 7.0, 1.0),            # stair-foot pole down over the terraces to the T2 pole
    (15.0, 11.0, 24.6, 23.5, 5.0, 21.6, .8),              # hall roof to the stable
    (25.2, 0.5, 8.4, 46.6, 0.5, 8.6, 1.2),                # along the bridge, gatehouse to far gate
    (0.0, 10.7, 23.0, 19.5, 10.7, 23.0, .6),              # bunting across the courtyard
]
