"""Cloudgate Gompa: every number of the place in one module (metres, WF axes: X right/east, Y away from the front
camera/north, Z up). timeline.py, paths.py, director.py, town.py and generate.py all read it, and so does the plan's
mockup (docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py), so the mockup and the level cannot drift.

Layout 2 (2026-12-03): the monastery top is the first release's; everything beneath it, the village, the trade road
with its gatehouse, spiral tunnel and stable well, the kora and the path network are new.
Plans: docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md, docs/plans/2026-12-03-gompa-layout-and-paths.md.
"""
import math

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

HORNS = {'HornL': (3.0, 10.2, 26.3, -1), 'HornR': (11.0, 10.2, 26.3, 1)}   # base x, y, z, which way it points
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
    (18.5, -2.4, 22.8, -0.6, BASE, 17.0, 'rock'),             # the waterfall's crag: the fall pours off its top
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
# The village hillside: stone-faced terrace pieces at nine heights, each with a wandering front edge (listed west to
# east) and a straight back edge hidden under the piece above it. They are staggered (an eastern chain C, E, G, I and a
# western one A, B, D, F, H), and C and B jut out over the pieces below as small promontories, so no two pieces line up
# and the houses on them do not stand in rows. name, top z, front edge [(x, y)], back y.
BANDS = [
    ('A', 11.0, [(-46, 6.0), (-41, 4.2), (-36, 5.4), (-31, 3.8), (-27, 5.0), (-22.5, 6.2), (-19, 7.6)], 13.0),
    ('B', 9.5, [(-46, -1.6), (-42, -2.8), (-39.0, -2.0), (-38.4, -6.8), (-34.6, -7.2), (-34.0, -2.4), (-28.5, -0.8),
                (-24, -1.6), (-19.5, -0.2), (-15.5, -1.0), (-13.6, 0.4)], 10.0),
    ('C', 8.0, [(-32, -7.6), (-28.5, -9.2), (-26.0, -8.6), (-25.4, -12.8), (-21.2, -13.4), (-20.0, -9.6), (-16.5, -8.6),
                (-12.5, -9.8), (-8.5, -8.8), (-5, -9.6), (-2.2, -8.2)], 1.0),          # the stair terrace
    ('D', 7.0, [(-46, -9.0), (-42.5, -10.6), (-38.5, -9.2), (-35, -10.8), (-31, -10.0)], -2.0),
    ('E', 5.5, [(-30, -16.0), (-26.5, -14.8), (-22.5, -16.6), (-18.5, -15.2), (-14.5, -16.8), (-10.5, -15.4), (-6.5, -16.4),
                (-3, -14.8), (0.5, -13.6)], -7.0),
    ('F', 4.0, [(-46, -16.0), (-42, -17.6), (-38, -15.8), (-34.5, -17.4), (-30.5, -16.6)], -9.0),
    ('G', 3.0, [(-28, -22.5), (-23.5, -21.0), (-19, -22.8), (-14.5, -21.4), (-10, -23.0), (-5.5, -21.6), (-1.5, -22.6),
                (2.0, -20.8)], -9.5),
    ('H', 1.5, [(-46, -23.0), (-41.5, -24.6), (-37, -22.8), (-33, -24.2), (-29, -23.4)], -14.0),
    ('I', 0.5, [(-26, -28.0), (-20, -29.2), (-14, -27.4), (-8, -28.6), (-4, -27.6)], -19.0),
]
BAND_Z = {name: z for name, z, _, _ in BANDS}


def band_poly(front, back):
    """The terrace piece's outline, counter-clockwise: the front edge west to east, then the back corners."""
    return [tuple(p) for p in front] + [(front[-1][0], back), (front[0][0], back)]


BAND_POLY = {name: band_poly(f, b) for name, z, f, b in BANDS}
VILLAGE_ROCK = [  # the hillside behind and beside the village (x0, y0, x1, y1, z0, z1, colour)
    (-47.0, 12.0, -8.0, 22.0, BASE, 15.0, 'rock'),              # the ridge behind terrace A
    (-13.6, 1.0, -8.0, 12.0, BASE, 13.0, 'rockdark'),           # the crag between terrace B and the stair's shoulder
    (-19.0, 10.0, -13.6, 12.0, BASE, 12.4, 'rockdark'),
    (-2.2, -9.5, 1.0, -1.5, BASE, 6.5, 'rockdark'),             # the ledge between terrace C and the pillar's foot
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
    (-7.4, -11.0, -3.8, -2.0, 10.5),       # 1.8 m wide: its row of wheels stands along the third flight's flank
    (-11.0, -7.4, -2.0, -0.4, 13.0),
    (-5.6, -2.0, -0.85, 1.0, 15.5),        # 1.85 m wide: its walking line keeps the pack yak's head out of the shoulder
]
LANDINGS = [  # x0, x1, y0, y1, z
    (-13.0, -11.0, -5.4, -3.8, 8.0),
    (-7.4, -5.6, -5.4, -2.2, 10.5),
    (-12.8, -11.0, -3.8, -0.4, 13.0),
    (-7.4, -5.6, -2.2, 1.0, 15.5),
]
# Prayer wheels up the stair (the cost-cut plan): one on each tread but the lowest, on the right-hand side of a walker
# going up, so each flight's walking line keeps 0.82 m from its row (the pack yak's side 0.17 m from a drum; a villager
# passes within WHEEL_REACH and turns each one). (y of the wheels, y of the walking line, facing) a flight.
STAIR_WHEEL_Y = [(-5.18, -4.36, (0.0, 1.0)), (-2.46, -3.28, (0.0, -1.0)), (-1.78, -0.96, (0.0, 1.0)), (-0.63, 0.19, (0.0, 1.0))]


def stair_wheel_slots():
    """The stair run's wheels, going up: (x, y, tread top z, facing x, facing y), the drum centred on its tread."""
    out = []
    for (x0, x1, y0, y1, zb), (wy, ly, face) in zip(FLIGHTS, STAIR_WHEEL_Y):
        d = 1 if x1 > x0 else -1
        for i in range(1, STAIR_STEPS):
            out.append((round(x0 + d * STAIR_TREAD * (i + .5), 3), wy, zb + STAIR_RISE * (i + 1), face[0], face[1]))
    return out

# ---- the village ----------------------------------------------------------------------------------------------------
# Four house shapes (width, depth, wall height), each shared by several sites: in the engine, four meshes placed as
# actors with a heading. The byre is the pack yak's shed.
HOUSE_TYPES = {'cottage': (3.2, 2.8, 2.8), 'house': (3.8, 3.2, 3.2), 'tall': (3.6, 3.4, 4.4), 'long': (5.0, 3.0, 3.0),
               'byre': (3.6, 3.2, 2.6)}
# The 24 house sites in their placement order: the Houses setting shows the first N, so changing it adds or removes the
# next whole house and never moves the rest. Sites 1-14 are all in the Still view, spread over the village so that a
# small count still reads as a scattered village; 15-24 fill the western pieces and the lowest ones, seen on the Journey.
# Each house faces the lane it is reached from, turned up to 30 degrees off it, at its own setback: positions found by
# a nearest-valid-spot search from hand-picked targets (on one level, clear of the terrace above, of lanes, of other
# houses and their paths), then frozen here. name, shape, centre x, y, heading (degrees; 0 = door facing south).
HOUSES_RAW = [
    ('H1', 'house', -11.56, -12.03, 11.7), ('H2', 'tall', -18.31, -4.0, 11.9), ('H3', 'long', -24.97, 2.91, 22.3),
    ('H4', 'cottage', -4.29, -17.78, -20.7), ('H5', 'cottage', -5.7, -11.71, 16.5), ('H6', 'house', -27.79, -3.73, 4.7),
    ('H7', 'tall', -15.81, 3.29, -14.4), ('H8', 'house', -16.37, -11.16, -3.3), ('H9', 'cottage', -35.54, 2.04, -0.9),
    ('H10', 'house', -23.42, -9.84, 169.4), ('H11', 'house', -30.9, 8.64, 30.3), ('H12', 'cottage', -24.12, 10.08, 10.8),
    ('H13', 'cottage', -19.88, 5.53, 17.6), ('H14', 'cottage', -36.55, -3.15, 155.1), ('H15', 'tall', -11.24, -17.99, 25.1),
    ('H16', 'long', -41.95, -5.77, -15.7), ('H17', 'cottage', -27.97, -11.89, 6.0), ('H18', 'cottage', -37.77, 9.98, -2.6),
    ('H19', 'house', -25.62, -18.17, 16.4), ('H20', 'cottage', -41.36, -13.0, -19.1), ('H21', 'cottage', -8.49, -24.5, 26.7),
    ('H22', 'house', -40.96, 1.26, 11.6), ('H23', 'house', -35.27, -12.73, 12.7), ('H24', 'tall', -40.74, -20.2, 14.2),
]
HOUSES_MAX = len(HOUSES_RAW)        # 24: the Houses setting's range is 0-24
HOUSES_DEFAULT = 14                 # every house the Still view sees
BYRE_RAW = ('Byre', 'byre', -22.8, -3.0, 4.0)     # on the stair terrace, wide door facing the lane; always there
HERD = [(-6.0, -6.4, 8.0, .25, 1.0), (-2.4, -11.2, 5.5, .52, .75), (-43.2, 9.0, 11.0, .05, 1.0),
        (-32.5, -20.0, 1.5, .62, 1.0), (-44.0, -20.0, 1.5, .20, .7)]   # grazing in place: x, y, z, heading (rev), scale
# Each grazing yak stands on its terrace with ground at least 2.5 m x scale all round (tests/test_monastery_layout.py):
# HerdYak3 stood over the void in front of terrace H until 2026-12-03, and HerdYak2 2 m from the west end of terrace A; both
# moved to spots that leave every prayer-wheel slot where it was.
FLAG_POLES = [(-14.0, -8.4, 8.0, 4.2), (-44.0, 3.0, 9.5, 4.0), (1.4, -17.4, 3.0, 4.0)]   # x, y, foot z, height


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
    """The height of the ground at (x, y): the highest terrace piece or rock block there (None over the void)."""
    best = None
    for name, z, _, _ in BANDS:
        if pip(BAND_POLY[name], x, y):
            best = z if best is None else max(best, z)
    for x0, y0, x1, y1, z0, z1, _ in PILLAR + VILLAGE_ROCK + FAR:
        if x0 <= x <= x1 and y0 <= y <= y1:
            best = z1 if best is None else max(best, z1)
    return best


def seg_dist(p, a, b):
    ax, ay = a[0], a[1]
    dx, dy = b[0] - ax, b[1] - ay
    L2 = dx * dx + dy * dy
    u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy)


# Houses with their floor height: (name, shape, centre x, y, heading, w, d, h, z)
HOUSES = [(n, t, x, y, yaw) + HOUSE_TYPES[t] + (top_z(x, y),) for n, t, x, y, yaw in HOUSES_RAW]
BYRE = BYRE_RAW + HOUSE_TYPES['byre'] + (top_z(BYRE_RAW[2], BYRE_RAW[3]),)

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
_ly = [ly for wy, ly, face in STAIR_WHEEL_Y]       # each flight's walking line, 0.82 m left of its wheels
node('F1a', -11.0, _ly[0], 8.0); node('F1b', -7.4, _ly[0], 10.5)
node('L1a', -6.5, _ly[0], 10.5); node('L1b', -6.5, _ly[1], 10.5)
node('F2a', -7.4, _ly[1], 10.5); node('F2b', -11.0, _ly[1], 13.0)
node('L2a', -11.9, _ly[1], 13.0); node('L2b', -11.9, _ly[2], 13.0)
node('F3a', -11.0, _ly[2], 13.0); node('F3b', -7.4, _ly[2], 15.5)
node('L3a', -6.5, _ly[2], 15.5); node('L3b', -6.5, _ly[3], 15.5)
node('F4a', -5.6, _ly[3], 15.5); node('F4b', -2.0, _ly[3], 18.0)
node('TL', -1.2, 0.2, 18.0); node('TL2', -1.0, 1.6, 18.0)
node('CW', 0.6, 2.2, 18.0); node('CN', 0.6, 10.4, 18.0)
node('HDo', HALL_WEST_DOOR[0], HALL_WEST_DOOR[1], 18.0); node('HDi', HALL_WEST_DOOR[0], HALL_WEST_DOOR[1] + 1.4, 18.0)
for a, b, kind in (('SF', 'F1a', 'landing'), ('F1a', 'F1b', 'stair'), ('F1b', 'L1a', 'landing'), ('L1a', 'L1b', 'landing'),
                   ('L1b', 'F2a', 'landing'), ('F2a', 'F2b', 'stair'), ('F2b', 'L2a', 'landing'), ('L2a', 'L2b', 'landing'),
                   ('L2b', 'F3a', 'landing'), ('F3a', 'F3b', 'stair'), ('F3b', 'L3a', 'landing'), ('L3a', 'L3b', 'landing'),
                   ('L3b', 'F4a', 'landing'), ('F4a', 'F4b', 'stair'), ('F4b', 'TL', 'court'), ('TL', 'TL2', 'court'),
                   ('TL2', 'CW', 'court'), ('CW', 'CN', 'court'), ('CN', 'HDo', 'court')):
    edge(a, b, kind, 'on the stair' if kind in ('stair', 'landing') else 'on the courtyard')
edge('HDo', 'HDi', 'door', 'in the hall (hidden)')
# The kora: the clockwise circuit round the hall and the chorten that the villager going up walks before going in,
# keeping them (and the prayer wheels along them) on the right: north up the west side, east behind the hall and the
# chorten, south down the pillar's east edge, west through the gap between the stable and the hall, and along the hall
# front to its west door.
KORA = [('KW0', -1.15, 2.4), ('KW1', -1.15, 19.9), ('KN1', 15.95, 19.9), ('KN2', 16.6, 19.1), ('KN3', 23.4, 19.1),
        ('KE1', 23.4, 11.0), ('KE2', 15.6, 10.6), ('KG', 13.7, 10.55), ('KF', 13.2, 10.0), ('KF2', 1.6, 10.0)]
#   (round the chorten east of the hall too, so its ring of wheels is on the walker's right)
CHORTEN = (19.5, 15.3)              # a stupa on the monastery top, east of the hall, ringed by prayer wheels
for name, x, y in KORA:
    node(name, x, y, COURT_Z)
for a, b in zip(['TL2'] + [k[0] for k in KORA], [k[0] for k in KORA] + ['CN']):
    edge(a, b, 'kora', 'on the kora')

# The village lanes: polylines (x, y, z) wandering along the terrace pieces; consecutive points at different heights
# are a flight of steps (rise 0.3125 m, tread 0.42-0.48 m). Lanes meet where they share a point; the stair foot is SF.
LANES = [
    ('C', [(-12.5, -4.6, 8), (-14.4, -6.4, 8), (-16.6, -7.2, 8), (-20.6, -7.9, 8), (-24.6, -6.4, 8), (-28.6, -7.6, 8), (-31.0, -5.6, 8), (-31.7, -5.2, 8)]),
    ('Ce', [(-12.5, -4.6, 8), (-11.6, -6.6, 8), (-8.6, -7.4, 8), (-5.2, -8.0, 8), (-3.2, -7.2, 8)]),
    ('Cb', [(-14.4, -6.4, 8), (-15.0, -2.6, 8), (-15.0, -0.4, 9.5)]),
    ('B', [(-15.0, -0.4, 9.5), (-17.4, 0.4, 9.5), (-19.5, 0.7, 9.5), (-24.0, -0.7, 9.5), (-28.5, 0.1, 9.5), (-33.0, -1.5, 9.5),
           (-37.5, -0.3, 9.5), (-42.0, -1.9, 9.5), (-44.6, -0.9, 9.5)]),
    ('BA', [(-32.0, -1.15, 9.5), (-32.0, 1.9, 9.5), (-32.0, 4.3, 11)]),
    ('A', [(-21.4, 8.4, 11), (-24.0, 7.2, 11), (-27.4, 6.0, 11), (-32.0, 4.3, 11), (-36.0, 6.3, 11), (-40.6, 5.2, 11)]),
    ('CD', [(-31.7, -5.2, 8), (-33.05, -5.2, 7)]),
    ('D', [(-33.05, -5.2, 7), (-33.4, -8.6, 7), (-35.0, -9.4, 7), (-38.6, -8.3, 7), (-42.5, -9.7, 7), (-45.0, -8.6, 7)]),
    ('CE', [(-8.6, -7.4, 8), (-8.6, -8.6, 8), (-8.6, -11.96, 5.5), (-8.6, -14.6, 5.5)]),
    ('E', [(-1.0, -12.6, 5.5), (-4.6, -14.0, 5.5), (-8.6, -14.6, 5.5), (-10.6, -14.6, 5.5), (-14.6, -15.8, 5.5), (-18.6, -14.4, 5.5),
           (-22.6, -15.6, 5.5), (-26.6, -14.0, 5.5), (-29.2, -15.0, 5.5)]),
    ('EG', [(-18.6, -14.4, 5.5), (-18.6, -14.9, 5.5), (-18.6, -18.26, 3.0), (-18.6, -21.6, 3.0)]),
    ('G', [(1.0, -20.4, 3), (-1.5, -21.6, 3), (-5.5, -20.7, 3), (-10.0, -22.0, 3), (-14.5, -20.5, 3), (-18.6, -21.6, 3), (-23.5, -20.1, 3), (-27.0, -21.4, 3)]),
    ('GI', [(-12.0, -21.85, 3), (-12.0, -22.0, 3), (-12.0, -25.36, 0.5), (-12.0, -26.7, 0.5)]),
    ('I', [(-5.0, -26.8, 0.5), (-8.0, -27.7, 0.5), (-12.0, -26.7, 0.5), (-14.0, -26.5, 0.5), (-20.0, -28.3, 0.5), (-24.5, -27.2, 0.5)]),
    ('DF', [(-38.6, -8.3, 7), (-38.6, -9.0, 7), (-38.6, -12.36, 4), (-38.6, -15.0, 4)]),
    ('F', [(-44.6, -16.0, 4), (-42.0, -16.7, 4), (-38.6, -15.0, 4), (-34.5, -16.5, 4), (-31.4, -15.8, 4)]),
    ('FH', [(-36.0, -15.75, 4), (-36.0, -16.4, 4), (-36.0, -19.76, 1.5), (-36.0, -22.0, 1.5)]),
    ('H', [(-44.6, -22.2, 1.5), (-41.5, -23.6, 1.5), (-36.0, -22.0, 1.5), (-33.0, -23.3, 1.5), (-30.0, -22.6, 1.5)]),
]
STEP_RISE = 0.3125
# Every lane segment, as (a, b, lane name): a flight when a and b differ in height
LANE_SEGS = [(p, q, ln) for ln, pts in LANES for p, q in zip(pts, pts[1:])]


def is_flight(a, b):
    return abs(a[2] - b[2]) > .01


def door_points(h, depth=1.2):
    """A house's door (on its front face), the point inside it, and its yard point 0.9 m in front of the door."""
    name, typ, cx, cy, yaw, w, d, hh, z = h
    door = local_xy(cx, cy, yaw, 0, -d / 2)
    inside = local_xy(cx, cy, yaw, 0, -d / 2 + depth)
    yard = local_xy(cx, cy, yaw, 0, -d / 2 - 0.9)
    return (door[0], door[1], z), (inside[0], inside[1], z), (yard[0], yard[1], z)


def nearest_on_level_lanes(p):
    """The nearest point to p on a level lane segment at p's height: (distance, segment index, point)."""
    best = None
    for k, (a, b, ln) in enumerate(LANE_SEGS):
        if is_flight(a, b) or abs(a[2] - p[2]) > .01:
            continue
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        u = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
        q = (a[0] + u * dx, a[1] + u * dy, a[2])
        dd = math.hypot(p[0] - q[0], p[1] - q[1])
        if best is None or dd < best[0]:
            best = (dd, k, q)
    return best


_key = {}


def lane_vertex(p):
    """The node at a lane point, shared by every lane passing it (the stair foot is SF)."""
    k = (round(p[0], 2), round(p[1], 2), round(p[2], 2))
    if k not in _key:
        if math.dist(k, N['SF']) < .01:
            _key[k] = 'SF'
        else:
            _key[k] = node(f'V{len(_key)}', *k)
    return _key[k]


# where each house (and the byre) joins its lane
SPURS = {}
_extra = {}
for h in HOUSES + [BYRE]:
    door, inside, yard = door_points(h, 2.0 if h[0] == 'Byre' else 1.2)
    dd, k, q = nearest_on_level_lanes(yard)
    SPURS[h[0]] = (door, inside, yard, q)
    _extra.setdefault(k, []).append(q)
for k, (a, b, ln) in enumerate(LANE_SEGS):
    pts = [a] + sorted(_extra.get(k, []), key=lambda q: math.dist(a[:2], q[:2])) + [b]
    for p, q in zip(pts, pts[1:]):
        if math.dist(p, q) < 1e-6:
            continue
        flight = is_flight(p, q)
        edge(lane_vertex(p), lane_vertex(q), 'steps' if flight else 'lane', 'in the village')
for h in HOUSES + [BYRE]:
    tag = 'BY' if h[0] == 'Byre' else h[0]
    door, inside, yard, q = SPURS[h[0]]
    node(tag + 'o', *door)
    node(tag + 'i', *inside)
    node(tag + 'y', *yard)
    edge(lane_vertex(q), tag + 'y', 'lane', 'in the village')
    edge(tag + 'y', tag + 'o', 'lane', 'in the village')
    edge(tag + 'o', tag + 'i', 'door', 'in the byre (hidden)' if tag == 'BY' else 'at home (hidden)')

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
SHOW_VIEW = FRONT                                     # the hour show starts from the front view and ends at SHOW_RAISED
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
    (2.6, 12.6, 35.2, -14.0, -8.4, 12.2, 2.0),            # tower to the pole at the stair foot
    (11.4, 12.6, 35.2, 53.0, -1.0, 14.0, 2.4),            # tower to the far pinnacle
    (-0.3, 11.0, 24.6, -44.0, 3.0, 13.5, 2.6),            # hall roof to the pole at the west end of terrace B
    (-14.0, -8.4, 12.2, 1.4, -17.4, 7.0, 1.0),            # stair-foot pole down over the terraces to the pole on G
    (15.0, 11.0, 24.6, 23.5, 5.0, 21.6, .8),              # hall roof to the stable
    (25.2, 0.5, 8.4, 46.6, 0.5, 8.6, 1.2),                # along the bridge, gatehouse to far gate
    (0.0, 10.7, 23.0, 19.5, 10.7, 23.0, .6),              # bunting across the courtyard
]


# ---- prayer wheels ----------------------------------------------------------------------------------------------------
# Hand prayer wheels in open galleries: a drum on a spindle at hand height under a little roof, turned clockwise by
# someone passing with the wheel on their right. The Prayer wheels setting (0-234, default 108, a sacred number: a mala
# has 108 beads) shows the first N slots in this placement order: the gallery along the courtyard's front edge (the row
# the Still view sees), the stair, then the kora round the hall. Wheels rest until a villager passes and gives each one
# a turn. Will, 2026-12-04: no ring round the chorten ("remove the prayer wheels in a circle") and the maximum "drop to
# 228ish": 234 is the whole-run boundary there, so every wheel stands on the monastery top or the stair and the village
# lanes have none (plan docs/plans/2026-12-04-gompa-rocks-cliffs-wheel.md, section 6).
WHEEL_SPACING = 0.5
WHEEL_R = 0.2                     # drum radius; the drum spans 0.55-1.25 m above the floor, its roof 1.6-1.72 m
PRAYER_WHEELS_MAX, PRAYER_WHEELS_DEFAULT = 234, 108
DEFAULT_ENDS_IN = 'the kora: behind the hall'      # the one run the default 108 may stop part-way along
WHEEL_RUNS = [  # name, z, slot line [(x, y)] (or a ring: centre, radius, count), facing (the side the turner stands on)
    ('the courtyard front, outer row', COURT_Z, [(0.25, -0.25), (23.0, -0.25)], (0.0, -1.0)),
    ('the stair, right-hand side going up', None, ('stair',), None),
    #   the default, 108, ends 11 wheels into 'the kora: behind the hall': the front row (45), the stair (28), the kora's
    #   courtyard west edge (15) and hall west wall (9), then 11 of the 30 behind the hall
    ('the kora: courtyard west edge', COURT_Z, [(-0.55, 2.75), (-0.55, 10.35)], (-1.0, 0.0)),
    ('the kora: hall west wall', COURT_Z, [(-0.55, 13.9), (-0.55, 18.9)], (-1.0, 0.0)),
    ('the kora: behind the hall', COURT_Z, [(-0.2, 19.3), (14.9, 19.3)], (0.0, 1.0)),
    ('the kora: hall front, east of the door', COURT_Z, [(13.25, 10.75), (DOOR[0] + DOOR_W + .35, 10.75)], (0.0, -1.0)),
    ('the kora: hall front, west of the door', COURT_Z, [(DOOR[0] - DOOR_W - .35, 10.75), (1.95, 10.75)], (0.0, -1.0)),
    ('the courtyard front, inner row', COURT_Z, [(0.25, 0.35), (23.0, 0.35)], (0.0, 1.0)),
    ('the kora: its north wall, outer row', COURT_Z, [(-0.2, 20.55), (23.0, 20.55)], (0.0, -1.0)),
]
VILLAGE_WHEEL_LANES = ['C', 'Ce', 'Cb', 'E', 'CE', 'B', 'BA', 'G', 'EG', 'A', 'D', 'CD', 'F', 'DF', 'H', 'FH', 'I', 'GI']   # nearest the stair first
GATEHOUSE_RUN = ('the gatehouse ledge', 4.0, [(24.5, 3.3), (27.6, 3.3)], (0.0, -1.0))
WHEEL_LANE_OFFSET = 0.9           # village wheels stand this far from the lane's centre line, both sides


def _slots_along(pts, spacing, start=0.3):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int((L - 2 * start) / spacing) + 1
        for i in range(max(0, n)):
            u = (start + i * spacing) / L
            out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, (x1 - x0) / L, (y1 - y0) / L))
    return out


def _wheel_clear(x, y, z, taken, face=None):
    """A village slot is usable when it stands on its terrace, clear of lanes, steps, house sites, paths, poles, the
    grazing yaks and the other wheels."""
    if top_z(x, y) != z or any(top_z(x + dx, y + dy) != z for dx, dy in ((.3, 0), (-.3, 0), (0, .3), (0, -.3))):
        return False
    for a, b, ln in LANE_SEGS:
        if min(a[2], b[2]) - .01 <= z <= max(a[2], b[2]) + .01 and seg_dist((x, y), a, b) < WHEEL_LANE_OFFSET - .05:
            return False
    for h in HOUSES + [BYRE]:
        if pip(rect_poly(h[2], h[3], h[5], h[6], h[4], .6), x, y):
            return False
        door, inside, yard, q = SPURS[h[0]]
        m = 1.0 if h is BYRE else .65                                # the pack yak's way into the byre is wider
        if abs(h[8] - z) < .01 and (seg_dist((x, y), yard, q) < m or seg_dist((x, y), door, yard) < m):
            return False
        if h is BYRE and math.hypot(x - q[0], y - q[1]) < 1.8:
            return False
    for px, py, pz, ph in FLAG_POLES:
        if math.hypot(x - px, y - py) < .5:
            return False
    for hx, hy, hz, hd, sc in HERD:
        if math.hypot(x - hx, y - hy) < 1.7 * sc + .45:
            return False
    for (ax, ay, az), (bx, by, bz) in zip(dict(LANES)['C'], dict(LANES)['C'][1:]):
        L = math.hypot(bx - ax, by - ay)                         # the pack yak's lane: at a bend its 2 m body sweeps
        ux, uy = (bx - ax) / L * .8, (by - ay) / L * .8           # past the corner, so keep each leg's extension clear
        if abs(az - z) < .01 and seg_dist((x, y), (ax - ux, ay - uy), (bx + ux, by + uy)) < .75:
            return False
    for jx, jy, jz, r in _JUNCTIONS:                            # where lanes meet a yak swings wide as it turns
        if abs(jz - z) < .01 and math.hypot(x - jx, y - jy) < r:
            return False
    for t in taken:
        if abs(t[2] - z) < .5:
            d = math.hypot(x - t[0], y - t[1])
            if d < WHEEL_SPACING - .02 or (face and d < .8 and face[0] * t[3] + face[1] * t[4] < .9):
                return False                                         # a wheel of another gallery, turned another way
    for a, b, c, d in ((-13.0, -5.4, -2.0, 1.0),):              # the stair's footprint
        if a - .4 <= x <= c + .4 and b - .4 <= y <= d + .4:
            return False
    return True


def _junctions():
    """Where lane C (the pack yak's way to the byre) meets another lane, and the stair foot, with the radius kept clear of
    wheels there: a 2 m yak swings its ends wide as it turns. People are short enough to need no such margin."""
    seen = {}
    for ln, pts in LANES:
        for p_ in pts:
            seen.setdefault((round(p_[0], 2), round(p_[1], 2), p_[2]), set()).add(ln)
    out = [(x, y, z, 1.3) for (x, y, z), lns in seen.items() if len(lns) > 1 and 'C' in lns]    # only the pack yak's lane
    sf = LANES[0][1][0]
    return out + [(sf[0], sf[1], sf[2], 1.8)]


_JUNCTIONS = _junctions()


def _make_wheels():
    out = []      # (x, y, z, facing x, facing y, run)
    for name, z, pts, face in WHEEL_RUNS:
        if pts[0] == 'stair':
            out += [(x, y, z_, fx, fy, name) for x, y, z_, fx, fy in stair_wheel_slots()]
            continue
        if pts[0] == 'ring':
            _, (cx, cy), r, n = pts
            for k in range(n):
                a = 2 * math.pi * k / n
                out.append((round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3), z, round(math.cos(a), 4), round(math.sin(a), 4), name))
            continue
        for x, y, ux, uy in _slots_along(pts, WHEEL_SPACING):
            out.append((round(x, 3), round(y, 3), z, face[0], face[1], name))
    for ln in VILLAGE_WHEEL_LANES:
        if ln == 'Ce':                                   # after the stair terrace's lane, the traders' wheels by the gatehouse
            name, z, gpts, face = GATEHOUSE_RUN
            for x, y, ux, uy in _slots_along(gpts, WHEEL_SPACING):
                out.append((round(x, 3), round(y, 3), z, face[0], face[1], name))
        pts = dict(LANES)[ln]
        for side in (1, -1):
            for p, q in zip(pts, pts[1:]):
                if is_flight(p, q):
                    continue
                for x, y, ux, uy in _slots_along([p[:2], q[:2]], WHEEL_SPACING, .45):
                    nx, ny = -uy * side, ux * side           # the side's normal; the wheel faces back toward the lane
                    sx, sy = x + nx * WHEEL_LANE_OFFSET, y + ny * WHEEL_LANE_OFFSET
                    if _wheel_clear(sx, sy, p[2], out, (-nx, -ny)):
                        out.append((round(sx, 3), round(sy, 3), p[2], -nx, -ny, f'lane {ln}'))
    return out[:PRAYER_WHEELS_MAX]


WHEELS = _make_wheels()            # every slot, in placement order (the setting shows the first N)
STAIR_RUN = WHEEL_RUNS[1][0]


def wheel_ground(w):
    """The floor a wheel slot stands on: its tread for the stair run, else the terrain (top_z)."""
    return w[2] if w[5] == STAIR_RUN else top_z(w[0], w[1])

# ---- low walls along the terrace edges, boulders and shrubs (for the look; all solid for the checks) ------------------
def _make_walls():
    """Dry-stone walls 0.5 m high along every terrace front that drops to something lower, broken where a lane or a
    flight comes within 0.9 m, beside a prayer wheel, and here and there at random (fixed seed)."""
    import random
    rng = random.Random(5)
    out = []      # (cx, cy, z, length, heading deg)
    for name, z, front, back in BANDS:
        for (x0, y0), (x1, y1) in zip(front, front[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, round(L / 0.6))
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            nx, ny = -uy, ux                                  # inward (the piece is on the left of its front edge)
            for i in range(n):
                u0, u1 = i / n, (i + 1) / n
                mx, my = x0 + (x1 - x0) * (u0 + u1) / 2, y0 + (y1 - y0) * (u0 + u1) / 2
                cx, cy = mx + nx * .17, my + ny * .17
                tin, tout = top_z(mx + nx * .2, my + ny * .2), top_z(mx - nx * .35, my - ny * .35)
                if tin != z or (tout is not None and tout > z - .4):
                    continue
                if any(min(a[2], b[2]) - .01 <= z <= max(a[2], b[2]) + .01 and seg_dist((cx, cy), a, b) < .9 for a, b, ln in LANE_SEGS):
                    continue
                ends = [(cx + ux * L / n / 2 * k, cy + uy * L / n / 2 * k) for k in (-1, 0, 1)]
                if any(abs(w[2] - z) < .01 and math.hypot(ex - w[0], ey - w[1]) < .6 for w in WHEELS for ex, ey in ends):
                    continue
                if any(abs(h[8] - z) < 3 and pip(rect_poly(h[2], h[3], h[5], h[6], h[4], .3), ex, ey) for h in HOUSES + [BYRE] for ex, ey in ends):
                    continue
                if rng.random() < .08:
                    continue
                out.append((round(cx, 3), round(cy, 3), z, round(L / n + .03, 3), round(math.degrees(math.atan2(uy, ux)), 2)))
    return out


WALLS = _make_walls()


def _make_decor():
    """Boulders and shrubs scattered over the open ground (fixed seed), clear of lanes, houses, wheels, walls and the
    grazing yaks: (kind, x, y, z, w, d, h, heading deg)."""
    import random
    rng = random.Random(11)
    cand = []
    for name, z, front, back in BANDS:
        xs = [p[0] for p in front]
        for k in range(400):
            x = rng.uniform(min(xs), max(xs))
            y = rng.uniform(min(p[1] for p in front) - .5, back)
            if top_z(x, y) == z:
                cand.append((x, y, z))
    rng.shuffle(cand)
    out = []
    for x, y, z in cand:
        kind = 'boulder' if len([o for o in out if o[0] == 'boulder']) < 18 else 'shrub'
        if len(out) >= 50:
            break
        if any(min(a[2], b[2]) - .01 <= z <= max(a[2], b[2]) + .01 and seg_dist((x, y), a, b) < 1.4 for a, b, ln in LANE_SEGS):
            continue
        if any(pip(rect_poly(h[2], h[3], h[5], h[6], h[4], 1.5), x, y) for h in HOUSES + [BYRE]):
            continue
        if any(abs(h[8] - z) < .01 and (seg_dist((x, y), SPURS[h[0]][2], SPURS[h[0]][3]) < 1.0) for h in HOUSES + [BYRE]):
            continue
        if any(math.hypot(x - w[0], y - w[1]) < 1.3 for w in WHEELS if abs(w[2] - z) < .5):
            continue
        if any(math.hypot(x - w[0], y - w[1]) < .7 for w in WALLS if abs(w[2] - z) < .5):
            continue
        if any(math.hypot(x - hx, y - hy) < 2.2 for hx, hy, hz, hd, sc in HERD) or any(math.hypot(x - px, y - py) < 1.0 for px, py, pz, ph in FLAG_POLES):
            continue
        if any(math.hypot(x - o[1], y - o[2]) < 2.6 for o in out):
            continue
        if -13.5 <= x <= -1.5 and -5.9 <= y <= 1.5:                 # the stair
            continue
        if kind == 'boulder':
            s_ = rng.uniform(.7, 1.7)
            item = ('boulder', round(x, 2), round(y, 2), z, round(s_ * rng.uniform(.8, 1.3), 2), round(s_, 2), round(s_ * rng.uniform(.45, .8), 2), round(rng.uniform(0, 90), 1))
        else:
            r = rng.uniform(.45, .8)
            item = ('shrub', round(x, 2), round(y, 2), z, round(2 * r, 2), round(2 * r, 2), round(r * rng.uniform(1.1, 1.8), 2), round(rng.uniform(0, 45), 1))
        if not on_ground(item):                                     # hanging over a terrace edge
            continue
        out.append(item)
    return out


def on_ground(item, pad=.1):
    """A boulder or shrub (DECOR entry) standing on its own terrace with ground under its whole footprint, plus pad, so
    none hangs over an edge (2026-12-03: ten of the 44 did, found with the grazing yak that stood over the void). Rock
    rising behind it is fine: a boulder may lean on the terrace riser."""
    kind, x, y, z, w, d, h, hd = item
    fp = rect_poly(x, y, w, d, hd if kind == 'boulder' else 0, pad)
    pts = fp + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(fp, fp[1:] + fp[:1])]
    return top_z(x, y) == z and all((lambda t: t is not None and t >= z)(top_z(px, py)) for px, py in pts)


DECOR = _make_decor()


# ---- the level around the layout: cameras, light, cells and the second pass --------------------------------------------
STILL = CONCEPT_VIEW            # the Still view (Camera motion: Still) is the fitted view, as is Journey stop 1
LAPS_PER_QUARTER = 3
LAP_EASE = .08
HOLD_HOUR, HOLD_QUARTER = 26.0, 10.0
SHOT_LEAD, SHOT_RELEASE = 20.0, 8.0

DAWN, DUSK = 19800.0, 63000.0
LIGHTS = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .05, 0.)),
          ('Ambient', (.30, .32, .42), (.62, .62, .60), (.05, .02, 0.)))
DANCER_CELL, SOLO_CELL, DRUM_CELL, SNOW_CELL0 = 230, 231, 232, 240
SKY_CELLS = (284, 285, 286)
# Visibility mailboxes of the movers and the settings-driven scenery. Each walker has its own cell, so it can go in at a
# door or down the well on its own (the caravan walks 3 m apart). Houses, their lit windows and the prayer wheels have
# one cell per site, so the Houses and Prayer wheels settings switch whole sites on and off.
CARAVAN_CELLS = (204, 217, 218, 219)          # caravan yaks 1 to 3, the herder
PACK_CELL, VILLAGER_CELL0, VULTURE_CELL, DIALLIT_CELL, LAMP_CELL0 = 205, 206, 208, 210, 211
SMOKE_CELLS = (209, 221, 222)
CLOUD_TRANSLUCENT_CELL, CLOUD_OPAQUE_CELL = 215, 216      # the Cloud sea setting: mist layers and floor, or one opaque sea
# The cost cut (docs/plans/2026-12-03-gompa-layout-and-paths.md, "Cost cut"): the wheel slots are drawn as static
# meshes, one per chunk of consecutive slots (WHEEL_CHUNKS; the default 108 is a chunk boundary), each shown while the
# whole chunk is below the setting; the slots of the one part-filled chunk are shown by WHEEL_PARTS movable wheels; and
# a wheel being turned is covered by one of WHEEL_TURNERS drums (a little wider than the drum), placed on it for its turn.
WHEEL_CHUNKS = [0, 18, 36, 54, 72, 90, 108] + list(range(128, PRAYER_WHEELS_MAX, 20)) + [PRAYER_WHEELS_MAX]
WHEEL_PARTS = max(b - a for a, b in zip(WHEEL_CHUNKS, WHEEL_CHUNKS[1:])) - 1     # 19
WHEEL_TURNERS = (14, 10)                                  # drums for the passes every trip makes, and for a house's own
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
# fed over its top by FLUME; it turns -b, which carries its east side (under the pour) down (Will saw +b go backwards). History: beside the fall at x 23 ("not lined up"), centred in it ("it can't be in the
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
        r = min(p[5], p[6]) / 2 + .1
        ends.append((p[2] + r * math.cos(ang), p[3] + r * math.sin(ang), p[8] + p[7] - .15))
    return ends[0] + ends[1] + (sag, kind)


# Washing and bunting: strings with the fin deformer, like the prayer flags, between houses that are near each other.
LINE_HOUSES = [(5, 9), (1, 9), (10, 11)]      # each line shows with the later of its two houses (3.7 to 4.4 m long, all on one level)
LINES = [_line(5, 9, .5, 'cloth'), _line(1, 9, .5, 'pennant'), _line(10, 11, .5, 'pennant')]
PENNANT_COLOURS = ('flagred', 'flagyellow', 'flagblue', 'flagwhite', 'flaggreen')
FLAG_PITCH, FLAG_W, FLAG_H = .60, .52, .56
FLAG_COLOURS = ('flagblue', 'flagwhite', 'flagred', 'flaggreen', 'flagyellow')
LAMPS = [  # butter lamps: x, y, z per flicker group, on the stair's landings and along the courtyard
    [(-12.7, -5.2, 8.05), (-7.1, -5.2, 10.55), (-12.5, -3.6, 13.05)],
    [(-7.1, -2.0, 15.55), (-1.6, -0.45, 18.05), (1.6, 1.25, 18.05)],
    [(6.0, 1.25, 18.05), (11.0, 1.25, 18.05), (13.5, 1.25, 18.05)],
]

# Skydome: the dusk layer is a separately painted alpenglow panorama (Codex), laid over the day and night domes.
DUSK_SOURCE = 'gompa-dusk-source.png'
WARM_OPACITY = .85
