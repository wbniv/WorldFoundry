"""Make climb.json, the hillside under the climb (climb.py), as one closed triangle mesh. Run after changing any number
in climb.py:

    WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender --background --python-exit-code 1 \
        --python wflevels/monastery_village/climb_bake.py

The paving, each house's floor and its doorway are fixed at their own heights; between them the ground is the smoothest
surface that joins them (Laplace's equation on a half-metre grid), with broken rock added away from the lane and the
houses. That surface is then cut into triangles that follow the paving's and the house pads' edges exactly, small beside
the lane and large on the open hillside (Blender's constrained Delaunay triangulation).
"""
import json
import math
from pathlib import Path
import random
import sys

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import climb as C  # noqa: E402

CELL = .5
PAD = .14                         # level ground this far round a house
SHOULDER = .95                    # level ground this far beyond the paving, where the wheels and walls stand
OPEN = 3.0                        # spacing of the points on the open hillside


def inside(poly, X, Y):
    out = np.zeros(X.shape, bool)
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if y1 != y2:
            out ^= ((y1 > Y) != (y2 > Y)) & (X < x1 + (Y - y1) * (x2 - x1) / (y2 - y1))
    return out


def dist(poly, X, Y, closed=True):
    best = np.full(X.shape, 1e9)
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + (poly[:1] if closed else [])):
        dx, dy = x2 - x1, y2 - y1
        u = np.clip(((X - x1) * dx + (Y - y1) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1)
        best = np.minimum(best, np.hypot(X - x1 - u * dx, Y - y1 - u * dy))
    return best


def rect(x, y, w, d, yaw, pad):
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in
            ((-w / 2 - pad, -d / 2 - pad), (w / 2 + pad, -d / 2 - pad), (w / 2 + pad, d / 2 + pad), (-w / 2 - pad, d / 2 + pad))]


class House:
    def __init__(self, site):
        self.name, kind, self.x, self.y, self.yaw = site
        self.w, self.d, self.h = C.HOUSE_TYPES[kind]
        a = math.radians(self.yaw)
        self.door = (self.x + self.d / 2 * math.sin(a), self.y - self.d / 2 * math.cos(a))
        _, _, self.join = C.WALK.nearest(*self.door)
        self.z = self.join[2]
        self.pad = rect(self.x, self.y, self.w, self.d, self.yaw, PAD)
        jx, jy = self.join[0] - self.door[0], self.join[1] - self.door[1]
        n = math.hypot(jx, jy)
        ox, oy = -jy / n * .8, jx / n * .8              # the doorway: 1.6 m wide, from inside the wall out to the lane
        bx, by = self.door[0] - jx / n * .5, self.door[1] - jy / n * .5
        self.way = [(bx + ox, by + oy), (bx - ox, by - oy), (self.join[0] - ox, self.join[1] - oy), (self.join[0] + ox, self.join[1] + oy)]


LEDGE = 1.5                       # radius of a grazing yak's level ledge, times its scale


def ledge(x, y, r):
    return [(x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)) for k in range(8)]


houses = [House(s) for s in C.HOUSE_SITES + [C.BYRE_SITE]]


# ---- the surface ------------------------------------------------------------------------------------------------------
xs, ys = np.arange(-49.5, 1.5, CELL), np.arange(-34.5, 20.5, CELL)
X, Y = np.meshgrid(xs, ys)
hill = inside(C.OUTLINE, X, Y) | (dist(C.OUTLINE, X, Y) < .8)
paved_d = np.where(inside(C.PAVED, X, Y), 0, dist(C.PAVED, X, Y))
fixed = np.full(X.shape, np.nan)
north = hill & (Y > 13.0)                                # the ridge behind the village, a little above the top of the lane
fixed[north] = (15.2 + 1.3 * np.sin(X * .31) + .6 * np.sin(X * .83 + 1))[north]
for j, i in zip(*np.nonzero((paved_d < 1.1) & hill)):
    fixed[j, i] = C.lane_z(X[j, i], Y[j, i])
for h in houses:
    m = (inside(h.pad, X, Y) | inside(h.way, X, Y) | (dist(h.way, X, Y) < .2)) & (paved_d > 0) & hill
    fixed[m] = h.z


def relax(fixed):
    Z = np.where(np.isnan(fixed), 9.0, fixed)
    free = hill & np.isnan(fixed)
    ins = hill.astype(float)
    for _ in range(6000):
        num, den = np.zeros_like(Z), np.zeros_like(Z)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m = np.roll(ins, sh, ax)
            num += np.roll(Z, sh, ax) * m
            den += m
        Z[free] = (num / np.maximum(den, 1))[free]
    return Z


Z = relax(fixed)
ledges = []                                              # the grazing yaks' ledges, at the hillside's own height there
for x, y, _, scale in C.HERD_SITES:
    poly = ledge(x, y, LEDGE * scale)
    m = (inside(poly, X, Y) | (dist(poly, X, Y) < .3)) & np.isnan(fixed)
    ledges.append((poly, round(float(Z[m].mean()), 3)))
    fixed[m] = ledges[-1][1]
Z = relax(fixed)
away = paved_d.copy()
for poly in [h.pad for h in houses] + [p for p, _ in ledges]:
    away = np.minimum(away, np.where(inside(poly, X, Y), 0, dist(poly, X, Y)))
away = np.clip(away - 1.8, 0, 3) / 3                     # broken rock on the open ground, fading out by the lane and houses
Z += away * (.75 * np.sin(X * 1.1 + 2 * np.sin(Y * .6)) + .6 * np.sin(Y * 1.3 + X * .4))


def field(x, y):
    i, j = (x - xs[0]) / CELL, (y - ys[0]) / CELL
    i0, j0 = int(i), int(j)
    q = Z[j0:j0 + 2, i0:i0 + 2]
    u, v = i - i0, j - j0
    return float(q[0, 0] * (1 - u) * (1 - v) + q[0, 1] * u * (1 - v) + q[1, 0] * (1 - u) * v + q[1, 1] * u * v)


# ---- the triangles ----------------------------------------------------------------------------------------------------
def one(f, poly, x, y):
    return f(poly, np.array([x]), np.array([y]))[0]


def cut(poly, step):
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        n = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out


verts, edges = [], []


def ring(poly, step):
    k = len(verts)
    pts = cut(poly, step)
    verts.extend(pts)
    edges.extend((k + i, k + (i + 1) % len(pts)) for i in range(len(pts)))


ring(C.OUTLINE, 3.2)
ring(C.PAVED, 1.6)
for h in houses:
    ring(h.pad, 9)
for poly, _ in ledges:
    ring(poly, 9)
loose = [p[:2] for p in (C.WALK.point(s) for s in np.arange(.8, C.WALK.length - .8, 1.6))]          # down the middle of the lane
pave = cut(C.PAVED, 1.6)
for (x0, y0), (x1, y1) in zip(pave, pave[1:] + pave[:1]):                                            # the level shoulder
    n = math.hypot(x1 - x0, y1 - y0)
    loose.append(((x0 + x1) / 2 + (y1 - y0) / n * SHOULDER, (y0 + y1) / 2 - (x1 - x0) / n * SHOULDER))
for h in houses:
    loose += cut(rect(h.x, h.y, h.w, h.d, h.yaw, PAD + 1.0), 1.7)                                    # the bank round each house
rng = random.Random(16)
for _ in range(9000):
    loose.append((rng.uniform(-48, 0), rng.uniform(-33, 19)))
kept = []
for k, (x, y) in enumerate(loose):
    if not one(inside, C.OUTLINE, x, y) or one(dist, C.OUTLINE, x, y) < .7:
        continue
    on_lane = k < int((C.WALK.length - 1.6) / 1.6) + 1
    if not on_lane:
        if one(inside, C.PAVED, x, y) or one(dist, C.PAVED, x, y) < .6:
            continue
        if any(one(inside, p, x, y) or one(dist, p, x, y) < .5 for p in [h.pad for h in houses] + [p for p, _ in ledges]):
            continue
    gap = .7 if k < len(loose) - 9000 else OPEN * (.75 + .25 * min(1, one(dist, C.PAVED, x, y) / 5))
    if any(math.hypot(x - a, y - b) < gap for a, b in kept):
        continue
    kept.append((x, y))
verts += kept
co, _, faces, *_ = delaunay_2d_cdt([Vector(v) for v in verts], edges, [], 0, 1e-4)
co = [(round(v[0], 3), round(v[1], 3)) for v in co]

tris, kinds = [], []
for f in faces:
    a, b, c = (co[i] for i in f)
    mx, my = (a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3
    area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(area) < 1e-6 or not one(inside, C.OUTLINE, mx, my):
        continue
    if abs(area) < .01 and all(one(dist, C.OUTLINE, *co[i]) < .002 for i in f):
        continue                                        # a sliver outside a straight piece of the outline, left by rounding
    tris.append(tuple(f) if area > 0 else tuple(reversed(f)))
used = sorted({i for t in tris for i in t})
index = {v: k for k, v in enumerate(used)}
co = [co[v] for v in used]
tris = [tuple(index[v] for v in t) for t in tris]


def height(x, y):
    if one(inside, C.PAVED, x, y) or one(dist, C.PAVED, x, y) < .01:
        return C.lane_z(x, y)
    for h in houses:
        if one(inside, h.pad, x, y) or one(dist, h.pad, x, y) < .01:
            return h.z
    for poly, z in ledges:
        if one(inside, poly, x, y) or one(dist, poly, x, y) < .01:
            return z
    if one(dist, C.PAVED, x, y) < SHOULDER + .05:
        return C.lane_z(x, y) - .03
    return field(x, y)


P = [(x, y, round(height(x, y), 3)) for x, y in co]
for t in tris:
    a, b, c = (P[i] for i in t)
    mx, my = (a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3
    n = np.cross(np.subtract(b, a), np.subtract(c, a))
    up = n[2] / np.linalg.norm(n)
    by_house = min(min(one(dist, h.pad, p[0], p[1]) for p in (a, b, c)) for h in houses) < .02
    kinds.append('paved' if one(inside, C.PAVED, mx, my) else 'stone' if up < .62 and by_house else 'rock' if up < .74 else 'earth')

count = {}
for t in tris:
    for a, b in zip(t, t[1:] + t[:1]):
        count[(a, b)] = count.get((a, b), 0) + 1
rim = {a: b for (a, b) in count if (b, a) not in count}
start = next(iter(rim))
edge = [start]
while rim[edge[-1]] != start:
    edge.append(rim[edge[-1]])
assert len(edge) == len(rim), 'the hillside must be one piece without holes'
C.MESH_FILE.write_text('{"verts": ' + json.dumps(P) + ',\n"tris": ' + json.dumps(tris) + ',\n"kinds": ' + json.dumps(kinds)
                       + ',\n"edge": ' + json.dumps(edge) + '}\n')
print(f'climb.json: {len(P)} vertices, {len(tris)} triangles:', {k: kinds.count(k) for k in set(kinds)}, f'{len(edge)} round the edge')
