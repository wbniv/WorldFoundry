"""Cloudgate Gompa: every number of the place in one module (metres, WF axes: X right/east, Y away from the front
camera/north, Z up). timeline.py, paths.py, director.py, town.py and generate.py all read it.

Layout 3 (2026-12-15): the village is the climb. One inclined lane, with the houses and the prayer wheels on it, goes up
to a roofed gate in the middle of the court's west side; its numbers and the hillside under it are climb.py's. Layout 2
(2026-12-03) made the trade road with its gatehouse, spiral tunnel and stable well, and the kora; the monastery top is
the first release's.
Plans: docs/plans/2026-12-15-gompa-village-climb.md, docs/plans/2026-12-03-gompa-layout-and-paths.md,
docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md.
"""
import math
import os

import climb
from climb import GATE, HOUSE_TYPES, ground

# ---- the monastery top (unchanged from the first release) ----------------------------------------------------------
COURT = (-0.3, -0.4, 19.5, 11.0)
COURT_Z = 18.0
DANCE_C = (7.0, 5.0)
HALL = (-0.3, 11.0, 15.0, 19.0)
TOWER = (2.6, 11.4, 11.4, 17.0)
DIAL = {'x': 7.0, 'y': 11.34, 'z': 29.0, 'r': 3.0}
DOOR = (6.7, 12.0)             # dancers and the drummer wait inside the hall wall and step out of the doorway; the leaves swing open first
DOOR_LEAVES = {'DoorL': (5.65, 10.9, 1), 'DoorR': (7.75, 10.9, -1)}   # hinge x, y, which way the closed leaf extends
DOOR_W, DOOR_H = 1.05, 2.6
YAK_STABLE = (17.0, 5.5)
YAK_HEAD_DX, YAK_HEAD_DZ = -1.105, 1.495      # the stable yak's head pivot from its body (heading 0.75, scale 1.3)

# Base x, y, z, which way it points. On stands at the hall roof's corners, outside the prayer-wheel rack and above the line
# of its lower rail from the cameras below, so the horns show beside either clockface (Will, 2027-01-02).
HORNS = {'HornL': (.05, 11.7, 27.5, -1), 'HornR': (13.95, 11.7, 27.5, 1)}     # the pivot, on the stand
HORN_BEHIND, HORN_ROOF_Z = .45, 25.6           # the length from the mouthpiece to the pivot; the hall roof the stands are on
# While a horn sounds a slight bulge runs from the mouthpiece to the bell (docs/plans/2027-01-02-gompa-long-horns.md): six
# morph targets, each the horn swollen about one place along it, and the director cells with their weights.
HORN_SWELL, HORN_SWELL_WIDTH = .12, .2         # how much the radius grows; the bulge's width as a part of the length
HORN_SWELL_AT = (0, .2, .4, .6, .8, 1.0)       # the targets' places: 0 the mouthpiece, 1 the bell's rim
HORN_SWELL_SECONDS = 1.2
HORN_LEN, HORN_REST, HORN_OUT = 5.2, .55, 1.0
YAK_CALL_FIRST, YAK_CALL_GAP, YAK_CALL_LEN = 1.0, 1.4, .8
DANCERS = 6
SNOW_GROUPS = 8
SNOW_TOP, SNOW_FALL = 36.0, 40.0
# The hour show's camera: the shipped front view and its push-ins (the Still view is the fitted CONCEPT_VIEW below).
FRONT = (7.0, -34.0, 12.0, 7.0, 11.0, 22.0)
# The hour call: the camera pushes in on the stable yak (it stands at x 13.8 after stepping out) while it calls.
YAK_SHOT = (10.0, -4.5, 25.4, 12.8, 5.5, 19.3)
# ... and lands on a closer, low three-quarter view of the head, horns, ruff and bell for the first calls.
YAK_CLOSE = (11.9, 9.2, 20.4, 12.6, 5.5, 19.4)
SHOW_RAISED = (7.0, -11.0, 22.0, 7.0, 7.0, 22.0)  # where the hour show's pull-back ends (eye, target), 4 m above the courtyard, 10.6 m in front of it
SHOTS = {15: (7.0, -9.0, 22.5, 7.0, 11.0, 26.0), 30: (7.0, -7.5, 22.0, 7.0, 7.0, 23.0),
         45: (7.0, -8.0, 21.5, 7.0, 6.0, 22.0)}
TAU = 2 * math.pi

CLOUD_Z = -8.0          # was 2.0: the cliff now drops 26 m from the courtyard into the cloud, as in the concept art
BASE = CLOUD_Z - 7.0    # every rock block runs down past the cloud floor
CLOUD_LAYERS = ((CLOUD_Z, .42), (CLOUD_Z - 2.5, .42))   # translucent mist layers (z, opacity): clouds are not opaque,
CLOUD_FLOOR = CLOUD_Z - 6.0                              # so the rock fades into them; an opaque floor ends the view
CLOUD_RADIUS = 140.0     # was 75: the Still view, raised for layout 3, saw past the rim
STABLE = (14.0, 1.0, 23.5, 10.0)                # was (14, 2, 19.2, 9): deeper, to hold the caravan's stalls and the well

# ---- the rock ---------------------------------------------------------------------------------------------------
# (x0, y0, x1, y1, z0, z1, colour). The pillar carries the monastery; the village's hillside (climb.py) falls away to the
# south and west of it; the far pinnacle carries the other end of the bridge.
PILLAR = [
    (-2.0, -0.6, 24.0, 22.0, BASE, COURT_Z, 'rock'),          # the monastery pillar: the courtyard is its top
    (-4.5, -3.0, 26.5, 24.0, BASE, CLOUD_Z - 2.0, 'rockdark'),  # its foot spreads out in the mist
    (0.5, -2.2, 5.0, -0.6, BASE, 10.5, 'rockdark'),           # buttresses and crags down the front face, so it reads as
    (6.5, -2.6, 11.5, -0.6, BASE, 14.8, 'rock'),              # fluted rock rather than one slab
    (13.0, -2.0, 17.0, -0.6, BASE, 7.5, 'rockdark'),
    (18.5, -2.4, 22.8, -0.6, BASE, 17.0, 'rock'),             # the waterfall's crag: the fall pours off its top
    (-2.0, -1.5, 1.2, -0.6, BASE, 16.2, 'rock'),
    (3.0, -3.8, 7.6, -2.0, BASE, 3.5, 'rock'),
    (9.8, -3.6, 15.0, -2.4, BASE, 1.0, 'rockdark'),
    (15.6, -4.2, 20.2, -2.2, BASE, -2.5, 'rock'),
    (21.0, -3.0, 24.0, -2.2, BASE, 6.0, 'rockdark'),
    (11.6, -1.4, 13.0, -0.6, 2.0, 17.2, 'rockdark'),
    (-3.0, 22.0, 25.0, 28.0, BASE, 12.0, 'rockdark'),         # a lower step behind the hall
    (24.0, -2.5, 27.0, 5.0, BASE, 4.0, 'rockdark'),           # the east ledge: gatehouse, bridge head; it ends at BRIDGE x0
]
FAR = [
    (48.5, -9.0, 58.0, 8.0, BASE, 11.0, 'rock'),              # the far pinnacle
    (50.0, -7.5, 56.5, 6.0, 11.0, 13.5, 'rockdark'),
    (45.0, -1.5, 48.5, 2.5, BASE, 4.0, 'rockdark'),           # the ledge the bridge lands on
]
SNOWCAPS = [(50.0, -7.5, 56.5, 6.0, 13.5, 14.1)]

# ---- the village ----------------------------------------------------------------------------------------------------
# The house sites in reveal order (climb.HOUSE_SITES): the Houses setting shows the first N, so changing it adds or
# removes the next whole house and never moves the rest.
HOUSES_RAW = climb.HOUSE_SITES
HOUSE_INDEX = {house[0]: i for i, house in enumerate(HOUSES_RAW)}
HOUSES_MAX = len(HOUSES_RAW)        # 24: the Houses setting's range is 0-24
HOUSES_DEFAULT = 14
BYRE_RAW = climb.BYRE_SITE          # the pack yak's shed, before the second big turn; always there
# Grazing in place on the open hillside between the lane's runs, and the flag poles: their height is the ground's.
HERD = [(x, y, round(ground(x, y), 3), heading, scale) for x, y, heading, scale in climb.HERD_SITES]
FLAG_POLES = [(x, y, round(ground(x, y), 3), h) for x, y, h in ((-45.2, -20.6, 6.5), (-39.6, 8.0, 5.1), (-2.6, -22.8, 7.5))]


def pip(poly, x, y):
    """Point in polygon (ray casting)."""
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def rect_poly(cx, cy, w, d, yaw_deg, pad=0.0):
    """A w x d rectangle centred on (cx, cy), turned yaw degrees counter-clockwise (its local -y side is the front)."""
    a = math.radians(yaw_deg)
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + u * c - v * s_, cy + u * s_ + v * c)
            for u, v in ((-w / 2 - pad, -d / 2 - pad), (w / 2 + pad, -d / 2 - pad), (w / 2 + pad, d / 2 + pad), (-w / 2 - pad, d / 2 + pad))]


def local_xy(cx, cy, yaw_deg, u, v):
    a = math.radians(yaw_deg)
    return (cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a))


def top_z(x, y):
    """The height of the ground at (x, y): the hillside or the highest rock block there (None over the void)."""
    best = ground(x, y)
    for x0, y0, x1, y1, z0, z1, _ in PILLAR + FAR:
        if x0 <= x <= x1 and y0 <= y <= y1:
            best = z1 if best is None else max(best, z1)
    return best


def seg_dist(p, a, b):
    ax, ay = a[0], a[1]
    dx, dy = b[0] - ax, b[1] - ay
    L2 = dx * dx + dy * dy
    u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy)


def _on_lane(site):
    """A house with its floor level with the lane at its own door: (name, shape, centre x, y, heading, w, d, h, z)."""
    name, shape, x, y, yaw = site
    w, d, h = HOUSE_TYPES[shape]
    return site + (w, d, h, round(climb.lane_z(*local_xy(x, y, yaw, 0, -d / 2)), 3))


HOUSES = [_on_lane(site) for site in HOUSES_RAW]
BYRE = _on_lane(BYRE_RAW)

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


# The climb. Villagers walk climb.PERSON_LINE, on the right going up, where the prayer wheels are; the pack yak keeps to
# the middle of the lane on climb.YAK_LINE. Every house, and the byre, joins its line at the nearest point to its door.
def door_points(h, depth=1.2):
    """A house's door (on its front face), the point inside it, and where it joins the walker's line."""
    name, typ, cx, cy, yaw, w, d, hh, z = h
    door, inside = local_xy(cx, cy, yaw, 0, -d / 2), local_xy(cx, cy, yaw, 0, -d / 2 + depth)
    _, s, q = (climb.YAK_LINE if h is BYRE else climb.PERSON_LINE).nearest(*door)
    return (*door, z), (*inside, z), tuple(q), s


JOIN = {}                        # house name -> distance along its walker's line where its path meets it


def _lane_edges(line, tag, sites, end):
    """The line as edges between the points where the sites' paths join it, from its foot (node tag + 'foot') to `end`."""
    stops = [(0.0, node(tag + 'foot', *line.pts[0]))]
    for h in sites:
        name = 'BY' if h is BYRE else h[0]
        door, inside, join, s = door_points(h, 2.0 if h is BYRE else 1.2)
        JOIN[h[0]] = s
        for suffix, p in (('o', door), ('i', inside), ('j', join)):
            node(name + suffix, *p)
        steps = [tuple(join[k] + (door[k] - join[k]) * u for k in (0, 1)) for u in (.2, .4, .6, .75, .9)]      # on the ground as drawn
        edge(name + 'j', name + 'o', 'spur', 'in the village', [join] + [(*p, ground(*p)) for p in steps] + [door])
        edge(name + 'o', name + 'i', 'door', 'in the byre (hidden)' if h is BYRE else 'at home (hidden)')
        stops.append((s, name + 'j'))
    stops = sorted(stops) + [(line.length, end)]
    for (s0, a), (s1, b) in zip(stops, stops[1:]):
        edge(a, b, 'climb', 'on the climb',
             [N[a]] + [p for p, d in zip(line.pts, line.d) if s0 + .05 < d < s1 - .05] + [N[b]])


# At the top both go straight in through the gate. Inside, the villager going up turns left along the kora; the pack
# yak makes one easy turn north on the open court and goes straight in at the hall's west door, and so, the other way,
# does the villager coming down.
KX = -1.15                                            # the kora's west side
node('PT', *climb.PERSON_LINE.pts[-1]); node('YT', *climb.YAK_LINE.pts[-1])
_lane_edges(climb.PERSON_LINE, 'P', HOUSES, 'PT')
_lane_edges(climb.YAK_LINE, 'Y', [BYRE], 'YT')
node('HDo', HALL_WEST_DOOR[0], HALL_WEST_DOOR[1], 18.0); node('HDi', HALL_WEST_DOOR[0], HALL_WEST_DOOR[1] + 1.4, 18.0)
node('CN', HALL_WEST_DOOR[0], 10.4, 18.0)
for _a, _y in (('PT', climb.PERSON_LINE.pts[-1][1]), ('YT', GATE['y'])):
    edge(_a, 'CN', 'court', 'on the courtyard', climb.fillet([N[_a], (HALL_WEST_DOOR[0], _y, 18.0), N['CN']], 1.9, 4))
edge('CN', 'HDo', 'court', 'on the courtyard')
edge('HDo', 'HDi', 'door', 'in the hall (hidden)')
# The kora: the clockwise circuit round the hall and the chorten that the villager going up walks before going in,
# keeping them (and the prayer wheels along them) on the right: north up the west side, east behind the hall and the
# chorten, south down the pillar's east edge, west through the gap between the stable and the hall, and along the hall
# front to its west door.
KORA = [('KW1', KX, 19.9), ('KN1', 15.95, 19.9), ('KN2', 16.6, 19.1), ('KN3', 23.4, 19.1),
        ('KE1', 23.4, 11.0), ('KE2', 15.6, 10.6), ('KG', 13.7, 10.55), ('KF', 13.2, 10.0), ('KF2', 1.6, 10.0)]
#   (round the chorten east of the hall too, so its ring of wheels is on the walker's right)
CHORTEN = (19.5, 15.3)              # a stupa on the monastery top, east of the hall, ringed by prayer wheels
for name, x, y in KORA:
    node(name, x, y, COURT_Z)
edge('PT', 'KW1', 'kora', 'on the kora', climb.fillet([N['PT'], (KX, N['PT'][1], COURT_Z), N['KW1']], .9, 3))
for a, b in zip([k[0] for k in KORA], [k[0] for k in KORA[1:]] + ['CN']):
    edge(a, b, 'kora', 'on the kora')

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
SPEED = {'yak': 0.4375,        # a 1.6 s cycle for a yak of size 1: the pace the gait was worked out for (timeline.DUTY)
         'person': 1.0}
SLOW = {'climb': 0.85, 'well': 0.6, 'tunnel': 0.85}     # speed factor on climbing edges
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
CROSSINGS = (35.0, 325.0, 610.0)      # seconds into each quarter: three crossings a quarter (one every five minutes)
#   crossing n of the hour (n = 3 * quarter + k) is inbound when n is even, so the caravan is away during the hour show
#   (n = 11 outbound) and in its stalls at :15 and :45.
VILLAGER_UP = (120.0, [0, 5, 3, 9])     # start time in the quarter; per quarter, the site (index) it leaves, taken
VILLAGER_DOWN = (640.0, [6, 1, 8, 2])   # modulo the Houses setting, so it is always a house that is there (none at 0)
PACK = (230.0, 60.0)                  # behind the villager going up, and well down the lane before the next comes down: starts up from the byre at this time in the quarter; stays inside the hall this long
SHOW_WINDOWS = ((-20.0, 26.0), (880.0, 900.0))       # quarter seconds when nothing may cross the courtyard (lead + show)

# Visibility: a walker is drawn unless it is on a hidden edge, or far enough along a portal edge:
#   door:  hidden once its centre is (length / 2 + 0.3) m inside the opening, so the whole body is in the dark recess;
#   well:  hidden once its top is 0.1 m below the floor it went down from.
HIDE_PAD = 0.3

# ---- the camera ---------------------------------------------------------------------------------------------------
CONCEPT_VIEW = (4.0, -38.0, 26.0, -8.0, 4.0, 15.5)       # the Still view and Journey stop 1 (eye, target): turned west and
#   raised for layout 3, so the climb is in the picture beside the dial (10.5 % of picture height; the floor is 10 %)
SHOW_VIEW = FRONT                                     # the hour show starts from the front view and ends at SHOW_RAISED
BRIDGE_VIEW = (44.0, -21.0, 10.0, 14.0, 4.0, 16.0)        # the concept's bridge view, as near as the layout allows: the
#   caravan on the bridge heading for the gatehouse, the monastery and dial above, the village to the left. (The concept
#   looks straight along the bridge at the dial; here the dial faces south and the bridge runs east-west, so the view is
#   taken from the south-east, where both the caravan and the dial read.)
GATE_VIEW = (-15.0, -8.0, 25.5, -4.0, 4.6, 18.5)          # the Journey's aside as the villager going up walks in at the gate
# Easing from the Journey to an aside and back is a straight blend of the two poses, which ran along the cliff face and
# past the hall roof (0.95 m from the rock at 17:13). The eye bows out by this much half way, in metres.
BRIDGE_BOW = 16.0                                         # south, in front of the pillar
GATE_BOW = (-6.0, 4.0)                                    # west over the village, and up
JOURNEY = [  # eye x, y, z, target x, y, z: a closed loop, three laps a quarter
    CONCEPT_VIEW,
    (-41.0, -44.0, 6.0, -22.0, -14.0, 7.0),               # 2 low in front of the foot of the climb
    (-27.0, -22.0, 16.5, -6.0, 3.0, 16.5),                # 3 over the first big turn, up the last run to the gate
    (-12.0, 30.0, 33.0, 8.0, 8.0, 22.0),                  # 4 high behind the roofs
    (32.0, 24.0, 22.0, 24.0, 3.0, 9.0),                   # 5 over the stable, down toward the gorge
    BRIDGE_VIEW,                                          # 6 the far ledge, back along the bridge (meets the caravan)
    (26.0, -24.0, 9.0, 8.0, 6.0, 14.0),                   # 7 round the front of the pillar, back to stop 1
]

# ---- flags (for the look only) -------------------------------------------------------------------------------------
def _pole(k):
    x, y, z, h = FLAG_POLES[k]
    return round(z + h, 3)


STRINGS = [  # x0, y0, z0, x1, y1, z1, sag
    (-0.3, 11.0, 24.6, -2.6, -22.8, _pole(2), 2.4),        # hall roof to the first turn, clear of both clockfaces
    (11.4, 12.6, 35.2, 53.0, -1.0, 14.0, 2.4),            # tower to the far pinnacle
    (-0.3, 11.0, 24.6, -39.6, 8.0, _pole(1), 1.3),         # hall roof to the pole above the second big turn
    (-45.2, -20.6, _pole(0), -2.6, -22.8, _pole(2), 1.2),   # over the lower village, foot of the climb to the first big turn
    (15.0, 11.0, 24.6, 23.5, 5.0, 21.6, .8),              # hall roof to the stable
    (26.9, -0.3, 8.4, 45.05, -0.3, 8.6, 1.2),             # bridge-edge poles, clear of both portal roofs
    (0.0, 10.7, 23.0, 19.5, 10.7, 23.0, .6),              # bunting across the courtyard
]


# ---- prayer wheels ----------------------------------------------------------------------------------------------------
# Hand prayer wheels: a drum on a spindle at hand height, turned clockwise by someone passing with the wheel on their
# right. One mala of 108 goes up the climb (climb.WHEEL_RUNS), 20 stand on the court, and the Prayer wheels setting shows
# all of them or none. Wheels rest until a villager passes and gives each one a turn. The court's west row and the hall
# front open for the gate and the pack yak's way to the hall door.
WHEEL_SPACING = climb.WHEEL_SPACING
WHEEL_R = 0.2                     # drum radius; the drum spans 0.55-1.25 m above the floor, its roof 1.6-1.72 m
PRAYER_WHEELS_DEFAULT = 1
CLIMB_RUN = 'the climb'
WHEEL_RUNS = [
    (CLIMB_RUN, None, None, None),
    ('the courtyard west approach', COURT_Z, [(-.55, 2.75), (-.55, 10.35)], (-1.0, 0.0)),
    ('the hall front west of the door', COURT_Z, [(1.4, 10.75), (5.4, 10.75)], (0.0, -1.0)),
    ('the hall front stacked pairs', COURT_Z, [(8.1, 10.75), (13.25, 10.75)], (0.0, -1.0)),
]
# No wheel stands here (x0, y0, x1, y1): the way in from the gate, and the swing of the pack yak at the hall door.
WHEELS_CLEAR = [(-2.0, 2.9, 2.0, 9.2), (-.2, 9.2, 2.0, 11.0)]


def _slots_along(pts, spacing, start=0.3):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int((L - 2 * start) / spacing) + 1
        for i in range(max(0, n)):
            u = (start + i * spacing) / L
            out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, (x1 - x0) / L, (y1 - y0) / L))
    return out


def _make_wheels():
    out = []  # (x, y, base z, facing x, facing y, run)
    for name, z, pts, face in WHEEL_RUNS:
        if name == CLIMB_RUN:
            out += [slot + (name,) for slot in climb.wheel_slots()]
            continue
        stacked = name.endswith('stacked pairs')
        for x, y, ux, uy in _slots_along(pts, .8 if stacked else WHEEL_SPACING):
            if any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in WHEELS_CLEAR):
                continue
            out.append((round(x, 3), round(y, 3), z, face[0], face[1], name + (' lower' if stacked else '')))
            if stacked:
                out.append((round(x, 3), round(y, 3), z + .75, face[0], face[1], name + ' upper'))
    return out


WHEELS = _make_wheels()
PRAYER_WHEELS_MAX = len(WHEELS)


# ---- low walls along the lane, boulders and shrubs (for the look; all solid for the checks) --------------------------
WALL_OFFSET = climb.HALF_W + .2


def _make_walls():
    """Dry-stone walls half a metre high along the lane's edges where the ground beyond falls away, following its slope;
    open at every door, prayer wheel, bend and flag pole: (x0, y0, z0, x1, y1, z1) of each piece's foot."""
    out = []
    ways = [(door_points(h)[0], door_points(h)[2]) for h in HOUSES + [BYRE]]
    for side in (1, -1):                                         # right, then left, going up
        s = 1.0
        while s < climb.WALK.length - 8.5:
            ends = []
            for v in (s, s + 1.2):
                (x, y, z), (hx, hy) = climb.WALK.at(v)
                px, py = x + side * hy * WALL_OFFSET, y - side * hx * WALL_OFFSET
                ends.append((px, py, climb.ground(px, py), x + side * hy * 4.0, y - side * hx * 4.0, z))
            s += 1.2
            (x0, y0, z0, u0, v0, l0), (x1, y1, z1, u1, v1, l1) = ends
            if z0 is None or z1 is None or not .8 < math.dist((x0, y0), (x1, y1)) < 1.6:
                continue
            drop = max(l - (g if g is not None else -9) for g, l in ((climb.ground(u0, v0), l0), (climb.ground(u1, v1), l1)))
            mid = ((x0 + x1) / 2, (y0 + y1) / 2)
            pts = ((x0, y0), mid, (x1, y1))
            if drop < .8 or any(pip(climb.PAVED, *p) or abs(z - climb.lane_z(*p)) > .25 for p, z in zip(pts, (z0, (z0 + z1) / 2, z1))):
                continue
            if any(seg_dist(p, a, b) < 1.0 for p in pts for a, b in ways):
                continue
            if any(math.hypot(p[0] - w[0], p[1] - w[1]) < .55 for p in pts for w in WHEELS):
                continue
            if any(pip(rect_poly(h[2], h[3], h[5], h[6], h[4], .3), *p) for p in pts for h in HOUSES + [BYRE]):
                continue
            if any(math.hypot(p[0] - x, p[1] - y) < .6 for p in pts for x, y, *_ in FLAG_POLES):
                continue
            out.append(tuple(round(v, 3) for v in (x0, y0, z0, x1, y1, z1)))
    return out


WALLS = _make_walls()


def footing(x, y, w, d, hd):
    """The lowest ground under a w x d footprint: where a thing that stands on a slope has to start (None over an edge)."""
    fp = rect_poly(x, y, w, d, hd)
    z = [ground(*p) for p in fp + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(fp, fp[1:] + fp[:1])] + [(x, y)]]
    return None if None in z else min(z)


def _make_decor():
    """Boulders and shrubs scattered over the open hillside (fixed seed), clear of the lane, houses, wheels, walls and the
    grazing yaks, each bedded at the lowest ground under it: (kind, x, y, z, w, d, h, heading deg)."""
    import random
    rng = random.Random(11)
    out = []
    ways = [(door_points(h)[0], door_points(h)[2]) for h in HOUSES + [BYRE]]
    for _ in range(4000):
        if len(out) >= 50:
            break
        x, y = rng.uniform(-48, -2), rng.uniform(-33, 18)
        kind = 'boulder' if len(out) < 22 else 'shrub'
        steep = climb.slope(x, y)
        if steep is None or steep > (1.1 if kind == 'boulder' else .6):
            continue
        if pip(climb.PAVED, x, y) or min(seg_dist((x, y), a, b) for a, b in zip(climb.PAVED, climb.PAVED[1:])) < 1.5:
            continue
        if any(pip(rect_poly(h[2], h[3], h[5], h[6], h[4], 1.3), x, y) for h in HOUSES + [BYRE]):
            continue
        if any(seg_dist((x, y), a, b) < 1.4 for a, b in ways) or any(math.hypot(x - w[0], y - w[1]) < 1.3 for w in WHEELS):
            continue
        if any(math.hypot(x - hx, y - hy) < 2.4 for hx, hy, *_ in HERD) or any(math.hypot(x - px, y - py) < 1.0 for px, py, *_ in FLAG_POLES):
            continue
        if any(math.hypot(x - o[1], y - o[2]) < 2.4 for o in out):
            continue
        if kind == 'boulder':
            s_ = rng.uniform(.7, 1.9)
            w, d, h, hd = s_ * rng.uniform(.8, 1.3), s_, s_ * rng.uniform(.55, .95), rng.uniform(0, 90)
        else:
            r = rng.uniform(.45, .8)
            w, d, h, hd = 2 * r, 2 * r, r * rng.uniform(1.1, 1.8), rng.uniform(0, 45)
        z = footing(x, y, w * .7, d * .7, hd)
        if z is None or footing(x, y, w + .4, d + .4, hd) is None or ground(x, y) > z + .4 * h:      # or it would be buried
            continue
        out.append((kind, round(x, 2), round(y, 2), round(z, 3), round(w, 2), round(d, 2), round(h, 2), round(hd, 1)))
    return out


DECOR = _make_decor()


# ---- the level around the layout: cameras, light, cells and the second pass --------------------------------------------
# The Still view (Camera motion: Still) is the fitted view, as is Journey stop 1. For close-up captures only, build with
# GOMPA_STILL=x,y,z,tx,ty,tz to stand it anywhere; with GOMPA_FOLLOW=pk (the pack yak), vl0 or vl1 (the villagers going up
# and coming down) as well, those six numbers are offsets from that walker.
STILL = tuple(map(float, os.environ['GOMPA_STILL'].split(','))) if 'GOMPA_STILL' in os.environ else CONCEPT_VIEW
FOLLOW = os.environ.get('GOMPA_FOLLOW', '')
LAPS_PER_QUARTER = 3
LAP_EASE = .08
HOLD_HOUR, HOLD_QUARTER = 26.0, 10.0
SHOT_LEAD, SHOT_RELEASE = 20.0, 8.0

DAWN, DUSK = 19800.0, 63000.0
LIGHTS = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .05, 0.)),
          ('Ambient', (.30, .32, .42), (.62, .62, .60), (.05, .02, 0.)))
DANCER_CELL, SOLO_CELL, DRUM_CELL, SNOW_CELL0 = 230, 231, 232, 240
SPLIT_DANCER_CELL, SPLIT_SOLO_CELL = 235, 236
SKY_CELLS = (284, 285, 286)
# Visibility mailboxes of the movers and the settings-driven scenery. Each walker has its own cell, so it can go in at a
# door or down the well on its own (the caravan walks 3 m apart). Houses, their lit windows and the prayer wheels have
# one cell per site, so the Houses and Prayer wheels settings switch whole sites on and off.
CARAVAN_CELLS = (204, 217, 218, 219)          # caravan yaks 1 to 3, the herder
PACK_CELL, VILLAGER_CELL0, VULTURE_CELL, DIALLIT_CELL, LAMP_CELL0 = 205, 206, 208, 210, 211
DIAL_CELL, RACK_CELL = 1140, 1141
HORN_MORPH_CELL0 = 1142                                   # 10 cells: six weights, tint R G B, glow (both horns)
SMOKE_CELLS = (209, 221, 222)
PERFORMANCE_VISIBILITY = {
    'Cliffs and court': (223, ('Rock',)),
    'Terraces': (224, ('Terraces',)),                       # the hillside's earth and the lane's paving
    'Retaining walls': (225, ('Walls',)),
    'Waterfall': (226, ('WaterfallLip', 'WaterfallLedge', 'WaterfallBrink', 'FallSheet0', 'FallFlume', 'Spray')),
    'Waterfall streaks': (229, ('FallSheet1',)),
    'Prayer flags': (227, tuple(f'String{i}' for i in range(len(STRINGS)))),
}
TERRACE_OPT_CELL = 228
TERRACE_SIDE_CELL, TERRACE_SIDE_SMALL_CELL = 233, 234
FALL_ORIGINAL_CELL, FALL_SIMPLIFIED_CELL = 202, 203
CLOUD_TRANSLUCENT_CELL, CLOUD_OPAQUE_CELL = 215, 216      # the Cloud sea setting: mist layers and floor, or one opaque sea
# The cost cut (docs/plans/2026-12-03-gompa-layout-and-paths.md, "Cost cut"): the wheel slots are drawn as static
# meshes, one per chunk of consecutive slots (WHEEL_CHUNKS; the default 108 is a chunk boundary), each shown while the
# whole chunk is below the setting; the slots of the one part-filled chunk are shown by WHEEL_PARTS movable wheels; and
# a wheel being turned is covered by one of WHEEL_TURNERS drums (a little wider than the drum), placed on it for its turn.
WHEEL_CHUNKS = [0, PRAYER_WHEELS_MAX]
WHEEL_PARTS = 0  # the On/Off setting never needs a partially populated chunk
WHEEL_TURNERS = 12                                        # turning drums: more than a villager ever has turning at once
WHEEL_CHUNK_CELL0 = 1000                                  # 26 cells: chunk c shows while its last slot is below the setting
WHEEL_PART_CELL0 = 1030                                   # 19 cells: movable wheel j stands on slot (chunk start + j)
WHEEL_TURN_CELL0 = 1060                                   # 24 cells: a turning drum
HOUSE_BLOCK = 4                                           # houses are drawn four at a time where a whole block is shown
HOUSE_CELL0 = 1520                                        # 24 cells: house site k on its own (the part-filled block)
LIT_CELL0 = 1550                                          # 24 cells: its lit windows on their own
LINE_CELL0 = 1575                                         # 3 cells: a washing line or bunting, with the later of its houses
HOUSE_BLOCK_CELL0 = 1580                                  # 6 cells: houses 4b to 4b+3 in one mesh, while all four are shown
LIT_BLOCK_CELL0 = 1590                                    # 6 cells: their lit windows in one mesh, while all four are lit


def dial_fraction(view=None):
    """The dial's height as a fraction of the picture's height from `view` (the Still view by default)."""
    view = view or STILL
    d = math.dist(view[:3], (DIAL['x'], DIAL['y'], DIAL['z']))
    return 2 * DIAL['r'] / (2 * d * math.tan(math.radians(30)))


CARAVAN_YAKS = 3
VILLAGERS = 2
PERSON_HEM = .42                  # a walker's robe stops here; the legs swing below it
YAK_HIP = .6                      # a yak's hip height at scale 1

# Vultures: orbit centre, radius, height, period in seconds.
VULTURES = [((12.0, 8.0), 17.0, 31.0, 47.0), ((10.0, 6.0), 22.0, 36.0, 61.0)]
# Cloud puffs drifting on the cloud top: x, y, z, radius.
CLOUDS = [(-10, -12, CLOUD_Z + 1.2, 20), (26, -8, CLOUD_Z + 2.0, 15), (6, -18, CLOUD_Z + .6, 26)]

# Chimneys: the house sites whose smoke rises in the mornings and evenings (sites 1 to 3, in every count above 2).
CHIMNEYS = [0, 1, 2]
SMOKE_PUFFS = 3


def chimney(k):
    """World (x, y, z) of house site k's chimney top."""
    name, typ, cx, cy, yaw, w, d, h, z = HOUSES[k]
    x, y = local_xy(cx, cy, yaw, w * .25, d * .2)
    return x, y, z + h + 1.15


# The waterfall pours off the crag on the pillar's front into the mist; the water wheel turns beside it.
FALL = {'x': 20.6, 'y': -2.45, 'z0': 17.0, 'z1': CLOUD_Z, 'w': 1.5}   # z0 was 12.5: "not tall enough" (Will, 2026-12-04)
WATERWHEEL = (23.3, -2.5, 7.9, 1.6)           # x, y, z centre, radius (paddle tips at +0.25); the axle runs along y. An
# overshot wheel (Will, 2026-12-04: "1. A") on a trestle on the crag east of the fall, its paddles clear of the fall,
# fed over its top by FLUME; it turns +b, the direction Will confirmed on cast1 seeing the flume up close. History: beside the fall at x 23 ("not lined up"), centred in it ("it can't be in the
# center of the waterflow"), west of it with the water through its paddles, then this.
WHEEL_FOOT = 6.0                              # the crag top the trestle stands on
FLUME = (20.9, 23.5, -2.72, 10.7, 9.95)       # x where it leaves the fall, x of its lip (past the wheel's top), y, z at each end
FALL_GROUPS = 3
# The streaks flow at a steady opacity (Will, 2026-12-04: the fade-in/fade-out per group "looks more like pulsating rather
# than flowing"). Each moving layer repeats every FALL_SPACING (the front sheet every FALL_SHEET_SPACING) and falls one
# spacing per period, so its wrap is no jump anywhere except at the top, where an opaque glassy brink FALL_BRINK tall
# hides it ("the waterfall has a gap at the top"), and at the bottom, inside the spray and the mist.
FALL_OPACITY = .55                                 # the streaks' material opacity (three layers overlap)
FALL_SPACING, FALL_SHEET_SPACING = 2.4, 2.0
FALL_PERIODS, FALL_SHEET_PERIOD = (.9, 1.05, 1.2), 1.1   # seconds each streak layer, and the front sheet, takes to fall one spacing
FALL_BRINK = 2.5                                   # the brink covers the top this far down: more than either spacing
PLUME = (53.0, -1.0, 14.3)                    # the far pinnacle's snowy crest


def _line(i, j, sag, kind):
    """A washing line or bunting from house site i's eaves to site j's: (x0, y0, z0, x1, y1, z1, sag, kind)."""
    a, b = HOUSES[i], HOUSES[j]
    ends = []
    for p, q in ((a, b), (b, a)):
        ang = math.atan2(q[3] - p[3], q[2] - p[2])
        local_angle = ang - math.radians(p[4])
        dx, dy = abs(math.cos(local_angle)), abs(math.sin(local_angle))
        r = min(p[5] / (2 * dx) if dx > 1e-9 else float('inf'),
                p[6] / (2 * dy) if dy > 1e-9 else float('inf')) + .35
        ends.append((p[2] + r * math.cos(ang), p[3] + r * math.sin(ang), p[8] + p[7] - .15))
    return ends[0] + ends[1] + (sag, kind)


# Washing and bunting between neighbouring houses 4-7 m apart, clear of the lane and the wheels, with the fin deformer like
# the prayer flags.
LINE_HOUSES = [(HOUSE_INDEX[a], HOUSE_INDEX[b]) for a, b in (('H7', 'H14'), ('H3', 'H11'), ('H12', 'H19'))]
LINES = [_line(i, j, .5, kind) for (i, j), kind in zip(LINE_HOUSES, ('cloth', 'pennant', 'cloth'))]
PENNANT_COLOURS = ('flagred', 'flagyellow', 'flagblue', 'flagwhite', 'flaggreen')
FLAG_PITCH, FLAG_W, FLAG_H = .60, .52, .56
FLAG_COLOURS = ('flagblue', 'flagwhite', 'flagred', 'flaggreen', 'flagyellow')
def _foot(x, y):
    return round(ground(x, y) + .03, 3)


LAMPS = [  # butter lamps: x, y, z per flicker group: by the gate, inside it, and along the courtyard
    [(GATE['x0'] - .3, GATE['y'] - 1.7, _foot(GATE['x0'] - .3, GATE['y'] - 1.7)), (GATE['x0'] - .3, GATE['y'] + 1.7, _foot(GATE['x0'] - .3, GATE['y'] + 1.7)), (1.6, 1.25, 18.05)],
    [(-1.7, GATE['y'] - 1.8, 18.05), (-1.7, GATE['y'] + 1.8, 18.05), (4.0, 1.25, 18.05)],
    [(6.0, 1.25, 18.05), (11.0, 1.25, 18.05), (13.5, 1.25, 18.05)],
]

# Skydome: the dusk layer is a separately painted alpenglow panorama (Codex), laid over the day and night domes.
DUSK_SOURCE = 'gompa-dusk-source.png'
WARM_OPACITY = .85
