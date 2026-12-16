"""The side walls (wflevels/advent_24_buildings/sides.py, docs/plans/2026-12-03-advent-building-detail.md): the front's bays and horizontals
carried round the corner, at the front's heights, on the softened wall and inside the triangle budget."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, fronts, sides = level_modules.load('advent_24_buildings', 'layout', 'fronts', 'sides')
WINDOWS = json.loads((ROOT / 'wflevels/advent_24_buildings/windows.json').read_text())
ROUND = (5, 20, 23)
WALLED = [n for n in range(1, 25) if n not in ROUND]


def build(n):
    w, d, h, _ = L.BODY[n]
    fit = fronts.fit(n, w, d, h) if n in fronts.KINDS else fronts.box(n, w, d, h)
    return fit, {s: sides.side(n, fit.soft, fit.wall_h, WINDOWS[str(n)], s, full=s in sides.shown(n)) for s in (-1, 1)}


def triangles(side):
    return sum(len(pts) - 2 for part in side for pts, *_ in part)


def test_every_house_with_corners_has_side_walls_of_one_kind():
    assert sorted([*sides.BAYS, *sides.PANELS]) == WALLED == sorted(sides.COURSES)
    source = (ROOT / 'wflevels/advent_24_buildings/blender_create_advent_24_buildings.py').read_text()
    textured = {1, 18, 24} | {2, 4, 6, 8, 12, 13, 15, 19, 22}
    assert 'n in (1, 18, 24) else' in source and 'n in (2, 4, 6, 8, 12, 13, 15, 19, 22) else' in source
    assert set(sides.PANELS) == textured, 'a side with a wood or plaster texture keeps it: the texture has its own checkbox'


def test_the_full_sides_are_the_ones_the_camera_passes():
    """From 40 degrees round, the furthest the remote steers, a side wall is seen when the eye is beyond it."""
    reach = L.ORBIT_R * math.sin(2 * math.pi * L.ORBIT_DEG / 360)
    for n in WALLED:
        x = L.building_origin(n)[0]
        for s in (-1, 1):
            seen = s * (s * reach - x) > L.BODY[n][0] / 2
            assert (s in sides.shown(n)) or not seen, (n, s, 'the orbit shows this side')


@pytest.mark.parametrize('n', WALLED)
def test_what_is_painted_on_a_side_is_where_the_front_has_it(n):
    fit, both = build(n)
    so, art_w = fit.soft, fronts.ART_3 if n == 3 else fit.soft.w
    for s, side in both.items():
        assert side.textured and side.plain
        for pts, uvs, outward in side.textured + side.lit:
            assert len(pts) == len(uvs) == 4 and all(0 <= u <= 1 and 0 <= v <= 1 for u, v in uvs)
            fill = n in sides.FILL and {v for _, v in uvs} == {sides.FILL[n][1][1], sides.FILL[n][1][3]}        # plain wall: its rows are only a colour
            for (x, y, z), (_, v) in zip(pts, uvs):
                assert fill or z == pytest.approx(min(fit.wall_h, max(0, fronts.z_of_v(n, art_w, fit.wall_h, v))), abs=.02), (n, v, z)
                assert 0 <= s * x - so.half(z) <= .24 and abs(y) <= so.depth(z) - so.bevel + 1e-9, 'on its own wall, between the bevels'
        for pts, key, _ in side.plain:
            assert key in ('frame', 'snow') and all(-1e-9 <= s * x - so.half(z) <= .24 and -1e-9 <= z <= fit.wall_h + 1e-9 for x, _, z in pts)


@pytest.mark.parametrize('n', WALLED)
def test_the_painting_keeps_about_its_scale_on_the_side(n):
    """A bay or a panel is never stretched or squeezed by more than a fifth against the front."""
    fit, both = build(n)
    art_w = fronts.ART_3 if n == 3 else fit.soft.w
    for pts, uvs, _ in both[sides.shown(n)[0]].lit:
        across, along = abs(uvs[1][0] - uvs[0][0]) * art_w, math.dist(pts[0], pts[1])
        assert 0.8 <= along / across <= 1.25, (n, along / across)


@pytest.mark.parametrize('n', WALLED)
def test_the_layers_of_a_side_do_not_fight(n):
    """The side texture stands 0.010 m off the wall; every painted layer has at least 4 mm to the next one at the same place."""
    fit, both = build(n)
    for s, side in both.items():
        off = lambda f: s * f[0][0][0] - fit.soft.half(f[0][0][2])
        flat = [f for f in side.textured if f[2][0]]
        bays = [f for f in flat if any(abs(off(f) + sides.LIT - off(g)) < 1e-9 and f[1] == g[1] for g in side.lit)]
        assert len(bays) == len(side.lit)
        assert all(off(f) >= (.0119 if n in sides.BAYS else .0159) for f in flat)
        assert all(off(f) >= max(map(off, side.lit), default=0) + .02 for f in flat if f not in bays and off(f) > .05), 'a course stands in front of the windows'


def test_the_frames_of_the_bays_sit_on_the_painted_windows():
    for n in sides.FRAMED:
        groups = sides.window_groups(n, WINDOWS[str(n)])
        assert groups, n
        fit, both = build(n)
        side = both[sides.shown(n)[0]]
        assert sum(1 for _, key, o in side.plain if key == 'frame' and o == (0, -1, 0)) == len(groups) * sides.BAYS[n][2]
    assert len(sides.window_groups(7, WINDOWS['7'])) == 2, "day 7's three casements are one window, in two rows"


def test_the_level_stays_inside_the_budget_and_the_seen_sides_get_the_triangles():
    cost = {n: {s: triangles(side) for s, side in build(n)[1].items()} for n in WALLED}
    full = sum(c for n, both in cost.items() for s, c in both.items() if s in sides.shown(n))
    rest = sum(c for n, both in cost.items() for s, c in both.items() if s not in sides.shown(n))
    assert rest < full / 5 and full + rest <= 2000, (full, rest)
    assert all(c <= 130 for both in cost.values() for c in both.values()), cost
    assert json.loads((ROOT / 'wflevels/advent_24_buildings/actor-map.json').read_text())['triangles'] <= 38000


@pytest.mark.parametrize('n', ROUND)
def test_the_painting_of_a_round_tower_goes_on_past_its_edge(n):
    """The front's painting covers the half of the tower that faces the camera; the moving camera saw a bare stripe beside it."""
    w, d, h, _ = L.BODY[n]
    so = fronts.soft(n, w, d, h)
    shell = sides.shell(so, h)
    assert len(shell.textured) == len(shell.lit) == 2 * sides.SHELL[2] and not shell.plain
    for s in (-1, 1):
        mine = [f for f in shell.textured if s * f[2][0] > 0]
        start = min(mine, key=lambda f: f[0][0][1])
        assert start[0][0][1] == pytest.approx(0, abs=1e-9) and start[1][0][0] == pytest.approx(0 if s < 0 else 1), 'it starts at the edge of the painting'
        for (a, ua, _), (b, ub, _) in zip(mine, mine[1:]):
            assert a[1] == pytest.approx(b[0]) and ua[1] == pytest.approx(ub[0])
    assert all(0 <= u <= 1 and 0 <= v <= 1 for _, uvs, _ in shell.textured for u, v in uvs)
    # the steering's two ends see no bare wall, and the shell has the tower's own corners (a chord between others would sink into it)
    a0, a1, steps = sides.SHELL
    assert (a1 - a0) / steps == 360 / 16
    bx, by, _ = L.building_origin(n)
    for turn in (-1, 1):
        turn *= 2 * math.pi * L.STEER_AZ_MAX
        dx, dy = L.ORBIT_R * math.sin(turn) - bx, by - (L.WIDE_LOOK[1] - L.ORBIT_R * math.cos(turn))
        assert math.degrees(math.atan2(abs(dx), dy) + math.acos(w / 2 / math.hypot(dx, dy))) <= a1


# ---- the sweep of 2026-12-16 (the plan's table): what the model now takes from the art

def test_the_battlements_of_day_9_are_the_painted_ones():
    w, d, h, _ = L.BODY[9]
    fit = fronts.fit(9, w, d, h)
    tops = sorted((min(x for x, _, _ in pts) / w + .5, max(x for x, _, _ in pts) / w + .5) for pts, _, o in fit.facade if o == (0, -1, 0)
                  and max(z for *_, z in pts) == pytest.approx((1 - fronts.CURTAIN_V_9[1]) * w))
    assert len(tops) == len(fronts.CURTAIN_9) == 7
    assert all(a == pytest.approx(c, abs=1e-6) and b == pytest.approx(e, abs=1e-6) for (a, b), (c, e) in zip(tops, fronts.CURTAIN_9))
    spans = sorted([*fronts.CURTAIN_9, *fronts.TOWER_9])
    assert all(b < c for (_, b), (c, _) in zip(spans, spans[1:])), 'there is air between the merlons (they used to run into one block)'
    assert fit.wall_h + fit.rise == pytest.approx((1 - fronts.TOWER_V_9[1]) * w) and L.BODY[9][2] == pytest.approx(fit.wall_h)


def test_the_collars_of_the_lighthouse_lie_in_its_painted_red_bands():
    from PIL import Image
    buildings = level_modules.load('advent_24_buildings', 'buildings')
    art = Image.open(ROOT / 'wflevels/advent_24_buildings/textures/src/lighthouse-unlit-concept.png').convert('RGB')
    h = L.BODY[23][2]
    for fraction in buildings.BANDS_23:
        for z in (h * fraction, h * fraction + .32):
            r, g, b = art.resize((1, 200), Image.BOX).getpixel((0, round((1 - z / h) * 199)))
            assert r > 1.5 * g, (fraction, z, (r, g, b))


def test_no_square_frame_stands_round_an_arched_doorway():
    for n, (lo, hi, top) in fronts.NO_FRAME.items():
        w, d, h, _ = L.BODY[n]
        fit = fronts.fit(n, w, d, h)
        below = fronts.z_of_v(n, w, fit.wall_h, top)
        for (x0, x1, _, z1), _ in fronts.window_shapes(n, w, fit.wall_h, WINDOWS[str(n)]):
            assert not (lo < (x0 + x1) / 2 / w + .5 < hi and z1 < below), (n, x0, x1, z1)


if __name__ == '__main__':                                                    # the cost table of the plan
    for n in WALLED:
        both = build(n)[1]
        print(n, *(f"{'left' if s < 0 else 'right'} {triangles(side)}{'' if s in sides.shown(n) else ' (plain)'}" for s, side in both.items()), sum(map(triangles, both.values())))
