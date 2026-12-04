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
    assert {c['cls'] for c in cs if c['tree'] != 'finale'} == set(range(L.FLAME_CLASSES))
    assert {c['cls'] for c in cs if c['tree'] == 'finale'} == {L.FLAME_CLASSES}
    t = candles.triangle_count()
    assert t['forest'] + t['sticks'] + t['flames'] <= 6500, t     # the plan: about 5 500 on a level of 22 000 under a 38 000 cap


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
    used = set(range(L.FLAME0, L.FLAME0 + 2 * (L.FLAME_CLASSES + 1))) | {L.VIS_CANDLES, L.VIS_FOREST, L.VIS_FIN_CANDLES}
    others = (set(range(300, 324)) | set(range(330, 354)) | set(range(360, 364)) | set(range(370, 398)) | set(range(400, 424))
              | set(range(430, 454)) | {L.VIS_DETAIL, L.VIS_TRAIN})
    assert not used & others
    assert max(used) < L.C_STARTED
    assert not {L.C_CAND, L.C_FLK, L.C_FT, L.C_FX} & set(range(880, 891))


def test_the_flames_flicker_irregularly_and_each_class_on_its_own_phase():
    changes = []
    for cls in range(L.FLAME_CLASSES + 1):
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
    assert all(cells.get(L.FLAME0 + 2 * c, 0) + cells.get(L.FLAME0 + 2 * c + 1, 0) <= 1 for c in range(L.FLAME_CLASSES + 1))
    assert tl.candle_cells(dec12, 64800.0, candles=0)[L.VIS_CANDLES] == 0
    assert tl.candle_cells(dec12, 64800.0, forest=0)[L.VIS_FOREST] == 0
    assert tl.candle_cells(dec12, 64800.0, lights=0)[L.VIS_CANDLES] == 0
    still = tl.candle_cells(dec12, 64800.0, flicker=0)
    assert all(still[L.FLAME0 + 2 * c] == 1 and still[L.FLAME0 + 2 * c + 1] == 0 for c in range(L.FLAME_CLASSES))
    dec24 = tl.dream(tl.day_number(2026, 12, 24), 64800.0)
    assert tl.candle_cells(dec24, 64800.0)[L.VIS_FIN_CANDLES] == 1
    july = tl.dream(tl.day_number(2026, 7, 1), 64800.0)
    assert tl.candle_cells(july, 64800.0)[L.VIS_CANDLES] == 0
