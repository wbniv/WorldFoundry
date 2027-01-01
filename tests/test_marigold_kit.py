"""The Marigold kit (wflevels/marigold_common) serves two villages: it may not know either one, and its parts must build
from both plans' layouts. docs/plans/2026-12-12-mexican-cuckoo-village.md, "Phases for the two versions" (Phase S)."""
import ast
import json
import math
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'wflevels/marigold_common'
VILLAGE = ROOT / 'wflevels/mexican_cuckoo_village'
PLAN = ROOT / 'docs/plans/2026-12-12-mexican-cuckoo-village'
LOCAL = {'layout', 'scene', 'timeline', 'director', 'capture', 'generate', 'layout_data', 'layout_data_island'}


@pytest.fixture
def modules(monkeypatch):
    """Import by name from the kit, the plan and the village, and forget the names afterwards: other tests load their
    own layout and director modules."""
    monkeypatch.syspath_prepend(str(PLAN))
    monkeypatch.syspath_prepend(str(KIT))
    monkeypatch.syspath_prepend(str(VILLAGE))
    names = LOCAL | {p.stem for p in KIT.glob('*.py')}
    saved = {n: sys.modules.pop(n) for n in names if n in sys.modules}
    yield lambda name: __import__(name)
    for n in names:
        sys.modules.pop(n, None)
    sys.modules.update(saved)


def test_the_kit_imports_no_village():
    for path in KIT.glob('*.py'):
        for node in ast.walk(ast.parse(path.read_text())):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [node.module] if isinstance(node, ast.ImportFrom) else []
            assert not LOCAL & set(names), (path.name, names)


def test_the_parts_build_from_both_layouts(modules):
    K, a, b = modules('marigold_kit'), modules('layout_data'), modules('layout_data_island')
    for part in (K.clock_house, K.dial, K.bays, K.portals, K.fountain):
        one, two = part(a), part(b)
        assert one.triangles() and one == two, part.__name__      # shared parts are the same to the last digit
    clocks = [modules('marigold_mesh').Scene() for _ in range(2)]
    for s, D in zip(clocks, (a, b)):
        K.add_clock(s, D)
    assert len(clocks[0].models) == 13 and clocks[0] == clocks[1]  # the dial, rings, hands, aperture, hatch and dog too
    for D, lookouts in ((a, [a.MIRADOR]), (b, b.MIRADORS)):
        for site in D.HOUSES:
            assert 14 <= K.house(site, D.ground_z).triangles() <= 160, site      # walls and roof, then openings
        for M in lookouts:
            assert K.lookout(M, D.ground_z).triangles()


def test_the_committed_level_carries_this_director(modules):
    """The .lev in the repository holds the script the kit compiles now, so a kit change needs the level rebuilt."""
    built = json.loads((VILLAGE / 'actor-map.json').read_text())
    script = modules('director').script(built['indices'], built['fields'])
    lev = (VILLAGE / 'mexican_cuckoo_village.lev').read_text()
    assert json.dumps(script.strip())[1:-1] in lev


def test_the_camera_holds_the_front_view_through_the_show(modules):
    tl, L = modules('timeline'), modules('layout')
    for minute, second in ((0, 0), (0, 23.9), (15, 7.9), (30, 0), (45, 4)):
        assert tl.CAMERA.camera(minute, second, 0) == L.FRONT
    assert math.dist(tl.CAMERA.camera(7, 0, 0)[:3], L.FRONT[:3]) > 1


def test_houses_stand_in_one_order_and_windows_light_one_by_one(modules):
    """Houses adds houses from the nearest and never swaps one for another; lit windows belong to houses that stand."""
    tl, M = modules('timeline'), modules('marigold_life')
    for count in (0, 1, 18, 35):
        cells = tl.frame(21, 5, 0, houses=count)[1]
        assert [cells[M.HOUSE_CELL + i] for i in range(35)] == [1] * count + [0] * (35 - count)
        assert [cells[M.LIT_CELL + i] for i in range(35)] == [1] * count + [0] * (35 - count)
    lit = [sum(tl.frame(17, m, 0, houses=35)[1][M.LIT_CELL + i] for i in range(35)) for m in range(25, 60, 5)] + \
          [sum(tl.frame(18, m, 0, houses=35)[1][M.LIT_CELL + i] for i in range(35)) for m in range(0, 30, 5)]
    assert lit == sorted(lit) and lit[0] == 0 and lit[-1] == 35 and len(set(lit)) > 5


def test_each_effect_has_its_own_switch(modules):
    tl, M = modules('timeline'), modules('marigold_life')
    on = tl.frame(21, 5, 0)[1]
    for name, gone in (('paper', {M.PAPER_CELL, M.FIESTA_CELL}), ('falls', {M.FALLS_CELL}), ('windows', {M.LIT_CELL + i for i in range(18)}),
                       ('glow', {M.GLOW_CELL} | {c for pair in M.FLAME_CELLS for c in pair if on[c]})):
        off = tl.frame(21, 5, 0, **{name: 0})[1]
        assert {c for c in on if on[c] != off[c]} == gone, name
    assert tl.fins(21, 5, 0) and not tl.fins(21, 5, 0, paper=0)
    assert not any(any(c) for c in tl.poses(0, 9.0, parade=0).values())          # the troupe rests, and the dog still calls
    assert tl.frame(10, 0, 9.0, parade=0)[0]['XoloBody', 'y'] == tl.frame(10, 0, 9.0)[0]['XoloBody', 'y']


def test_the_strings_hang_clear_and_the_drops_repeat(modules):
    M, DR, D = modules('marigold_life'), modules('marigold_dressing'), modules('layout_data')
    assert len(DR.strings(D)) == len(D.PAPEL_PICADO)                # cloth_strings' own checks run inside
    for period, _ in M.SPRAY:
        assert abs(60 / period - round(60 / period)) < 1e-9 or abs(42 / period - round(42 / period)) < 1e-9
