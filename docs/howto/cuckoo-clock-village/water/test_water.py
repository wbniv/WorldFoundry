"""Tests for the water resources (docs/howto/cuckoo-clock-village/water.md).

Run in the Linux container (never on the host):

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/water/test_water.py

Three groups: the builders' own rules; the proof that they rebuild shipped villages' water exactly (Lantern Bridge's
disc, the Dutch village's glints and rain rings, Cloudgate Gompa's waterfall streaks and their fall); and the engine
facts the sub-HOWTO states, read from the source so a change to the engine fails here before it misleads a village.
"""
from __future__ import annotations

import math
import random
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'wflevels' / 'clock_common'))
sys.path.insert(0, str(ROOT / 'tests'))
import water as W  # noqa: E402
from clock_mesh import Mesh  # noqa: E402
import level_modules  # noqa: E402


def _same(a, b, tol=1e-12):
    assert len(a.faces) == len(b.faces) and a.colors == b.colors
    for fa, fb in zip(a.faces, b.faces):
        pa, pb = [a.vertices[i] for i in fa], [b.vertices[i] for i in fb]
        assert len(pa) == len(pb)
        for p, q in zip(pa, pb):
            assert all(abs(x - y) <= tol for x, y in zip(p, q)), (p, q)


# ---- the builders' rules -------------------------------------------------------------------------------------------
def test_the_disc_is_one_convex_face_at_one_height():
    m = Mesh('w')
    W.water_disc(m, 33.0, -1.2)
    assert len(m.faces) == 1 and len(m.vertices) == 48
    assert {v[2] for v in m.vertices} == {-1.2}
    pts = m.vertices
    cross = [(pts[(i + 1) % 48][0] - pts[i][0]) * (pts[(i + 2) % 48][1] - pts[i][1])
             - (pts[(i + 1) % 48][1] - pts[i][1]) * (pts[(i + 2) % 48][0] - pts[i][0]) for i in range(48)]
    assert all(c > 0 for c in cross)                  # convex and counter-clockwise seen from above: it faces up


def test_glints_and_rings_stand_clear_of_the_water():
    assert W.GLINT_LIFT >= 3 * W.FLICKER_GAP
    assert W.DECAL_LIFT[0] >= W.GLINT_LIFT
    g = Mesh('g')
    W.scatter_glints(g, random.Random(1), 20, (0, 5), (0, 2), W.GLINT_LIFT)
    assert min(v[2] for v in g.vertices) == pytest.approx(W.GLINT_LIFT)
    frames = [Mesh(f'r{i}') for i in range(8)]
    impacts = W.rain_rings(frames, random.Random(2), [((0, 5), (0, 2), 30)], .04)
    assert len(impacts) == 30 and all(len(f.faces) for f in frames)
    assert sum(len(f.faces) for f in frames) == 30 * 5 * 8         # 5 ages, 8 segments each


def test_the_fall_is_steady_and_wraps_by_one_spacing():
    period, spacing = 1.05, 2.4
    zs = [W.scroll_offset(period * k / 40, period, spacing, 1 / 3) for k in range(80)]
    steps = [(b - a) % -spacing for a, b in zip(zs, zs[1:])]
    assert max(steps) - min(steps) < 1e-9 and abs(steps[0] + spacing / 40) < 1e-9
    assert W.wrap_is_hidden(2.5, (2.4, 2.0)) and not W.wrap_is_hidden(2.4, (2.4, 2.0))


def test_sway_and_bob_periods_divide_the_minute_and_the_hour():
    for period in (12.0, 6.0):                        # the glints, and the Dutch lamp reflections
        assert W.water_sway(0.0, period) == pytest.approx(W.water_sway(60.0, period), abs=1e-12)
        assert W.water_sway(0.0, period) == pytest.approx(W.water_sway(3600.0, period), abs=1e-9)


# ---- the shipped villages, rebuilt exactly -------------------------------------------------------------------------
def test_the_disc_is_lantern_bridges_water():
    L, town = level_modules.load('lantern_bridge', 'layout', 'town')
    t = town.Town()
    town.ground(t)
    mine = Mesh('Water')
    W.water_disc(mine, 33.0, L.WATER_Z)
    _same(t.models['Water'][0], mine)


def test_glints_and_rain_rings_are_the_dutch_villages():
    town = level_modules.load('dutch_cuckoo_village', 'town')
    shipped = town.build().models
    rng = random.Random(592)                         # the Dutch build makes this generator just before its glints
    glints = Mesh('WaterGlints')
    W.scatter_glints(glints, rng, 64, (-11.45, 11.45), (-4.19, -1.88), .03)
    _same(shipped['WaterGlints'][0], glints)
    frames = [Mesh(f'RainRings{f}') for f in range(town.RING_FRAMES)]
    W.rain_rings(frames, rng, [((-11.6, 11.6), (-4.17, -1.89), 88), ((6.81, 8.13), (-1.4, 10.55), 32)], .04)
    for f in range(town.RING_FRAMES):
        _same(shipped[f'RainRings{f}'][0], frames[f])


def test_streak_layers_and_their_fall_are_gompas_waterfall():
    L, tl, town = level_modules.load('monastery_village', 'layout', 'timeline', 'town')
    t = town.Town()
    town.waterfall(t)
    f = L.FALL
    x0, x1 = f['x'] - f['w'] / 2, f['x'] + f['w'] / 2
    for name, columns, half in (('Fall', 7, .14), ('FallFast', 3, .31)):
        for g in range(L.FALL_GROUPS):
            mine = Mesh(f'{name}{g}')
            W.streak_layer(mine, x0, x1, f['y'] - .01 * (g + 1) - .02, f['z0'], f['z1'] - 2.4, columns, half,
                           L.FALL_SPACING, shift=(g - 1) * .09)
            _same(t.models[f'{name}{g}'][0], mine)
    brink = t.models['WaterfallBrink'][0]
    assert W.wrap_is_hidden(f['z0'] - min(v[2] for v in brink.vertices), (L.FALL_SPACING, L.FALL_SHEET_SPACING))
    for second in (0.0, 0.37, 1.9, 13.25):
        w = tl.frame(12, 3, second, effects={'Simplified waterfall': 1})[0]
        s = 3 * 60 + second                           # Gompa's t: seconds since the hour
        for g in range(L.FALL_GROUPS):
            want = W.scroll_offset(s, L.FALL_PERIODS[g], L.FALL_SPACING, g / L.FALL_GROUPS)
            assert w[f'FallFast{g}', 'z'] == pytest.approx(want, abs=1e-9)
        assert w['FallSheet1', 'z'] == pytest.approx(W.scroll_offset(s, L.FALL_SHEET_PERIOD, L.FALL_SHEET_SPACING, .5),
                                                     abs=1e-9)


def test_the_glint_sway_is_the_shipped_directors():
    dutch = (ROOT / 'wflevels/dutch_cuckoo_village/director.py').read_text()
    lantern = (ROOT / 'wflevels/lantern_bridge/director.py').read_text()
    assert re.search(r"cv-sc cv@ 12 / cv-sin \.13 \* \{ix\[\"WaterGlints\"\]\} cv-wx", dutch)
    assert re.search(r'\{get\("t"\)\} 12 / sin-rev \.13 \* \{ix\["WaterGlints"\]\} lb-wx', lantern)


# ---- the engine facts water.md states ------------------------------------------------------------------------------
def _src(path):
    return (ROOT / path).read_text(errors='replace')


def test_engine_material_opacity_mailbox_and_no_uv_scroll():
    inc = _src('wfsource/source/mailbox/mailbox.inc')
    assert re.search(r'MAILBOXENTRY\( MATERIAL_OPACITY, 3051 \)', inc)
    names = re.findall(r'MAILBOXENTRY\(\s*(\w+)\s*,', inc)
    assert not [n for n in names if re.search(r'UV|SCROLL_U|TEXTURE_OFFSET|TEX_OFFSET', n)], 'a UV-scroll mailbox exists now'
    assert 'SetMaterialOpacity(0, value.AsFloat())' in _src('wfsource/source/game/actor.cc')


def test_engine_has_fish_and_fin_deformers_as_forth_words():
    z = _src('engine/stubs/scripting_zforth.cc')
    assert ': fish-deform 171 sys ;' in z and ': fin-deform 172 sys ;' in z
