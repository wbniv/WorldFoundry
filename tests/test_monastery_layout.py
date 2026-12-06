"""Cloudgate Gompa, layout 2: the plan's sixteen checks against the level's own layout.py and paths.py, and the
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


@pytest.fixture(scope="module")
def scene(mockup):
    return mockup.build_new()


def test_the_first_fifteen_checks_pass_on_the_levels_own_layout(mockup, scene):
    """Checks 1-15 pass (the 15th, 2026-12-03: fixed props stand on ground). The 16th, the show's sightlines and sizes,
    is test_the_show_keeps_the_dial_and_dancers_in_clear_sight below."""
    results = mockup.checks(scene)
    assert len(results) == 16
    failed = [r for r in results[:15] if not r[0]]
    assert not failed, failed


def test_the_show_keeps_the_dial_and_dancers_in_clear_sight(mockup, scene):
    """Will, 2026-12-03: "have we verified that the clock and dancers are visible (mostly closely)? last time the view was
    too far away AND obstructed by the prayer wheels". Every 0.5 s of the hour show (10:00 and 12:00) and the solos at :30
    and :45, with Prayer wheels at their maximum (234) and Houses at 24: no solid (a prayer wheel, the kora's included, a flag pole, a house,
    a parapet, the rock) crosses the line from the show camera to the dial centre or to a dancer's head or chest (or the
    drummer's or cymbalist's head), and each is large enough whenever anyone performs: the plan's floor was the dial 10 %
    and a dancer 5 % at its closest, 3 % at its farthest; since the hour show's pull-back ends at the raised view over the
    courtyard front (L.SHOW_RAISED, Will's decision 2026-12-03) the floor is what that achieves, build_mockup.SHOW_MIN:
    the dial 20 %, every dancer 8 %, drummer and cymbalist 7.5 %."""
    assert mockup.SHOW_MIN["dial"][1] >= .10 and mockup.SHOW_MIN["dancer"] >= (.05, .03)
    r = mockup.show_visibility(scene)
    assert not r["blocks"], mockup.show_visibility_text(r)
    assert not r["small"], mockup.show_visibility_text(r)


def test_the_show_check_can_fail(mockup, scene):
    """Negative controls for the check above: a synthetic prayer wheel on a sightline that is clear is reported, and the
    camera moved 40 m back along its view breaks the size rule."""
    w, _ = tl.frame(10, 45, 6.0, wheels=L.PRAYER_WHEELS_MAX, houses=L.HOUSES_MAX)
    cam = [w["Camera", a] for a in "xyz"]
    dial = (L.DIAL["x"], L.DIAL["y"], L.DIAL["z"])
    seg = [("the solo dance at :45", 10, 45, 6.0, 6.0)]
    assert not mockup.show_visibility(scene, segments=seg)["blocks"]          # clear without it
    m = [cam[i] + (dial[i] - cam[i]) * .5 for i in range(3)]
    fp = mockup.rect_xy(m[0] - .25, m[1] - .25, m[0] + .25, m[1] + .25)
    fake = {"poly": fp, "bb": mockup._bb(fp), "z0": m[2] - 1.0, "z1": m[2] + .72, "src": "synthetic prayer wheel"}
    hits = mockup.show_visibility(scene, extra=[fake], segments=seg)["blocks"]
    assert any(b[3] == "synthetic prayer wheel" and b[2] == "dial centre" for b in hits), hits
    assert not mockup.show_visibility(scene, segments=[("the solo dance at :45", 10, 45, 0.0, 12.0)])["small"]
    small = mockup.show_visibility(scene, back=40.0, segments=[("the solo dance at :45", 10, 45, 0.0, 12.0)])["small"]
    assert any(s.startswith("dial") for s in small) and any(s.startswith("Dancer0") for s in small), small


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
    """At rest unless a visible villager came within reach in the last WHEEL_TURN seconds; and the walk up the stair
    turns its wheels one after another. A turn is drawn by a turning drum on the wheel (timeline.wheel_state)."""
    turned = set()
    for sec4 in range(0, 3600 * 4, 3):
        sec = sec4 / 4
        shown, turning = tl.wheel_state(tl.frame(10, int(sec // 60), sec % 60, wheels=L.PRAYER_WHEELS_MAX))
        for i, a in turning.items():
            assert i in tl.WHEEL_PASSES and i in shown, (sec, i)
            if min(a, 1 - a) < 1e-9:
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
    stair = [i for i, wl in enumerate(L.WHEELS) if wl[5] == L.STAIR_RUN]
    assert len(set(stair) & turned) > .8 * len(stair), (len(set(stair) & turned), len(stair))
    assert all(i not in tl.WHEEL_PASSES for i, wl in enumerate(L.WHEELS) if wl[5] == "the courtyard front, outer row"
               and wl[0] > 1.5), "nobody walks past the camera-side row east of the stair head"


def test_the_stair_has_a_row_of_wheels_on_the_right_going_up():
    """The winding stair's drums face the route and turn for both villagers."""
    run = [(k, w) for k, w in enumerate(L.WHEELS) if w[5] == L.STAIR_RUN]
    slots = L.stair_wheel_slots()
    assert len(run) == len(slots) == L.STAIR_STEPS // 2
    for (k, wheel), slot in zip(run, slots):
        assert all(abs(a-b) < 1e-6 for a,b in zip(wheel[:5], slot))
        assert {term[0] for term in tl.WHEEL_PASSES.get(k, [])} == {"Villager0", "Villager1"}


def test_settings_switch_whole_sites_and_nothing_moves():
    for n in (0, 1, 3, 4, 14, 23, 24):
        cells = tl.frame(21, 40, 0, houses=n)[1]
        assert [tl.house_shown(cells, k) for k in range(24)] == [True] * n + [False] * (24 - n), n
        assert [tl.lit_shown(cells, k) for k in range(24)] == [True] * n + [False] * (24 - n), n
        # each house drawn once: whole blocks of four as one mesh, the rest on their own
        own = [k for k in range(24) if cells[L.HOUSE_CELL0 + k]]
        assert own == list(range(n - n % L.HOUSE_BLOCK, n)), (n, own)
        assert sum(cells[L.HOUSE_BLOCK_CELL0 + b] for b in range(6)) == n // L.HOUSE_BLOCK
        assert not any(cells[L.LIT_CELL0 + k] and cells[L.LIT_BLOCK_CELL0 + k // 4] for k in range(24))
    for cloud, (tr, op) in ((0, (1, 0)), (1, (0, 1))):
        cells = tl.frame(12, 7, 0, cloud=cloud)[1]
        assert (cells[L.CLOUD_TRANSLUCENT_CELL], cells[L.CLOUD_OPAQUE_CELL]) == (tr, op)


def test_wheels_switch_as_a_complete_arrangement():
    for enabled in (0, 1):
        w, cells = tl.frame(12, 7, 0, wheels=enabled)
        shown, turning = tl.wheel_state((w, cells))
        assert shown == (set(range(L.PRAYER_WHEELS_MAX)) if enabled else set())
        if not enabled:
            assert not turning
    assert set(tl.WHEEL_PASSES) == set(range(L.PRAYER_WHEELS_MAX))


def test_the_still_view_is_the_fitted_view():
    w = tl.frame(10, 7, 0, still=1)[0]
    assert math.dist([w["Camera", a] for a in "xyz"], L.STILL[:3]) < 1e-6
    assert math.dist([w["LookAt", a] for a in "xyz"], L.STILL[3:]) < 1e-6
