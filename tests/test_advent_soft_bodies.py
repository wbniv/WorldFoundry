"""Bodies that are not perfectly square (docs/plans/2026-12-03-advent-building-detail.md, design point 5): the bevels, the batter and the ridge
sag stay within their limits, and the painting, the window frames, the niche and the plaque stay on the softened wall."""
import json
import math
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, fronts = level_modules.load('advent_24_buildings', 'layout', 'fronts')
WINDOWS = json.loads((ROOT / 'wflevels/advent_24_buildings/windows.json').read_text())
BOXES = (16, 18)
ROUND = (5, 20, 23)
WALLED = sorted([*fronts.KINDS, *BOXES])


def build(n):
    w, d, h, _ = L.BODY[n]
    return fronts.box(n, w, d, h) if n in BOXES else fronts.fit(n, w, d, h)


def test_every_door_has_a_softened_body_and_the_limits_are_the_plans():
    assert sorted([*WALLED, *ROUND]) == list(range(1, 25))
    assert (fronts.BEVEL, fronts.BATTER, fronts.RIDGE_SAG) == (0.10, 0.01, 0.05)
    made = {n: fronts.soft(n, *L.BODY[n][:3]) for n in range(1, 25)}
    for n, so in made.items():
        assert 0.075 <= so.bevel <= fronts.BEVEL and 0.007 <= so.batter <= fronts.BATTER
        assert so == fronts.soft(n, *L.BODY[n][:3]), 'seeded: the same build gives the same houses'
        assert (0.03 <= so.sag <= fronts.RIDGE_SAG) if n in fronts.SAG_DOORS else so.sag == 0
    assert len({(so.bevel, so.batter) for so in made.values()}) == 24, 'no two houses are alike'
    assert not {3, 7, 10, 14, 24} & set(fronts.SAG_DOORS), 'Will approved these roofs on 2026-12-04'


@pytest.mark.parametrize('n', WALLED)
def test_the_walls_are_closed_and_lean_in(n):
    """Each vertical edge of the octagon joins exactly two faces, at the same points: no gap for the snow behind to show through."""
    fit = build(n)
    so, h = fit.soft, fit.wall_h
    edges = Counter()
    for pts in [p for p, *_ in fit.facade + fit.solid]:
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if {a[2], b[2]} == {0.0, h}:
                lo, hi = sorted((a, b), key=lambda p: p[2])
                edges[tuple(round(c, 6) for c in (*lo[:2], *hi[:2]))] += 1
    strips = 2 * sky_strip(n, fit)                                             # the corner of the art that paints sky (fronts.SKY_EDGE)
    assert len(edges) == 8 + (fit.houses - 1) + strips and set(edges.values()) == {2}, edges
    for x0, y0, x1, y1 in edges:
        if abs(abs(x0) - so.w / 2) < 1e-6:
            assert abs(x0) - abs(x1) == pytest.approx(so.batter * h, abs=1e-5)
        if abs(abs(y0) - so.d / 2) < 1e-6:
            assert abs(y0) - abs(y1) == pytest.approx(so.batter * h, abs=1e-5)


def sky_strip(n, fit):
    """Whether the sky painted beside the building reaches past the bevel on to the flat front, which then has a strip of its own at each edge."""
    return (.5 - fronts.SKY_EDGE.get(n, 0)) * fit.soft.w < fit.soft.flat(fit.wall_h)


@pytest.mark.parametrize('n', WALLED)
def test_the_painting_keeps_its_place_and_its_scale(n):
    """A painted point keeps the x and z it had on the square front: the painting is trimmed and folded, never squeezed. 2 px of 1254 is
    0.0016 of the width, and a point is out by at most a tenth of that."""
    fit, (w, d, h, _) = build(n), L.BODY[n]
    hw = w / fit.houses
    for pts, uvs, _ in fit.facade:
        for (x, _, z), (u, v) in zip(pts, uvs):
            centres = [(k - (fit.houses - 1) / 2) * hw for k in range(fit.houses)]
            sky = fronts.SKY_EDGE.get(n, 0)                                    # this far in from the edge the art paints sky: the wall goes on there
            assert min(abs(x - c - (u - .5) * hw) for c in centres) < 0.00016 * w or (sky and abs(min(u, 1 - u) - sky) < 1e-9 and abs(x) >= (.5 - sky) * w - 1e-9), (n, x, u)
            if n in fronts.KINDS and 0 < z < fit.wall_h:
                assert z == pytest.approx(fronts.z_of_v(n, w if n != 3 else fronts.ART_3, h, v), abs=0.02)


@pytest.mark.parametrize('n', WALLED)
def test_window_frames_stay_on_the_flat_of_the_leaning_front(n):
    fit, (w, d, h, _) = build(n), L.BODY[n]
    so = fit.soft
    shapes = fronts.window_shapes(n, w, h, WINDOWS[str(n)])
    assert shapes
    for pts, _ in fronts.relief([r for r, _ in shapes], -d / 2, [lc for _, lc in shapes]):
        for p in pts:
            x, y, z = so.point(p)
            assert (x, z) == (p[0], p[2]), 'the frame stays on its painted window'
            assert abs(x) <= so.flat(z) + 0.09, (n, x, so.flat(z))             # a sill's end may reach over the bevel, as far as a sill reaches
            assert -0.1201 <= y + so.depth(z) <= 1e-9, 'on the wall or up to 0.12 m in front of it'


@pytest.mark.parametrize('n', range(1, 25))
def test_the_plaque_stands_clear_of_the_wall(n):
    """The plan wants the plaque about 0.12 m proud, so that the turn of a house cannot bury its edge. The hinge is 0.08 m in front of the square
    front and the wall leans away from it."""
    w, d, h, ph = L.BODY[n]
    so, turn = fronts.soft(n, w, d, h), math.radians(0.8)
    x, y, z = L.building_origin(n)
    proud = y - d / 2 - L.plaque_hinge(n)[1]
    r = L.PLAQUE_R * 1.12
    for dx in (-r, r):
        for dz in (-r, r):
            wall = so.lean(ph + dz) - abs(dx) * math.sin(turn) - d / 2 * (1 - math.cos(turn))
            assert 0.07 <= proud + wall <= 0.17, (n, proud + wall)


@pytest.mark.parametrize('n', WALLED)
def test_the_painted_layers_stay_joined_at_the_folds(n):
    """The unlit and the lit painting stand 0.010 and 0.015 m off the body. Each is moved along the mitre of the corner, so a layer has no slit
    at its fold and the layers never touch each other or the body."""
    fit = build(n)
    for out in (.010, .015):
        ends = Counter()
        for pts, _, normal in fit.facade:
            if all(p[2] <= fit.wall_h + 1e-9 for p in pts) and min(p[2] for p in pts) == 0:
                ends.update({tuple(round(c, 5) for c in fit.soft.push(p, normal, out)) for p in pts})
        assert sorted(ends.values()) == [1] * 4 + [2] * (2 * (fit.houses + 1 + 2 * sky_strip(n, fit))), 'each inner corner is shared by its two faces'


def test_a_sagging_ridge_hangs_in_the_middle_and_keeps_its_ends_and_eaves():
    quad, uvs = [(0., 0., 4.), (8., 0., 4.), (8., 2., 6.), (0., 2., 6.)], [(0, 1), (2, 1), (2, 0), (0, 0)]
    strips = fronts.sag_strips(quad, .05, uvs)
    assert len(strips) == fronts.SAG_STEPS
    pts = [p for s, _ in strips for p in s]
    assert all(z == 4 for _, y, z in pts if y == 0) and all(z == 6 for x, y, z in pts if y == 2 and x in (0, 8))
    assert min(z for x, y, z in pts if y == 2) == pytest.approx(5.95)
    for (a, ua), (b, ub) in zip(strips, strips[1:]):
        assert (a[1], ua[1]) == (b[0], ub[0]) and (a[2], ua[2]) == (b[3], ub[3]), 'the slates run on from strip to strip'
    assert fronts.sag_strips(quad, 0.0, uvs) == [(quad, uvs)]
    turned = fronts.sag_strips(quad[2:] + quad[:2], .05)                        # the same slope, its corners listed from the ridge
    assert sorted(p for s, _ in turned for p in s) == sorted(pts)


def test_a_course_follows_the_outline_and_turns_the_corner():
    so = fronts.soft(19, *L.BODY[19][:3])
    whole, side = fronts.course(so, 5.0, 5.3, .1), fronts.course(so, 5.0, 5.3, .1, front=False, sides=(1,))
    assert len(whole) == 10 and len(side) == 4
    assert min(p[0] for pts, _ in side for p in pts) == pytest.approx(so.flat(5.0) + .1 * math.tan(math.pi / 8), abs=.06)
    for pts, o in whole:
        assert all(abs(p[0]) <= so.half(5.0) + .1 + 1e-9 and 5.0 <= p[2] <= 5.3 for p in pts)


@pytest.mark.parametrize('n', WALLED)
def test_every_painted_face_is_turned_to_the_viewer(n):
    """The painted faces go into their mesh as they are listed, so one listed the other way round is culled and the plain wall shows through
    (a pale beam down day 8's left corner, 2026-12-16)."""
    for pts, _, normal in build(n).facade:
        a, b, c = pts[0], pts[1], pts[2]
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        assert sum(p * q for p, q in zip(cross, normal)) > 0, (n, pts, normal)
