"""Yule Lads' Cove: the reference model's own checks, the director in the real zForth VM, the plan's layout checks
and the exported level's actor map.

Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md (Build gates 2 and 3, Acceptance 3; HOWTO T1 to T4). The VM
comparison is tests/verify_iceland_cuckoo_village_forth.py; the Journey clearance runs at build time
(wflevels/iceland_cuckoo_village/clearance.py, inside the Blender export) and here against the pure-Python scene.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland_cuckoo_village.py
"""
import math
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

LEVEL = ROOT / "wflevels/iceland_cuckoo_village"


def test_the_plan_layout_still_holds_together():
    L = level_modules.load("iceland_cuckoo_village", "layout")
    assert L.P.checks() == [], "the plan's own numbers"
    assert L.checks() == [], "the level's houses (three sheds moved seaward in the grey-box)"


def test_house_sites_and_front_doors_are_clear():
    L = level_modules.load("iceland_cuckoo_village", "layout")
    assert L.site_obstructions() == []


def test_the_stream_runs_past_every_house_and_the_bank():
    """Will, 2026-12-17: "river runs thru houses". The houses had moved and nothing checked the water against them."""
    L = level_modules.load("iceland_cuckoo_village", "layout")
    assert not [p for p in L.site_obstructions() if "stream" in p]
    good = L.STREAM
    L.STREAM = [(20.2, 18.8), (19.6, 9.0), (20.0, 5.5), (21.8, 2.0), (22.2, -2.0), (21.9, -6.0), (21.2, -9.0)]
    try:
        found = L.site_obstructions()
    finally:
        L.STREAM = good
    assert "the stream runs through house 8" in found and "the stream runs through house 13" in found


def test_the_stream_lies_on_the_drawn_ground():
    S = level_modules.load("iceland_cuckoo_village", "layout", "scene")[1]
    s = S.Scene()
    S.ground(s)
    land, water = s.models["Ground"][0], s.models["Water"][0]
    heights = []
    for face in water.faces[2:]:                                  # after the waterfall and its pool: the stream's steps
        a, b, c, d = (water.vertices[i] for i in face)
        for u in (0.0, 0.25, 0.5, 0.75, 1.0):
            for v in (0.0, 0.25, 0.5, 0.75, 1.0):
                x, y, z = ((1 - v) * ((1 - u) * a[i] + u * b[i]) + v * ((1 - u) * d[i] + u * c[i]) for i in range(3))
                heights.append(z - S.surface_z(land, x, y))
    assert len(heights) > 1000
    assert min(heights) > 0.02, "the land shows through the water"
    assert max(heights) < 0.25, "the water hangs in the air"


def test_the_reference_model_checks_itself():
    tl = level_modules.load("iceland_cuckoo_village", "layout", "timeline")[1]
    tl.selftest()


def test_the_director_matches_the_reference_model_in_the_real_vm():
    import verify_iceland_cuckoo_village_forth as v
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad, here = v.run(Path(tmp))
    assert not bad, "\n".join(bad[:20])
    assert count > 4000
    assert here < 64 * 1024, f"the director takes {here} bytes of the 128 KB zForth dictionary"


def test_houses_show_the_first_n_sites_and_their_lights_follow():
    L, tl = level_modules.load("iceland_cuckoo_village", "layout", "timeline")
    for houses in range(L.MAX_HOUSES + 1):
        _, cells = tl.frame(21, 0, 0.0, houses=houses)               # night: every shown house is lit
        shown = [cells[L.HOUSE_CELL0 + i] for i in range(L.MAX_HOUSES)]
        lit = [cells[L.LIT_CELL0 + i] for i in range(L.MAX_HOUSES)]
        assert shown == [1] * houses + [0] * (L.MAX_HOUSES - houses)
        assert lit == shown
    _, cells = tl.frame(21, 0, 0.0, lights=0)
    assert not any(cells[L.LIT_CELL0 + i] for i in range(L.MAX_HOUSES))
    _, cells = tl.frame(12, 0, 30.0)
    assert not any(cells[L.LIT_CELL0 + i] for i in range(L.MAX_HOUSES)), "no lit windows at noon"


def test_the_settings_dawn_and_dusk_are_different_pictures():
    """Both once showed the middle of a fade (06:00 and 18:00), which is one and the same sky."""
    L, tl = level_modules.load("iceland_cuckoo_village", "layout", "timeline")
    (dawn, dawn_cells), (dusk, dusk_cells) = (tl.frame(14, 30, 0, still=1, time_of_day=mode)[:2] for mode in (1, 3))
    assert dawn["IcelandSkyDay", 3051] - dusk["IcelandSkyDay", 3051] > 0.4
    lit = [sum(cells[L.LIT_CELL0 + i] for i in range(L.DEFAULT_HOUSES)) for cells in (dawn_cells, dusk_cells)]
    assert lit[0] < lit[1], lit


def test_smoke_settings_change_wind_and_wisp():
    L, tl = level_modules.load("iceland_cuckoo_village", "layout", "timeline")
    i = L.SMOKES[0]
    name = f"Smoke{i + 1:02}"
    x, y, z = L.chimney(i)
    steady = tl.frame(10, 1, 15, wind=0, smoke_drift=0, smoke_rise=0, smoke_opacity=0)[0]
    assert (steady[name, 'x'], steady[name, 'y'], steady[name, 'z']) == (x, y, z)
    assert steady[name, 3051] == 0
    turning = tl.frame(10, 1, 15, wind=1)[0]
    fixed = tl.frame(10, 1, 15, wind=0)[0]
    assert abs(turning[name, 'y'] - y) > .1
    assert abs(fixed[name, 'y'] - y) < 1e-9


def test_no_smoke_stands_still_at_a_chimney():
    """Will, 2026-12-17: "there's always a smoke puff stuck on many(all?) houses in lads cove": a fixed wisp stood on every
    chimney. Every smoke model must rise and fade out, and between them a chimney is never without smoke."""
    L, scene, tl = level_modules.load("iceland_cuckoo_village", "layout", "scene", "timeline")
    frames = [tl.frame(10, 1, 10 + k * .25)[0] for k in range(37)]          # one 9 s smoke cycle
    models = [m for m in scene.build().models if m.startswith("Smoke")]
    assert len(models) == len(L.SMOKES) * len(L.WISPS)
    for name in models:
        heights = [f[name, "z"] for f in frames]
        assert max(heights) - min(heights) > 2, name
        assert min(f[name, 3051] for f in frames) < .01, name
    for i in L.SMOKES:
        assert min(max(f[f"{w}{i + 1:02}", 3051] for w, _ in L.WISPS) for f in frames) > .2, i


def test_effect_controls_are_bound_to_the_correct_models():
    L, scene = level_modules.load("iceland_cuckoo_village", "layout", "scene")
    models = scene.build().models
    for i in L.SMOKES:
        for wisp, _ in L.WISPS:
            assert models[f"{wisp}{i + 1:02}"][2] == L.SMOKE_CELL0 + i
    for i in range(L.WAVES_N):
        assert models[f"Wave{i}"][2] == L.SURF_CELL
    assert models["FallStreaks"][2] == L.FALL_CELL
    for i in range(len(L.GRASS)):
        assert models[f"Grass{i}"][2] == L.GRASS_CELL
    for i in range(L.LEDGE_BIRDS):
        assert models[f"LedgePuffin{i}"][2] == L.BIRDS_CELL
    assert models["YuleShoe"][2] == L.YULE_SHOE_CELL


def test_the_journey_clears_the_scene_and_the_front_view_sees_the_show():
    """The same gate generate.py runs inside Blender, here on the pure-Python scene (all 24 houses)."""
    scene, clearance = level_modules.load("iceland_cuckoo_village", "scene", "clearance")
    report = clearance.check(scene.build().models)
    assert report["eye_min"] >= clearance.EYE_CLEAR


def test_the_exported_actor_map_names_every_actor_the_director_writes():
    D = level_modules.load("iceland_cuckoo_village", "layout", "timeline", "forth", "director")[3]
    data = json.loads((LEVEL / "actor-map.json").read_text())
    missing = [n for n in D.ACTORS if n not in data["indices"]]
    assert not missing
    L = level_modules.load("iceland_cuckoo_village", "layout")
    for i in range(L.MAX_HOUSES):
        assert f"House{i + 1:02}" in data["indices"] and f"Lit{i + 1:02}" in data["indices"]


def test_the_dial_says_which_half_of_the_day_it_is():
    """Roman stays on one ring; runes and Arabic switch at noon, with all other rings hidden."""
    L, tl, N = level_modules.load("iceland_cuckoo_village", "layout", "timeline", "numerals")
    rings = list(N.ring_cells(0, 0, L.DIAL_CELLS))
    for numerals, style in enumerate(N.STYLES):
        style_cells = L.DIAL_CELLS[style]
        for hour in range(24):
            cells = tl.frame(hour, 30, 0.0, numerals=numerals)[1]
            assert {c: cells[c] for c in rings} == N.ring_cells(hour, numerals, L.DIAL_CELLS)
            if style == "roman":
                assert cells[style_cells] == 1
            assert sum(cells[c] for c in rings) == 1, (style, hour)
        if style != "roman":
            am, pm = style_cells
            assert tl.frame(11, 59, 59.99, numerals=numerals)[1][am] == 1 and tl.frame(12, 0, 0.0, numerals=numerals)[1][pm] == 1
    am, pm = L.DIAL_CELLS["runes"]
    assert tl.frame(9, 0, 0.0)[1][am] == 1 and tl.frame(21, 0, 0.0)[1][pm] == 1, "Runes is the default"
    data = json.loads((LEVEL / "actor-map.json").read_text())
    assert {"DialAM", "DialPM", "RunesAM", "RunesPM", "Roman", "IcelandSkyNight", "IcelandSkyDay",
            "IcelandSkyWarm"} <= set(data["indices"])


def test_every_lad_has_a_grass_roof_and_the_houses_show_over_them():
    """Will, 2026-12-17: "the lads' coves are missing their little grass roofs. after you add them, you'll have to raise the
    buildings behind them". Bay 7 is the doorway under the clock's gable and has none, as in the concept art."""
    L, scene, clearance = level_modules.load("iceland_cuckoo_village", "layout", "scene", "clearance")
    assert [k + 1 for k, apex in enumerate(L.BAY_APEX) if apex is None] == [7]
    models = scene.build().models
    bank = models["Bank"][0]
    turf = [bank.vertices[i] for face, colour in zip(bank.faces, bank.colors) if colour == "turf" for i in face]
    for b, apex in zip(L.BAYS, L.BAY_APEX):
        if apex:
            assert max(z for x, y, z in turf if math.hypot(x - b["x"], y - b["y"]) < 1.5) > apex, b["n"]
    world = clearance.World({"Bank": models["Bank"]})                    # only the bays and their roofs
    eye = L.FRONT[:3]
    for x, y, w, d, h, deg, kind in L.HOUSES[:L.DEFAULT_HOUSES]:
        a = math.radians(deg)
        door = (x + d / 2 * math.sin(a), y - d / 2 * math.cos(a), L.ground_z(x, y) + 0.5)
        ray = [q - p for p, q in zip(eye, door)]
        length = math.sqrt(sum(c * c for c in ray))
        assert not world.hit(eye, [c / length for c in ray], length), (x, y, kind)
