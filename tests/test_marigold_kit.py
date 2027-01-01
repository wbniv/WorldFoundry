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
            assert K.house(site, D.ground_z).triangles() == 14, site     # 4 walls, 2 slopes, 2 gable ends
        for M in lookouts:
            assert K.lookout(M, D.ground_z).triangles()


def test_the_committed_level_carries_this_director(modules):
    """The .lev in the repository holds the script the kit compiles now, so a kit change needs the level rebuilt."""
    script = modules('director').script(json.loads((VILLAGE / 'actor-map.json').read_text())['indices'])
    lev = (VILLAGE / 'mexican_cuckoo_village.lev').read_text()
    assert json.dumps(script.strip())[1:-1] in lev


def test_the_camera_holds_the_front_view_through_the_show(modules):
    tl, L = modules('timeline'), modules('layout')
    for minute, second in ((0, 0), (0, 23.9), (15, 7.9), (30, 0), (45, 4)):
        assert tl.CAMERA.camera(minute, second, 0) == L.FRONT
    assert math.dist(tl.CAMERA.camera(7, 0, 0)[:3], L.FRONT[:3]) > 1
