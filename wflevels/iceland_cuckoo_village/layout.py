"""Yule Lads' Cove: every number of the level, in one module (plan docs/plans/2026-12-02-icelandic-cuckoo-village.md).

Metres, WF axes (X right, Y depth away from the front camera, Z up). The plan's numbers come from its bundle,
docs/plans/2026-12-02-icelandic-cuckoo-village/layout_data.py, imported here so the drawings and the level cannot
drift; this file adds what the grey-box needed on top of them: the bays' frames, homes and doorsteps, the cast and
their gestures, the hatch and puffin, the Journey's look points and the mailboxes. Grey-box changes to the plan's
numbers are marked GREY-BOX below and listed in README.md.

timeline.py (the reference model), director.py (the zForth director), scene.py (the geometry), clearance.py and
generate.py (the Blender export) all read this file.
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'docs/plans/2026-12-02-icelandic-cuckoo-village'))
import layout_data as P  # noqa: E402  the plan's numbers and the HOWTO's layout checks
import numerals as dial_numerals  # noqa: E402

FOOTPRINT = P.FOOTPRINT
ROOM = (-40.0, -40.0, -6.0, 40.0, 40.0, 32.0)          # the room actor's bounds (the skydome inside); every actor stays inside

# ---- the bank and its thirteen bays -------------------------------------------------------------------------------
N = P.N_BAYS
# PHASE 4: the cast grew 1.5 times (Will, 2026-12-09, decision 6), so the openings rise from the plan's 2.6 m to 3.3 m
# and the bank with them; the bays' arc, pitch, width and count are the plan's.
BAY_W, BAY_H = P.BAY_W, 3.3
NICHE_D = 1.8                  # how deep each bay is cut into the bank
BANK_H = 3.9                   # turf bank top
BANK_D = 2.5                   # bank depth behind the bay front line (the layout check keeps houses behind it)
# Each bay has its own small gabled turf roof, as in the concept art (Will, 2026-12-17: "the lads' coves are missing their
# little grass roofs"). The heights vary; bays 6 and 8 stay low, below the puffin's shelf and the window shoe in the front view,
# and bay 7 has none: it is the doorway under the clock's own gable, as in the art.
BAY_EAVE = 3.42
BAY_APEX = (5.20, 5.05, 4.90, 5.05, 4.90, 4.30, None, 4.30, 4.90, 5.05, 4.90, 5.05, 5.20)
BAY_ROOF_W = 1.62              # half the width of a roof: neighbours meet in a valley over the post between two bays
HILL = 1.5                     # the hillside behind (and its cliff and peaks) stands this much higher, to show over those roofs
HOME_D = 1.0                   # a figure stands this deep in its bay between shows
STEP_D = 0.7                   # the doorstep in front of the bay: figures leave along the bay's axis through it
APPROACH_D = 2.3               # coming home they first reach this point on the axis, past the open gate leaves' tips
SOLO_STEP = HOME_D + STEP_D + 0.6   # a solo walks this far out of its bay along the axis
LANE_SETBACK = P.LANE_SETBACK
ADVANCE = 1.6                  # the procession's shared advance along the lane, to the left (-x), half a bay pitch
GATE_LEAF = BAY_W / 2          # two leaves per bay, hinged at the bay's sides
GATE_H = 0.75                  # low wicket gates: the lads stay visible in their bays between shows (HOWTO C3)


def bay_slope(x):
    e = 1e-4
    return (P.bay_y(x + e) - P.bay_y(x - e)) / (2 * e)


def lane_y(x):
    """The procession lane: the bay arc pushed LANE_SETBACK toward the camera. The plan's marks lie on it."""
    return P.bay_y(x) - LANE_SETBACK


BAYS = []
for b in P.BAYS:
    s = bay_slope(b['x'])
    root = math.sqrt(1 + s * s)
    nx, ny = s / root, -1 / root                       # out of the bay, toward the lane (the bowl's inward normal)
    assert abs(P.bay_y(b['x']) - b['y']) < 0.006            # the plan rounds to centimetres; the level uses the arc
    BAYS.append({'n': b['n'], 'x': b['x'], 'y': P.bay_y(b['x']), 'c': math.atan(s) / math.tau,   # heading: the model's -y = (nx, ny)
                 'nx': nx, 'ny': ny, 'tx': -ny, 'ty': nx})
HOME = [(b['x'] - b['nx'] * HOME_D, b['y'] - b['ny'] * HOME_D) for b in BAYS]
STEP = [(b['x'] + b['nx'] * STEP_D, b['y'] + b['ny'] * STEP_D) for b in BAYS]
APPROACH = [(b['x'] + b['nx'] * APPROACH_D, b['y'] + b['ny'] * APPROACH_D) for b in BAYS]
MARKS = [(x, lane_y(x)) for x, _ in P.MARKS]     # the plan's marks, unrounded onto the lane
assert all(abs(a[1] - b[1]) < 0.006 for a, b in zip(MARKS, P.MARKS))
HINGES = [((b['x'] - b['tx'] * GATE_LEAF + b['nx'] * 0.03, b['y'] - b['ty'] * GATE_LEAF + b['ny'] * 0.03),
           (b['x'] + b['tx'] * GATE_LEAF + b['nx'] * 0.03, b['y'] + b['ty'] * GATE_LEAF + b['ny'] * 0.03)) for b in BAYS]

# ---- the cast -------------------------------------------------------------------------------------------------------
# Each lad is two actors: 'Lad<n>' (the body, origin at the feet, facing -y at heading 0) and 'Prop<n>' (the prop,
# posed in the body's frame). A gesture is one wave w(p), p = (time - start - stagger) / period in revolutions, kinds:
# sin, pos = max(0, sin), abs = |sin|, lift = (1 - cos) / 2. It moves the body by body_g = (dz, da, dc) * w and the
# prop by prop_g = (dx, dy, dz, da, db, dc) * w about prop_base = (x, y, z) in the body's frame. Plan "Thirteen
# performers"; grey-box shapes, not final art.
CAST_SCALE = 1.5               # Will, 2026-12-09 (decision 6): the lads and the puffin about 1.5 times, to read at 720p
CAST_UNIT = [
    dict(n=1, name='Stekkjastaur', english='Sheep-Cote Clod', height=1.55, girth=0.30, robe='slate', trim='wool',
         hat='hood', prop='crook', period=1.0, wave='abs', body_g=(0.16, 0.0, 0.0),
         prop_base=(0.40, -0.05, 0.0), prop_g=(0.0, 0.0, 0.0, 0.05, 0.0, 0.0)),
    dict(n=2, name='Giljagaur', english='Gully Gawk', height=1.45, girth=0.32, robe='moss', trim='oat',
         hat='cap', prop='pail', period=2.0, wave='pos', body_g=(0.0, 0.0, 0.06),
         prop_base=(0.0, -0.42, 0.70), prop_g=(0.0, 0.0, 0.10, 0.0, 0.12, 0.0)),
    dict(n=3, name='Stúfur', english='Stubby', height=0.95, girth=0.36, robe='rust', trim='oat',
         hat='pom', prop='pan', period=2.4, wave='lift', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.0, -0.34, 0.55), prop_g=(0.0, 0.10, 0.70, -0.05, 0.0, 0.0)),
    dict(n=4, name='Þvörusleikir', english='Spoon Licker', height=1.70, girth=0.22, robe='heather', trim='wool',
         hat='cone', prop='spoon', period=1.6, wave='sin', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.32, -0.25, 0.80), prop_g=(0.0, 0.0, 0.15, 0.08, 0.0, 0.12)),
    dict(n=5, name='Pottasleikir', english='Pot Licker', height=1.40, girth=0.40, robe='peat', trim='oat',
         hat='flat', prop='pot', period=1.2, wave='sin', body_g=(0.0, 0.05, 0.0),
         prop_base=(0.0, -0.50, 0.50), prop_g=(0.06, 0.0, 0.0, 0.0, 0.0, 0.05)),
    dict(n=6, name='Askasleikir', english='Bowl Licker', height=1.50, girth=0.30, robe='indigo', trim='wool',
         hat='hood', prop='bowl lid', period=2.0, wave='pos', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.0, -0.45, 0.92), prop_g=(0.0, 0.0, 0.30, 0.10, 0.0, 0.0)),
    dict(n=7, name='Hurðaskellir', english='Door Slammer', height=1.60, girth=0.34, robe='oxblood', trim='oat',
         hat='cap', prop='door', period=2.2, wave='pos', body_g=(0.0, 0.06, 0.0),
         prop_base=(0.36, -0.30, 0.10), prop_g=(0.0, 0.0, 0.0, 0.0, 0.0, 0.22)),
    dict(n=8, name='Skyrgámur', english='Skyr Gobbler', height=1.35, girth=0.42, robe='mustard', trim='wool',
         hat='pom', prop='skyr spoon', period=0.9, wave='sin', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.30, -0.50, 0.85), prop_g=(0.0, 0.0, 0.20, 0.15, 0.0, 0.0)),
    dict(n=9, name='Bjúgnakrækir', english='Sausage Swiper', height=1.50, girth=0.26, robe='teal', trim='oat',
         hat='cone', prop='sausage pole', period=2.6, wave='lift', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.30, -0.20, 1.00), prop_g=(0.0, 0.40, 0.0, 0.06, 0.0, 0.0)),
    dict(n=10, name='Gluggagægir', english='Window Peeper', height=1.50, girth=0.28, robe='sky', trim='wool',
         hat='flat', prop='window', period=2.4, wave='sin', body_g=(0.0, 0.0, 0.04),
         prop_base=(0.0, -0.45, 1.10), prop_g=(0.30, 0.0, 0.0, 0.0, 0.0, 0.0)),
    dict(n=11, name='Gáttaþefur', english='Door Sniffer', height=1.75, girth=0.28, robe='plum', trim='oat',
         hat='hood', prop='loaf', period=1.8, wave='sin', body_g=(0.04, 0.0, 0.08),
         prop_base=(0.34, -0.30, 0.80), prop_g=(0.0, 0.0, 0.10, 0.0, 0.0, 0.0)),
    dict(n=12, name='Ketrókur', english='Meat Hook', height=1.60, girth=0.32, robe='pine', trim='wool',
         hat='cap', prop='hook', period=3.0, wave='lift', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.30, -0.20, 0.90), prop_g=(0.0, 0.0, 0.45, 0.0, 0.0, 0.0)),
    dict(n=13, name='Kertasníkir', english='Candle Beggar', height=1.45, girth=0.30, robe='cream', trim='oxblood',
         hat='pom', prop='candle lantern', period=2.6, wave='lift', body_g=(0.0, 0.0, 0.0),
         prop_base=(0.30, -0.30, 0.90), prop_g=(0.0, 0.0, 0.40, 0.05, 0.0, 0.0)),
]


def _scaled(c, k=CAST_SCALE):
    out = dict(c, unit=c, height=c['height'] * k, girth=c['girth'] * k,
               prop_base=tuple(v * k for v in c['prop_base']),
               prop_g=tuple(v * k for v in c['prop_g'][:3]) + tuple(c['prop_g'][3:]),
               body_g=(c['body_g'][0] * k,) + tuple(c['body_g'][1:]))
    return out


CAST = [_scaled(c) for c in CAST_UNIT]       # what the clock moves; scene.py builds each mesh at unit size and scales it
WAVES = ('sin', 'pos', 'abs', 'lift')
SOLOS = {15: 0, 30: 6, 45: 12}                 # minute -> lad index: Sheep-Cote Clod, Door Slammer, Candle Beggar
STAGGER = 0.23                                 # seconds between neighbouring lads' gesture phases

# ---- the clock gable, the dial and the puffin's hatch ----------------------------------------------------------------
# GREY-BOX: the first engine capture showed the plan's front eye (0, -17.5, 8) cuts bays 1 and 13 off at the 91.5 degree
# horizontal field: the bowl brings its ends toward the camera, and the procession's advance carries lad 1 further
# out. The eye moves back over the cove to y = -26 (FRONT below; timeline's self-test now checks the width), and the
# dial grows from r 1.5 to 1.95 and rises to z 7.0 (into the pediment) to keep more than 10 % of the picture height.
DIAL_SCALE = dial_numerals.SCALE  # enlarge the dial and labels together for 720p viewing
CLOCK = dict(P.CLOCK, dial_z=7.0, dial_r=1.95 * DIAL_SCALE)    # x, y (centre), w, d, h (eave), face_y, dial_z, dial_r
GABLE_APEX = 10.4
DIAL = {'x': CLOCK['x'], 'y': CLOCK['face_y'] - 0.06, 'z': CLOCK['dial_z'], 'r': CLOCK['dial_r']}
# PHASE 4: the hatch grows with the puffin (0.9 x 0.8 -> 1.3 x 1.2) and its centre rises from the plan's z 4.7 to 4.9, above the
# taller bank, so the front view still sees all of it.
HATCH = {'x': P.BURROW['x'], 'y': CLOCK['face_y'] - 0.06, 'z': 4.9, 'w': 1.3, 'h': 1.2}  # centre of the door
HATCH_HINGE_Z = HATCH['z'] + HATCH['h'] / 2    # hinged along its top edge; it swings out and up
SHELF_Z = HATCH['z'] - HATCH['h'] / 2 - 0.02   # the grassy shelf the puffin stands on
PUFFIN_SCALE = CAST_SCALE
PUFFIN_HIDDEN_Y = CLOCK['face_y'] + 0.65       # inside the burrow, behind the face
PUFFIN_READY_Y = CLOCK['face_y'] - 0.45        # out on its shelf
CALL_FIRST, CALL_GAP, BOB_LEN = 1.0, 1.4, 0.8  # plan "The show": first bob at :01, then every 1.4 s

# ---- shore, stream, jetty, boat ---------------------------------------------------------------------------------------
SEA_Z = -0.6
BEACH = P.BEACH
SEA = P.SEA
JETTY = P.JETTY
JETTY_Z = 0.35
BOAT = P.BOAT
VILLAGE_SETBACK = 2.0  # move the houses and back cliff away from the clock and procession
RIDGE_Y, RIDGE_H = P.RIDGE_Y + VILLAGE_SETBACK + 1.5, P.RIDGE_H + HILL
FALL = {**P.FALL, 'y': P.FALL['y'] + VILLAGE_SETBACK}
# The stream runs from the plunge pool round the outside of the village, east of the church (site 22) and house 8, past the
# end of the bank to the cove. The plan's course crossed bay 13's doorstep, and the next one ran through house 13 and the
# corner of house 8 once the houses had moved (Will, 2026-12-17); site_obstructions() now checks the water too.
# It swings wide of the church, so the Journey camera sees grass between them and the water does not seem to enter it.
STREAM = [(20.9, 18.9), (24.0, 18.5), (27.6, 17.2), (29.6, 14.0), (28.9, 10.0), (26.8, 6.0), (24.2, 2.0), (22.6, -2.0),
          (21.9, -6.0), (21.2, -9.0)]
STREAM_W = 0.9
STREAM_GAP = 0.3               # the least dry ground between the water and a house's roof edge or the bank
POOL = (FALL['x'] - 1.4, RIDGE_Y - 1.94, FALL['x'] + 1.4, RIDGE_Y - 0.14)      # the plunge pool: x0, y0, x1, y1


def stream_course(step=0.25):
    """The stream's centre line in short steps: a Catmull-Rom curve through STREAM, so it bends without corners."""
    q = [STREAM[0]] + STREAM + [STREAM[-1]]
    course = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = math.ceil(math.dist(b, c) / step)
        for k in range(n):
            u = k / n
            course.append(tuple(0.5 * (2 * b[i] + (c[i] - a[i]) * u + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * u * u
                                       + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * u ** 3) for i in (0, 1)))
    return course + [STREAM[-1]]


def stream_banks(half=STREAM_W / 2):
    """The stream's (left, right) edge points, one pair for each point of its course, shared by neighbouring steps."""
    course = stream_course()
    pairs = []
    for i, (x, y) in enumerate(course):
        (ax, ay), (bx, by) = course[max(0, i - 1)], course[min(len(course) - 1, i + 1)]
        d = math.hypot(bx - ax, by - ay)
        ox, oy = -(by - ay) / d * half, (bx - ax) / d * half
        pairs.append(((x - ox, y - oy), (x + ox, y + oy)))
    return pairs


# GREY-BOX: the plan's puffin ledge (-19, -4) sat on mark 1; the mechanical puffins' rock now stands on the beach at
# the headland's tip, out of every walk.
LEDGE = (-21.0, -10.2)
HEADLAND = P.HEADLAND

# ---- houses: 24 sites in fixed placement order; the Houses setting shows the first n ----------------------------------
# GREY-BOX: sites 19, 20 and 23 (fish sheds) stood on the front view's sightlines to marks 1, 2, 12 and 13 once
# Houses passed 18 (clearance.py found it); they move seaward onto the beach, below those sightlines.
HOUSES = list(P.HOUSES)
# Move the eleventh hut clear of the clock's front-view silhouette so its
# chimney and drifting smoke have a visible source.
HOUSES[10] = (16.0, 15.0) + tuple(HOUSES[10][2:])
HOUSES[18] = (-17.5, -11.3) + tuple(HOUSES[18][2:])
HOUSES[19] = (16.0, -10.9) + tuple(HOUSES[19][2:])
HOUSES[22] = (11.6, -10.3) + tuple(HOUSES[22][2:])
# Stagger and turn a few outbuildings around the farmsteads rather than
# presenting every gable on one regular frontage.
for _i, (_dx, _dy, _da) in {4: (1.0, -.7, 16), 6: (.5, 1.0, -16), 7: (-.8, .5, 14)}.items():
    _x, _y, _w, _d, _h, _a, _kind = HOUSES[_i]
    HOUSES[_i] = (_x + _dx, _y + _dy, _w, _d, _h, _a + _da, _kind)
# Shoreline fish racks are not houses; keep their verified sightlines across the procession.
HOUSES = [(x, y + (0.0 if kind == 'shed' else VILLAGE_SETBACK), w, d, h, yaw, kind)
          for x, y, w, d, h, yaw, kind in HOUSES]
# Clear every modeled front door and separate intersecting buildings, including
# optional sites. Positions are world coordinates after the village setback.
for _i, (_x, _y) in {0: (-10.0402, 8.5025), 2: (-15.8054, 7.2935), 6: (-22.0, 6.2),
                       8: (-13.673, 12.016), 9: (14.9764, 12.3564), 10: (16.845, 16.22),
                       11: (-19.9142, 10.3414), 12: (19.227, 12.3874), 13: (-22.3157, 14.3275),
                       14: (1.0555, 15.2024), 15: (11.899, 15.652), 16: (-10.1738, 16.5015),
                       17: (-22.5, -3.5), 20: (-17.3492, 15.3292), 21: (22.8768, 14.0891)}.items():
    HOUSES[_i] = (_x, _y, *HOUSES[_i][2:])
DEFAULT_HOUSES = P.DEFAULT_HOUSES
MAX_HOUSES = len(HOUSES)


def hill_foot(x):
    """(y where the hillside starts, how far it takes to rise) at x: behind the niches, gentler past the bank's ends."""
    return P.bay_y(min(abs(x), BAYS[-1]['x'])) + 1.95, 1.0 + 3.0 * min(1.0, max(0.0, (abs(x) - 21.0) / 3.0))


def ground_z(x, y):
    """The terrain under the village: the lane and bank floor at 0, terraces rising behind toward the ridge, the beach
    falling to the sea. (The bank and the cliff are solid models on top of this.)"""
    if y < BEACH[1]:
        return SEA_Z - 0.7
    if y < BEACH[3]:
        return SEA_Z * (BEACH[3] - y) / (BEACH[3] - BEACH[1])
    # The hillside rises inside the back of the bank and carries the houses: grass meets the bays' roofs with no ditch between.
    start, run = hill_foot(x)
    u = min(1.0, max(0.0, (y - start) / run))
    return (3.0 + HILL) * u * u * (3 - 2 * u) + min(1.0, max(0.0, (y - 7.5) / 9.0)) * 1.2


def chimney(i):
    """World position of house site i's chimney top (its smoke actor's pivot), or None for sheds and the church."""
    cx, cy, w, d, h, deg, kind = HOUSES[i]
    if kind not in ('farm', 'hut'):
        return None
    lx, ly, top = (0.0, -d * 0.25, h + 0.55) if kind == 'farm' else (0.0, -d * 0.25, h + 0.45)
    a = math.radians(deg)
    return (cx + lx * math.cos(a) - ly * math.sin(a), cy + lx * math.sin(a) + ly * math.cos(a), ground_z(cx, cy) + top)


SMOKES = [i for i in range(len(HOUSES)) if chimney(i) is not None]


def site_obstructions():
    """Report overlapping sites and objects within 1.3 m of a front door.

    Test all sites together: every lower Houses setting is a prefix of this set.
    Rectangles are rotated in the same local frame as the generated houses.
    """
    def rectangle(h, x0, y0, x1, y1):
        x, y, _, _, _, angle, _ = h
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        return [(x + px*c - py*s, y + px*s + py*c)
                for px, py in ((x0,y0), (x1,y0), (x1,y1), (x0,y1))]

    def intersects(a, b):
        for p in (a, b):
            for i in range(2):
                dx = p[i+1][0] - p[i][0]
                dy = p[i+1][1] - p[i][1]
                aa = [v[0]*-dy + v[1]*dx for v in a]
                bb = [v[0]*-dy + v[1]*dx for v in b]
                if max(aa) <= min(bb) + 1e-6 or max(bb) <= min(aa) + 1e-6:
                    return False
        return True

    # The gabled roofs extend past the walls; include that overhang. Fish
    # racks have no front door but still occupy a roof footprint.
    footprints = [rectangle(h, -h[2]/2-(.3 if h[6] == 'farm' else .2),
                            -h[3]/2-(.9 if h[6] == 'church' else .2),
                            h[2]/2+(.3 if h[6] == 'farm' else .2), h[3]/2+.3)
                  for h in HOUSES]
    clock = rectangle((CLOCK['x'], CLOCK['y'], 0, 0, 0, 0, 'clock'),
                      -CLOCK['w']/2, -CLOCK['d']/2, CLOCK['w']/2, CLOCK['d']/2)
    bank = [rectangle((b['x'], b['y'], 0, 0, 0, b['c']*360, 'bank'),
                      -(2.4 if i == 0 else 1.75), 0,
                      2.4 if i == N-1 else 1.75, BANK_D)
            for i, b in enumerate(BAYS)]
    problems = []
    # The stream, with STREAM_GAP of dry ground on each side, and the plunge pool.
    edges = stream_banks(STREAM_W / 2 + STREAM_GAP)
    water = [[a[0], b[0], b[1], a[1]] for a, b in zip(edges, edges[1:])]
    water.append([(POOL[0], POOL[1]), (POOL[2], POOL[1]), (POOL[2], POOL[3]), (POOL[0], POOL[3])])
    if any(intersects(w, bay) for w in water for bay in bank):
        problems.append('the stream runs into the bay bank')
    for i, h in enumerate(HOUSES):
        if any(intersects(w, footprints[i]) for w in water):
            problems.append(f'the stream runs through house {i+1}')
        if h[6] in ('farm', 'hut', 'church') and h[1] > 4:
            # Leave room for the basalt columns and roof overhang in front of
            # the solid cliff, not just the wall at RIDGE_Y.
            if max(v[1] for v in footprints[i]) > RIDGE_Y - 1.2:
                problems.append(f'house {i+1} reaches the cliff columns')
        if intersects(footprints[i], clock):
            problems.append(f'house {i+1} overlaps the clock')
        if h[6] != 'shed' and any(intersects(footprints[i], bay) for bay in bank):
            problems.append(f'house {i+1} overlaps the bay bank')
        for j in range(i):
            if intersects(footprints[i], footprints[j]):
                problems.append(f'houses {j+1} and {i+1} overlap')
        if h[6] not in ('farm', 'hut', 'church'):
            continue
        front = -h[3]/2 - (.9 if h[6] == 'church' else 0)
        door = rectangle(h, -.4, front-1.3, .4, front-.04)
        if intersects(door, clock):
            problems.append(f'house {i+1} door blocked by the clock')
        if any(intersects(door, bay) for bay in bank):
            problems.append(f'house {i+1} door blocked by the bay bank')
        for j, footprint in enumerate(footprints):
            if i != j and intersects(door, footprint):
                problems.append(f'house {i+1} door blocked by house {j+1}')
    return problems


# ---- the camera -------------------------------------------------------------------------------------------------------
FRONT = (0.0, -26.0, 9.0, 0.0, 5.5, 4.6)         # eye x, y, z, look x, y, z (GREY-BOX: the plan's was (0, -17.5, 8) -> (0, 5.5, 5))
FOV_V = 60.0
HITHER = 0.12
# Journey: the plan's six stops (front and harbour, along the turf gables, behind the roofs toward the ridge, past
# the waterfall, low along the cove and jetty, round the puffin headland), each paired with a point to look at, plus
# the in-between points the clearance gate needed. Leg durations follow the eye's travel, so the speed is even.
JOURNEY = [
    FRONT,
    (-9.0, -9.5, 4.4, -15.0, 3.0, 2.6),         # over the lane, toward the western gables and windows
    (-19.0, -3.0, 5.2 + HILL, -15.0, 8.0, 2.8 + HILL),        # the gables (plan stop 2)
    (-19.5, 7.6, 16.0 + HILL, -6.0, 5.0, 4.0),         # rise above the western terraces
    (-4.0, 16.0, 20.0 + HILL, 0.0, 0.0, 4.0),           # look over the farmhouse and roofs toward the cove
    (11.0, 15.6, 19.0 + HILL, 16.0, 4.0, 5.0),          # descend toward the waterfall
    (18.6, 3.0, 10.0 + HILL, 20.2, 18.0, 4.5 + HILL),         # past the waterfall, above the set-back houses
    (20.5, -9.0, 4.4, 10.0, -12.0, 0.8),        # down past the stream's mouth
    (15.5, -16.0, 2.4, 6.0, -10.0, 0.8),        # out over the water, seaward of the sheds
    (8.0, -15.2, 1.8, -2.0, -11.0, 1.2),        # low along the cove and jetty (plan stop 5)
    (-17.5, -13.0, 3.6, -20.0, -4.0, 1.2),      # round the puffin headland (plan stop 6)
]
LAPS_PER_QUARTER = 4
# The skydome (clock_common/sky_dome.py): an ellipsoid round every camera position, inside the room and the far clip.
SKY = {'radius': 37.0, 'centre_z': 3.5, 'height': 26.0, 'horizon_v': 0.62}
LAP_EASE = 0.08                # the first and last 8 % of each lap slow to a stop at the front view
HOLD_HOUR, HOLD_QUARTER = 24.0, 8.0

# ---- day and night (HOWTO "Day and night recipe"; the Dutch village's values) ------------------------------------------
DAWN, DUSK = 19800.0, 63000.0  # 05:30 and 17:30, each fading over an hour
LIGHTS = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .04, 0.)),
          ('Ambient', (.28, .31, .42), (.64, .63, .62), (.04, .01, 0.)))

# ---- life between shows (periods divide 3600 s; HOWTO pitfall "Repeating patterns") -------------------------------------
BOAT_ROCK, SEA_SWELL = 4.0, 6.0
WAVE_Y = BEACH[1] + 0.35       # the foam lines where the black beach meets the sea
WAVES_N = 3
FALL_PERIOD, FALL_STEP = 1.0, 0.75   # the waterfall's streaks fall one pattern step a second (a seamless sawtooth)
FALL_TOP = RIDGE_H - 0.3
GRASS = [(-12.0, -6.5), (-6.5, -7.2), (3.0, -6.8), (12.5, -6.2), (-21.5, -5.5), (19.0, -7.4), (-4.0, 9.2), (5.0, 10.5)]
GRASS_PERIODS = (4.0, 5.0)
LEDGE_BIRDS = 5
LEDGE_PERIOD = 3.0
SMOKE_PERIODS = (9.0,)
WIND_PERIOD = 300.0          # a shared, slowly turning wind; divides the hour for a seamless loop
# Each chimney has two wisps, half a cycle apart: one is always rising while the other fades. Nothing stays at the cap (Will,
# 2026-12-17: "there's always a smoke puff stuck on many(all?) houses in lads cove": a fixed wisp stood there before).
WISPS = (('Smoke', 0.0), ('SmokeB', 0.5))
SMOKE_OPACITY = 0.45          # the chimney smoke's material opacity (wf_opacity): sky and chimney show through
SAWTOOTH = {('FallStreaks', 'z'): FALL_STEP}    # wraps by exactly one pattern step: not a jump (HOWTO pitfall)
PERIODS = (BOAT_ROCK, SEA_SWELL, FALL_PERIOD, LEDGE_PERIOD, WIND_PERIOD) + GRASS_PERIODS + SMOKE_PERIODS + (900.0, 3600.0)

# ---- global user mailboxes ---------------------------------------------------------------------------------------------
HOUSE_CELL0 = 200              # house i is drawn while cell 200 + i is 1 (i < Houses)
LIT_CELL0 = 230                # its lit windows: shown, Window lights on, and after its dusk stagger
LAMP_CELL = 280                # the lane's lamps: Window lights on, from dusk to dawn
# Roman I–XII uses one visibility cell; the 24-hour styles switch rings at noon.
DIAL_CELLS = {'runes': (287, 288), 'roman': 289, 'arabic': (281, 282)}
DIAL_LABEL_R, DIAL_DIGIT_H = 1.42 * DIAL_SCALE, 0.40 * DIAL_SCALE
SKY_CELLS = (284, 285, 286)    # night, day and twilight domes: only the layers a moment needs are drawn
LOW_SKY_CELLS = (329, 330, 331)
LOW_SKY_SEGMENTS, LOW_SKY_RINGS = 16, 8
SMOKE_CELL0 = 300              # one per house: smoke toggle AND corresponding house visibility
SURF_CELL, FALL_CELL, GRASS_CELL, BIRDS_CELL = 324, 325, 326, 327
YULE_SHOE_CELL = 328           # the seasonal shoe in the farmhouse window

# ---- the settings holder (phase 5: wfsource/source/oas/icelandvillagesettings.oas) ------------------------------------
SETTINGS_TYPE = 'IcelandVillageSettings'
# director word, field label, default when the holder or its field is absent (the .oas defaults)
SETTINGS = (('still', 'Camera motion', 0), ('houses', 'Houses', DEFAULT_HOUSES), ('lights', 'Window lights', 1),
            ('numerals', 'Numerals', 0), ('seasonal', 'Seasonal events', 1), ('smoke', 'Chimney smoke', 1), ('surf', 'Surf foam', 1),
            ('fall', 'Waterfall streaks', 1), ('grass', 'Grass', 1), ('birds', 'Shore puffins', 1),
            ('sky-visible', 'Sky', 1), ('clockwork', 'Clockwork show', 1),
            ('sea-motion', 'Sea motion', 1), ('boat-motion', 'Boat motion', 1), ('sky-detail', 'Sky detail', 1),
            ('wind', 'Changing wind', 1),
            ('wind-cycle', 'Wind cycle', 2), ('smoke-cycle', 'Smoke cycle', 1),
            ('smoke-spacing', 'Smoke phase spacing percent', 31),
            ('smoke-drift', 'Smoke drift cm', 160), ('smoke-rise', 'Smoke rise cm', 240),
            ('smoke-opacity', 'Smoke opacity percent', 45), ('smoke-size', 'Smoke starting size percent', 50),
            ('smoke-growth', 'Smoke growth percent', 120), ('smoke-fade-in', 'Smoke fade in percent', 20),
            ('smoke-fade-out', 'Smoke fade out start percent', 55),
            ('time-preview', 'Time of day', 0))


def dial_fraction():
    """The dial's share of the picture height from the level's front eye (HOWTO D1 wants at least 10 %)."""
    return P.C.dial_fraction(FRONT[:3], (DIAL['x'], CLOCK['face_y'], DIAL['z']), DIAL['r'])


def checks():
    """The plan's layout checks (layout_data.checks, the HOWTO's village_layout_checks) run on the level's houses."""
    saved = P.HOUSES
    P.HOUSES = HOUSES
    try:
        return P.checks()
    finally:
        P.HOUSES = saved
