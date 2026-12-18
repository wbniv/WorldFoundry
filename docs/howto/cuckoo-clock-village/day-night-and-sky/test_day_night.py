"""Tests for day_night.py, and that it reproduces Yule Lads' Cove's sky, lights and windows, the German village's
envelope, the Dutch village's sky Forth, and the light tables of Cloudgate Gompa and Lantern Bridge.

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/day-night-and-sky/test_day_night.py

The sky builder's Blender half (pixel steps, dome) is checked against sky_dome.py by check_sky_dome.py in the Blender
container.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'wflevels' / 'clock_common'))
sys.path.insert(0, str(ROOT / 'tests'))

import day_night as DNS  # noqa: E402
import level_modules  # noqa: E402
import time_of_day as TOD  # noqa: E402  the standard Time of day setting


def hm(h, m=0, s=0.0):
    return h * 3600 + m * 60 + s


# --- the recipe ------------------------------------------------------------------------------------------------

def test_daylight_and_warmth_at_the_howtos_check_times():
    assert DNS.daylight(hm(5, 29)) == 0 and DNS.daylight(hm(6, 30)) == 1 and DNS.daylight(hm(12)) == 1
    assert DNS.daylight(hm(6)) == pytest.approx(.5) and DNS.daylight(hm(18)) == pytest.approx(.5)
    assert DNS.daylight(hm(18, 30)) == 0 and DNS.daylight(hm(23)) == 0
    assert DNS.warmth(DNS.daylight(hm(6))) == pytest.approx(1) and DNS.warmth(DNS.daylight(hm(12))) == 0
    # dawn and dusk give the same pair: the recipe alone cannot tell them apart
    assert DNS.daylight(hm(6, 10)) == pytest.approx(DNS.daylight(hm(17, 50)))


def test_the_light_reaches_the_tables_values():
    night = DNS.light_writes(DNS.LIGHTS_DUTCH, 0, 0)
    day = DNS.light_writes(DNS.LIGHTS_DUTCH, 1, 0)
    assert (night['Sun', 3048], night['Sun', 3049], night['Sun', 3050]) == (.20, .24, .36)
    assert (day['Sun', 3048], day['Sun', 3049], day['Sun', 3050]) == pytest.approx((.78, .76, .69))
    dusk = DNS.light_writes(DNS.LIGHTS_DUTCH, .5, 1)
    assert dusk['Sun', 3048] == pytest.approx(.20 + .5 * .58 + .14)


def test_only_the_layers_a_moment_needs_are_drawn():
    _, by_day = DNS.sky(1, 0, 'X', (284, 285, 286))
    _, by_night = DNS.sky(0, 0, 'X', (284, 285, 286))
    _, at_dusk = DNS.sky(.5, 1, 'X', (284, 285, 286))
    assert by_day == {284: 0, 285: 1, 286: 0} and by_night == {284: 1, 285: 0, 286: 0}
    assert at_dusk == {284: 1, 285: 1, 286: 1}


def test_a_jump_needs_no_history():
    seq = [hm(6, 5), hm(23), hm(6, 5)]
    got = [DNS.daylight(t) for t in seq]
    assert got[0] == got[2]


def test_the_time_of_day_settings_moments_look_different():
    day = [DNS.daylight(TOD.look_seconds(c, hm(9, 41))) for c in range(5)]
    assert day[TOD.LOCAL] == DNS.daylight(hm(9, 41)) and day[TOD.DAY] == 1 and day[TOD.NIGHT] == 0
    # the fades' midpoints (06:00, 18:00) are one picture; the setting's Dawn and Dusk lie past them, pale and deep
    assert day[TOD.DAWN] > .8 and .3 < day[TOD.DUSK] < .4


def test_a_sky_that_is_not_drawn_keeps_its_opacity():
    on, shown = DNS.sky(.5, 1, 'X', (284, 285, 286))
    off, hidden = DNS.sky(.5, 1, 'X', (284, 285, 286), drawn=False)
    assert on == off and set(shown.values()) == {1} and hidden == {284: 0, 285: 0, 286: 0}


def test_the_dome_encloses_its_route():
    assert DNS.encloses(30, 4, 20, [(0, -15, 6), (12, 8, 9)]) == []
    assert DNS.encloses(30, 4, 20, [(0, -29.5, 6)]) != []


def test_dome_geometry_has_the_builders_shape():
    v, uv, f = DNS.dome(30, 4, 20, .83)
    assert len(v) == (DNS.RINGS + 1) * (DNS.SEGMENTS + 1) and len(f) == DNS.RINGS * DNS.SEGMENTS
    assert min(z for _, _, z in v) == pytest.approx(-16) and max(z for _, _, z in v) == pytest.approx(24)
    assert min(t for _, t in uv) == pytest.approx(.02) and max(t for _, t in uv) == pytest.approx(.95)
    eq = [uv[i] for i, p in enumerate(v) if abs(p[2] - 4) < 1e-9]
    assert all(t == pytest.approx(.83) for _, t in eq)                     # the horizon row sits on horizon_v


def test_pixel_steps():
    np = pytest.importorskip('numpy')
    px = np.random.default_rng(1).random((256, 1024, 4)).astype(np.float32)
    s = DNS.seamless(px)
    assert np.allclose(s[:, -1], px[:, 0]) and np.array_equal(s[:, :-48], px[:, :-48])
    n = DNS.flat_nadir(px)
    assert np.allclose(n[:16], px[:20].mean(axis=(0, 1))) and np.array_equal(n[40:], px[40:])
    assert np.allclose(DNS.night_tint(px)[..., 0], px[..., 0] * .14) and np.array_equal(DNS.night_tint(px)[..., 3], px[..., 3])
    assert DNS.warm_tint(px)[..., :3].max() <= 1


# --- reproduces the shipped villages ---------------------------------------------------------------------------

def test_matches_yule_lads_coves_sky_lights_and_windows():
    L, T = level_modules.load('iceland_cuckoo_village', 'layout', 'timeline')
    assert L.LIGHTS == DNS.LIGHTS_DUTCH and (L.DAWN, L.DUSK) == (DNS.DAWN, DNS.DUSK)
    # two sets of domes: Sky detail 0 is the original, 1 (the default) the one with fewer triangles; Sky Off hides both
    sets = (('IcelandSky', L.SKY_CELLS), ('IcelandSkyLow', L.LOW_SKY_CELLS))
    for h in range(24):
        for m in (0, 7, 15, 29, 30, 44, 59):
            day = DNS.daylight(hm(h, m, 30.0))
            warm = DNS.warmth(day)
            for on, detail in ((1, 0), (1, 1), (0, 1)):
                writes, cells = T.frame(h, m, 30.0, houses=L.MAX_HOUSES, sky=on, sky_detail=detail)
                for k, v in DNS.light_writes(L.LIGHTS, day, warm).items():
                    assert writes[k] == pytest.approx(v), (h, m, k)
                for n, (prefix, layer_cells) in enumerate(sets):
                    sw, sc = DNS.sky(day, warm, prefix, layer_cells, drawn=on and n == detail)
                    for k, v in sw.items():
                        assert writes[k] == pytest.approx(v), (h, m, on, detail, k)
                    assert {c: cells[c] for c in sc} == sc, (h, m, on, detail, prefix)
                for i in range(L.MAX_HOUSES):
                    assert cells[L.LIT_CELL0 + i] == DNS.window_lit(i, h, m), (h, m, i)
            writes, cells = T.frame(h, m, 30.0)                             # the level's defaults draw the second set
            assert {c: cells[c] for c in L.LOW_SKY_CELLS} == DNS.sky(day, warm, 'IcelandSkyLow', L.LOW_SKY_CELLS)[1]


def test_matches_the_german_villages_envelope():
    F = level_modules.load('cuckoo_village', 'forth')
    assert F.DNS.LIGHTS_GERMAN is DNS.LIGHTS_GERMAN and DNS.LIGHTS_GERMAN[0][1] == (.20, .22, .30)   # forth.py writes this table
    D = level_modules.load('cuckoo_village', 'daynight')
    for s in range(0, 86400, 37):
        day, warm = D.appearance(float(s))
        assert DNS.daylight(s) == pytest.approx(day, abs=1e-12) and DNS.warmth(DNS.daylight(s)) == pytest.approx(warm, abs=1e-12)


# The Dutch village's sky Forth as its director wrote it before it called sky_forth (2026-12-18): pinned, so a change
# to the module that would change the level's script fails here and not only in a byte-for-byte rebuild.
DUTCH_SKY_FORTH = [
    ': quay-sky',
    ' cv-look-sod cv-s cv!',
    ' cv-s cv@ 19800 - 3600 / cv-sm 1 cv-s cv@ 63000 - 3600 / cv-sm - * cv-f cv!',
    ' cv-f cv@ 1 cv-f cv@ - * 4 * cv-w cv!',
    ' cv-f cv@ 3051 41 write-actor-mailbox',
    ' cv-w cv@ .45 * 3051 42 write-actor-mailbox',
    ' 0.2 cv-f cv@ 0.5800 * + cv-w cv@ 0.14 * + 3048 7 write-actor-mailbox',
    ' 0.24 cv-f cv@ 0.5200 * + cv-w cv@ 0.04 * + 3049 7 write-actor-mailbox',
    ' 0.36 cv-f cv@ 0.3300 * + cv-w cv@ 0 * + 3050 7 write-actor-mailbox',
    ' 0.28 cv-f cv@ 0.3600 * + cv-w cv@ 0.04 * + 3048 8 write-actor-mailbox',
    ' 0.31 cv-f cv@ 0.3200 * + cv-w cv@ 0.01 * + 3049 8 write-actor-mailbox',
    ' 0.42 cv-f cv@ 0.2000 * + cv-w cv@ 0 * + 3050 8 write-actor-mailbox',
    ' cv-f cv@ .999 < if 1 else 0 then 284 cv!',
    ' cv-f cv@ .001 > if 1 else 0 then 285 cv!',
    ' cv-w cv@ .005 > if 1 else 0 then 286 cv! ;',
]


def test_matches_the_dutch_villages_sky_forth():
    D = level_modules.load('dutch_cuckoo_village', 'director')
    ix = {'DutchSkyDay': 41, 'DutchSkyWarm': 42, 'Sun': 7, 'Ambient': 8}
    assert D.LIGHTS == DNS.LIGHTS_DUTCH
    got = DNS.sky_forth('quay-sky', 'cv', ix, 'DutchSky', DNS.LIGHTS_DUTCH, D.SKY_CELLS)
    assert got == DUTCH_SKY_FORTH and D.sky_words(ix) == DUTCH_SKY_FORTH       # the director calls sky_forth
    all_layers = DNS.sky_forth('quay-sky', 'cv', ix, 'DutchSky', DNS.LIGHTS_DUTCH, D.SKY_CELLS, all_layers=True)
    assert all_layers == DUTCH_SKY_FORTH[:-3] + [' 1 284 cv! 1 285 cv! 1 286 cv! ;']   # the DUTCH_SKY_ALL probe


def test_a_clockexpr_level_gets_the_same_recipe():
    """Cloudgate Gompa writes its clock programme in clockexpr: daylight with clockexpr's sm and sky with its ite give
    expressions that evaluate to the plain recipe (to float32 rounding, as the engine's VM does)."""
    import clockexpr as CE
    P = CE.Program(prefix='dn')
    sod = CE.X('v', 'hr') * 3600 + CE.X('v', 'mi') * 60 + CE.X('v', 'sc')
    P.set('daylight', DNS.daylight(sod, smooth=CE.sm))
    d = P.var('daylight')
    P.set('warm', d * (1 - d) * 4)                       # Gompa's own order of the warmth product
    w = P.var('warm')
    writes, cells = DNS.sky(d, w, 'G', (284, 285, 286), .85, DNS.THRESHOLDS_GOMPA, ite=CE.ite)
    for (actor, mailbox), e in {**writes, **DNS.light_writes(DNS.LIGHTS_GOMPA, d, w)}.items():
        P.write(actor, mailbox, e)
    for cell, e in cells.items():
        P.cell(cell, e)
    for h in range(24):
        for m in (0, 15, 29, 30, 44, 59):
            got_w, got_c = P.run({'hr': h, 'mi': m, 'sc': 30.0, 'day': 0}, {})
            day = DNS.daylight(hm(h, m, 30.0))
            warm = DNS.warmth(day)
            want_w, want_c = DNS.sky(day, warm, 'G', (284, 285, 286), .85, DNS.THRESHOLDS_GOMPA)
            want_w.update(DNS.light_writes(DNS.LIGHTS_GOMPA, day, warm))
            assert got_w.keys() == want_w.keys() and all(got_w[k] == pytest.approx(v, abs=1e-6) for k, v in want_w.items())
            assert {c: int(got_c[c]) for c in want_c} == want_c, (h, m)


def test_matches_gompa_and_lantern_bridge_light_tables():
    G = level_modules.load('monastery_village', 'layout')
    B = level_modules.load('lantern_bridge', 'layout')
    assert G.LIGHTS == DNS.LIGHTS_GOMPA == B.LIGHTS
    assert (G.DAWN, G.DUSK) == (DNS.DAWN, DNS.DUSK) and G.SKY_CELLS == B.SKY_CELLS == (284, 285, 286)


def test_the_engine_still_has_the_light_and_opacity_mailboxes():
    src = (ROOT / 'wfsource/source/mailbox/mailbox.inc').read_text(errors='replace')
    for n in (3048, 3049, 3050, 3051):
        assert str(n) in src, n
