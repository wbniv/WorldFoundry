"""The Triple-axis Tourbillon's starry sky: the star plan in Python and the director in the shipped zForth VM.

Plan docs/plans/2026-12-24-tourbillon-starry-sky.md, verification steps 1 and 2.
"""
import ast
import importlib.util
import math
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/triple_axis_tourbillon"
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(LEVEL))


def load(name):
    spec = importlib.util.spec_from_file_location("tourbillon_" + name, LEVEL / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sky = load("sky")


def test_bright_stars_fill_24_groups_in_four_bands():
    stars = sky.bright_stars()
    assert len(stars) == 240
    assert sum(s["four"] for s in stars) == 30
    for group in range(24):
        mine = [s for s in stars if s["group"] == group]
        low, high = sky.BANDS[sky.group_band(group)]
        assert len(mine) == 10
        assert all(low <= abs(s["el"]) <= high for s in mine), group
    for band in range(4):
        assert len({s["group"] for s in stars if s["band"] == band}) == 6


def test_every_group_and_the_faint_stars_go_right_round_the_sky():
    stars = sky.bright_stars()
    for band in range(4):
        for quarter in range(4):
            here = [s for s in stars if s["band"] == band and -180 + 90 * quarter <= s["az"] < -90 + 90 * quarter]
            assert len(here) >= 10, (band, quarter, len(here))
    faint = sky.faint_stars()
    assert len(faint) == 1600
    assert {s["tone"] for s in faint} == {0, 1}
    assert any(s["el"] > 60 for s in faint) and any(s["el"] < -60 for s in faint)
    # the Milky Way has more stars than a strip of the same width elsewhere would
    near = sum(abs(sky.milky_distance(sky.direction(s["az"], s["el"]))) < .15 for s in faint)
    assert near > 600


def test_the_same_seed_gives_the_same_sky():
    again = load("sky")
    assert again.bright_stars() == sky.bright_stars()
    assert again.faint_stars() == sky.faint_stars()
    assert again.group_waves() == sky.group_waves()


def test_twinkle_wraps_with_the_hour_and_stays_in_range():
    waves = sky.group_waves()
    cycles = [n for group in waves for n, _ in group]
    assert len(set(cycles)) == 72
    assert all(isinstance(n, int) and 720 <= n < 1800 for n in cycles)      # 3600 / n seconds: 2 s to 5 s
    for group in range(24):
        assert math.isclose(sky.group_opacity(group, 0, 1), sky.group_opacity(group, 3600, 1), abs_tol=1e-9)
        assert sky.group_opacity(group, 1234.5, 0) == sky.MEAN
        for tenth in range(0, 36000, 7):
            for strength in (1, 2):
                assert 0 <= sky.group_opacity(group, tenth / 10, strength) <= 1


def test_low_stars_twinkle_more_and_about_as_much_as_measured():
    def rms(group):
        values = [sky.group_opacity(group, i * .37, 1) for i in range(4000)]
        mean = sum(values) / len(values)
        return math.sqrt(sum((v - mean) ** 2 for v in values) / len(values)) / mean
    by_band = [sum(rms(b * 6 + k) for k in range(6)) / 6 for b in range(4)]
    for got, want in zip(by_band, sky.BAND_RMS):
        assert abs(got - want) < .02, by_band
    assert by_band[0] > by_band[2] > by_band[3]


def test_a_shooting_star_every_40_to_80_seconds_each_under_a_second():
    starts = [hour * 3600 + minute * 60 + sky.shooting_event(hour, minute)["start"] for hour in range(24) for minute in range(60)]
    gaps = {b - a for a, b in zip(starts, starts[1:] + [starts[0] + 86400])}
    assert min(gaps) >= 40 and max(gaps) <= 80 and len(gaps) > 5
    for hour, minute in ((0, 0), (10, 8), (23, 59)):
        start = sky.shooting_event(hour, minute)["start"]
        assert sky.shooting_state(hour, minute, start - .01, 0) is None
        assert sky.shooting_state(hour, minute, start + sky.SHOOT_SECONDS + .01, 0) is None
        first, last = (sky.shooting_state(hour, minute, start + u * sky.SHOOT_SECONDS, 0) for u in (.05, .95))
        assert last["el"] < first["el"]                                     # it falls
        assert abs(last["az"]) > abs(first["az"])                           # and moves away from the clock


def test_the_streak_turns_from_plus_x():
    a, b, c = sky.streak_turn(0, 0, 0)
    assert (a, b, c) == (0, 0, .25)                                          # looking +Y
    (face,) = sky.streak()
    assert len(face) == 4 and all(p[0] == sky.R_SHOOT for p in face)
    assert max(p[1] for p in face) > 10                                      # the tail


def test_textures_are_never_black_and_day_is_lighter_than_night():
    np = pytest.importorskip("numpy")
    night = sky.night_texture()
    assert night.shape == (256, 512, 3) and night[..., 2].min() >= 9
    day, warm = sky.gradient_texture(sky.DAY_STOPS), sky.gradient_texture(sky.WARM_STOPS)
    assert day.shape == warm.shape == (64, 16, 3)
    assert day.mean() > 2.5 * night.mean()
    assert np.abs(night[:, 0].astype(int) - night[:, -1].astype(int)).max() < 24      # no seam


# --- The director in the shipped zForth VM -------------------------------------------------------------------------

SCRIPT = re.compile(r'''\{ 'STR' \{ 'NAME' "Script" \} \{ 'STR' ("(?:\\.|[^"\\])*") \} \}''')


def director():
    (script,) = SCRIPT.findall((LEVEL / "triple_axis_tourbillon.lev").read_text())
    return ast.literal_eval(script)


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    """The built level's director running in the shipped zForth VM."""
    if shutil.which("cc") is None or shutil.which("c++") is None:
        pytest.skip("needs the zForth VM's C and C++ compilers")
    import json
    import test_clocks_settings_forth as clocks
    import verify_minute_machine_forth as vm
    level = "triple_axis_tourbillon"
    script = director()
    constants = sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", script)))
    tmp = tmp_path_factory.mktemp("sky-vm")
    ids, indices = vm.build_with(tmp, clocks.host_source("tb-tick"), constants, clocks.Generator(level))
    # the settings object and field numbers as the director reads them
    actor = int(re.search(r": sk-mode (\d+) ", script).group(1))
    fields = {name: int(re.search(rf": {word} {actor} (\d+) property@", script).group(1))
              for name, word in (("Sky", "sk-mode"), ("Twinkle", "sk-twinkle"), ("Shooting stars", "sk-shooting"),
                                 ("Time of day", "tb-tod"))}
    fields["Camera drift"] = int(re.search(r": sk-yaw \d+ (\d+) property@", script).group(1))
    host = clocks.Clock(tmp, ids)
    yield host, indices, actor, fields
    host.close()


def run(world, clock, **settings):
    """One frame at (hour, minute, second). Returns ({mailbox: value}, {(actor, mailbox): value})."""
    host, _, actor, fields = world
    host.clear()
    for name, value in settings.items():
        host.setting(actor, fields[name], value)
    status, dsp, rsp, writes = host.frame(clock[0] * 3600 + clock[1] * 60 + clock[2])
    assert (status, dsp, rsp) == (0, 0, 0), (clock, settings)
    globals_ = {mailbox: value for (a, mailbox), value in writes.items() if a < 0}
    return globals_, {key: value for key, value in writes.items() if key[0] >= 0}


def test_vm_group_opacities_match_python(world):
    indices = world[1]
    names = {f"StarGroup{g:02d}": g for g in range(24)}
    # 3048-3051 are light colours and opacity
    for clock in ((0, 0, 0.0), (5, 59, 59.0), (12, 0, 0.0), (17, 59, 59.0), (23, 59, 59.5), (7, 30, 12.25), (7, 2, 3.75)):
        for twinkle in (0, 1, 2):
            _, actors = run(world, clock, Twinkle=twinkle)
            second = clock[1] * 60 + clock[2]
            for name, group in names.items():
                got = actors[(indices[name], 3051)]
                assert abs(got - sky.group_opacity(group, second, twinkle)) < .004, (clock, twinkle, name, got)


def test_vm_sky_setting_shows_the_right_pieces(world):
    indices = world[1]
    cells = sky.CELLS
    shown = lambda g: {name for name, cell in cells.items() if g.get(cell, 0) != 0 and name != "shoot"}
    for hour in (0, 6, 12, 18):
        assert shown(run(world, (hour, 0, 0), Sky=0)[0]) == {"night", "stars"}
        assert shown(run(world, (hour, 0, 0), Sky=2)[0]) == set()
    assert shown(run(world, (0, 0, 0), Sky=1)[0]) == {"night", "stars"}
    assert shown(run(world, (12, 0, 0), Sky=1)[0]) == {"day"}
    dusk, actors = run(world, (18, 0, 0), Sky=1)
    assert shown(dusk) == {"night", "day", "warm", "stars"}
    assert abs(actors[(indices["SkyDay"], 3051)] - .5) < .01
    assert abs(actors[(indices["SkyWarm"], 3051)] - sky.WARM_OPACITY) < .01
    assert abs(actors[(indices["FaintStars"], 3051)] - .5) < .01
    # the existing Time of day setting drives it: Day at midnight, Night at noon
    assert shown(run(world, (0, 0, 0), **{"Sky": 1, "Time of day": 2})[0]) == {"day"}
    assert shown(run(world, (12, 0, 0), **{"Sky": 1, "Time of day": 4})[0]) == {"night", "stars"}


def test_vm_a_clock_jump_back_gives_the_same_frame(world):
    first = run(world, (3, 20, 9.5))
    run(world, (19, 45, 44.0))
    assert run(world, (3, 20, 9.5)) == first


def test_vm_shooting_star_matches_python(world):
    name = world[1]["ShootingStar"]
    model = load("model")

    def check(clock, yaw, **settings):
        hour, minute, second = clock
        globals_, actors = run(world, clock, **settings)
        state = sky.shooting_state(hour, minute, second, yaw)
        assert globals_[sky.CELLS["shoot"]] != 0
        for mailbox, want in zip((3012, 3013, 3014), sky.streak_turn(state["az"], state["el"], state["turn"])):
            got = actors[(name, mailbox)]
            assert abs((got - want + .5) % 1 - .5) < .001, (clock, mailbox, got, want)
        assert abs(actors[(name, 3051)] - state["opacity"]) < .01

    for hour, minute in ((0, 0), (9, 41), (13, 7), (22, 58)):
        event = sky.shooting_event(hour, minute)
        x, y, _, lx, ly, _ = model.camera_pose(event["start"])
        yaw = math.degrees(math.atan2(ly - y, lx - x)) - 90
        for u in (.1, .5, .9):
            check((hour, minute, event["start"] + u * sky.SHOOT_SECONDS), yaw)
        for second, settings in ((event["start"] - .5, {}), (event["start"] + 1.5, {}),
                                 (event["start"] + .4, {"Shooting stars": 0}), (event["start"] + .4, {"Sky": 2})):
            assert run(world, (hour, minute, second), **settings)[0][sky.CELLS["shoot"]] == 0, (second, settings)
    # with the camera held still the heading is 0, whatever its route would have been
    check((9, 41, sky.shooting_event(9, 41)["start"] + .4), 0, **{"Camera drift": 1})
