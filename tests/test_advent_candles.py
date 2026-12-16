"""The Advent forest and candles (docs/plans/2026-12-04-advent-candles-and-time-of-day.md): geometry, budget, flicker."""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, tl, candles = level_modules.load('advent_24_buildings', 'layout', 'timeline', 'candles')


def test_the_forest_is_a_lot_of_trees_on_the_back_shelf_and_grows_the_same_every_time():
    trees = candles.forest()
    assert len(trees) >= 250, len(trees)
    assert trees == candles.forest(candles.FOREST_COUNT, candles.FOREST_SEED)
    xs = [t['base'][0] for t in trees]
    ys = [t['base'][1] for t in trees]
    assert min(xs) >= -candles.FOREST_X and max(xs) <= candles.FOREST_X
    assert candles.FOREST_Y0 <= min(ys) and max(ys) <= candles.FOREST_Y1 <= 80.0       # on the shelf, which ends at y = 80
    assert all(t['base'][2] == L.ROWS[0][1] for t in trees)
    spacing = min(math.dist(a['base'][:2], b['base'][:2]) for i, a in enumerate(trees) for b in trees[i + 1:])
    assert spacing >= candles.FOREST_SPACING - 1e-9
    for n in range(1, 9):                                                              # no fir inside a back-row building
        x, y, _ = L.building_origin(n)
        w, d, _, _ = L.BODY[n]
        assert not any(abs(t['base'][0] - x) < w / 2 + 1.0 and abs(t['base'][1] - y) < d / 2 + 1.0 for t in trees), n
    assert sum(1 for t in trees if t['two_tier']) == candles.FOREST_NEAR


def test_every_candle_stands_on_its_trees_branch():
    for candle in candles.candles():
        x, y, z = candle['foot']
        trees = candles.HERO_FIRS + candles.forest()
        ok = False
        for tree in trees:
            bx, by, bz = tree['base']
            for dz, r, h in tree['tiers']:
                if bz + dz <= z <= bz + dz + h:
                    frac = (z - bz - dz) / h
                    if abs(math.hypot(x - bx, y - by) - r * (1 - frac)) < 1e-6:
                        ok = True
        assert ok, candle


def test_candles_are_counted_classed_and_within_the_frame_budget():
    cs = candles.candles()
    hero = [c for c in cs if c['tree'] == 'hero']
    assert len(hero) == candles.HERO_CANDLES * (len(candles.HERO_FIRS) - 1)
    assert sum(1 for c in cs if c['tree'] == 'finale') == candles.FINALE_CANDLES
    assert sum(1 for c in cs if c['tree'] == 'forest') == candles.CANDLES_PER_FOREST_TREE * candles.FOREST_CANDLE_TREES
    assert {c['cls'] for c in cs if c['tree'] == 'hero'} == set(range(L.FLAME_CLASSES))
    assert {c['cls'] for c in cs if c['tree'] == 'finale'} == {L.FLAME_CLASSES}
    assert {c['cls'] for c in cs if c['tree'] == 'forest'} == set(range(L.FOREST_CLASS0, L.MANY_CLASS0)), 'the forest has its own classes'
    assert {c['cls'] for c in cs if c['tree'] == 'many'} == set(range(L.MANY_CLASS0, L.FLAME_CLASS_COUNT)), 'so do the many-candles trees'
    t = candles.triangle_count()
    assert t['forest'] + t['sticks'] + t['flames'] <= 8100, t     # the plan: about 5 500 on a level of 22 000 under a 38 000 cap; the every-tree flames added 2 200 (the generator asserts the level total)


def test_sticks_and_flames_have_the_planned_triangle_counts_and_face_outward():
    foot = (3.0, 4.0, 5.0)
    sticks = candles.stick_faces(foot)
    assert sum(len(f) - 2 for f, _ in sticks) == 10
    for pts, out in sticks[:4]:
        cx = sum(p[0] for p in pts) / 4 - foot[0]
        cy = sum(p[1] for p in pts) / 4 - foot[1]
        assert cx * out[0] + cy * out[1] > 0
    for pose in (1, 2):
        flame = candles.flame_faces(foot, pose)
        assert sum(len(f) - 2 for f, _ in flame) == 6
        assert all(p[2] >= foot[2] + candles.STICK_HEIGHT - 1e-9 for f, _ in flame for p in f)
    tall = max(p[2] for f, _ in candles.flame_faces(foot, 1) for p in f)
    short = max(p[2] for f, _ in candles.flame_faces(foot, 2) for p in f)
    assert tall > short, 'pose 1 is the tall flame'


def test_the_flame_cells_are_clear_of_every_other_cell():
    used = (set(range(L.FLAME0, L.FLAME0 + 2 * L.FLAME_CLASS_COUNT)) | {L.VIS_CANDLES, L.VIS_FOREST, L.VIS_FIN_CANDLES, L.VIS_FOREST_CANDLES, L.VIS_MANY_CANDLES}
            | {L.VIS_TOD_SKY_DAY, L.VIS_TOD_SKY_NIGHT, L.VIS_TOD_VEIL_DAY, L.VIS_TOD_VEIL_NIGHT})
    assert len(used) == 5 + 2 * L.FLAME_CLASS_COUNT + 4, 'no two of them share a cell'
    others = (set(range(300, 324)) | set(range(330, 354)) | set(range(360, 364)) | set(range(370, 398)) | set(range(L.VIS_FACADE_LIT0, L.VIS_FACADE_LIT0 + 24))
              | set(range(430, 454)) | {L.VIS_DETAIL, L.VIS_TRAIN})
    assert not used & others
    assert max(used) < L.C_STARTED
    assert not {L.C_CAND, L.C_FLK, L.C_FT, L.C_FX, L.C_FOR} & set(range(880, 891))


def test_the_flames_flicker_irregularly_and_each_class_on_its_own_phase():
    changes = []
    for cls in range(L.FLAME_CLASS_COUNT):
        last, n = None, 0
        for i in range(3600):
            on = tl.flame_x(i / 60, cls) > 0
            n += last is not None and on != last
            last = on
        changes.append(n / 60)
    assert all(6.0 <= c <= 8.5 for c in changes), changes                  # about seven changes a second, the cuckoo village's rate
    pattern = [[tl.flame_x(i / 60, cls) > 0 for i in range(120)] for cls in range(L.FLAME_CLASSES)]
    assert len({tuple(p) for p in pattern}) == L.FLAME_CLASSES, 'no two classes move together'
    assert abs(tl.flame_x(59.999, 3) - tl.flame_x(-0.001, 3)) < 1e-6, 'continuous where the minute wraps'


def test_the_candle_cells_follow_the_settings_the_season_and_the_finale():
    dec12 = tl.dream(tl.day_number(2026, 12, 12), 64800.0)
    cells = tl.candle_cells(dec12, 64800.0)
    assert cells[L.VIS_CANDLES] == 1 and cells[L.VIS_FIN_CANDLES] == 0 and cells[L.VIS_FOREST] == 1
    assert all(cells.get(L.FLAME0 + 2 * c, 0) + cells.get(L.FLAME0 + 2 * c + 1, 0) <= 1 for c in range(L.FLAME_CLASS_COUNT))
    assert tl.candle_cells(dec12, 64800.0, candles=0)[L.VIS_CANDLES] == 0
    assert tl.candle_cells(dec12, 64800.0, forest=0)[L.VIS_FOREST] == 0
    assert tl.candle_cells(dec12, 64800.0, lights=0)[L.VIS_CANDLES] == 1
    still = tl.candle_cells(dec12, 64800.0, flicker=0)
    assert all(still[L.FLAME0 + 2 * c] == 1 and still[L.FLAME0 + 2 * c + 1] == 0 for c in range(L.FLAME_CLASSES))
    dec24 = tl.dream(tl.day_number(2026, 12, 24), 64800.0)
    assert tl.candle_cells(dec24, 64800.0)[L.VIS_FIN_CANDLES] == 1
    july = tl.dream(tl.day_number(2026, 7, 1), 64800.0)
    assert tl.candle_cells(july, 64800.0)[L.VIS_CANDLES] == 0


def test_the_forest_candles_have_their_own_checkbox_and_need_the_forest():
    dec12 = tl.dream(tl.day_number(2026, 12, 12), 64800.0)
    on = tl.candle_cells(dec12, 64800.0)
    assert on[L.VIS_FOREST_CANDLES] == 1 and on[L.VIS_CANDLES] == 1
    off = tl.candle_cells(dec12, 64800.0, forest_candles=0)
    assert off[L.VIS_FOREST_CANDLES] == 0 and off[L.VIS_CANDLES] == 1, 'the hero trees keep theirs'
    assert all(off.get(L.FLAME0 + 2 * c, 0) + off.get(L.FLAME0 + 2 * c + 1, 0) == 0 for c in range(L.FOREST_CLASS0, L.MANY_CLASS0))
    assert any(off.get(L.FLAME0 + 2 * c, 0) + off.get(L.FLAME0 + 2 * c + 1, 0) == 1 for c in range(L.FLAME_CLASSES))
    nofor = tl.candle_cells(dec12, 64800.0, forest=0)
    assert nofor[L.VIS_FOREST] == 0 and nofor[L.VIS_FOREST_CANDLES] == 0 and nofor[L.VIS_CANDLES] == 1, 'no candles float in a hidden forest'
    assert tl.candle_cells(dec12, 64800.0, candles=0)[L.VIS_FOREST_CANDLES] == 0


def test_time_of_day_is_dusk_clock_day_or_night():
    assert tl.tod_amounts(43200.0, L.TOD_DUSK) == (0.0, 0.0) and tl.tod_cells(0.0) == {c: 0 for c in (490, 491, 492, 493)}
    assert tl.tod_amounts(0.0, L.TOD_CLOCK) == (0.0, 1.0) and tl.tod_amounts(43200.0, L.TOD_CLOCK) == (1.0, 0.0)
    assert tl.tod_amounts(43200.0, L.TOD_NIGHT) == (0.0, 1.0) and tl.tod_amounts(0.0, L.TOD_DAY) == (1.0, 0.0)
    d, n = tl.tod_amounts(6 * 3600.0, L.TOD_CLOCK)                      # 06:00, the middle of the dawn fade: the blue hour again
    assert d == 0.0 and n == 0.0
    d, n = tl.tod_amounts(18 * 3600.0, L.TOD_CLOCK)
    assert d == 0.0 and n == 0.0
    assert tl.tod_amounts(5.75 * 3600, L.TOD_CLOCK)[1] > 0 and tl.tod_amounts(6.25 * 3600, L.TOD_CLOCK)[0] > 0
    op = tl.tod_opacity(43200.0, L.TOD_DAY)
    assert op['TodSkyDay'] == 1.0 and op['TodVeilDay'] == L.VEIL_DAY_ALPHA and op['TodSkyNight'] == 0.0 and op['TodVeilNight'] == 0.0
    assert tl.tod_cells(43200.0, L.TOD_DAY)[L.VIS_TOD_VEIL_DAY] == 1 and tl.tod_cells(43200.0, L.TOD_DAY)[L.VIS_TOD_VEIL_NIGHT] == 0


def test_the_every_tree_flames_have_their_own_checkbox_need_the_forest_and_stay_apart_from_the_few():
    """Will, 2026-12-04: "even more forest candles isn't nearly enough". Candles on every forest tree lights two small flames (no stick) on each of
    the forest's firs, in its own flame classes, so neither checkbox lights the other's flames."""
    dec12 = tl.dream(tl.day_number(2026, 12, 12), 64800.0)
    both = tl.candle_cells(dec12, 64800.0, forest_candles=1, many_candles=1)
    assert both[L.VIS_FOREST_CANDLES] == 1 and both[L.VIS_MANY_CANDLES] == 1
    few_only = tl.candle_cells(dec12, 64800.0, forest_candles=1, many_candles=0)
    assert few_only[L.VIS_MANY_CANDLES] == 0 and few_only[L.VIS_FOREST_CANDLES] == 1
    assert all(few_only.get(L.FLAME0 + 2 * c, 0) + few_only.get(L.FLAME0 + 2 * c + 1, 0) == 0 for c in range(L.MANY_CLASS0, L.FLAME_CLASS_COUNT))
    many_only = tl.candle_cells(dec12, 64800.0, forest_candles=0, many_candles=1)
    assert many_only[L.VIS_FOREST_CANDLES] == 0 and many_only[L.VIS_MANY_CANDLES] == 1
    assert all(many_only.get(L.FLAME0 + 2 * c, 0) + many_only.get(L.FLAME0 + 2 * c + 1, 0) == 0 for c in range(L.FOREST_CLASS0, L.MANY_CLASS0))
    assert tl.candle_cells(dec12, 64800.0, forest=0, many_candles=1)[L.VIS_MANY_CANDLES] == 0, 'no candles float in a hidden forest'
    assert tl.candle_cells(dec12, 64800.0, candles=0, many_candles=1)[L.VIS_MANY_CANDLES] == 0
    cs = candles.candles()
    many = [c for c in cs if c['tree'] == 'many']
    assert len(many) == len(candles.forest()) * candles.CANDLES_PER_MANY_TREE, 'two flames on every forest tree'
    assert len(candles.many_candle_trees(candles.forest())) == len(candles.forest())
    faces = candles.glow_faces(many[0]['foot'], 1) + candles.glow_faces(many[0]['foot'], 2)
    assert sum(len(pts) - 2 for pts, _ in faces) == 4, 'a flame-only candle is two triangles a pose, and has no stick'
    assert all(abs(c['foot'][1] - t['base'][1]) <= max(r for _, r, _ in t['tiers']) + 1e-6 for c, t in zip(many[::2], candles.forest()))
