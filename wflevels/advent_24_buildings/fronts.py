"""Fitted fronts: the geometry of a building whose painted front carries its own roofline.

docs/plans/2026-12-03-advent-building-detail.md. A painted front is a square elevation. Where it paints a gable, a
stepped gable or a slate roof with a cross gable, the model must be that shape, not a box with a different roof on
top. Each kind below returns plain data in the building's local frame (X across the front, Y depth with the front at
y = -d/2, Z up from the ground), so the generator and the tests share it and no part of it needs Blender:

    Fit.facade   [(points, uvs, normal)]   textured faces, UV in the art (u right, v down; 0..1)
    Fit.solid    [(points, key, outward)]  vertex-coloured faces; key 'wall' is the body colour, 'trim' the dark wood or stone
    Fit.roof     [(points, outward)]       roof faces for the roof texture (and its plain twin)

Kinds: stepped (3, a stepped brick gable on a gable-end roof), gable_end (24, a front gable whose bargeboards bound
the art and whose corners are the roof behind) and cross_gable (7, a slate roof with a cross gable and dormers).
The traced numbers are read off the art on a 0.05 grid (docs/plans/2026-12-03-advent-building-detail/).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

Pt = Tuple[float, float, float]


@dataclass
class Fit:
    wall_h: float                      # the eave line above the ground (layout.BODY h)
    rise: float                        # how far the roof peaks above wall_h
    facade: List[Tuple[List[Pt], List[Tuple[float, float]], Pt]] = field(default_factory=list)
    solid: List[Tuple[List[Pt], str, Pt]] = field(default_factory=list)
    roof: List[Tuple[List[Pt], Pt]] = field(default_factory=list)


# stepped gable of day 3: (v top, v bottom, u left, u right) of each crow step above the wing cornice, then the finial
STEPS_3 = ((0.22, 0.30, 0.30, 0.70), (0.165, 0.22, 0.34, 0.66), (0.105, 0.165, 0.385, 0.615),
           (0.055, 0.105, 0.43, 0.57), (0.03, 0.055, 0.455, 0.545))
FINIAL_3 = ((0.46, 0.03), (0.5, 0.0), (0.54, 0.03))


def _quad(pts, normal, uvs=None):
    return list(pts), uvs, normal


def _wall_box(W, d, h, fy):
    """Four walls and the floor of a body, vertex-coloured; the painted front goes over the front wall."""
    x0, x1, y1 = -W / 2, W / 2, fy + d
    return [([(x0, fy, 0), (x1, fy, 0), (x1, fy, h), (x0, fy, h)], 'wall', (0, -1, 0)),
            ([(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)], 'wall', (0, 1, 0)),
            ([(x0, fy, 0), (x0, y1, 0), (x0, y1, h), (x0, fy, h)], 'wall', (-1, 0, 0)),
            ([(x1, fy, 0), (x1, y1, 0), (x1, y1, h), (x1, fy, h)], 'wall', (1, 0, 0))]


def stepped(W: float, d: float, wall_v: float = 0.30) -> Fit:
    """Day 3: the art is square, drawn uniformly (W high). The stepped gable stands as a 0.3 m plate in front of a gable-end roof."""
    fy, H = -d / 2, W
    z = lambda v: (1 - v) * H
    wall_h = z(wall_v)
    ridge = z(0.105) - 0.05
    fit = Fit(wall_h, rise=H - wall_h)
    fit.solid += _wall_box(W, d, wall_h, fy)
    fit.facade.append(_quad([(-W / 2, fy, 0), (W / 2, fy, 0), (W / 2, fy, wall_h), (-W / 2, fy, wall_h)], (0, -1, 0),
                            [(0, 1), (1, 1), (1, wall_v), (0, wall_v)]))
    t = 0.3
    for vt, vb, u0, u1 in STEPS_3:
        x0, x1 = (u0 - .5) * W, (u1 - .5) * W
        zt, zb = z(vt), z(vb)
        fit.facade.append(_quad([(x0, fy, zb), (x1, fy, zb), (x1, fy, zt), (x0, fy, zt)], (0, -1, 0), [(u0, vb), (u1, vb), (u1, vt), (u0, vt)]))
        fit.solid += [([(x0, fy + t, zb), (x1, fy + t, zb), (x1, fy + t, zt), (x0, fy + t, zt)], 'wall', (0, 1, 0)),
                      ([(x0, fy, zt), (x1, fy, zt), (x1, fy + t, zt), (x0, fy + t, zt)], 'wall', (0, 0, 1)),
                      ([(x0, fy, zb), (x0, fy + t, zb), (x0, fy + t, zt), (x0, fy, zt)], 'wall', (-1, 0, 0)),
                      ([(x1, fy, zb), (x1, fy + t, zb), (x1, fy + t, zt), (x1, fy, zt)], 'wall', (1, 0, 0))]
    pts = [((u - .5) * W, fy, z(v)) for u, v in FINIAL_3]
    fit.facade.append(_quad(pts, (0, -1, 0), [(u, v) for u, v in FINIAL_3]))
    # gable-end roof behind the plate: two slopes to a ridge along Y, eaves 0.3 m out
    o, y0, y1 = 0.3, fy + t, fy + d + 0.3
    eave = wall_h - 0.15
    fit.roof += [([(-W / 2 - o, y0, eave), (0, y0, ridge), (0, y1, ridge), (-W / 2 - o, y1, eave)], (-0.6, 0, 0.8)),
                 ([(W / 2 + o, y0, eave), (W / 2 + o, y1, eave), (0, y1, ridge), (0, y0, ridge)], (0.6, 0, 0.8))]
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
    fit.solid += _wall_box(W, d, wall_h, fy)
    fit.facade.append(_quad([(-W / 2, fy, 0), (W / 2, fy, 0), (W / 2, fy, wall_h), (-W / 2, fy, wall_h)], (0, -1, 0),
                            [(0, 1), (1, 1), (1, eave_v), (0, eave_v)]))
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
    fit.solid += _wall_box(W, d, wall_h, fy)
    fit.facade.append(_quad([(-W / 2, fy, 0), (W / 2, fy, 0), (W / 2, fy, wall_h), (-W / 2, fy, wall_h)], (0, -1, 0),
                            [(0, 1), (1, 1), (1, wall_v), (0, wall_v)]))
    # the slate band on the front slope: eave at the front, ridge over the middle of the depth
    fit.facade.append(_quad([(-W / 2, fy, wall_h), (W / 2, fy, wall_h), (W / 2, 0.0, ridge), (-W / 2, 0.0, ridge)], (0, -0.8, 0.6),
                            [(0, wall_v), (1, wall_v), (1, 0), (0, 0)]))
    # the cross gable: the timber triangle at the front plane, its apex at the ridge height
    ub = 0.25
    xa = (ub - .5) * W
    fit.facade.append(_quad([(xa, fy, wall_h), (-xa, fy, wall_h), (0, fy, ridge)], (0, -1, 0),
                            [(ub, wall_v), (1 - ub, wall_v), (0.5, 0.0)]))
    # roof faces: the back slope, the two end triangles (plain), and the two cross-gable slopes (A, B, C triangles)
    fit.roof += [([(-W / 2, d / 2, wall_h), (W / 2, d / 2, wall_h), (W / 2, 0.0, ridge), (-W / 2, 0.0, ridge)], (0, 0.8, 0.6)),
                 ([(xa, fy, wall_h), (0, fy, ridge), (0, 0.0, ridge)], (-0.6, 0, 0.8)),
                 ([(-xa, fy, wall_h), (0, 0.0, ridge), (0, fy, ridge)], (0.6, 0, 0.8))]
    fit.solid += [([(-W / 2, fy, wall_h), (-W / 2, 0.0, ridge), (-W / 2, d / 2, wall_h)], 'wall', (-1, 0, 0)),
                  ([(W / 2, fy, wall_h), (W / 2, d / 2, wall_h), (W / 2, 0.0, ridge)], 'wall', (1, 0, 0))]
    return fit


KINDS = {3: 'stepped', 7: 'cross_gable', 24: 'gable_end'}

# The blank medallion (or blank panel) of each art that the plaque hangs on: (u, v, half-width in u of the clear area).
# layout.BODY's ph is derived from it, so the plaque sits on the art and not over a painted window (Will 2026-12-03: "MOVING").
MEDALLION = {3: (0.5, 0.42, 0.15), 7: (0.5, 0.41, 0.17), 24: (0.5, 0.45, 0.18)}


def medallion_z(n: int, W: float, wall_h: float) -> float:
    """The height above the ground of door n's medallion centre."""
    u, v, _ = MEDALLION[n]
    if KINDS[n] == 'gable_end':
        return wall_h + (0.19 - v) * wall_h / (1 - 0.19)
    return (1 - v) * W


def fit(n: int, W: float, d: float, wall_h: float) -> Fit:
    kind = KINDS[n]
    if kind == 'stepped':
        return stepped(W, d)
    if kind == 'gable_end':
        return gable_end(W, d, wall_h)
    return cross_gable(W, d)
