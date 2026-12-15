"""Cloudgate Gompa, layout 3: the village is the climb. One inclined lane from the lowest house to the roofed gate in
the middle of the court's west side, the 24 house sites and the byre on it, its prayer wheels, and the hillside under it.

Every number here was found and checked by the plan's placement study and then frozen:
docs/plans/2026-12-15-gompa-village-climb.md (layout_data.py beside it). The hillside is one closed triangle mesh,
climb.json, made from these numbers by climb_bake.py (rerun it after changing any of them); town.py draws exactly those
triangles and ground() reads them, so what a foot stands on is what is drawn. Plain Python, no dependencies: layout.py,
paths.py, town.py and the tests all read it. Metres, WF axes: X right/east, Y away/north, Z up.
"""
import json
import math
from pathlib import Path

COURT_Z = 18.0
# The lane's corners (x, y, z): uneven runs, two big turns, no steps. Its last 8.6 m run due east, square on to the
# court's west side.
LANE = [
    (-44.0, -19.5, 0.5), (-38.5, -22.6, 1.3), (-33.2, -20.4, 2.1), (-28.6, -24.6, 2.7), (-21.8, -22.8, 3.8),
    (-17.2, -26.0, 4.3), (-9.6, -23.9, 5.4), (-5.0, -19.2, 6.1), (-7.0, -14.4, 6.6), (-12.4, -12.9, 7.4),
    (-16.2, -15.4, 7.9), (-22.6, -12.2, 9.0), (-26.4, -8.2, 9.5), (-32.2, -10.2, 10.4), (-37.6, -6.6, 11.3),
    (-38.6, -1.4, 11.8), (-34.4, 2.2, 12.3), (-28.6, 0.2, 13.2), (-23.8, 3.8, 14.0), (-19.2, 2.2, 14.8),
    (-15.4, 6.2, 15.6), (-10.4, 5.0, 16.7), (-5.2, 5.0, 17.75), (-3.6, 5.0, 18.0), (-1.4, 5.0, 18.0)]
HALF_W = 1.4                      # the paving is 2.8 m wide everywhere, wider at the two big turns
# The kani: the walk-through gate at the top. x0..x1 along the lane, y its centre line, the clear width, the wall
# thickness, the headroom, and where its roof ends.
GATE = {'x0': -4.6, 'x1': -2.0, 'y': 5.0, 'clear': 2.8, 'wall': .55, 'head': 3.0, 'roof': 22.0}
WALL_X = -1.9                     # the hillside ends this far into the pillar (whose west face is x -2): no gap at the join
# The edge of the hillside, anticlockwise. It runs on into the pillar along its east side.
OUTLINE = [(-48.4, -16), (-47.6, -24.5), (-41, -29.4), (-34.5, -27.6), (-30, -32), (-22, -30.4), (-17, -33.2), (-8, -31.6),
           (-1.6, -27.4), (.2, -20.5), (-1.6, -15), (-4, -11), (-3.2, -6), (WALL_X, -3.5), (WALL_X, 16), (-7, 19), (-16, 17.2),
           (-24, 19), (-32, 14.6), (-39, 12.8), (-44, 7), (-46, 0), (-44.4, -8)]
# The paving's outline, anticlockwise: the lane widened to 2.8 m, its corners mitred, with round bays at the big turns.
PAVED = [(-2.92, -20.4), (-3.3, -20.9), (-3.8, -21.28), (-4.38, -21.52), (-5.0, -21.6), (-5.34, -21.55), (-8.86, -25.15),
         (-17.46, -27.52), (-22.07, -24.32), (-28.98, -26.15), (-33.49, -22.04), (-38.59, -24.16), (-44.69, -20.72),
         (-43.31, -18.28), (-38.41, -21.05), (-32.91, -18.77), (-28.22, -23.05), (-21.53, -21.28), (-16.94, -24.48),
         (-10.34, -22.65), (-7.35, -19.6), (-7.4, -19.2), (-7.32, -18.58), (-7.08, -18.0), (-7.64, -16.49), (-8.1, -16.3),
         (-8.56, -15.96), (-8.9, -15.5), (-8.99, -15.3), (-12.16, -14.42), (-16.11, -17.01), (-23.45, -13.34), (-26.8, -9.82),
         (-32.4, -11.75), (-37.08, -8.63), (-37.6, -8.7), (-38.14, -8.63), (-38.65, -8.42), (-39.09, -8.09), (-39.42, -7.65),
         (-39.63, -7.14), (-39.7, -6.6), (-39.63, -6.06), (-39.42, -5.55), (-39.27, -5.35), (-39.61, -3.56), (-39.8, -3.48),
         (-40.3, -3.1), (-40.68, -2.6), (-40.92, -2.02), (-41.0, -1.4), (-40.92, -0.78), (-40.68, -0.2), (-40.3, 0.3),
         (-39.8, 0.68), (-39.22, 0.92), (-38.6, 1.0), (-38.04, 0.93), (-36.49, 2.25), (-36.43, 2.74), (-36.22, 3.25),
         (-35.88, 3.69), (-35.45, 4.02), (-34.94, 4.23), (-34.4, 4.3), (-33.86, 4.23), (-33.35, 4.02), (-32.91, 3.69),
         (-32.58, 3.25), (-32.49, 3.02), (-28.85, 1.77), (-24.04, 5.37), (-19.59, 3.82), (-15.86, 7.75), (-10.23, 6.4),
         (WALL_X, 6.4), (WALL_X, 3.6), (-10.57, 3.6), (-14.94, 4.65), (-18.81, 0.58), (-23.56, 2.23), (-28.35, -1.37),
         (-33.38, 0.37), (-33.86, 0.17), (-34.4, 0.1), (-34.66, 0.13), (-36.23, -1.21), (-36.2, -1.4), (-36.28, -2.02),
         (-36.52, -2.6), (-36.86, -3.04), (-36.52, -4.8), (-36.12, -5.12), (-35.78, -5.55), (-35.57, -6.06), (-35.54, -6.29),
         (-32.0, -8.65), (-26.0, -6.58), (-21.75, -11.06), (-16.3, -13.79), (-12.64, -11.38), (-8.24, -12.6), (-8.1, -12.49),
         (-7.57, -12.28), (-7.0, -12.2), (-6.43, -12.28), (-5.9, -12.49), (-5.44, -12.84), (-5.09, -13.3), (-4.88, -13.83),
         (-4.8, -14.4), (-4.88, -14.97), (-5.06, -15.42), (-4.45, -16.87), (-3.8, -17.12), (-3.3, -17.5), (-2.92, -18.0),
         (-2.68, -18.58), (-2.6, -19.2), (-2.68, -19.82)]
# Four house shapes (width, depth, wall height), each shared by several sites. The byre is the pack yak's shed.
HOUSE_TYPES = {'cottage': (3.2, 2.8, 2.8), 'house': (3.8, 3.2, 3.2), 'tall': (3.6, 3.4, 4.4), 'long': (5.0, 3.0, 3.0),
               'byre': (3.6, 3.2, 2.6)}
# The 24 house sites in reveal order: the Houses setting shows the first N, and every count is spread over the whole
# climb. Each opens onto the lane, at its own setback and turned its own way: name, shape, centre, heading (degrees).
HOUSE_SITES = [
    ('H1', 'house', -43.46, -24.28, 142.2), ('H2', 'cottage', -13.18, -21.05, 8.3), ('H3', 'house', -24.27, -5.16, -31.4),
    ('H4', 'house', -21.09, 7.47, 46.2), ('H5', 'cottage', -31.74, -26.2, 141.9), ('H6', 'house', -6.99, -9.73, -12.7),
    ('H7', 'cottage', -40.49, 3.56, 45.8), ('H8', 'cottage', -36.98, -25.52, -152.9), ('H9', 'tall', -9.27, -27.96, -162.0),
    ('H10', 'cottage', -30.42, -5.04, 6.3), ('H11', 'house', -14.33, 1.67, -117.9), ('H12', 'long', -26.03, -28.47, -162.9),
    ('H13', 'cottage', -13.28, -8.84, -0.3), ('H14', 'long', -31.84, 6.71, -4.8), ('H15', 'cottage', -38.35, -18.21, 34.4),
    ('H16', 'house', -4.09, -24.28, -122.8), ('H17', 'tall', -41.72, -6.38, 97.1), ('H18', 'cottage', -11.77, 8.72, -7.3),
    ('H19', 'house', -16.19, -29.31, -164.8), ('H20', 'cottage', -19.0, -17.8, 153.0), ('H21', 'cottage', -26.19, 6.94, 11.2),
    ('H22', 'tall', -28.46, -19.31, -39.0), ('H23', 'cottage', -9.44, -18.01, 41.9), ('H24', 'cottage', -43.11, -0.55, 91.7),
]
BYRE_SITE = ('Byre', 'byre', -20.57, -9.08, -33.4)
# The climb's 108 prayer wheels (one mala), always on the right going up: runs of (distance along the lane of the first,
# how many), half a metre apart, broken by doors and bends.
WHEEL_SPACING = .5
WHEEL_OFFSET = HALF_W + .32       # from the lane's centre line
WHEEL_RUNS = [(8.5, 5), (13.5, 4), (21.0, 7), (26.0, 7), (33.0, 7), (39.0, 3), (46.5, 4), (52.5, 4), (57.0, 4), (61.0, 7),
              (69.5, 3), (79.5, 7), (86.5, 3), (92.0, 4), (97.0, 8), (101.5, 10), (108.5, 6), (118.5, 15)]
# Grazing yaks (x, y, heading in revolutions, scale), each on a small level ledge of its own in the open hillside.
HERD_SITES = [(-18.0, -6.2, .9, 1.0), (-31.5, -15.2, .1, 1.0), (-41.5, -13.5, .3, .8), (-26.4, 10.6, .6, 1.0), (-15.5, 11.2, .4, .7)]
PERSON_SIDE = .75                 # villagers keep this far right of the centre line going up, within reach of the wheels


# ---- lines along the lane --------------------------------------------------------------------------------------------
def fillet(pts, r, n=8):
    """Round each corner of an (x, y, z) polyline with a curve that leaves and meets the legs at about radius r (less
    where a leg is short), in n chords."""
    out = [tuple(map(float, pts[0]))]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = math.dist(a[:2], b[:2]), math.dist(c[:2], b[:2])
        ua, uc = [(a[k] - b[k]) / la for k in range(3)], [(c[k] - b[k]) / lc for k in range(3)]
        half = math.acos(max(-1.0, min(1.0, ua[0] * uc[0] + ua[1] * uc[1]))) / 2
        if half > 1.55:
            out.append(tuple(map(float, b)))
            continue
        t = min(r / math.tan(half), .45 * la, .45 * lc)
        p, q = [b[k] + ua[k] * t for k in range(3)], [b[k] + uc[k] * t for k in range(3)]
        for i in range(n + 1):
            u = i / n
            out.append(tuple((1 - u) ** 2 * p[k] + 2 * u * (1 - u) * b[k] + u * u * q[k] for k in range(3)))
    out.append(tuple(map(float, pts[-1])))
    return out


class Line:
    """A polyline read by distance along it (measured flat, from its first point)."""

    def __init__(self, pts):
        self.pts = [tuple(p) for p in pts]
        self.d = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.d.append(self.d[-1] + math.dist(a[:2], b[:2]))
        self.length = self.d[-1]

    def point(self, s):
        s = max(0.0, min(self.length, s))
        for i in range(len(self.pts) - 1):
            if s <= self.d[i + 1] and self.d[i + 1] > self.d[i]:
                u = (s - self.d[i]) / (self.d[i + 1] - self.d[i])
                return tuple(p + (q - p) * u for p, q in zip(self.pts[i], self.pts[i + 1]))
        return self.pts[-1]

    def at(self, s):
        """(point, unit heading), the heading smoothed over half a metre."""
        a, b = self.point(s - .25), self.point(s + .25)
        n = math.dist(a[:2], b[:2])
        return self.point(s), ((b[0] - a[0]) / n, (b[1] - a[1]) / n)

    def nearest(self, x, y):
        """(distance, distance along, point) of the nearest point of the line."""
        best = None
        for i, (a, b) in enumerate(zip(self.pts, self.pts[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]
            n2 = dx * dx + dy * dy
            if n2 < 1e-12:
                continue
            u = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / n2))
            p = tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
            d = math.hypot(x - p[0], y - p[1])
            if best is None or d < best[0]:
                best = (d, self.d[i] + u * math.sqrt(n2), p)
        return best


WALK = Line(fillet(LANE, 1.5))            # the lane's centre line with its corners rounded: the ground's height comes from it


def lane_z(x, y):
    """The paving's height at (x, y): the lane is level across."""
    return WALK.nearest(x, y)[2][2]


def _beside(pts, off):
    """The polyline `off` metres to the right of pts (mitred), at the paving's height there."""
    out = []
    for i, p in enumerate(pts):
        dirs = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(pts):
                n = math.dist(pts[a][:2], pts[b][:2])
                dirs.append(((pts[b][0] - pts[a][0]) / n, (pts[b][1] - pts[a][1]) / n))
        nx, ny = sum(d[1] for d in dirs), -sum(d[0] for d in dirs)
        n = math.hypot(nx, ny)
        nx, ny = nx / n, ny / n
        k = off / (nx * dirs[0][1] - ny * dirs[0][0])
        out.append((p[0] + nx * k, p[1] + ny * k))
    return [(x, y, lane_z(x, y)) for x, y in out]


def wheel_slots():
    """(x, y, z, facing x, facing y) of each wheel on the climb, from the bottom up."""
    out = []
    for s0, n in WHEEL_RUNS:
        for i in range(n):
            (x, y, _), (hx, hy) = WALK.at(s0 + i * WHEEL_SPACING)
            x, y = x + hy * WHEEL_OFFSET, y - hx * WHEEL_OFFSET
            out.append((round(x, 3), round(y, 3), round(ground(x, y), 3), -hy, hx))
    return out


# ---- the hillside -----------------------------------------------------------------------------------------------------
MESH_FILE = Path(__file__).with_name('climb.json')
_mesh = json.loads(MESH_FILE.read_text()) if MESH_FILE.exists() else {'verts': [], 'tris': [], 'kinds': [], 'edge': []}
VERTS = [tuple(v) for v in _mesh['verts']]
TRIS = [tuple(t) for t in _mesh['tris']]         # anticlockwise seen from above
KINDS = _mesh['kinds']                            # per triangle: paved, earth, rock or stone (a bank held up by a wall)
EDGE = _mesh['edge']                              # the vertices round the outside, anticlockwise
_BIN = 2.0
_bins = {}
for _i, _t in enumerate(TRIS):
    _xs, _ys = [VERTS[v][0] for v in _t], [VERTS[v][1] for v in _t]
    for _gx in range(math.floor(min(_xs) / _BIN), math.floor(max(_xs) / _BIN) + 1):
        for _gy in range(math.floor(min(_ys) / _BIN), math.floor(max(_ys) / _BIN) + 1):
            _bins.setdefault((_gx, _gy), []).append(_i)


def ground(x, y):
    """The hillside's height at (x, y), from the triangles town.py draws; None off it."""
    for i in _bins.get((math.floor(x / _BIN), math.floor(y / _BIN)), ()):
        a, b, c = (VERTS[v] for v in TRIS[i])
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
        v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
        if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
            return a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
    return None


def _stand(x, y):
    z = ground(x, y)
    return lane_z(x, y) if z is None else z                    # (None only while climb_bake.py makes the first climb.json)


def _walked(line, r):
    """A walker's line: corners rounded at r in three chords, standing on the ground as it is
    drawn (read every 0.6 m; the points a straight line already gives are dropped)."""
    flat = Line(fillet(line, r, 3))
    out = []
    for a, b in zip(flat.pts, flat.pts[1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / .6))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    out.append(flat.pts[-1][:2])
    pts = [(x, y, COURT_Z if x > GATE['x0'] + 1.0 else _stand(x, y)) for x, y in out]
    keep = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, p, b = keep[-1], pts[i], pts[i + 1]
        u = math.dist(a[:2], p[:2]) / (math.dist(a[:2], p[:2]) + math.dist(p[:2], b[:2]))
        if math.dist(p, [a[k] + (b[k] - a[k]) * u for k in range(3)]) > .015:
            keep.append(p)
    return Line(keep + [pts[-1]])


YAK_LINE = _walked(LANE, 1.5)                                    # the pack yak keeps to the middle
PERSON_LINE = _walked(_beside(LANE, PERSON_SIDE), 1.2)           # villagers keep right going up, by the wheels


def slope(x, y, r=.6):
    """How steep the ground is round (x, y): the greatest rise or fall within r, per metre (None at the edge)."""
    z = ground(x, y)
    ring = [ground(x + r * math.cos(k * math.pi / 6), y + r * math.sin(k * math.pi / 6)) for k in range(12)]
    return None if z is None or None in ring else max(abs(v - z) for v in ring) / r
