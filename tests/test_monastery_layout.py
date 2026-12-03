"""Cloudgate Gompa, layout 2: the plan's fourteen checks against the level's own layout.py and paths.py, and the
regression guards for the walkers that "scale into nothing" (Will, 2026-12-03).

Plan docs/plans/2026-12-03-gompa-layout-and-paths.md (Verification 3). The mockup's checks run on layout.py itself
(build_mockup.py reads it), the director's reference model (timeline.py) must put every walker where paths.py's
timetable does, no walker is ever scaled, and a prayer wheel turns only while a person passes it.
"""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MOCKUP = ROOT / "docs/plans/2026-12-03-gompa-layout-and-paths"
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(MOCKUP))
import level_modules  # noqa: E402

L, PA, tl = level_modules.load("monastery_village", "layout", "paths", "timeline")
WALKERS = ("CaravanYak0", "CaravanYak1", "CaravanYak2", "Herder", "PackYak", "Villager0", "Villager1")
CELL = {"CaravanYak0": L.CARAVAN_CELLS[0], "CaravanYak1": L.CARAVAN_CELLS[1], "CaravanYak2": L.CARAVAN_CELLS[2],
        "Herder": L.CARAVAN_CELLS[3], "PackYak": L.PACK_CELL, "Villager0": L.VILLAGER_CELL0, "Villager1": L.VILLAGER_CELL0 + 1}


@pytest.fixture(scope="module")
def mockup():
    import build_mockup
    return build_mockup


def test_the_fourteen_checks_pass_on_the_levels_own_layout(mockup):
    results = mockup.checks(mockup.build_new())
    assert len(results) == 14
    failed = [r for r in results if not r[0]]
    assert not failed, failed


def test_the_mockup_reads_the_level_layout():
    import newlayout
    assert newlayout.HOUSES == L.HOUSES and newlayout.WHEELS == L.WHEELS and newlayout.E == L.E
    assert Path(newlayout.pip.__code__.co_filename).resolve() == ROOT / "wflevels/monastery_village/layout.py"


def _hour(n_houses):
    return PA.by_walker(PA.BASE_TRIPS + PA.VILL_TRIPS[n_houses])


@pytest.mark.parametrize("houses", [0, 1, 14, 24])
def test_the_director_walks_the_timetable(houses):
    """Every walker, every second of a daylight hour: where paths.py (the mockup's timetable) puts it, and drawn exactly
    when the portal rule says, except within a frame of a portal (both models step at different instants there)."""
    by_w = _hour(houses)
    worst, flips = 0.0, 0
    for sec in range(3600):
        w, cells = tl.frame(10, sec // 60, sec % 60, houses=houses)
        for name in WALKERS:
            if name not in by_w:                                         # no villagers at 0 houses
                assert cells[CELL[name]] == 0, (houses, sec, name)
                continue
            pos, _, vis, _, _ = PA.pose(name, sec, by_w)
            if cells[CELL[name]] != (1 if vis else 0):
                near = [PA.pose(name, sec + d, by_w)[2] for d in (-.3, .3)]
                assert near[0] != near[1], (houses, sec, name, vis, cells[CELL[name]])
                flips += 1
                continue
            if vis:
                d = math.hypot(w[name, "x"] - pos[0], w[name, "y"] - pos[1])
                # within 3 cm: the director keeps the bridge as its chord and adds the sag from x (paths.deck_drop),
                # so along the deck it runs up to 2 cm off the timetable's sagging polyline
                assert d < .03, (houses, sec, name, (w[name, "x"], w[name, "y"]), pos)
                assert abs(w[name, "z"] - pos[2]) < .16, (houses, sec, name, w[name, "z"], pos)   # body bob, the deck's dip
                worst = max(worst, d)
    assert flips < 40, flips
    print(f"houses {houses}: worst {worst * 1000:.2f} mm, {flips} portal-instant differences")


@pytest.mark.parametrize("houses", [0, 1, 14, 24])
def test_no_walker_is_ever_scaled(houses):
    """The bug (2026-12-03): the caravan, the pack yak and the villagers grew out of nothing and shrank into nothing.
    Nothing that walks, nor its legs, may be written a scale, at any second of the hour, by day or by night."""
    walkers = tuple(n for n in WALKERS)
    for hour in (10, 22):
        for sec in range(0, 3600, 3):
            w, _ = tl.frame(hour, sec // 60, sec % 60, houses=houses)
            for (name, axis) in w:
                if name.startswith(walkers):
                    assert axis not in (3040, 3041, 3042), (houses, hour, sec, name, axis)


def test_trips_start_only_in_daylight_and_are_never_cut():
    """A villager or the pack yak out at dusk walks on until it is in at its door."""
    for name in ("Villager0", "Villager1", "PackYak"):
        seen = []
        for sec in range(17 * 3600, 19 * 3600, 2):
            seen.append(tl.frame(sec // 3600, sec // 60 % 60, sec % 60)[1][CELL[name]])
        # once a trip has begun it runs whole: the cell never drops out and back within a trip
        runs = "".join("1" if c else "0" for c in seen)
        assert "101" not in runs and "1001" not in runs, name


def test_prayer_wheels_turn_only_as_a_person_passes():
    """At rest unless a visible villager came within reach in the last WHEEL_TURN seconds; and the walk up the kora
    turns its wheels one after another."""
    turned = set()
    for sec4 in range(0, 3600 * 4, 3):
        sec = sec4 / 4
        w, cells = tl.frame(10, int(sec // 60), sec % 60)
        for i in tl.WHEEL_PASSES:
            a = w[f"Wheel{i}", "c"]
            if abs(a - round(a)) < 1e-9:
                continue
            turned.add(i)
            ok = False
            for back in range(0, int(tl.WHEEL_TURN * 4) + 2):
                t_ = sec - back / 4
                if t_ < 0:
                    break
                w2, c2 = tl.frame(10, int(t_ // 60), t_ % 60)
                for v in (0, 1):
                    if c2[L.VILLAGER_CELL0 + v] and math.hypot(w2[f"Villager{v}", "x"] - L.WHEELS[i][0],
                                                               w2[f"Villager{v}", "y"] - L.WHEELS[i][1]) <= tl.WHEEL_REACH + .3:
                        ok = True
                if ok:
                    break
            assert ok, (sec, i, a)
    kora = [i for i, wl in enumerate(L.WHEELS[:L.PRAYER_WHEELS_DEFAULT]) if wl[5].startswith("the kora")]
    assert len(set(kora) & turned) > .8 * len(kora), (len(set(kora) & turned), len(kora))
    assert all(i not in tl.WHEEL_PASSES for i, wl in enumerate(L.WHEELS) if wl[5] == "the courtyard front, outer row"
               and wl[0] > 1.5), "nobody walks past the camera-side row east of the stair head"


def test_settings_switch_whole_sites_and_nothing_moves():
    for n in (0, 1, 14, 24):
        cells = tl.frame(21, 40, 0, houses=n)[1]
        assert [cells[L.HOUSE_CELL0 + k] for k in range(24)] == [1.0] * n + [0.0] * (24 - n)
        assert all(cells[L.LIT_CELL0 + k] == (1.0 if k < n else 0.0) for k in range(24))
    for n in (0, 108, 250, 500):
        cells = tl.frame(12, 7, 0, wheels=n)[1]
        assert sum(cells[L.WHEEL_CELL0 + k] for k in range(500)) == n and all(cells[L.WHEEL_CELL0 + k] for k in range(n))
    for cloud, (tr, op) in ((0, (1, 0)), (1, (0, 1))):
        cells = tl.frame(12, 7, 0, cloud=cloud)[1]
        assert (cells[L.CLOUD_TRANSLUCENT_CELL], cells[L.CLOUD_OPAQUE_CELL]) == (tr, op)


def test_the_still_view_is_the_fitted_view():
    w = tl.frame(10, 7, 0, still=1)[0]
    assert math.dist([w["Camera", a] for a in "xyz"], L.STILL[:3]) < 1e-6
    assert math.dist([w["LookAt", a] for a in "xyz"], L.STILL[3:]) < 1e-6
