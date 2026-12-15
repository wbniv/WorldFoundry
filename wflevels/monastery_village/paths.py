"""Cloudgate Gompa: the path network as routes, the hour's timetable of trips, and every walker's pose at any second of
the hour (metres, seconds). The reference for the walkers: timeline.py compiles these same trips into the director.

Every trip begins and ends out of sight (behind a door, below the well) or at rest in a stall; a walker is never scaled.
Plans: docs/plans/2026-12-15-gompa-village-climb.md, and docs/plans/2026-12-03-gompa-layout-and-paths.md ("Paths and
portals", "The timetable").
"""
import heapq
import math

import layout as L


def bridge_z(x):
    b = L.BRIDGE
    u = (x - b['x0']) / (b['x1'] - b['x0'])
    return b['z'] + .1 - 4 * b['sag'] * u * (1 - u)



# ---- the path network and the timetable (layout 2) ----------------------------------------------------------------
def edge_points(a, b, kind, pts):
    if pts:
        return [tuple(p) for p in pts]
    pa, pb = L.N[a], L.N[b]
    if kind == 'bridge':
        out = []
        for i in range(25):
            u = i / 24
            x = pa[0] + (pb[0] - pa[0]) * u
            out.append((x, pa[1], bridge_z(x)))
        out[0] = pa
        out[-1] = pb
        return out
    return [pa, pb]


def plen(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


EDGES = []
for (a, b, kind, where, pts) in L.E:
    P = edge_points(a, b, kind, pts)
    vis = 'h' if kind == 'tunnel' else ('door' if kind == 'door' else ('well' if kind == 'well' else 'v'))
    EDGES.append({'a': a, 'b': b, 'kind': kind, 'where': where, 'pts': P, 'len': plen(P), 'vis': vis})

ADJ = {}
for i, e in enumerate(EDGES):
    ADJ.setdefault(e['a'], []).append((i, False, e['b']))
    ADJ.setdefault(e['b'], []).append((i, True, e['a']))


def route(src, dst):
    """Shortest route on the network: a list of (edge index, reversed)."""
    best = {src: 0.0}
    prev = {}
    q = [(0.0, src)]
    while q:
        d, u = heapq.heappop(q)
        if u == dst:
            break
        if d > best.get(u, 1e18):
            continue
        for i, rev, v in ADJ.get(u, []):
            nd = d + EDGES[i]['len']
            if nd < best.get(v, 1e18):
                best[v] = nd
                prev[v] = (u, i, rev)
                heapq.heappush(q, (nd, v))
    if dst not in prev and dst != src:
        raise SystemExit(f'no route {src} -> {dst}')
    out = []
    v = dst
    while v != src:
        u, i, rev = prev[v]
        out.append((i, rev))
        v = u
    return out[::-1]


WK = {w[0]: {'id': w[0], 'kind': w[1], 'scale': w[2], 'col': w[3], 'label': w[4],
             'len': L.KINDS[w[1]][0] * w[2], 'w': L.KINDS[w[1]][1] * w[2], 'h': L.KINDS[w[1]][2] * w[2]} for w in L.WALKERS}


def trip(w, legs, t0, speed=None, day=False, steady=False):
    """A walker's timed trip along a route: {'w', 'e': [signed 1-based edge ids], 't': [times at edge boundaries]}.
    steady: one pace throughout (the caravan, so its spacing never closes up on a climb)."""
    v = speed or L.SPEED[WK[w]['kind']]
    ts = [t0]
    ids = []
    for i, rev in legs:
        e = EDGES[i]
        ts.append(ts[-1] + e['len'] / (v * (1.0 if steady else L.SLOW.get(e['kind'], 1.0))))
        ids.append(-(i + 1) if rev else i + 1)
    return {'w': w, 'e': ids, 't': [round(t, 3) for t in ts], 'day': 1 if day else 0}


KORA_WAY = ['PT'] + [k[0] for k in L.KORA] + ['CN']     # the villager going up walks the kora before going in


def route_via(points):
    legs = []
    for a, b in zip(points, points[1:]):
        legs += route(a, b)
    return legs


def dist_to(legs, name):
    """Distance along a route until it reaches node `name`."""
    acc = 0.0
    for i, rev in legs:
        e = EDGES[i]
        acc += e['len']
        if (e['a'] if rev else e['b']) == name:
            return acc
    return acc


def timetable(n_houses=L.HOUSES_DEFAULT, villagers=True, others=True):
    """The hour's trips with n_houses houses: the caravan and the pack yak (others) and the villagers (villagers)."""
    trips = []
    v = L.SPEED['yak']
    gap_t = L.CARAVAN_GAP / v
    for q in range(4):
        base = 900.0 * q
        for k, tq in enumerate(L.CROSSINGS):
            n = 3 * q + k
            inbound = n % 2 == 0
            T = base + tq
            if not others:
                continue
            if inbound:
                order = [('CaravanYak0', 'SS0'), ('CaravanYak1', 'SS1'), ('CaravanYak2', 'SS2'), ('Herder', 'HSs')]
                for j, (w, dst) in enumerate(order):
                    trips.append(trip(w, route('BEY', dst), T + j * gap_t, speed=v, steady=True))
            else:
                order = [('CaravanYak2', 'SS2'), ('CaravanYak1', 'SS1'), ('CaravanYak0', 'SS0'), ('Herder', 'HSs')]
                legs = {src: route(src, 'BEY') for _, src in order}
                to_well = {src: dist_to(l, 'WLt') for src, l in legs.items()}
                far = max(to_well.values())
                for j, (w, src) in enumerate(order):     # staggered so they reach the well, where the routes join, a gap apart
                    trips.append(trip(w, legs[src], T + j * gap_t + (far - to_well[src]) / v, speed=v, steady=True))
        if villagers and n_houses:
            t_up, picks_up = L.VILLAGER_UP
            home = L.HOUSES[picks_up[q] % n_houses][0] + 'i'
            trips.append(trip('Villager0', route(home, 'PT') + route_via(KORA_WAY) + route('CN', 'HDi'), base + t_up, day=True))
            t_dn, picks_dn = L.VILLAGER_DOWN
            trips.append(trip('Villager1', route('HDi', L.HOUSES[picks_dn[q] % n_houses][0] + 'i'), base + t_dn, day=True))
        if not others:
            continue
        t_pk, rest = L.PACK
        up = trip('PackYak', route('BYi', 'HDi'), base + t_pk, day=True)
        trips.append(up)
        trips.append(trip('PackYak', route('HDi', 'BYi'), up['t'][-1] + rest, day=True))
    return trips


BASE_TRIPS = timetable(villagers=False)                                  # the caravan and the pack yak: the same at any count
VILL_TRIPS = [timetable(n, others=False) for n in range(L.HOUSES_MAX + 1)]   # the villagers, for each Houses value 0-24
TRIPS = BASE_TRIPS + VILL_TRIPS[L.HOUSES_DEFAULT]


def edge_pose(e, s):
    """Point and unit direction at distance s from the edge's first point."""
    pts = e['pts']
    s = max(0.0, min(e['len'], s))
    acc = 0.0
    for p, q in zip(pts, pts[1:]):
        d = math.dist(p, q)
        if acc + d >= s or q is pts[-1]:
            u = 0.0 if d == 0 else (s - acc) / d
            pos = tuple(p[k] + (q[k] - p[k]) * u for k in range(3))
            dr = tuple((q[k] - p[k]) / (d or 1) for k in range(3))
            return pos, dr
        acc += d
    return pts[-1], (1, 0, 0)


def visible_on(e, s, pos, wk):
    if e['vis'] == 'h':
        return False
    if e['vis'] == 'door':
        return s < wk['len'] / 2 + L.HIDE_PAD
    if e['vis'] == 'well':
        return e['pts'][0][2] - pos[2] < wk['h'] + .1
    return True


def by_walker(trips):
    out = {}
    for tr in sorted(trips, key=lambda r: r['t'][0]):
        out.setdefault(tr['w'], []).append(tr)
    return out


BY_W = by_walker(TRIPS)


def pose(w, t, by_w=None):
    """(position, direction, visible, edge index, moving) of walker w at second t of the hour (hourly periodic)."""
    trips = (by_w or BY_W)[w]
    cur = None
    for tr in trips:
        if tr['t'][0] <= t:
            cur = tr
    if cur is None:
        cur = trips[-1]
    if cur['t'][0] <= t < cur['t'][-1]:
        ts = cur['t']
        k = max(i for i in range(len(ts) - 1) if ts[i] <= t)
        ref = cur['e'][k]
        e = EDGES[abs(ref) - 1]
        frac = (t - ts[k]) / (ts[k + 1] - ts[k])
        s = e['len'] * (1 - frac if ref < 0 else frac)
        pos, dr = edge_pose(e, s)
        if ref < 0:
            dr = tuple(-c for c in dr)
        return pos, dr, visible_on(e, s, pos, WK[w]), abs(ref) - 1, True
    ref = cur['e'][-1]
    e = EDGES[abs(ref) - 1]
    s = 0.0 if ref < 0 else e['len']
    pos, dr = edge_pose(e, s - 1e-3 if ref > 0 else 1e-3)
    if ref < 0:
        dr = tuple(-c for c in dr)
    return pos, dr, visible_on(e, s, pos, WK[w]), abs(ref) - 1, False


# ---- routes as tables, for the director (timeline.py) ------------------------------------------------------------------
# A route is a list of legs (edge index, reversed). For the director each route becomes a table of rows (s, x, y, z, h):
# the feet position and heading (revolutions; 0 faces -y) at distance s along it. Hidden stretches (the tunnels, the road
# beyond) keep only their ends, with their true lengths, so timing is exact while the director stores a handful of rows;
# so does the bridge, whose sag the director adds from x (deck_drop), as the deck itself dips and sways.
# A heading turns linearly over TURN metres either side of each vertex (less on short segments), so a walker never
# snaps round a corner.
TURN = .7


def legs_vertices(legs):
    """[(s, x, y, z, hidden_after)] along the route: every vertex, hidden edges collapsed to their ends."""
    out = []
    s = 0.0
    for i, rev in legs:
        e = EDGES[i]
        pts = list(reversed(e['pts'])) if rev else list(e['pts'])
        hidden = e['vis'] == 'h'
        if hidden or e['kind'] == 'bridge':
            pts = [pts[0], pts[-1]]
            seg = [e['len']]
        else:
            seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
        if not out:
            out.append([0.0, *pts[0], hidden])
        else:
            out[-1][4] = hidden
        for q, d in zip(pts[1:], seg):
            s += d
            if d > 1e-9:
                out.append([s, *q, hidden])
    return [tuple(v) for v in out]


def heading_of(dx, dy):
    return math.atan2(dx, -dy) / (2 * math.pi)


def route_rows(legs, turn=TURN):
    """The route's table rows (s, x, y, z, h), with the heading ramps inserted (see TURN). Beside a chord shorter than two
    ramps (the lane's rounded corners) the heading simply turns from vertex to vertex, which takes fewer rows."""
    v = legs_vertices(legs)
    heads = []
    for a, b in zip(v, v[1:]):
        dx, dy = b[1] - a[1], b[2] - a[2]
        h = heads[-1] if (math.hypot(dx, dy) < 1e-6 and heads) else heading_of(dx, dy)
        if heads:
            h = heads[-1] + ((h - heads[-1] + .5) % 1.0 - .5)          # unwrapped: never more than half a turn
        heads.append(h)
    if math.hypot(v[1][1] - v[0][1], v[1][2] - v[0][2]) < 1e-6:          # a route that starts straight down (the well)
        heads[0] = heads[1] if len(heads) > 1 else heads[0]
    seg = [b[0] - a[0] for a, b in zip(v, v[1:])]

    def at(k, s):                                                       # point on segment k at distance s
        a, b = v[k], v[k + 1]
        u = (s - a[0]) / (b[0] - a[0])
        return tuple(a[j] + (b[j] - a[j]) * u for j in (1, 2, 3))

    rows = [(v[0][0], *v[0][1:4], heads[0])]
    for k in range(1, len(v) - 1):
        h0, h1 = heads[k - 1], heads[k]
        if abs(h1 - h0) < 1e-9 or turn <= 0:
            rows.append((v[k][0], *v[k][1:4], h1))
            continue
        soft = abs(h1 - h0) < .12                                         # under 43 degrees: part of a rounded corner
        for k_, h_, way in ((k - 1, h0, -1), (k, h1, 1)):
            if way > 0:
                rows.append((v[k][0], *v[k][1:4], (h0 + h1) / 2))
            if not (soft and seg[k_] < 2 * turn):
                s_ = v[k][0] + way * min(turn, .45 * seg[k_])
                rows.append((s_, *at(k_, s_), h_))
    rows.append((v[-1][0], *v[-1][1:4], heads[-1]))
    return rows


def softened(rows, lo, hi, reach=.8, step=.3):
    """The rows with the stretch from s = lo to hi rounded: every `step` metres, the place and heading averaged over
    `reach` metres either side (less near the route's ends, which stay put). A yak is 2.3 m long: it cannot take a sharp corner
    with all its hooves on the ground. s stays the distance along the unrounded route."""
    def at(s):
        for a, b in zip(rows, rows[1:]):
            if s <= b[0] or b is rows[-1]:
                u = (s - a[0]) / (b[0] - a[0])
                return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]

    def mean(s):
        r = min(reach, s - rows[0][0], rows[-1][0] - s)
        got = [at(s + r * (i + .5 - 8) / 8) for i in range(16)]
        z = at(s)[2]                                                 # the height is the ground's: not averaged
        m = [sum(c) / 16 for c in zip(*got)]
        return (s, m[0], m[1], z, *m[3:])
    count = max(1, round((hi - lo) / step))
    mids = [mean(lo + (hi - lo) * i / count) for i in range(count + 1)]
    return [r for r in rows if r[0] < lo - 1e-6] + mids + [r for r in rows if r[0] > hi + 1e-6]


def with_grade(rows, reach=.5):
    """The rows with one more column: the climb per metre walked, averaged over `reach` metres either side."""
    def z(s):
        for a, b in zip(rows, rows[1:]):
            if s <= b[0]:
                return a[3] + (b[3] - a[3]) * max(0.0, s - a[0]) / max(1e-9, b[0] - a[0])
        return rows[-1][3]
    return [(*r, (z(r[0] + reach) - z(r[0] - reach)) / (min(rows[-1][0], r[0] + reach) - max(0.0, r[0] - reach))) for r in rows]


def pruned(rows, tol=.004):
    """The rows without those that a straight line between their neighbours already gives (positions within tol metres,
    headings within a thousandth of a turn): the points where the houses' paths join the lane."""
    keep = [rows[0]]
    for r, after in zip(rows[1:], rows[2:]):
        a = keep[-1]
        u = (r[0] - a[0]) / (after[0] - a[0])
        want = [p + (q - p) * u for p, q in zip(a, after)]
        if max(abs(x - y) for x, y in zip(r[1:4], want[1:4])) > tol or any(abs(x - y) > .001 for x, y in zip(r[4:], want[4:])):
            keep.append(r)
    return keep + [rows[-1]]


def deck_drop(x):
    """How far the bridge deck's top lies below the straight line between its ends at x (0 off the bridge): paths.py's
    bridge edges sag as bridge_z, 0.1 m above the ends' height, except at the ends themselves."""
    b = L.BRIDGE
    u = min(1.0, max(0.0, (x - b['x0']) / (b['x1'] - b['x0'])))
    return 4 * b['sag'] * u * (1 - u)


def route_length(legs):
    return sum(EDGES[i]['len'] for i, _ in legs)


def time_rows(legs, kind, steady=False):
    """(seconds from the start, s) at every change of pace along the route: a walker slows on the climb, in the well and
    in the tunnel (L.SLOW), unless steady (the caravan keeps one pace)."""
    v = L.SPEED[kind]
    rows = [(0.0, 0.0)]
    t = s = 0.0
    for i, rev in legs:
        e = EDGES[i]
        pace = v * (1.0 if steady else L.SLOW.get(e['kind'], 1.0))
        t += e['len'] / pace
        s += e['len']
        if rows and len(rows) >= 2 and abs((s - rows[-1][1]) / (t - rows[-1][0]) - (rows[-1][1] - rows[-2][1]) / (rows[-1][0] - rows[-2][0])) < 1e-9:
            rows[-1] = (t, s)                                           # same pace as the last stretch: extend it
        else:
            rows.append((t, s))
    return rows


def visible_spans(legs, walker):
    """The stretches of the route (s from, s to) where the walker is drawn (the portal rule of visible_on)."""
    wk = WK[walker]
    spans, s = [], 0.0
    for i, rev in legs:
        e = EDGES[i]
        n = e['len']
        if e['vis'] == 'v':
            span = (s, s + n)
        elif e['vis'] == 'door':                  # drawn while within half its length plus HIDE_PAD of the opening (a)
            reach = min(n, wk['len'] / 2 + L.HIDE_PAD)
            span = (s + n - reach, s + n) if rev else (s, s + reach)
        elif e['vis'] == 'well':                  # drawn while its top is less than its height + 0.1 m below the lip (a)
            drop = e['pts'][0][2] - e['pts'][-1][2]
            reach = min(n, (wk['h'] + .1) / drop * n)
            span = (s + n - reach, s + n) if rev else (s, s + reach)
        else:
            span = None
        if span:
            if spans and abs(spans[-1][1] - span[0]) < 1e-9:
                spans[-1] = (spans[-1][0], span[1])
            else:
                spans.append(span)
        s += n
    return spans


def nodes_of(legs, start):
    out = [start]
    for i, rev in legs:
        e = EDGES[i]
        out.append(e['a'] if rev else e['b'])
    return out
