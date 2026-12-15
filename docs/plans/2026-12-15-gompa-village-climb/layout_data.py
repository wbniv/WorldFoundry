"""Cloudgate Gompa, layout 3: the village is the climb. Numbers, terrain and checks for the plan's drawings.

Reads layout2.py, the level's layout.py frozen as it was before layout 3, for everything that stays (court, hall, pillar, bridge, cameras) and defines what
changes: one inclined lane, a hillside fitted to it, 24 houses and 108 prayer wheels along it, the kani gate.
Run: python3 layout_data.py   -> checks on stdout, layout.json beside this file. Exits 1 if a check fails.
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import contains_xy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout2 as L  # noqa: E402  (layout 2, frozen; layout 3 itself now lives in wflevels/monastery_village/climb.py)

# ---- the lane: hand-placed corners (x, y, z). Uneven runs, two big turns, no stairs. ---------------------------------
LANE = [
    (-44.0, -19.5, 0.5), (-38.5, -22.6, 1.3), (-33.2, -20.4, 2.1), (-28.6, -24.6, 2.7), (-21.8, -22.8, 3.8),
    (-17.2, -26.0, 4.3), (-9.6, -23.9, 5.4), (-5.0, -19.2, 6.1), (-7.0, -14.4, 6.6), (-12.4, -12.9, 7.4),
    (-16.2, -15.4, 7.9), (-22.6, -12.2, 9.0), (-26.4, -8.2, 9.5), (-32.2, -10.2, 10.4), (-37.6, -6.6, 11.3),
    (-38.6, -1.4, 11.8), (-34.4, 2.2, 12.3), (-28.6, 0.2, 13.2), (-23.8, 3.8, 14.0), (-19.2, 2.2, 14.8),
    (-15.4, 6.2, 15.6), (-10.4, 5.0, 16.7), (-5.2, 5.0, 17.75), (-3.6, 5.0, 18.0), (-1.4, 5.0, 18.0)]
HALF_W = 1.4                      # the lane is 2.8 m wide everywhere
TURNS = {7: 2.4, 8: 2.2, 14: 2.1, 15: 2.4, 16: 2.1}      # wider paved bays at the two big turns (lane corner: radius)
FILLET = 1.5                      # walkers round each corner on this radius; the paving keeps its corners
GATE = {'x0': -4.6, 'x1': -2.0, 'y': 5.0, 'clear': 2.8, 'wall': .55, 'head': 3.0, 'roof': 22.0}   # the kani gate
OUTLINE = [(-48.4, -16), (-47.6, -24.5), (-41, -29.4), (-34.5, -27.6), (-30, -32), (-22, -30.4), (-17, -33.2), (-8, -31.6), (-1.6, -27.4),
           (.2, -20.5), (-1.6, -15), (-4, -11), (-3.2, -6), (-2, -3.5), (-2, 16), (-7, 19), (-16, 17.2), (-24, 19),
           (-32, 14.6), (-39, 12.8), (-44, 7), (-46, 0), (-44.4, -8)]
CELL = 0.5
SEED = 16


def fillet(pts, r):
    """Round each corner of a polyline with an arc of radius r (less where the legs are short)."""
    out = [np.array(pts[0], float)]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = (np.array(p, float) for p in (a, b, c))
        la, lc = np.linalg.norm((a - b)[:2]), np.linalg.norm((c - b)[:2])
        ua, uc = (a - b) / la, (c - b) / lc
        half = math.acos(max(-1, min(1, float(ua[:2] @ uc[:2])))) / 2
        if half > 1.55:
            out.append(b)
            continue
        t = min(r / math.tan(half), .45 * la, .45 * lc)
        p, q = b + ua * t, b + uc * t
        out += [(1 - u) ** 2 * p + 2 * u * (1 - u) * b + u * u * q for u in np.linspace(0, 1, 9)]
    out.append(np.array(pts[-1], float))
    return np.array(out)


WALK = fillet(LANE, FILLET)
_d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(WALK[:, :2], axis=0), axis=1))]
LEN = float(_d[-1])
CLIMB_END = float(_d[np.argmax(WALK[:, 2] >= 17.999)])


def at(s):
    """(x, y, z) and unit heading on the walked line at distance s."""
    p = np.array([np.interp(s, _d, WALK[:, k]) for k in range(3)])
    a, b = (np.array([np.interp(v, _d, WALK[:, k]) for k in (0, 1)]) for v in (max(0, s - .25), min(LEN, s + .25)))
    h = (b - a) / np.linalg.norm(b - a)
    return p, h


_raw = LineString([p[:2] for p in LANE])
PAVED = unary_union([_raw.buffer(HALF_W, cap_style=2, join_style=2, mitre_limit=1.6)] +
                    [Point(LANE[i][:2]).buffer(r, 6) for i, r in TURNS.items()])
WALK_LINE = LineString(WALK[:, :2])
HILL = Polygon(OUTLINE)


def z_on_lane(x, y):
    return float(np.interp(WALK_LINE.project(Point(x, y)), _d, WALK[:, 2]))


_STATIONS = [at(v)[0] for v in np.arange(0, LEN, 1.0)]


# ---- houses: both sides of the lane, each turned to it, at its own setback -------------------------------------------
KIND_CYCLE = ['house', 'cottage', 'tall', 'cottage', 'long', 'house', 'cottage', 'tall', 'house', 'cottage']


def rect(h, pad=0.0):
    return Polygon(L.rect_poly(h['x'], h['y'], h['w'], h['d'], h['yaw'], pad))


def place(kind, s, side, setback, twist):
    (x, y, _), h = at(s)
    n = np.array([-h[1], h[0]]) * side                   # +1 the walker's left going up, -1 right
    w, d, hh = L.HOUSE_TYPES[kind]
    c = np.array([x, y]) + n * (HALF_W + setback + d / 2)
    yaw = math.degrees(math.atan2(-n[0], n[1])) + twist
    house = dict(kind=kind, x=float(c[0]), y=float(c[1]), yaw=yaw, w=w, d=d, h=hh, side=side)
    dx, dy = L.local_xy(house['x'], house['y'], yaw, 0, -d / 2)
    q = WALK_LINE.interpolate(WALK_LINE.project(Point(dx, dy)))
    house.update(s=float(WALK_LINE.project(Point(dx, dy))), door=(dx, dy), join=(q.x, q.y), z=z_on_lane(dx, dy))
    return house


def house_ok(h, taken):
    r = rect(h)
    if r.distance(PAVED) < .18 or not HILL.buffer(-.9).contains(r):
        return False
    if math.dist(h['door'], h['join']) > HALF_W + 2.6:
        return False
    if any(rect(o).distance(r) < max(.9, .8 * abs(o['z'] - h['z'])) for o in taken):
        return False                                     # neighbours at different heights need a bank between them
    way = LineString([h['door'], h['join']]).buffer(.6)
    if any(rect(o).intersects(way) for o in taken):
        return False
    # the lane it backs on to (another leg) must be far enough away that the bank between them can stand
    return all(abs(p[2] - h['z']) < 1.0 or r.distance(Point(p[:2])) - HALF_W > .72 * abs(p[2] - h["z"]) - .2
               for p in _STATIONS)


def make_houses():
    rng = random.Random(SEED)
    byre = None
    out = []
    for _ in range(400):                                   # the pack yak's byre first: beside the second big turn
        h = place('byre', rng.uniform(52, 92), rng.choice((1, -1)), rng.uniform(.5, 1.2), rng.uniform(-8, 8))
        if house_ok(h, []):
            byre = h
            break
    s, k = 4.0, 0
    while s < CLIMB_END - 7 and len(out) < 24:
        best = None
        for _ in range(60):
            side = rng.choice((1, 1, -1)) if k % 5 else -1
            h = place(KIND_CYCLE[k % len(KIND_CYCLE)], s + rng.uniform(-1.2, 1.2), side,
                      rng.choice((.35, .5, .9, 1.5, 2.2)), rng.uniform(-16, 16))
            if house_ok(h, out + [byre]):
                best = h
                break
        if best:
            out.append(best)
            k += 1
        s += rng.choice((2.6, 3.4, 4.4, 5.8))
    tries = 0
    while len(out) < 24 and tries < 6000:                  # fill the remaining sites where there is still room
        tries += 1
        h = place(rng.choice(KIND_CYCLE), rng.uniform(3, CLIMB_END - 7), rng.choice((1, -1)),
                  rng.choice((.35, .6, 1.2, 2.0)), rng.uniform(-18, 18))
        if house_ok(h, out + [byre]):
            out.append(h)
    out.sort(key=lambda h: h['s'])
    order = sorted(range(len(out)), key=lambda i: (i * 7) % len(out)) if len(out) % 7 else list(range(len(out)))
    out = [out[i] for i in order]                           # reveal order: every count is spread over the whole climb
    for i, h in enumerate(out):
        h['name'] = f'H{i + 1}'
    byre['name'] = 'Byre'
    return out, byre


HOUSES, BYRE = make_houses()


# ---- prayer wheels: one mala (108) on the climber's right, in runs broken by doors, bends and gaps ---------------------
def make_wheels():
    doors = [h['s'] for h in HOUSES + [BYRE] if h['side'] < 0]
    bodies = [rect(h, .25) for h in HOUSES + [BYRE]]
    slots = []
    s = 2.0
    while s < CLIMB_END - 2.2:
        (x, y, z), h = at(s)
        n = np.array([h[1], -h[0]])
        q = np.array([x, y]) + n * (HALF_W + .32)
        p = Point(q)
        ok = all(abs(s - d) > 1.3 for d in doors) and PAVED.distance(p) > .22 and not any(b.contains(p) for b in bodies)
        ok = ok and all(math.hypot(q[0] - w['x'], q[1] - w['y']) > .47 for w in slots)
        if ok:
            slots.append(dict(x=float(q[0]), y=float(q[1]), z=float(z), fx=float(-n[0]), fy=float(-n[1]), s=s))
        s += .5
    runs = []
    for w in slots:
        if runs and w['s'] - runs[-1][-1]['s'] < .6:
            runs[-1].append(w)
        else:
            runs.append([w])
    rng = random.Random(SEED)
    cut = []
    for r in runs:                                          # no run longer than 15; leave a gap of two between runs
        while len(r) >= 3:
            n = min(len(r), rng.choice((7, 9, 11, 13, 15)))
            cut.append(r[:n])
            r = r[n + 1:]
    total = sum(map(len, cut))
    while total > 108:                                      # thin evenly: shorten the longest run
        r = max(cut, key=len)
        r.pop()
        total -= 1
    return [w for r in cut for w in r], [len(r) for r in cut]


WHEELS, RUNS = make_wheels()


# ---- the hillside: the smoothest surface through the lane, the house floors and the court's foot ---------------------
def make_ground():
    xs = np.arange(-49, .5 + CELL / 2, CELL)
    ys = np.arange(-35, 21 + CELL / 2, CELL)
    X, Y = np.meshgrid(xs, ys)
    inside = contains_xy(HILL.buffer(.3), X, Y)
    fixed = np.full(X.shape, np.nan)
    north = inside & (Y > 13.0)                             # the ridge behind the village, a little above the top lane
    fixed[north] = (15.2 + 1.3 * np.sin(X * .31) + .6 * np.sin(X * .83 + 1))[north]
    lane = contains_xy(PAVED.buffer(1.1), X, Y) & inside
    for j, i in zip(*np.nonzero(lane)):
        fixed[j, i] = z_on_lane(X[j, i], Y[j, i])
    for h in HOUSES + [BYRE]:
        pad = unary_union([rect(h, .35), LineString([h['door'], h['join']]).buffer(.7)]).difference(PAVED)
        fixed[contains_xy(pad, X, Y) & inside] = h['z']
    Z = np.where(np.isnan(fixed), 9.0, fixed)
    free = inside & np.isnan(fixed)
    ins = inside.astype(float)
    for _ in range(5000):
        num = np.zeros_like(Z)
        den = np.zeros_like(Z)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m = np.roll(ins, sh, ax)
            num += np.roll(Z, sh, ax) * m
            den += m
        Z[free] = (num / np.maximum(den, 1))[free]
    # broken rock on the free ground, fading out toward the lane and the houses
    from scipy.ndimage import distance_transform_edt
    away = np.clip(distance_transform_edt(np.isnan(fixed)) * CELL - 1.6, 0, 3) / 3
    Z += away * (.55 * np.sin(X * 1.1 + 2 * np.sin(Y * .6)) + .45 * np.sin(Y * 1.3 + X * .4))
    Z[~inside] = np.nan
    return xs, ys, Z, lane


XS, YS, GZ, LANE_CELLS = make_ground()


def ground(x, y):
    """Height of the new hillside at (x, y), bilinear; None over the void."""
    i, j = (x - XS[0]) / CELL, (y - YS[0]) / CELL
    i0, j0 = int(i), int(j)
    if not (0 <= i0 < len(XS) - 1 and 0 <= j0 < len(YS) - 1):
        return None
    q = GZ[j0:j0 + 2, i0:i0 + 2]
    if np.isnan(q).any():
        return None
    u, v = i - i0, j - j0
    return float(q[0, 0] * (1 - u) * (1 - v) + q[0, 1] * u * (1 - v) + q[1, 0] * (1 - u) * v + q[1, 1] * u * v)


# ---- what changes on the court ----------------------------------------------------------------------------------------
# The pack yak's line: straight in through the gate, one 90 degree turn north on the open court, straight into the
# hall's west door. The court's west wheel gallery opens for the gate (wheels with y 3.0-9.1 go).
COURT_WAY = fillet([(-3.6, 5.0, 18), (0.6, 5.0, 18), (0.6, 11.0, 18), (0.6, 12.4, 18)], 1.9)
COURT_WHEELS = [w for w in L.WHEELS if w[5] != L.STAIR_RUN and not (w[5] == 'the courtyard west approach' and 2.9 < w[1] < 9.2)
                and not (w[5] == 'the hall front west of the door' and w[0] < 2)]   # the one beside the west door
POLES = [(-45.2, -20.6, 4.2), (-39.6, 8.0, 4.5), (-2.6, -22.8, 6.5)]
HERD = [(-12.0, -7.6, .9, 1.0), (-31.5, -15.2, .1, 1.0), (-41.5, -13.5, .3, .8), (-30.0, 7.6, .6, 1.0), (-15.5, 11.2, .4, .7)]


# The Still view (and Journey stop 1) turns west and rises, so the climb is in a 16:9 picture beside the dial.
STILL = (4.0, -38.0, 26.0, -8.0, 4.0, 13.0)


def framed(v, p, m=.97):
    """Is p inside a 16:9 picture (60 degrees tall) from camera v?"""
    e = np.array(v[:3])
    f = np.array(v[3:]) - e
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r)
    q, t = np.array(p) - e, math.tan(math.radians(30))
    d = q @ f
    return d > 0 and abs(q @ r / d / t / (16 / 9)) < m and abs(q @ np.cross(r, f) / d / t) < m


# Journey stops 2 and 3 move: the old ones would fly through the new hillside. The other five stay.
JOURNEY = [STILL] + list(L.JOURNEY)[1:]
JOURNEY[1] = (-41.0, -44.0, 6.0, -22.0, -14.0, 7.0)         # low in front of the foot of the climb
JOURNEY[2] = (-27.0, -22.0, 16.5, -6.0, 3.0, 16.5)          # over the first big turn, looking up the last run at the gate

# ---- checks -----------------------------------------------------------------------------------------------------------
def yak_boxes(line, scale=.9, load=.15):
    """The loaded pack yak's footprint every 0.2 m along a line, turned to its direction of travel."""
    ls = LineString(line[:, :2])
    w, l = (1.0 + 2 * load) * scale, 2.3 * scale
    for s in np.arange(l / 2, ls.length - .1, .2):
        a, b = ls.interpolate(max(0, s - l / 2)), ls.interpolate(min(ls.length, s + l / 2))
        c = ((a.x + b.x) / 2, (a.y + b.y) / 2)
        yield s, Polygon(L.rect_poly(*c, l, w, math.degrees(math.atan2(b.y - a.y, b.x - a.x))))


def dsm():
    """Top surface of everything on a 0.25 m grid, for sight lines."""
    g = .25
    xs, ys = np.arange(-49, 28, g), np.arange(-35, 25, g)
    X, Y = np.meshgrid(xs, ys)
    T = np.full(X.shape, -99.0)
    for j in range(len(ys)):
        for i in range(len(xs)):
            v = ground(xs[i], ys[j]) if xs[i] < 0 else None
            if v is not None:
                T[j, i] = v
    for x0, y0, x1, y1, z0, z1, _ in L.PILLAR:
        if (x0, y0) == (-8.0, 1.0):
            continue
        m = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        T[m] = np.maximum(T[m], z1)
    hid = np.zeros(X.shape, int)
    for k, h in enumerate(HOUSES + [BYRE]):
        m = contains_xy(rect(h, .3), X, Y)
        T[m] = np.maximum(T[m], h['z'] + h['h'] + .35)
        hid[m] = k + 1
    m = (X >= GATE['x0']) & (X <= GATE['x1']) & (abs(Y - 5) < 1.95)
    T[m] = GATE['roof']
    return xs, ys, T, g


def seen(eye, p, surf, skip=.5):
    xs, ys, T, g = surf
    eye, p = np.array(eye), np.array(p)
    n = int(np.linalg.norm(p - eye) / .2)
    q = eye + (p - eye) * np.linspace(0, 1, n)[:, None]
    q = q[np.linalg.norm(q - p, axis=1) > skip]
    i, j = ((q[:, 0] - xs[0]) / g).astype(int), ((q[:, 1] - ys[0]) / g).astype(int)
    ok = (i >= 0) & (j >= 0) & (i < len(xs)) & (j < len(ys))
    return not (T[j[ok], i[ok]] > q[ok, 2] + .05).any()


def checks():
    out = []

    def add(name, ok, detail):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    g = [(b[2] - a[2]) / math.dist(a[:2], b[:2]) for a, b in zip(LANE, LANE[1:]) if b[2] > a[2]]
    add('Grade', max(g) <= .22, f'{LEN:.0f} m of lane, 0 steps; climbs {LANE[-1][2] - LANE[0][2]:.1f} m, average {17.5 / CLIMB_END:.1%}, legs {min(g):.0%} to {max(g):.0%}')
    off = max(abs(ground(*at(s)[0][:2]) - at(s)[0][2]) for s in np.arange(.5, CLIMB_END, .25))
    edge = []
    for s in np.arange(.8, CLIMB_END - 1.2, .5):
        p, h = at(s)
        for o in (-1.2, 1.2):
            v = ground(p[0] - h[1] * o, p[1] + h[0] * o)
            edge.append(99 if v is None else abs(v - p[2]))
    add('Supported', off < .12 and max(edge) < .45, f'ground under the centre line within {off * 100:.0f} cm, under both edges of the lane within {max(edge) * 100:.0f} cm of it, no gaps')
    bodies = [(h['name'], rect(h)) for h in HOUSES + [BYRE]]
    drums = [Point(w['x'], w['y']).buffer(.28) for w in WHEELS]
    worst, wheel = 9, 9
    out_of = 0
    for s, b in yak_boxes(WALK):
        if s > LEN - 2.6:                                # past the gate: the court check below covers it
            break
        out_of = max(out_of, b.difference(PAVED).area)
        worst = min(worst, min(r.distance(b) for _, r in bodies))
        wheel = min(wheel, min(d.distance(b) for d in drums))
    add('Loaded yak on the lane', out_of < .01 and worst > .3 and wheel > .3, f'its turning footprint stays on the paving at every corner; nearest house {worst:.2f} m, nearest wheel {wheel:.2f} m')
    room = min(HALF_W * 2 - (1.3 * .9) - .5, 9)
    add('Yak and villager pass', room > .6, f'2.8 m lane less a 1.17 m loaded yak and a 0.5 m villager leaves {room:.2f} m')
    gx = box(GATE['x0'], 5 - 1.4 - GATE['wall'], GATE['x1'], 5 - 1.4).union(box(GATE['x0'], 6.4, GATE['x1'], 6.4 + GATE['wall']))
    cw = [Point(w[0], w[1]).buffer(.28) for w in COURT_WHEELS]
    c1 = min(b.distance(gx) for _, b in yak_boxes(COURT_WAY))
    c2 = min(min(d.distance(b) for d in cw) for _, b in yak_boxes(COURT_WAY))
    add('Top: gate, turn, hall door', c1 > .5 and c2 > .25, f'straight through the gate {c1:.2f} m clear each side, one turn on the open court, wheels {c2:.2f} m clear, into the existing west door')
    h_in = math.degrees(math.atan2(LANE[-1][1] - LANE[-4][1], LANE[-1][0] - LANE[-4][0]))
    add('One side, square on', abs(h_in) < .1, f'last {math.dist(LANE[-4][:2], (-2, 5)):.1f} m run due east into the west side at y 5.0, {5 + .6:.1f} m from the south-west corner')
    gaps = [(round(y, 1)) for y in np.arange(-3, 15.5, .25) if ground(-2.3, y) is None]
    add('Nothing to see into', not gaps, 'hillside is one closed surface that meets the pillar all along its west face; the gate has a roof and two solid sides')
    names = [h['name'] for h in HOUSES]
    add('House sites', len(names) == 24, f"{len(names)} houses and the byre, {sum(h['side'] > 0 for h in HOUSES)} on the climber's left and {sum(h['side'] < 0 for h in HOUSES)} on the right; none overlap")
    dd = [math.dist(h['door'], h['join']) - HALF_W for h in HOUSES + [BYRE]]
    add('Doors on the lane', max(dd) < 2.7, f'every door opens on the lane at its own height, {min(dd):.1f} to {max(dd):.1f} m from the paving')
    bury, stand = 0, 0
    for h in HOUSES + [BYRE]:
        ring = rect(h, 1.1).exterior
        v = [ground(p.x, p.y) for p in (ring.interpolate(u, normalized=True) for u in np.linspace(0, 1, 40))]
        v = [x for x in v if x is not None]
        bury = max(bury, (max(v) - h['z']) / h['h'])
        stand = max(stand, h['z'] - min(v))
    add('Not buried, not floating', bury < .97 and stand < 3.2, f'houses are dug into the bank, which never reaches the eaves (at most {bury:.0%} of the wall); the tallest foundation is {stand:.1f} m')
    add('Prayer wheels', len(WHEELS) == 108, f'{len(WHEELS)} on the climb in {len(RUNS)} runs of {min(RUNS)} to {max(RUNS)}, always on the right going up; {len(COURT_WHEELS)} stay on the court')
    surf = dsm()
    st = np.arange(1, CLIMB_END, .5)

    def counts(v):
        roofs = sum(framed(v, p) and seen(v[:3], p, surf, .8) for p in ((h['x'], h['y'], h['z'] + h['h'] + .5) for h in HOUSES))
        return roofs, np.mean([framed(v, p) and seen(v[:3], p, surf) for p in (at(s)[0] + (0, 0, 1.0) for s in st)])
    (r0, w0), (r1, w1) = counts(L.STILL), counts(STILL)
    df = L.dial_fraction(STILL)
    keep = all(framed(STILL, p) for p in ((7, 14, 35.4), (27, .5, 4), (L.FALL['x'], L.FALL['y'], 10)))
    add('Still view', df >= .10 and keep and w1 > .6, f'camera re-aimed: {r1} of 24 roofs in the picture (shipped aim: {r0}) and a walker in sight on {w1:.0%} of the climb (shipped aim: {w0:.0%}); dial {df:.1%} of picture height; tower top, waterfall and bridge head in frame')
    D = L.DIAL
    ring = [(D['x'] + D['r'] * math.cos(a), D['y'], D['z'] + D['r'] * math.sin(a)) for a in np.linspace(0, 6.28, 24)]
    clear = all(seen(v[:3], p, surf) for v in (STILL, L.FRONT, L.SHOW_RAISED) for p in ring)
    add('Dial and show', clear, 'nothing new in front of the dial from the Still, front and hour-show cameras; the dance floor is untouched')
    near = 99
    for i, v in enumerate(JOURNEY):
        n = JOURNEY[(i + 1) % len(JOURNEY)]
        for u in np.linspace(0, 1, 80):
            x, y, z = (v[k] + (n[k] - v[k]) * u for k in range(3))
            i0, i1 = (int((x + o - surf[0][0]) / .25) for o in (-1, 1))
            j0, j1 = (int((y + o - surf[1][0]) / .25) for o in (-1, 1))
            t = surf[2][max(j0, 0):max(j1, 0), max(i0, 0):max(i1, 0)]
            if t.size:
                near = min(near, z - t.max())
    add('Journey camera', near > 1.5, f'stops 2 and 3 re-aimed; straight lines between stops pass {near:.1f} m above everything new (the build repeats this on the real curve)')
    up = LEN / (1.0 * .85)
    kora = [(k[1], k[2]) for k in L.KORA]
    walk = sum(math.dist(a, b) for a, b in zip(kora, kora[1:]))
    t0, down0 = L.VILLAGER_UP[0], L.VILLAGER_DOWN[0]
    pack = L.PACK[0] + (CLIMB_END - BYRE['s'] + 14) / (.8 * .85)
    ok = t0 + up + walk < 870 and down0 + 30 < 870 and 26 < t0 + up and pack + L.PACK[1] < 870
    add('Timetable', ok, f'from the lowest door to the court {up:.0f} s, then the {walk:.0f} m kora: in the hall at {(t0 + up + walk) / 60:.0f} min past the quarter; pack yak up from the byre in {(CLIMB_END - BYRE["s"]) / (.8 * .85):.0f} s. Nobody is on the court during a show')
    return out


def lane_tris():
    import shapely
    from shapely import constrained_delaunay_triangles as cdt
    out = []
    for t in cdt(shapely.segmentize(PAVED, 1.0)).geoms:
        out += [[round(x, 2), round(y, 2), round(z_on_lane(x, y) + .14, 2)] for x, y in list(t.exterior.coords)[:3]]
    return out


def export():
    r = lambda v: round(float(v), 3)  # noqa: E731
    step = 2
    gx, gy = XS[::step], YS[::step]
    return dict(
        lane=[list(p) for p in LANE], walk=[[r(v) for v in p] for p in WALK], len=r(LEN), climb=r(CLIMB_END),
        paved=[[r(a), r(b)] for a, b in PAVED.exterior.coords], outline=OUTLINE,
        laneTris=lane_tris(),
        houses=[{k: ([r(x) for x in v] if isinstance(v, tuple) else r(v) if isinstance(v, float) else v) for k, v in h.items()} for h in HOUSES],
        byre={k: ([r(x) for x in v] if isinstance(v, tuple) else r(v) if isinstance(v, float) else v) for k, v in BYRE.items()},
        wheels=[[r(w[k]) for k in ('x', 'y', 'z', 'fx', 'fy', 's')] for w in WHEELS],
        courtWheels=[[r(w[0]), r(w[1]), r(w[2]), w[3], w[4]] for w in COURT_WHEELS],
        courtWay=[[r(v) for v in p] for p in COURT_WAY], gate=GATE, runs=RUNS,
        grid=dict(x0=r(gx[0]), y0=r(gy[0]), d=CELL * step, nx=len(gx), ny=len(gy),
                  z=[None if np.isnan(v) else round(float(v), 2) for v in GZ[::step, ::step].ravel()]),
        pillar=[b for b in L.PILLAR if (b[0], b[1]) != (-8.0, 1.0)], far=L.FAR, court=L.COURT, hall=L.HALL, tower=L.TOWER,
        dial=L.DIAL, stable=L.STABLE, gatehouse=L.GATEHOUSE, farGate=L.FAR_GATE, bridge=L.BRIDGE, chorten=L.CHORTEN,
        still=STILL, stillOld=L.STILL, journey=JOURNEY, bridgeView=L.BRIDGE_VIEW, fall=L.FALL, waterwheel=L.WATERWHEEL, base=L.BASE, cloud=L.CLOUD_Z,
        oldStair=[[r(v) for v in p] for p in L.STAIR_PATH], poles=[[x, y, r(ground(x, y) or 0), h] for x, y, h in POLES],
        herd=[[x, y, r(ground(x, y)), a, s] for x, y, a, s in HERD])


if __name__ == '__main__':
    res = checks()
    for c in res:
        print({True: 'PASS', False: 'FAIL', None: 'NOTE'}[c['ok']], f"{c['name']}: {c['detail']}")
    (HERE / 'layout.json').write_text(json.dumps(dict(export(), checks=res)))
    sys.exit(any(c['ok'] is False for c in res))
