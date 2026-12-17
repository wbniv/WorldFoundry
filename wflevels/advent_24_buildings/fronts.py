"""Fitted fronts: the geometry of a building whose painted front carries its own roofline.

docs/plans/2026-12-03-advent-building-detail.md. A painted front is a square elevation. Where it paints a gable, a
stepped gable or a slate roof with a cross gable, the model must be that shape, not a box with a different roof on
top. Each kind below returns plain data in the building's local frame (X across the front, Y depth with the front at
y = -d/2, Z up from the ground), so the generator and the tests share it and no part of it needs Blender:

    Fit.facade   [(points, uvs, normal)]   textured faces, UV in the art (u right, v down; 0..1)
    Fit.solid    [(points, key, outward)]  vertex-coloured faces; key 'wall' is the body colour, 'trim' the dark wood or stone
    Fit.roof     [(points, outward)]       roof faces for the roof texture (and its plain twin)

Kinds: stepped (3, a stepped brick gable on a gable-end roof), gable_end (24, a front gable whose bargeboards bound
the art and whose corners are the roof behind), cross_gable (7, a slate roof with a cross gable and dormers) and
gothic_gable (13, a parapet with pinnacles and a gable finial cut out of the art, a hip roof where the art paints slate).
The traced numbers are read off the art on a 0.05 grid (docs/plans/2026-12-03-advent-building-detail/).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

Pt = Tuple[float, float, float]


# ---- bodies that are not perfectly square (the plan's design point 5; Will, 2026-12-03: "they're PERFECTLY square"). These are the
# limits; every door has its own values a little under them, from a seeded random, so a build always gives the same houses.
BEVEL = 0.10                           # metres cut off each vertical edge of a body, along both walls
BATTER = 0.01                          # how far the walls lean in: metres inwards a metre up, to the eave line
RIDGE_SAG = 0.05                       # metres the middle of a ridge hangs below its ends
SAG_DOORS = (1, 8, 16, 18)             # the gable roofs (3, 7 and 24 have ridges too, and Will approved those roofs as they are)
SAG_STEPS = 4                          # a sagging slope is this many strips wide


@dataclass(frozen=True)
class Soft:
    """The softened outline of a body w x d x h at any height: an octagon with bevelled corners that gets smaller upwards.

    The painting keeps its scale: the front is narrower by the lean and ends at the bevel, and the painting is trimmed and folded round the
    bevel with it. So a painted point keeps its x and z, and only its y follows the lean (point)."""
    w: float
    d: float
    h: float
    bevel: float = 0.0
    batter: float = 0.0
    sag: float = 0.0

    def lean(self, z: float) -> float:
        """How far the walls stand inside the footprint at height z. Nothing above the eave line leans further."""
        return self.batter * min(max(z, 0.0), self.h)

    def half(self, z: float) -> float:
        return self.w / 2 - self.lean(z)

    def depth(self, z: float) -> float:
        return self.d / 2 - self.lean(z)

    def flat(self, z: float) -> float:
        """Half the width of the flat front, between the bevels."""
        return self.half(z) - self.bevel

    def point(self, p: Pt) -> Pt:
        """Where a point of the square body, or of something standing on it or in front of it, goes. In x the painting stays where it is and
        only what would stick out of the side is brought in; in y everything moves with the wall it belongs to."""
        x, y, z = p
        lean, sx, sy = self.lean(z), math.copysign(1, x), math.copysign(1, y)
        x = x - sx * lean if abs(x) >= self.w / 2 - 1e-9 else sx * min(abs(x), self.half(z))
        y = y - sy * lean if abs(y) >= self.d / 2 - 1e-9 else y * self.depth(z) / (self.d / 2)
        return (x, y, z)

    def outline(self, z: float, out: float = 0.0):
        """The front of the octagon at height z, `out` metres proud of it, from the back of the left wall to the back of the right one."""
        m, hx, hy, b = out * math.tan(math.pi / 8), self.half(z), self.depth(z), self.bevel
        right = [(hx - b + m, -hy - out, z), (hx + out, -hy + b - m, z), (hx + out, hy, z)]
        return [(-x, y, z) for x, y, _ in reversed(right)] + right

    def push(self, p: Pt, normal: Pt, out: float) -> Pt:
        """p moved `out` metres off its face. The corners of the octagon move along the mitre, so two neighbouring faces stay joined."""
        x, y, z = p
        for (a, b, _), (a1, b1, _) in zip(self.outline(z), self.outline(z, out)):
            if abs(x - a) < 5e-3 and abs(y - b) < 5e-3 and b < 0:
                return (a1, b1, z)
        n = math.sqrt(sum(c * c for c in normal))
        return tuple(c + k / n * out for c, k in zip(p, normal))


def soft(n: int, W: float, d: float, wall_h: float) -> Soft:
    rng = random.Random(104729 * n)
    return Soft(W, d, wall_h, BEVEL * rng.uniform(.8, 1), BATTER * rng.uniform(.75, 1), RIDGE_SAG * rng.uniform(.7, 1) if n in SAG_DOORS else 0.0)


def sag_strips(quad, sag: float, uvs=None, steps: int = SAG_STEPS):
    """A roof slope (eave, eave, ridge, ridge in either order) as strips whose ridge hangs `sag` lower in the middle: [(points, uvs)]."""
    top = max(p[2] for p in quad)
    ridge = [abs(p[2] - top) < 1e-6 for p in quad]
    if not sag or len(quad) != 4 or sum(ridge) != 2:
        return [(list(quad), uvs)]
    k = next(i for i in range(4) if not ridge[i] and not ridge[(i + 1) % 4])      # the eave runs from k to k + 1
    (a, b, c, e), uv = [quad[(k + i) % 4] for i in range(4)], None if uvs is None else [uvs[(k + i) % 4] for i in range(4)]
    mix = lambda p, q, t: tuple(i + (j - i) * t for i, j in zip(p, q))
    low = lambda p, t: (p[0], p[1], p[2] - sag * 4 * t * (1 - t))
    out = []
    for i in range(steps):
        t0, t1 = i / steps, (i + 1) / steps
        out.append(([mix(a, b, t0), mix(a, b, t1), low(mix(e, c, t1), t1), low(mix(e, c, t0), t0)],
                    None if uv is None else [mix(uv[0], uv[1], t0), mix(uv[0], uv[1], t1), mix(uv[3], uv[2], t1), mix(uv[3], uv[2], t0)]))
    return out


def slate_uv(quad, tile: float):
    """The slates' UVs for one face of a roof: u along the eaves and v down the slope (0 at the face's highest point), in repeats of the texture
    `tile` metres across. They depend only on where a point lies in the face's plane, so a hip's trapezoid keeps straight rows however it is cut
    into triangles. Taken from the face's normal, not from its first edge, which on a side slope is the slanted hip."""
    a, b, c = quad[0], quad[1], quad[2]
    u_, w_ = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    n = [u_[1] * w_[2] - u_[2] * w_[1], u_[2] * w_[0] - u_[0] * w_[2], u_[0] * w_[1] - u_[1] * w_[0]]
    size = math.hypot(*n) * (1 if n[2] >= 0 else -1)
    n = [v / size for v in n]                                    # the upward unit normal
    up = [-n[2] * n[0], -n[2] * n[1], 1 - n[2] * n[2]]           # world up, laid into the face
    size = math.hypot(*up)
    up = [v / size for v in up] if size > 1e-6 else [0.0, 1.0, 0.0]          # a flat top: the rows run across it
    across = [up[1] * n[2] - up[2] * n[1], up[2] * n[0] - up[0] * n[2], up[0] * n[1] - up[1] * n[0]]
    us = [sum(i * j for i, j in zip(p, across)) for p in quad]
    vs = [sum(i * j for i, j in zip(p, up)) for p in quad]
    return [((u - min(us)) / tile, (max(vs) - v) / tile) for u, v in zip(us, vs)]


def soffits(roof, W: float, d: float, sag: float):
    """The undersides of a fitted roof's overhanging slopes, 2 cm below them: [(points, outward)]. Roof faces are one-sided, so from below the
    eaves (the side views of Inspect houses) an overhang without one is not drawn at all. Slopes that face the back are never seen from below."""
    out = []
    for pts, (ox, oy, oz) in roof:
        if oy > 0 or not any(abs(x) > W / 2 + .02 or abs(y) > d / 2 + .02 for x, y, _ in pts):
            continue
        for strip, _ in sag_strips(pts, sag):
            out.append(([(x, y, z - .02) for x, y, z in strip], (-ox, -oy, -oz)))
    return out


@dataclass
class Fit:
    wall_h: float                      # the eave line above the ground (layout.BODY h)
    rise: float                        # how far the roof peaks above wall_h
    facade: List[Tuple[List[Pt], List[Tuple[float, float]], Pt]] = field(default_factory=list)
    solid: List[Tuple[List[Pt], str, Pt]] = field(default_factory=list)
    roof: List[Tuple[List[Pt], Pt]] = field(default_factory=list)
    top_v: float = 0.0                 # the art row at the eave line: the wall shows the art from here down (walls)
    houses: int = 1                    # how many times the wall shows the art side by side (day 3)
    soft: Soft = None


# stepped gable of day 3, traced (trace_outline.py, outlines.json): (v top, v bottom, u left, u right) of each crow step above the
# wing cornice; the finial, and the wing ends (a ball at each corner, a scroll at the foot of the gable), as convex UV polygons
STEPS_3 = ((0.222, 0.305, 0.266, 0.734), (0.165, 0.222, 0.312, 0.688), (0.105, 0.165, 0.371, 0.629),
           (0.052, 0.105, 0.422, 0.578), (0.041, 0.052, 0.470, 0.530))
FINIAL_3 = ((0.482, 0.041), (0.518, 0.041), (0.512, 0.004), (0.5, 0.0), (0.488, 0.004))
WINGS_3 = (((0.010, 0.305), (0.062, 0.305), (0.058, 0.280), (0.036, 0.272), (0.014, 0.280)),
           ((0.221, 0.305), (0.266, 0.305), (0.266, 0.268), (0.244, 0.267), (0.223, 0.280)))
WALL_V_3 = 0.305
STEPPED_PITCH, STEPPED_EAVE_INSET = 45.0, 0.14      # day 3's roof: its pitch in degrees, and how far inside the widest step its eaves stand (m)
ART_3, HOUSES_3 = 7.0, 3              # day 3 is a row of HOUSES_3 houses, each the whole art squeezed across (the art is ART_3 m square at its own scale)


def row_xscale(foot: float, houses: int = HOUSES_3) -> float:
    """How far the art is squeezed across one house of a row `foot` metres wide (Will, 2026-12-04: "waaaay too wide, make it 40% the current
    width and place 3 of them in a row together like touching"): a house is foot / houses wide, the art is ART_3 wide at its own scale."""
    return foot / houses / ART_3


def _quad(pts, normal, uvs=None):
    return list(pts), uvs, normal


# How far in from its edge a door's art still paints the sky beside the building: the folded corner takes the wall next to it instead
SKY_EDGE = {6: .018, 8: .026, 9: .013, 14: .031, 17: .009}


def walls(fit: Fit, sky: float = 0.0):
    """The walls of a softened body: the painted front, folded round its two bevels, the two sides, the back and its bevels."""
    so, h = fit.soft, fit.wall_h
    lo, hi = so.outline(0.0), so.outline(h)
    W, hw = so.w, so.w / fit.houses
    uv = lambda x, z, k: ((x + W / 2 - k * hw) / hw, 1 - (1 - fit.top_v) * z / h)
    last, e = fit.houses - 1, W / 2 - sky * hw
    inside = lambda uvs: [(min(max(u, sky), 1 - sky), v) for u, v in uvs] if sky else uvs
    for i, k, out in ((1, 0, (-1, -1, 0)), (3, last, (1, -1, 0))):               # the bevels carry the strip of the art that belongs there
        pts = [lo[i], lo[i + 1], hi[i + 1], hi[i]]
        fit.facade.append((pts, inside([uv(x, z, k) for x, _, z in pts]), out))
    strip = e < so.flat(h)                         # the painted sky reaches past the bevel on to the flat front
    if strip:
        for s_, k in ((-1, 0), (1, last)):
            pts = [(s_ * x, -so.depth(z), z) for x, z in ((e, 0.0), (so.flat(0.0), 0.0), (so.flat(h), h), (e, h))]
            pts = pts[::s_]                        # seen from the front, both go round the same way
            fit.facade.append((pts, inside([uv(x, z, k) for x, _, z in pts]), (0, -1, 0)))
    for k in range(fit.houses):
        edge = lambda i, z: -W / 2 + i * hw if 0 < i < fit.houses else math.copysign(e if strip else so.flat(z), i - .5)
        pts = [(edge(i, z), -so.depth(z), z) for i, z in ((k, 0.0), (k + 1, 0.0), (k + 1, h), (k, h))]
        fit.facade.append((pts, [uv(x, z, k) for x, _, z in pts], (0, -1, 0)))
    b = so.bevel
    for s_ in (-1, 1):
        side = lambda y, z: (s_ * so.half(z), y * (so.depth(z) - b), z)
        back = lambda z: (s_ * so.flat(z), so.depth(z), z)
        fit.solid += [([side(-1, 0.0), side(1, 0.0), side(1, h), side(-1, h)], 'wall', (s_, 0, 0)),
                      ([side(1, 0.0), back(0.0), back(h), side(1, h)], 'wall', (s_, 1, 0))]
        if so.bevel:                   # what stands on the wall keeps square corners, like a cornice: its underside over the bevel
            x, y = so.half(h), -so.depth(h)
            fit.solid.append(([(s_ * (x - b), y, h), (s_ * x, y, h), (s_ * x, y + b, h)], 'wall', (0, 0, -1)))
    fit.solid.append(([(-so.flat(0.0), so.depth(0.0), 0.0), (so.flat(0.0), so.depth(0.0), 0.0), (so.flat(h), so.depth(h), h),
                       (-so.flat(h), so.depth(h), h)], 'wall', (0, 1, 0)))


def soften(fit: Fit, so: Soft, keep=(), sky: float = 0.0) -> Fit:
    """Bring the roofs and the skyline of a square body in to the softened one, and add its walls. keep: the keys of solid faces that stay
    (a roof that overhangs the walls stays too: it covers them either way)."""
    def facade(pts, uvs, normal):
        moved = [so.point(p) for p in pts]
        (xa, ua), (xb, ub) = [f((p[0], q[0]) for p, q in zip(pts, uvs)) for f in (min, max)]
        return moved, [(u + (m[0] - p[0]) * (ub - ua) / (xb - xa), v) for p, m, (u, v) in zip(pts, moved, uvs)], normal
    fit.soft = so
    fit.facade = [facade(*f) for f in fit.facade]
    fit.solid = [(pts if key in keep else [so.point(p) for p in pts], key, o) for pts, key, o in fit.solid]
    if all(abs(x) <= so.w / 2 + 1e-9 for pts, _ in fit.roof for x, _, _ in pts):
        fit.roof = [([so.point(p) for p in pts], o) for pts, o in fit.roof]
    walls(fit, sky)
    return fit


def box(n: int, W: float, d: float, wall_h: float) -> Fit:
    """A plain body with the whole art on its front (the timber houses 16 and 18): the generator adds the gable roof."""
    return soften(Fit(wall_h, 0.0), soft(n, W, d, wall_h))


def stepped(W: float, d: float, wall_v: float = WALL_V_3, houses: int = HOUSES_3) -> Fit:
    """Day 3: a row of `houses` row houses across a footprint W wide, touching. Each is the whole art, which is square and drawn uniformly at
    ART_3 high, squeezed across (row_xscale) to the house's width: the front wall takes the art, the steps, the finial and the wing ends are cut
    from it and stand 0.3 m deep in front of a gable-end roof wholly behind them."""
    fy, H = -d / 2, ART_3
    z = lambda v: (1 - v) * H
    wall_h = z(wall_v)
    hw = W / houses
    xs = row_xscale(W, houses)
    fit = Fit(wall_h, rise=H - wall_h, top_v=wall_v, houses=houses)
    t, y0, y1 = 0.3, fy + 0.3, fy + d
    e = (STEPS_3[0][3] - 0.5) * ART_3 * xs - STEPPED_EAVE_INSET           # half the roof's width at the eaves
    ridge = wall_h + e * math.tan(math.radians(STEPPED_PITCH))
    s_, c_ = math.sin(math.radians(STEPPED_PITCH)), math.cos(math.radians(STEPPED_PITCH))
    for k in range(houses):
        cx = (k - (houses - 1) / 2) * hw
        xl, xr = cx - hw / 2, cx + hw / 2
        pieces = [([(a, vb), (b, vb), (b, vt), (a, vt)], t / ART_3) for vt, vb, a, b in STEPS_3]
        pieces.append((list(FINIAL_3), t / ART_3))
        for wing in WINGS_3:
            pieces += [(list(wing), 0.2 / ART_3), ([(1 - u, v) for u, v in wing][1::-1] + [(1 - u, v) for u, v in wing][:1:-1], 0.2 / ART_3)]
        extrude_pieces(fit, pieces, ART_3, fy, xs=xs, cx=cx)
        # The roof is a steep (STEPPED_PITCH degrees) gable-end roof wholly behind the plate: its eaves stand on the wall tops inside the
        # widest step, so seen from the front its triangle is always inside the stepped silhouette. The wall tops outside the eaves are
        # capped with flat slabs and the back gable is closed, so nothing is open to the sky.
        fit.roof += [([(cx - e, y0, wall_h), (cx, y0, ridge), (cx, y1, ridge), (cx - e, y1, wall_h)], (-s_, 0, c_)),
                     ([(cx + e, y0, wall_h), (cx + e, y1, wall_h), (cx, y1, ridge), (cx, y0, ridge)], (s_, 0, c_)),
                     ([(xl, y0, wall_h), (cx - e, y0, wall_h), (cx - e, y1, wall_h), (xl, y1, wall_h)], (0, 0, 1)),
                     ([(cx + e, y0, wall_h), (xr, y0, wall_h), (xr, y1, wall_h), (cx + e, y1, wall_h)], (0, 0, 1))]
        fit.solid.append(([(cx - e, y1, wall_h), (cx + e, y1, wall_h), (cx, y1, ridge)], 'wall', (0, 1, 0)))
    return fit                                       # rise stays H - wall_h: the finial is the highest point


def gable_end(W: float, d: float, wall_h: float, eave_v: float = 0.19, peak_u: float = 0.37) -> Fit:
    """Day 24: the art keeps the box Will accepted (W wide, wall_h high). The wall is art v from eave_v to 1; above it the
    bargeboards rise to the apex, and the corners of the art (slate roof and snow behind the gable) are left to the
    real roof, which is what made the painted snow look disconnected."""
    fy = -d / 2
    sv = wall_h / (1 - eave_v)                       # metres per unit of v: the squash Will accepted
    x_edge = (0.5 - peak_u) * W                      # where the bargeboard reaches the top of the art
    zl = lambda v: wall_h + (eave_v - v) * sv        # world height of art row v above the eave
    slope = zl(0) - wall_h
    apex = zl(0) + slope * x_edge / (W / 2 - x_edge)  # the bargeboard line continued to the middle
    fit = Fit(wall_h, rise=apex - wall_h)
    fit.top_v = eave_v
    # the textured gable: a trapezoid from the eave line to the top of the art
    fit.facade.append(_quad([(-W / 2, fy, wall_h), (W / 2, fy, wall_h), (x_edge, fy, zl(0)), (-x_edge, fy, zl(0))], (0, -1, 0),
                            [(0, eave_v), (1, eave_v), (1 - peak_u, 0), (peak_u, 0)]))
    fit.solid.append(([(-x_edge, fy, zl(0)), (x_edge, fy, zl(0)), (0, fy, apex)], 'trim', (0, -1, 0)))
    o = 0.4
    y0, y1 = fy - o, fy + d + o
    eave = wall_h - 0.1
    ex = W / 2 + o
    ridge = apex + 0.05
    fit.roof += [([(-ex, y0, eave), (0, y0, ridge), (0, y1, ridge), (-ex, y1, eave)], (-0.4, 0, 0.9)),
                 ([(ex, y0, eave), (ex, y1, eave), (0, y1, ridge), (0, y0, ridge)], (0.4, 0, 0.9))]
    fit.rise = ridge - wall_h
    return fit


def cross_gable(W: float, d: float, wall_v: float = 0.285) -> Fit:
    """Day 7: uniform scale (W high). The wall is v from wall_v to 1; above it the slate roof (ridge along X, the art's own
    slate band on the front slope, with its painted dormers) and a cross gable in front: the timber triangle of the art."""
    fy = -d / 2
    H = W
    z = lambda v: (1 - v) * H
    wall_h = z(wall_v)
    ridge = H
    fit = Fit(wall_h, rise=ridge - wall_h)
    fit.top_v = wall_v
    # the slate band on the front slope: eave at the front, ridge over the middle of the depth
    fit.facade.append(_quad([(-W / 2, fy, wall_h), (W / 2, fy, wall_h), (W / 2, 0.0, ridge), (-W / 2, 0.0, ridge)], (0, -0.8, 0.6),
                            [(0, wall_v), (1, wall_v), (1, 0), (0, 0)]))
    # the cross gable: the timber triangle at the front plane, its apex at the ridge height
    ub = 0.25
    xa = (ub - .5) * W
    fit.facade.append(_quad([(xa, fy, wall_h), (-xa, fy, wall_h), (0, fy, ridge)], (0, -1, 0),
                            [(ub, wall_v), (1 - ub, wall_v), (0.5, 0.0)]))
    # roof faces: the back slope, the two end triangles (plain), and the two cross-gable slopes (A, B, C triangles)
    fit.roof += [([(-W / 2, d / 2, wall_h), (W / 2, d / 2, wall_h), (W / 2, 0.0, ridge), (-W / 2, 0.0, ridge)], (0, 0.8, 0.6))]
    # The cross gable's two side slopes are seen edge-on from the front: drawn with the roof texture they aliased into a shimmering dark strip
    # beside the gable (Will, 2026-12-04: "day 7 roof has topology issues"), so they are plain slate.
    fit.solid += [([(xa, fy, wall_h), (0, fy, ridge), (0, 0.0, ridge)], 'slate', (-0.6, 0, 0.8)),
                  ([(-xa, fy, wall_h), (0, 0.0, ridge), (0, fy, ridge)], 'slate', (0.6, 0, 0.8))]
    fit.solid += [([(-W / 2, fy, wall_h), (-W / 2, 0.0, ridge), (-W / 2, d / 2, wall_h)], 'wall', (-1, 0, 0)),
                  ([(W / 2, fy, wall_h), (W / 2, d / 2, wall_h), (W / 2, 0.0, ridge)], 'wall', (1, 0, 0))]
    return fit


def low_roof(W: float, d: float, wall_h: float, rise: float = 0.7, inset: float = 0.6, top_v: float = 0.0,
             glass: bool = False) -> Fit:
    """Flat-topped art (2, 10, 11, 17, 19, 21, 22): the art covers the whole wall, and a low hip roof sits behind the painted
    cornice instead of a generic slate gable. glass: the roof is vertex-coloured glazing, not the slate texture."""
    fy = -d / 2
    fit = Fit(wall_h, rise)
    fit.top_v = top_v
    _frustum(fit, W, d, fy, wall_h, rise, inset, glass)
    return fit


def _frustum(fit, W, d, fy, z0, rise, inset, glass=False, front_uv=None):
    """A hip roof: the wall top rectangle rises to a smaller one. front_uv: UVs of the front slope when the art paints it."""
    z1 = z0 + rise
    a, b = W / 2, W / 2 - inset
    y0, y1, y2, y3 = fy, fy + inset, fy + d - inset, fy + d
    faces = [([(-a, y0, z0), (a, y0, z0), (b, y1, z1), (-b, y1, z1)], (0, -0.6, 0.8)),
             ([(-a, y3, z0), (-b, y2, z1), (b, y2, z1), (a, y3, z0)], (0, 0.6, 0.8)),
             ([(-a, y0, z0), (-b, y1, z1), (-b, y2, z1), (-a, y3, z0)], (-0.6, 0, 0.8)),
             ([(a, y0, z0), (a, y3, z0), (b, y2, z1), (b, y1, z1)], (0.6, 0, 0.8)),
             ([(-b, y1, z1), (b, y1, z1), (b, y2, z1), (-b, y2, z1)], (0, 0, 1))]
    for k, (pts, outward) in enumerate(faces):
        if k == 0 and front_uv is not None:
            fit.facade.append((pts, front_uv, outward))
        elif glass:
            fit.solid.append((pts, 'glass', outward))
        else:
            fit.roof.append((pts, outward))


COPPER_PX, COPPER_M = 256, 8.2            # day 17's copper: the texture's width, and the metres it covers across a slope
COPPER_SEAM = .5                          # metres between two seams, or as near as fits from corner to corner: those of two slopes meet on the hip
# each face of the roof takes its own rows of the texture, (from, to) in pixels, in _frustum's order (front, back, left, right, top), because each
# has its own light and its own weathering. The rows run from the ridge down to the eaves; on the top from the back to the front.
COPPER_ROWS = ((4, 60), (68, 92), (100, 148), (156, 204), (212, 252))


def copper_seams(face: int, pts):
    """(from, to, pitch) in metres along the eaves of a face of day 17's roof: a whole number of seams from corner to corner."""
    along = [p[1 if face in (2, 3) else 0] for p in pts]
    lo, hi = min(along), max(along)
    return lo, hi, (hi - lo) / round((hi - lo) / COPPER_SEAM)


def copper_uv(face: int, pts):
    """UVs of a face of day 17's roof: u runs along the eaves at one scale and v down the slope, so the seams run straight down it."""
    v0, v1 = (r / COPPER_PX for r in COPPER_ROWS[face])
    along = 1 if face in (2, 3) else 0                                        # the sloped ends run along y
    down = [p[1] for p in pts] if face == 4 else [p[2] for p in pts]
    lo, hi = min(down), max(down)
    t = [(hi - q) / (hi - lo) for q in down]
    return [(.5 + p[along] / COPPER_M, v0 + (v1 - v0) * k) for p, k in zip(pts, t)]


def mansard(W: float, d: float, top_v: float = 0.13) -> Fit:
    """Day 4: uniform scale (W high). The painted slate band with its dormers is the steep front slope of a mansard."""
    fy = -d / 2
    H = W
    wall_h = (1 - top_v) * H
    rise = top_v * H
    fit = Fit(wall_h, rise)
    fit.top_v = top_v
    inset = 0.7
    ub = (W / 2 - inset) / W
    _frustum(fit, W, d, fy, wall_h, rise, inset, front_uv=[(0, top_v), (1, top_v), (0.5 + ub, 0.0), (0.5 - ub, 0.0)])
    return fit


def dome(cx, cy, z0, r, h, n=12, rings=4):
    """A hemisphere-like dome as (points, outward) faces: rings of n-gons, a cap of triangles."""
    faces = []
    ring = lambda k: [(cx + r * math.cos(2 * math.pi * i / n) * math.cos(math.pi / 2 * k / rings),
                       cy + r * math.sin(2 * math.pi * i / n) * math.cos(math.pi / 2 * k / rings),
                       z0 + h * math.sin(math.pi / 2 * k / rings)) for i in range(n)]
    for k in range(rings):
        lo, hi = ring(k), ring(k + 1)
        for i in range(n):
            j = (i + 1) % n
            mid = 2 * math.pi * (i + .5) / n
            out = (math.cos(mid), math.sin(mid), 0.6)
            if k == rings - 1:
                faces.append(([lo[i], lo[j], (cx, cy, z0 + h)], out))
            else:
                faces.append(([lo[i], lo[j], hi[j], hi[i]], out))
    return faces


def _drum(cx, cy, z0, r, h, n=12):
    faces = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        mid = (a0 + a1) / 2
        p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0)); p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        faces.append(([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z0 + h), (p0[0], p0[1], z0 + h)], (math.cos(mid), math.sin(mid), 0)))
    return faces


def domes(W: float, d: float, wall_h: float, spec, top_v: float = 0.0) -> Fit:
    """Days 6, 15 and 22: a low roof and real domes. spec: [(u, radius_in_W, drum_h, dome_h)] placed on the roof, on the front's line."""
    fit = low_roof(W, d, wall_h, rise=0.4, inset=0.5, top_v=top_v)
    fy = -d / 2
    top = wall_h + 0.4
    for u, rr, drum_h, dome_h in spec:
        cx, cy, r = (u - .5) * W, fy + max(rr * W + 0.5, d * .35), rr * W
        for pts, out in _drum(cx, cy, top, r, drum_h):
            fit.solid.append((pts, 'stone', out))
        for pts, out in dome(cx, cy, top + drum_h, r, dome_h):
            fit.solid.append((pts, 'gold', out))
        fit.solid.append(([(cx - .06, cy - .06, top + drum_h + dome_h), (cx + .06, cy - .06, top + drum_h + dome_h),
                           (cx + .06, cy + .06, top + drum_h + dome_h + .5), (cx - .06, cy + .06, top + drum_h + dome_h + .5)], 'gold', (0, -1, 0)))
    fit.rise = 0.4 + max(dh + dm for _, _, dh, dm in spec) + 0.5
    return fit


# Day 12's skyline, traced (trace_outline.py; the iron cresting is narrower than the 27 px opening and is left out): the
# left half as (u, v) points, mirrored; the corner tower, the glazed arch of the shed with its two ribs, and the pediment
ARCH_12 = ((0.0, 0.145), (0.03, 0.118), (0.058, 0.116), (0.064, 0.137), (0.075, 0.144), (0.10, 0.134), (0.13, 0.118),
           (0.16, 0.107), (0.19, 0.100), (0.215, 0.093), (0.222, 0.077), (0.27, 0.080), (0.33, 0.073), (0.338, 0.058),
           (0.40, 0.054), (0.41, 0.046), (0.44, 0.037), (0.46, 0.027), (0.48, 0.014), (0.494, 0.002), (0.5, 0.0))
WALL_V_12 = 0.147


def arched(W: float, d: float, profile=ARCH_12, wall_v: float = WALL_V_12) -> Fit:
    """Day 12: uniform scale (W high). The art's top is the arched glass shed between two corner towers, with a pediment in
    the middle: the skyline is cut from the art as strips standing 0.3 m deep on the wall top, and a barrel roof with the
    same profile runs back behind them."""
    fy, H = -d / 2, W
    wall_h = (1 - wall_v) * H
    pts = list(profile) + [(1 - u, v) for u, v in reversed(profile[:-1])]
    fit = Fit(wall_h, H - wall_h)
    fit.top_v = wall_v
    t = 0.3
    extrude_pieces(fit, [([(ua, wall_v), (ub, wall_v), (ub, vb), (ua, va)], t / W) for (ua, va), (ub, vb) in zip(pts, pts[1:])], W, fy)
    for (ua, va), (ub, vb) in zip(pts, pts[1:]):      # the barrel roof behind the strips
        x0, x1, z0, z1 = (ua - .5) * W, (ub - .5) * W, (1 - va) * H, (1 - vb) * H
        slope = (z1 - z0) / (x1 - x0)
        out = (-slope, 0, 1)
        fit.roof.append(([(x0, fy + t, z0), (x1, fy + t, z1), (x1, fy + d, z1), (x0, fy + d, z0)], out))
    return fit

# Day 14's roofline, traced (trace_outline.py, outlines.json; Will chose option B on 2026-12-04: keep the 3D curved roof, give it the
# art's silhouette). The art paints two roofs over the red front: low side roofs whose ridge is at v 0.077 with upturned outer
# tips (v 0.065), and a raised central roof over u 0.275..0.725, ridge v 0.029, tips v 0.021, eave v 0.12, finial to v 0.
PAGODA_14 = dict(wall_v=0.15, low_ridge_v=0.077, low_tip_v=0.065, high_u=0.275, high_ridge_v=0.029, high_tip_v=0.021,
                 high_eave_v=0.12, finial_v=0.0, overhang=0.55)


class Curved:
    """A concave hip roof over |x| <= a, |y| <= b with its ridge along |x| <= ra, the corners turned up by lift."""
    POWER = 1.7

    def __init__(self, a, b, ra, z_eave, z_top, lift, n_x, n_y, high=False):
        self.a, self.b, self.ra, self.z_eave, self.z_top, self.lift, self.n_x, self.n_y, self.high = a, b, ra, z_eave, z_top, lift, n_x, n_y, high

    def down(self, x, y):
        """How far down the slope a point lies: 0 on the ridge, 1 at the eaves."""
        return min(1.0, max(0.0, (abs(x) - self.ra) / (self.a - self.ra), abs(y) / self.b))

    def z_at(self, x, y):
        return self.z_eave + (self.z_top - self.z_eave) * (1 - self.down(x, y)) ** self.POWER + self.lift * (abs(x) / self.a) ** 4 * (abs(y) / self.b) ** 2

    def covers(self, x, y, z):
        return abs(x) <= self.a and abs(y) <= self.b and z < self.z_at(x, y) - .02

    def edge(self, i, j):
        """A corner of the grid, i of n_x along and j of n_y back."""
        x, y = -self.a + 2 * self.a * i / self.n_x, -self.b + 2 * self.b * j / self.n_y
        return x, y, self.z_at(x, y)

    def faces(self, key, under=None):
        """[(points, key, outward)]; the cells that lie wholly under another roof are left out."""
        out = []
        for j in range(self.n_y):
            for i in range(self.n_x):
                p = [self.edge(i, j), self.edge(i + 1, j), self.edge(i + 1, j + 1), self.edge(i, j + 1)]
                if under is not None and all(under.covers(*q) for q in p):
                    continue
                cx, cy = sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4
                way = (cx / self.a * .5, cy / self.b * .5, .85)
                out += [([p[0], p[1], p[2]], key, way), ([p[0], p[2], p[3]], key, way)]
        return out


def pagoda_roofs(W: float, d: float, g=PAGODA_14):
    """Day 14's low roof over the whole body and the raised one in its middle."""
    z = lambda v: (1 - v) * W
    eave, o = z(g['wall_v']), g['overhang']               # 5 cm lower, the wall's top came through the tiles as a red line
    # the low roof: its ridge at low_ridge_v runs almost to the ends (the art's side roofs are level from u 0.03 to 0.27), and
    # the corners turn up to low_tip_v
    low = Curved(W / 2 + o, d / 2 + o, 0.47 * W, eave, z(g['low_ridge_v']), z(g['low_tip_v']) - eave, 20, 10)
    # the raised central roof, set back from the front so its eave stands on the low roof; its tips at u 0.275 reach high_tip_v
    ha, ze, zt = (0.5 - g['high_u']) * W, z(g['high_eave_v']), z(g['high_ridge_v'])
    return low, Curved(ha, d / 2 * 0.6, ha * 0.92, ze, zt, z(g['high_tip_v']) - ze, 16, 6, high=True)


# The corners of the low roof's grid that the boards under its eaves follow: all of them where the edge curves up, few where it is level
EAVES_14 = (0, 1, 2, 3, 4, 10, 16, 17, 18, 19, 20)


def pagoda(W: float, d: float, g=PAGODA_14) -> Fit:
    """Day 14: the art is a red four-storey front under curved roofs with upturned corners. Uniform scale (W high). The 3D roofs
    take the art's two-level silhouette: low side roofs over the whole body and a raised central roof with a gold finial."""
    H = W
    z = lambda v: (1 - v) * H
    wall_h = z(g['wall_v'])
    fit = Fit(wall_h, H - wall_h)
    fit.top_v = g['wall_v']
    low, high = pagoda_roofs(W, d, g)
    fit.solid += low.faces('tile_low', under=high) + high.faces('tile_high')
    # the boards under the eaves, from the edge in to the wall: roof faces are one-sided, so from below there was no roof at all
    def board(p, q, way):
        inner = lambda c: (c[0] * W / 2 / low.a, c[1] * d / 2 / low.b, wall_h)
        fit.solid.append(([(*p[:2], p[2] - .01), (*q[:2], q[2] - .01), inner(q), inner(p)], 'eaves', way))
    for i, k in zip(EAVES_14, EAVES_14[1:]):
        board(low.edge(i, 0), low.edge(k, 0), (0, -.3, -1))
    for j in range(low.n_y):
        board(low.edge(0, j), low.edge(0, j + 1), (-.3, 0, -1))
        board(low.edge(low.n_x, j), low.edge(low.n_x, j + 1), (.3, 0, -1))
    # the gold finial at the middle of the ridge, to the top of the art
    zt, zf = high.z_top, z(g['finial_v'])
    fit.solid.append(([(-.1, -.1, zt - .1), (.1, -.1, zt - .1), (.06, .06, zf), (-.06, .06, zf)], 'gold', (0, -1, 0)))
    fit.solid.append(([(.1, -.1, zt - .1), (.1, .1, zt - .1), (.06, .06, zf)], 'gold', (1, 0, 0)))
    fit.solid.append(([(-.1, .1, zt - .1), (-.1, -.1, zt - .1), (-.06, .06, zf)], 'gold', (-1, 0, 0)))
    return fit


def silhouette_envelope(fit: Fit, u: float, W: float) -> float:
    """The top (art v, uniform scale) of everything the fit models over column u, seen square-on from the front."""
    x0, best = (u - .5) * W, None
    for pts, *_ in fit.facade + fit.solid + fit.roof:
        for (xa, _, za), (xb, _, zb) in zip(pts, list(pts[1:]) + [pts[0]]):
            if xa != xb and min(xa, xb) <= x0 <= max(xa, xb):
                zz = za + (zb - za) * (x0 - xa) / (xb - xa)
                best = zz if best is None or zz > best else best
    return 1.0 if best is None else 1 - best / W

# Day 9's battlements, read off the art: (u from, u to) of the merlons on the curtain and on the left tower (mirrored for the right one); v of
# the crenel floors and of the merlon tops
CURTAIN_9, CURTAIN_V_9 = ((.203, .265), (.298, .355), (.390, .440), (.475, .530), (.563, .615), (.650, .700), (.740, .797)), (.080, .043)
TOWER_9, TOWER_V_9 = ((.005, .045), (.080, .120), (.147, .197)), (.046, .008)
MERLON_DEPTH = 0.35


def gatehouse(W: float, d: float, tower_u: float = 0.20, bevel: float = 0.0, lean: float = 0.0) -> Fit:
    """Day 9: the art is a square gatehouse, a crenellated curtain between two taller square towers, with an arched door. The merlons are cut
    from the art and stand on the walls (they were one plain block on each tower and none on the curtain until 2026-12-16)."""
    fy = -d / 2
    H = W
    wall_v, tower_v = CURTAIN_V_9[0], TOWER_V_9[0]
    wall_h, th = (1 - wall_v) * H, (1 - tower_v) * H
    fit = Fit(wall_h, (1 - TOWER_V_9[1]) * H - wall_h)
    fit.top_v = wall_v
    tw = tower_u * W
    c = W / 2 - lean - bevel                            # the outer corner of a tower is bevelled like the wall below it
    u = lambda px: 0.5 + px / W
    for sx in (-1, 1):
        x0, x1 = (W / 2 - tw, W / 2) if sx > 0 else (-W / 2, -(W / 2 - tw))
        # the tower rises above the curtain: front, top and sides (the front takes the art's tower top)
        f0, f1 = max(x0, -c), min(x1, c)
        fit.facade.append(_quad([(f0, fy, wall_h), (f1, fy, wall_h), (f1, fy, th), (f0, fy, th)], (0, -1, 0), [(u(f0), wall_v), (u(f1), wall_v), (u(f1), tower_v), (u(f0), tower_v)]))
        if bevel:
            a, b = (sx * c, fy), (sx * W / 2, fy + bevel)
            fit.facade.append(([(*a, wall_h), (*b, wall_h), (*b, th), (*a, th)][::sx],      # seen from the front, both go round the same way
                               [(u(a[0]), wall_v), (u(b[0]), wall_v), (u(b[0]), tower_v), (u(a[0]), tower_v)][::sx], (sx, -1, 0)))
        y0, y1 = (fy + bevel if sx < 0 else fy), (fy + bevel if sx > 0 else fy)      # where the left and the right wall of the tower start
        top = [(f0, fy, th), (f1, fy, th), (x1, y1, th), (x1, fy + d, th), (x0, fy + d, th), (x0, y0, th)]
        top = [p for p, q in zip(top, top[-1:] + top) if p != q]             # a corner named twice gave the left tower's top no normal: it was dark
        fit.solid += [(top, 'deck', (0, 0, 1)),
                      ([(x0, y0, wall_h), (x0, fy + d, wall_h), (x0, fy + d, th), (x0, y0, th)], 'stone', (-1, 0, 0)),
                      ([(x1, y1, wall_h), (x1, fy + d, wall_h), (x1, fy + d, th), (x1, y1, th)], 'stone', (1, 0, 0)),
                      ([(x0, fy + d, wall_h), (x1, fy + d, wall_h), (x1, fy + d, th), (x0, fy + d, th)], 'stone', (0, 1, 0))]
    # the curtain top between the towers: a flat roof
    fit.solid.append(([(-W / 2 + tw, fy, wall_h), (W / 2 - tw, fy, wall_h), (W / 2 - tw, fy + d, wall_h), (-W / 2 + tw, fy + d, wall_h)], 'deck', (0, 0, 1)))
    towers = TOWER_9 + tuple((1 - ub, 1 - ua) for ua, ub in TOWER_9)
    extrude_pieces(fit, [([(ua, lo), (ub, lo), (ub, hi), (ua, hi)], MERLON_DEPTH / W)
                         for spans, (lo, hi) in ((CURTAIN_9, CURTAIN_V_9), (towers, TOWER_V_9)) for ua, ub in spans], W, fy, key='stone')
    return fit


# Day 13's skyline, traced from the art (trace_outline.py, outlines.json) and simplified to convex pieces in UV (u right,
# v down). Below PARAPET_V the art is the wall; above it the art paints slate roof behind a pierced parapet, and only the
# pinnacles, the finials and the gable's finial stand up into it. Each piece is cut out of the art and extruded back.
GOTHIC_13 = dict(
    parapet_v=0.084,                                  # the snow on the balustrade
    big=(0.029, 0.309, 0.687, 0.972), big_half=0.016, big_shoulder_v=0.066, big_tip_v=0.005,     # four spired pinnacles
    big_spire=(0.009, 0.016),                        # the spire's half-width and v where it narrows to the tip
    small=(0.096, 0.170, 0.244, 0.404, 0.600, 0.760, 0.830, 0.912), small_half=0.010,             # eight balustrade finials
    small_shoulder_v=0.067, small_tip_v=0.056,
    gable_foot=(0.452, 0.472, 0.073),                # the rake's foot on the parapet: outer u, inner u, v of its top
    finial=((0.485, 0.014), (0.5, 0.0)),             # the gable finial above the rake: shoulder (u, v) and the tip
    roof_rise=2.3, roof_inset=2.8,                   # the hip roof that stands where the art paints slate
)


def gothic_pieces(g=GOTHIC_13):
    """Day 13's skyline pieces above the parapet as [(uv polygon, extrusion depth in units of the art's width)], each
    convex, counter-clockwise as seen from the front (u right, z up), its first edge on the parapet line."""
    pv = g['parapet_v']
    out = []
    for c in g['big']:
        h = g['big_half']
        sh, sv = g['big_spire']
        out.append(([(c - h, pv), (c + h, pv), (c + h, g['big_shoulder_v']), (c + sh, sv), (c, g['big_tip_v']), (c - sh, sv),
                     (c - h, g['big_shoulder_v'])], 2 * h))
    for c in g['small']:
        h = g['small_half']
        out.append(([(c - h, pv), (c + h, pv), (c + h, g['small_shoulder_v']), (c, g['small_tip_v']), (c - h, g['small_shoulder_v'])], 2 * h))
    uo, ui, vf = g['gable_foot']
    (us, vs), (ut, vt) = g['finial']
    out.append(([(uo, pv), (1 - uo, pv), (1 - ui, vf), (ui, vf)], 0.05))
    out.append(([(ui, vf), (1 - ui, vf), (1 - us, vs), (ut, vt), (us, vs)], 0.05))
    return out


def gothic_envelope(u: float, g=GOTHIC_13) -> float:
    """The modelled skyline's top (art v) over column u: the highest piece, else the parapet."""
    best = g['parapet_v']
    for poly, _ in gothic_pieces(g):
        for (ua, va), (ub, vb) in zip(poly, poly[1:] + poly[:1]):
            if min(ua, ub) <= u <= max(ua, ub) and ua != ub:
                best = min(best, va + (vb - va) * (u - ua) / (ub - ua))
    return best


def extrude_pieces(fit, pieces, W, fy, xs=1.0, cx=0.0, key='wall'):
    """Cut each convex UV polygon out of a uniformly scaled art (x = (u - 0.5) W, z = (1 - v) W) and extrude it back by its
    depth (in units of W): the front takes the art, the back and the sides are the body colour. The first edge of each
    polygon sits on what is below it, so it gets no side face."""
    for poly, depth in pieces:
        t = depth * W
        front = [(cx + (u - .5) * W * xs, fy, (1 - v) * W) for u, v in poly]
        back = [(px, fy + t, pz) for px, _, pz in front]
        fit.facade.append((front, list(poly), (0, -1, 0)))
        fit.solid.append((back[::-1], key, (0, 1, 0)))
        for i in range(1, len(poly)):
            a, b = front[i], front[(i + 1) % len(poly)]
            ex, ez = b[0] - a[0], b[2] - a[2]
            ln = math.hypot(ex, ez)
            fit.solid.append(([a, (a[0], fy + t, a[2]), (b[0], fy + t, b[2]), b], key, (ez / ln, 0, -ex / ln)))


def painted_envelope(fit: Fit, u: float) -> float:
    """The top (art v) of the painted front over column u: the highest edge of any facade face's UV polygon there, else 1."""
    best = 1.0
    for _, uvs, _ in fit.facade:
        for (ua, va), (ub, vb) in zip(uvs, list(uvs[1:]) + [uvs[0]]):
            if ua != ub and min(ua, ub) <= u <= max(ua, ub):
                best = min(best, va + (vb - va) * (u - ua) / (ub - ua))
    return best


def gothic_gable(W: float, d: float, g=GOTHIC_13) -> Fit:
    """Day 13: uniform scale (W high, the art's own proportions). The wall is art v from the parapet down; the pinnacles,
    finials and gable finial are the art's own outline extruded back; a hip roof replaces the slate the art paints above."""
    fy, H = -d / 2, W
    z = lambda v: (1 - v) * H
    x = lambda u: (u - .5) * W
    wall_h = z(g['parapet_v'])
    rise = g['roof_rise']
    fit = Fit(wall_h, rise)
    fit.top_v = g['parapet_v']
    extrude_pieces(fit, gothic_pieces(g), W, fy)
    _frustum(fit, W, d, fy, wall_h, rise, g['roof_inset'])
    return fit


def pediment(W: float, d: float, eave_v: float = 0.155) -> Fit:
    """Day 8: uniform scale (W high). The wall is the art from the cornice (eave_v) down; the pediment is the art's triangle
    cut out and standing 0.35 m deep, and a gable roof runs back from it with its ridge at the apex."""
    fy, H = -d / 2, W
    wall_h = (1 - eave_v) * H
    fit = Fit(wall_h, rise=H - wall_h)
    fit.top_v = eave_v
    t = 0.35
    extrude_pieces(fit, [([(0.0, eave_v), (1.0, eave_v), (0.5, 0.0)], t / W)], W, fy)
    o, y0, y1, eave = 0.3, fy + t, fy + d + 0.3, wall_h - 0.1
    fit.roof += [([(-W / 2 - o, y0, eave), (0, y0, H), (0, y1, H), (-W / 2 - o, y1, eave)], (-0.6, 0, 0.8)),
                 ([(W / 2 + o, y0, eave), (W / 2 + o, y1, eave), (0, y1, H), (0, y0, H)], (0.6, 0, 0.8))]
    return fit


KINDS = {1: 'gable_end', 2: 'low_roof', 3: 'stepped', 4: 'mansard', 6: 'domes', 7: 'cross_gable', 8: 'pediment', 9: 'gatehouse',
         10: 'low_roof', 11: 'low_roof', 12: 'arched', 13: 'gothic_gable', 14: 'pagoda', 15: 'domes', 17: 'low_roof',
         19: 'low_roof', 21: 'low_roof', 22: 'domes', 24: 'gable_end'}
TOP_V = {6: 0.2}                                   # art rows above the wall that are painted roof (replaced by real domes)
PEAK_U = {1: 0.5, 24: 0.37}
EAVE_V = {1: 0.12, 24: 0.19}
DOMES = {6: [(0.5, 0.12, 0.5, 1.0), (0.06, 0.04, 0.3, 0.45), (0.94, 0.04, 0.3, 0.45), (0.27, 0.05, 0.3, 0.55), (0.73, 0.05, 0.3, 0.55)],
         15: [(0.5, 0.17, 0.4, 1.4)], 22: [(0.5, 0.10, 0.3, 0.9)]}
GLASS = (17,)

# The blank medallion (or blank panel) each plaque hangs on: (u, v, clear half-width in u). layout.BODY's ph is derived from it
# (medallion_z), so the plaque sits on the art and not over a painted window (Will 2026-12-03: "MOVING").
MEDALLION = {1: (0.5, 0.5, 0.2), 2: (0.5, 0.4621, 0.11), 3: (0.5, 0.42, 0.15), 4: (0.5, 0.43, 0.12), 6: (0.5, 0.4647, 0.12), 7: (0.5, 0.41, 0.17),
             8: (0.5, 0.48, 0.14), 9: (0.5, 0.38, 0.11), 10: (0.5, 0.27, 0.11), 11: (0.5, 0.62, 0.15), 12: (0.5, 0.4418, 0.10),
             13: (0.5, 0.445, 0.14), 14: (0.5, 0.53, 0.15), 15: (0.5, 0.33, 0.12), 17: (0.5, 0.37, 0.10), 19: (0.5, 0.2643, 0.07), 21: (0.5, 0.33, 0.15),
             22: (0.5, 0.50, 0.10), 24: (0.5, 0.45, 0.18)}


CLOCK_12 = (0.1718, 0.50)          # the small ring in day 12's gable: the art row of its centre, and the radius in metres of a clock that fits inside it (0.52)


def z_of_v(n: int, W: float, wall_h: float, v: float) -> float:
    """The height above the ground of art row v (0 top, 1 bottom) on door n's front, as the facade faces map it."""
    kind = KINDS.get(n)
    if kind == 'gable_end':
        eave = EAVE_V[n]
        return wall_h + (eave - v) * wall_h / (1 - eave)
    if kind in ('stepped', 'cross_gable', 'mansard', 'pagoda', 'gatehouse', 'gothic_gable', 'pediment', 'arched'):
        return (1 - v) * W
    if kind == 'domes' and n in TOP_V:
        return (1 - v) * W
    return (1 - v) * wall_h                                          # the art covers the whole wall


def medallion_z(n: int, W: float, wall_h: float) -> float:
    """The height above the ground of door n's medallion centre."""
    return z_of_v(n, W, wall_h, MEDALLION[n][1])


# ---- window relief (Phase 2): frames, reveals and sills around the painted windows, found by trace_windows.py
RELIEF_DEPTH, RELIEF_FRAME = 0.07, 0.06


# Doors whose glazing is lancet-headed (a pointed arch): the relief follows the point instead of boxing it in. Day 13's art is
# gothic, every window a lancet except the two flat-topped door leaves, which are listed by their (u0, v0) in windows.json.
LANCET = {13: {'skip': ((0.4299, 0.758), (0.5064, 0.758))}}
LANCET_RISE, LANCET_RISE_MAX = 0.6, 0.55            # the arch rises 0.6 of the window's width, but never over 0.55 of its height


# Painted glass that is not a window in the wall, as (u from, u to, v from) of the middles that get no frame: day 17's centre is an iron arch with a
# glazed door and side lights, all curved, and the boxes round them stood in front of the ironwork; days 6, 12, 13 and 15 have arched doorways; and
# day 10's is a lamp (the sweep of 2026-12-16).
NO_FRAME = {6: (.45, .55, .65), 10: (.60, .70, 0), 12: (.40, .61, 0), 13: (.42, .58, .65), 15: (.40, .60, .65), 17: (.30, .70, 0)}


# Doors whose windows have round heads and get frames that follow them: how far the glass goes on above windows.json's rectangles, which stop short
# of the heads (in art rows), and the height of the arch as a part of half the window's width (1 is a half circle).
ROUND = {19: (.015, 1.0), 21: (.011, .85)}
ROUND_STEPS = 7                          # an odd number: the crown is flat (with four pieces it had a corner there and looked pointed)


def window_shapes(n: int, W: float, wall_h: float, table):
    """(rect, head) for each window of door n that sits on the wall and has a believable size; rect is (x0, x1, z0, z1) in
    world metres and head is True for a pointed arch, 'round' for a round one and False for a straight one."""
    skip = LANCET.get(n, {}).get('skip', ())
    out = []
    if n == 3:                                    # a row of houses: the windows of the art, once in each house, squeezed with it
        xs, hw = row_xscale(W), W / HOUSES_3
        for k in range(HOUSES_3):
            cx = (k - (HOUSES_3 - 1) / 2) * hw
            for u0, v0, u1, v1 in table:
                x0, x1 = cx + (u0 - .5) * ART_3 * xs, cx + (u1 - .5) * ART_3 * xs
                z1, z0 = z_of_v(n, ART_3, wall_h, v0), z_of_v(n, ART_3, wall_h, v1)
                if z0 < 0.15 or z1 > wall_h - 0.1 or not (0.2 <= x1 - x0 <= 2.4) or not (0.4 <= z1 - z0 <= 3.2):
                    continue
                out.append(((x0, x1, z0, z1), False))
        return out
    lo, hi, top = NO_FRAME.get(n, (1, 0, 0))
    for u0, v0, u1, v1 in table:
        if lo < (u0 + u1) / 2 < hi and v0 > top:
            continue
        x0, x1 = (u0 - .5) * W, (u1 - .5) * W
        z1, z0 = z_of_v(n, W, wall_h, v0), z_of_v(n, W, wall_h, v1)
        if z0 < 0.15 or z1 > wall_h - 0.1 or not (0.3 <= x1 - x0 <= 2.4) or not (0.4 <= z1 - z0 <= 3.2):
            continue
        if n in ROUND:
            z1 = z_of_v(n, W, wall_h, v0 - ROUND[n][0])
        out.append(((x0, x1, z0, z1), 'round' if n in ROUND else n in LANCET and (u0, v0) not in skip))
    return out


def window_rects(n: int, W: float, wall_h: float, table) -> List[Tuple[float, float, float, float]]:
    """World (x0, x1, z0, z1) of each window of door n that sits on the wall and has a believable size."""
    return [rect for rect, _ in window_shapes(n, W, wall_h, table)]


def _lancet_faces(x0, x1, z0, z1, y0, y1, f):
    """Faces (points, outward) of the frame, reveal and head of a pointed window: the frame follows the two arcs of the arch
    (each drawn as one straight slope) from the springing line to the apex."""
    rise = min(LANCET_RISE * (x1 - x0), LANCET_RISE_MAX * (z1 - z0))
    zs, xm = z1 - rise, (x0 + x1) / 2
    s = rise / (xm - x0)                                  # slope of the left arc; the right one mirrors it
    c = math.hypot(1.0, s)
    X0, X1, Z0 = x0 - f, x1 + f, z0 - f
    zA = zs + f * (c - s)                                 # where the outer slope meets the outer side of the frame
    Zt = z1 + f * c                                       # the outer apex
    faces = []
    q = lambda pts, out: faces.append((pts, out))
    ln, rn = (-s, 0, 1), (s, 0, 1)                         # the outward normals of the left and right outer slopes
    # the frame ring seen from the front
    q([(X0, y0, Z0), (X1, y0, Z0), (X1, y0, z0), (X0, y0, z0)], (0, -1, 0))                # bottom bar
    q([(X0, y0, z0), (x0, y0, z0), (x0, y0, zs), (X0, y0, zA)], (0, -1, 0))                # left bar
    q([(x1, y0, z0), (X1, y0, z0), (X1, y0, zA), (x1, y0, zs)], (0, -1, 0))                # right bar
    q([(X0, y0, zA), (x0, y0, zs), (xm, y0, z1), (xm, y0, Zt)], (0, -1, 0))                # left head
    q([(x1, y0, zs), (X1, y0, zA), (xm, y0, Zt), (xm, y0, z1)], (0, -1, 0))                # right head
    # the outside of the frame
    q([(X0, y0, Z0), (X0, y1, Z0), (X0, y1, zA), (X0, y0, zA)], (-1, 0, 0))
    q([(X1, y0, Z0), (X1, y0, zA), (X1, y1, zA), (X1, y1, Z0)], (1, 0, 0))
    q([(X0, y0, zA), (X0, y1, zA), (xm, y1, Zt), (xm, y0, Zt)], ln)
    q([(X1, y0, zA), (xm, y0, Zt), (xm, y1, Zt), (X1, y1, zA)], rn)
    # the reveal: the inside faces of the opening
    q([(x0, y0, z0), (x0, y0, zs), (x0, y1, zs), (x0, y1, z0)], (1, 0, 0))
    q([(x1, y0, z0), (x1, y1, z0), (x1, y1, zs), (x1, y0, zs)], (-1, 0, 0))
    q([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, 1))
    q([(x0, y0, zs), (x0, y1, zs), (xm, y1, z1), (xm, y0, z1)], (s, 0, -1))                # under the left arc
    q([(x1, y0, zs), (xm, y0, z1), (xm, y1, z1), (x1, y1, zs)], (-s, 0, -1))               # under the right arc
    return faces


def _round_faces(x0, x1, z0, z1, y0, y1, f, bulge):
    """Faces (points, outward) of the frame and reveal of a round-headed window, the arch drawn as ROUND_STEPS straight pieces. The underside of
    the arch (no camera of the level gets below it) and the ledge behind the bottom bar (7 cm, behind the bar) are left out."""
    xm, a = (x0 + x1) / 2, (x1 - x0) / 2
    b = a * bulge
    zs, X0, X1, Z0 = z1 - b, x0 - f, x1 + f, z0 - f
    arc = [(math.cos(math.pi * k / ROUND_STEPS), math.sin(math.pi * k / ROUND_STEPS)) for k in range(ROUND_STEPS + 1)]      # from the right to the left
    inner, outer = [(xm + a * c, zs + b * s) for c, s in arc], [(xm + (a + f) * c, zs + (b + f) * s) for c, s in arc]
    faces = [([(X0, y0, Z0), (X1, y0, Z0), (X1, y0, z0), (X0, y0, z0)], (0, -1, 0)),                     # the bottom, left and right bars
             ([(X0, y0, z0), (x0, y0, z0), (x0, y0, zs), (X0, y0, zs)], (0, -1, 0)),
             ([(x1, y0, z0), (X1, y0, z0), (X1, y0, zs), (x1, y0, zs)], (0, -1, 0)),
             ([(X0, y0, Z0), (X0, y1, Z0), (X0, y1, zs), (X0, y0, zs)], (-1, 0, 0)),                     # the outside
             ([(X1, y0, Z0), (X1, y0, zs), (X1, y1, zs), (X1, y1, Z0)], (1, 0, 0)),
             ([(x0, y0, z0), (x0, y0, zs), (x0, y1, zs), (x0, y1, z0)], (1, 0, 0)),                      # the reveal
             ([(x1, y0, z0), (x1, y1, z0), (x1, y1, zs), (x1, y0, zs)], (-1, 0, 0))]
    for (pi, qi), (po, qo) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
        faces.append(([(p[0], y0, p[1]) for p in (pi, po, qo, qi)], (0, -1, 0)))
        faces.append(([(po[0], y0, po[1]), (po[0], y1, po[1]), (qo[0], y1, qo[1]), (qo[0], y0, qo[1])], ((po[0] + qo[0]) / 2 - xm, 0, (po[1] + qo[1]) / 2 - zs)))
    return faces


def relief(rects, fy: float, heads=(), bulge: float = 1.0):
    """Faces (points, outward) of a shallow frame, reveal and sill around each rectangle, on the front plane y = fy. heads (window_shapes) says
    which windows have a pointed or a round head: their frame and reveal follow it instead of boxing it in. bulge: ROUND's, for the round ones."""
    t, f = RELIEF_DEPTH, RELIEF_FRAME
    y0, y1 = fy - t, fy                               # the front of the relief and the wall
    faces = []
    for i, (x0, x1, z0, z1) in enumerate(rects):
        q = lambda pts, out: faces.append((pts, out))
        X0, X1, Z0, Z1 = x0 - f, x1 + f, z0 - f, z1 + f
        if i < len(heads) and heads[i]:
            faces += _round_faces(x0, x1, z0, z1, y0, y1, f, bulge) if heads[i] == 'round' else _lancet_faces(x0, x1, z0, z1, y0, y1, f)
        else:
            # the frame ring, seen from the front
            q([(X0, y0, z1), (X1, y0, z1), (X1, y0, Z1), (X0, y0, Z1)], (0, -1, 0))        # top bar
            q([(X0, y0, Z0), (X1, y0, Z0), (X1, y0, z0), (X0, y0, z0)], (0, -1, 0))        # bottom bar
            q([(X0, y0, z0), (x0, y0, z0), (x0, y0, z1), (X0, y0, z1)], (0, -1, 0))        # left bar
            q([(x1, y0, z0), (X1, y0, z0), (X1, y0, z1), (x1, y0, z1)], (0, -1, 0))        # right bar
            # the outside of the frame
            q([(X0, y0, Z1), (X1, y0, Z1), (X1, y1, Z1), (X0, y1, Z1)], (0, 0, 1))
            q([(X0, y0, Z0), (X0, y1, Z0), (X0, y1, Z1), (X0, y0, Z1)], (-1, 0, 0))
            q([(X1, y0, Z0), (X1, y0, Z1), (X1, y1, Z1), (X1, y1, Z0)], (1, 0, 0))
            # the reveal: the inside faces of the opening
            q([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, -1))
            q([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, 1))
            q([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (1, 0, 0))
            q([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (-1, 0, 0))
        # the sill: a slab below the frame that projects a little further
        sx0, sx1, sz0, sz1, sy = X0 - 0.08, X1 + 0.08, Z0 - 0.07, Z0, fy - 0.12
        q([(sx0, sy, sz0), (sx1, sy, sz0), (sx1, sy, sz1), (sx0, sy, sz1)], (0, -1, 0))
        q([(sx0, sy, sz1), (sx1, sy, sz1), (sx1, y1, sz1), (sx0, y1, sz1)], (0, 0, 1))
        q([(sx0, sy, sz0), (sx0, y1, sz0), (sx0, y1, sz1), (sx0, sy, sz1)], (-1, 0, 0))
        q([(sx1, sy, sz0), (sx1, sy, sz1), (sx1, y1, sz1), (sx1, y1, sz0)], (1, 0, 0))
    return faces


def fit(n: int, W: float, d: float, wall_h: float) -> Fit:
    """Door n's fitted body, softened (Soft)."""
    so = soft(n, W, d, square(n, W, d, wall_h).wall_h)
    return soften(square(n, W, d, wall_h, so), so, keep=('tile_low', 'tile_high', 'eaves', 'gold') if KINDS[n] == 'pagoda' else (),     # day 14's roofs overhang
                  sky=SKY_EDGE.get(n, 0.0))


def square(n: int, W: float, d: float, wall_h: float, so: Soft = Soft(1, 1, 1)) -> Fit:
    """What stands on door n's walls, over the square body."""
    kind = KINDS[n]
    if kind == 'stepped':
        return stepped(W, d)
    if kind == 'gable_end':
        return gable_end(W, d, wall_h, EAVE_V[n], PEAK_U[n])
    if kind == 'cross_gable':
        return cross_gable(W, d)
    if kind == 'low_roof':
        return low_roof(W, d, wall_h, glass=n in GLASS)
    if kind == 'mansard':
        return mansard(W, d)
    if kind == 'domes':
        return domes(W, d, wall_h, DOMES[n], TOP_V.get(n, 0.0))
    if kind == 'arched':
        return arched(W, d)
    if kind == 'pagoda':
        return pagoda(W, d)
    if kind == 'gothic_gable':
        return gothic_gable(W, d)
    if kind == 'pediment':
        return pediment(W, d)
    return gatehouse(W, d, bevel=so.bevel, lean=so.lean(wall_h))


# ---- the round tower's battlements (day 5)
CROWN_SIDES, CROWN_WALL, CROWN_MERLON, CROWN_DEPTH = 16, .65, .70, .42       # the tower's own sides; metres up to the deck, then to the top; a merlon's depth
CROWN_PROUD = .012                                                           # flush with the painting on the tower (its layers stand .010 and .015 off)
CROWN_V = .55                                                                # the art row at the crown's foot: plain courses from here up to the windows' sills


def crown(so: Soft, h: float):
    """Day 5's battlements: a ring on the tower's own sixteen sides and as wide as its top, with a merlon on every second side. Returns
    (painted [(points, uvs, outward)], plain [(points, outward)]). The stone is the tower's own painting at the tower's own scale (the front spreads
    it over 180 degrees, and behind that it runs back, as sides.shell has it); the deck and the merlons' tops are plain, with snow on them."""
    r = so.half(h) + CROWN_PROUD
    ring = lambda k, rad, z: (rad * math.sin(math.tau * k / CROWN_SIDES), -rad * math.cos(math.tau * k / CROWN_SIDES), z)
    def u_at(k):
        turn = ((k / CROWN_SIDES + .5) % 1.0 - .5) * 2                        # -1..1 from the back round the front (0) to the back
        return .5 + (turn if abs(turn) <= .5 else math.copysign(1 - abs(turn), turn))
    deck, top, scale = h + CROWN_WALL, h + CROWN_WALL + CROWN_MERLON, 1 / h
    v_at = lambda z: CROWN_V - (z - h) * scale
    painted, plain = [], [([ring(k, r, deck) for k in range(CROWN_SIDES)], (0, 0, 1))]
    for k in range(CROWN_SIDES):
        a, b, merlon = k, k + 1, k % 2 == 0
        ua, ub = u_at(a), u_at(b)
        mid, z1 = math.tau * (k + .5) / CROWN_SIDES, top if merlon else deck
        out = (math.sin(mid), -math.cos(mid), 0)
        painted.append(([ring(a, r, h), ring(b, r, h), ring(b, r, z1), ring(a, r, z1)], [(ua, v_at(h)), (ub, v_at(h)), (ub, v_at(z1)), (ua, v_at(z1))], out))
        if not merlon:
            continue
        q = r - CROWN_DEPTH
        du = CROWN_DEPTH / (math.pi * so.half(0.0))
        painted.append(([ring(a, q, deck), ring(b, q, deck), ring(b, q, top), ring(a, q, top)],
                        [(ua, v_at(deck)), (ub, v_at(deck)), (ub, v_at(top)), (ua, v_at(top))], tuple(-c for c in out)))
        for e, u, side in ((a, ua, -1), (b, ub, 1)):
            t = math.tau * e / CROWN_SIDES
            u2 = u + du if u < .5 else u - du
            painted.append(([ring(e, r, deck), ring(e, q, deck), ring(e, q, top), ring(e, r, top)],
                            [(u, v_at(deck)), (u2, v_at(deck)), (u2, v_at(top)), (u, v_at(top))], (side * math.cos(t), side * math.sin(t), 0)))
        plain.append(([ring(a, r, top), ring(b, r, top), ring(b, q, top), ring(a, q, top)], (0, 0, 1)))
    return [f for f in painted if f[2][1] < .95], plain                       # four faces turned straight back, which no camera sees, are left out


# ---- Phase 3 landmarks (behind the Building detail checkbox): the day 10 awning, the day 14 skirts, the day 7 hood and dormers
# All of them are extra actors drawn over the fitted front; positions are read off the art with a 0.05 grid.
AWNING = dict(u0=0.012, u1=0.988, v_top=0.455, v_val=0.525, v_bot=0.575, lobes=15, proj=0.95)


def awning(W: float, wall_h: float, fy: float, n: int = 10):
    """Day 10: a sloped awning cut from the art's own striped band, with a scalloped valance. Returns
    (textured, plain): textured is [(points, uvs, outward)] to be mapped with the front's art; plain is [(points, key, outward)]."""
    a = AWNING
    z = lambda v: z_of_v(n, W, wall_h, v)
    drop = z(a['v_top']) - z(a['v_bot'])
    P = a['proj']

    def pos(u, v):
        s = (v - a['v_top']) / (a['v_bot'] - a['v_top'])
        return ((u - .5) * W, fy - P * s, z(a['v_top']) - drop * s)
    out = (0, -drop, P)
    tex = []
    u0, u1, vt, vv, vb = a['u0'], a['u1'], a['v_top'], a['v_val'], a['v_bot']
    tex.append(([pos(u0, vt), pos(u1, vt), pos(u1, vv), pos(u0, vv)], [(u0, vt), (u1, vt), (u1, vv), (u0, vv)], out))
    step = (u1 - u0) / a['lobes']
    for i in range(a['lobes']):                      # each lobe of the valance is a half-ellipse, four quads
        ua = u0 + step * i
        for k in range(4):
            ta, tb = k / 4, (k + 1) / 4
            va = vv + (vb - vv) * math.sin(math.pi * ta)
            vbb = vv + (vb - vv) * math.sin(math.pi * tb)
            xa, xb = ua + step * ta, ua + step * tb
            tex.append(([pos(xa, vv), pos(xb, vv), pos(xb, vbb), pos(xa, va)], [(xa, vv), (xb, vv), (xb, vbb), (xa, va)], out))
    plain = []
    for sx, o in ((u0, (-1, 0, 0)), (u1, (1, 0, 0))):            # the two end gussets
        top, bot = pos(sx, vt), pos(sx, vv)
        plain.append(([top, (top[0], bot[1], bot[2]), (top[0], top[1], bot[2])], 'cream', o))
    return tex, plain


# the snow ledges of the day 14 front: (v of the ledge, u from, u to); each gets a curved skirt with turned-up ends
PAGODA_LEDGES = ((0.245, 0.27, 0.73), (0.275, 0.0, 0.27), (0.275, 0.73, 1.0), (0.49, 0.0, 0.27), (0.49, 0.73, 1.0), (0.70, 0.0, 1.0))


def skirt(x0: float, x1: float, z: float, fy: float, depth: float = 0.45, sag: float = 0.2, tip: float = 0.4, n: int = 8):
    """A curved eave skirt along the front: outer edge lower than the wall by sag, the ends turned up by tip."""
    faces = []
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    up = lambda x: tip * (abs((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 3)
    for i in range(n):
        a, b = xs[i], xs[i + 1]
        inner = lambda x: (x, fy, z + 0.5 * up(x))
        outer = lambda x: (x, fy - depth, z - sag + up(x))
        faces.append(([inner(a), inner(b), outer(b), outer(a)], 'skirt', (0, -0.5, 0.85)))
        o1, o2 = outer(a), outer(b)
        faces.append(([o1, o2, (o2[0], o2[1], o2[2] - 0.12), (o1[0], o1[1], o1[2] - 0.12)], 'eave', (0, -1, 0)))
    return faces


def pagoda_skirts(W: float, fy: float, n: int = 14):
    z = lambda v: (1 - v) * W
    faces = []
    for v, ua, ub in PAGODA_LEDGES:
        faces += skirt((ua - .5) * W, (ub - .5) * W, z(v), fy)
    return faces


DORMER_SETBACK = 0.42       # metres behind the front plane (it was 0.7: the painted dormer's frame showed under the box)


# Day 7's dormers in the art: (u of the left wall, the apex, the right wall), the rows of the sill, the eaves and the apex, and the lit window
DORMERS_7 = ((.098, .179, .258), (.746, .825, .902))
DORMER_V = (.239, .108, .018)
DORMER_WINDOWS = ((.113, .118, .244, .226), (.763, .118, .887, .226))
DORMER_CHEEK = (.025, .522, .155, .612)                  # braced plaster from under the left windows
DORMER_ROOF = (.278, .004, .392, .108)                   # slates with their snow, between the left dormer and the middle gable


def dormers(W: float, d: float, wall_h: float, proud: float = .006):
    """Day 7's two dormers, from its own painting: (painted, lit), each [(points, uvs, outward)]. Each stands upright on the slate slope over the
    painted dormer, as large as the art draws it, with a level ridge that runs back into the slope; lit is its window, `proud` in front."""
    fy = -d / 2
    yf, rate = fy + DORMER_SETBACK, (W - wall_h) / (d / 2)
    sill, eave, apex = DORMER_V
    zb = wall_h + rate * DORMER_SETBACK                                       # the slope at the dormer's foot
    z_at = lambda v: zb + (sill - v) * W
    back = lambda z: yf + (z - zb) / rate                                     # where a level line at height z meets the slope
    zt, zp, o = z_at(eave), z_at(apex), .07
    painted, lit = [], []
    for (ul, um, ur), (a, va, b, vb) in zip(DORMERS_7, DORMER_WINDOWS):
        xl, xm, xr = ((u - .5) * W for u in (ul, um, ur))
        painted.append(([(xl, yf, zb), (xr, yf, zb), (xr, yf, zt), (xm, yf, zp), (xl, yf, zt)],
                        [(ul, sill), (ur, sill), (ur, eave), (um, apex), (ul, eave)], (0, -1, 0)))
        u0, v0, u1, v1 = DORMER_CHEEK
        r0, q0, r1, q1 = DORMER_ROOF
        drop = o * (zp - zt) / (xm - xl)                                      # the eaves go on o metres past the walls, down the same slope
        for x, s in ((xl, -1), (xr, 1)):
            painted.append(([(x, yf, zb), (x, yf, zt), (x, back(zt), zt)], [(u0, v1), (u0, v0), (u1, v0)], (s, 0, 0)))
            painted.append(([(x + s * o, yf - o, zt - drop), (xm, yf - o, zp + .03), (xm, back(zp), zp + .03), (x + s * o, back(zt - drop), zt - drop)],
                            [(r0, q1), (r0, q0), (r1, q0), (r1, q1)], (s * .6, 0, .8)))
        lit.append(([((u - .5) * W, yf - proud, z_at(v)) for u, v in ((a, vb), (b, vb), (b, va), (a, va))], [(a, vb), (b, vb), (b, va), (a, va)], (0, -1, 0)))
    return painted, lit


def tudor_extras(W: float, d: float, wall_h: float, fy: float):
    """Day 7: a door hood and three floor beams, as (points, key, outward). Its dormers are painted (dormers)."""
    z = lambda v: (1 - v) * W
    f = []
    # the hood over the door: a small gable standing out from the wall, snow on its roof (key 'slate' is snowy off, 'hood' on)
    hx, hz0, hz1, hp = 0.15 * W, z(0.625), z(0.565) + 0.05, 0.55
    A, B = (0, fy - hp, z(0.565)), (0, fy, hz1)
    L1, L2, R1, R2 = (-hx, fy - hp, hz0), (-hx, fy, hz0), (hx, fy - hp, hz0), (hx, fy, hz0)
    f += [([L2, L1, A, B], 'hood', (-0.5, -0.3, 0.8)), ([R1, R2, B, A], 'hood', (0.5, -0.3, 0.8)),
          ([L1, R1, A], 'cream', (0, -1, 0))]
    # three floor-line beams across the front, 0.08 m proud
    for v in (0.285, 0.595, 0.865):
        zz = z(v)
        x0, x1, zt = -W / 2, W / 2, zz + 0.11
        f += [([(x0, fy - 0.08, zz - 0.11), (x1, fy - 0.08, zz - 0.11), (x1, fy - 0.08, zt), (x0, fy - 0.08, zt)], 'timber', (0, -1, 0)),
              ([(x0, fy - 0.08, zt), (x1, fy - 0.08, zt), (x1, fy, zt), (x0, fy, zt)], 'timber', (0, 0, 1))]
    return f


PLINTH_H, PLINTH_OUT = 0.28, 0.09


def course(so: Soft, z0: float, z1: float, out: float, front: bool = True, sides=(-1, 1)):
    """A band standing `out` metres proud of the walls from z0 to z1, following the softened outline: along the front (or only round the
    corner, with front False) and the given sides. Returns [(points, outward)]: the faces, then the tops, which take the snow."""
    lo, hi, wall = so.outline(z0, out), so.outline(z1, out), so.outline(z1)
    outward = ((-1, 0, 0), (-1, -1, 0), (0, -1, 0), (1, -1, 0), (1, 0, 0))
    runs = [i for i in range(5) if (i == 2 and front) or (i < 2 and -1 in sides) or (i > 2 and 1 in sides)]
    return ([([lo[i], lo[i + 1], hi[i + 1], hi[i]], outward[i]) for i in runs]
            + [([hi[i], hi[i + 1], wall[i + 1], wall[i]], (0, 0, 1)) for i in runs])


def plinth(so: Soft):
    """A base course round the front and the two sides, standing 0.09 m proud of the wall and 0.28 m high (Building detail)."""
    return course(so, 0.0, PLINTH_H, PLINTH_OUT)
