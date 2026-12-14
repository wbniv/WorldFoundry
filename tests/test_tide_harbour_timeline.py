"""Tide Harbour's model (wflevels/tide_harbour/timeline.py): the tide, the sun, the clock, the look, the options.

Plan: docs/plans/2026-11-21-tide-harbour-clock.md, Phase 2 and Verification 1. Pure Python, no engine.
"""
import datetime as dt
import math
import statistics
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

import level_modules  # noqa: E402
from test_tide_constants import PUBLISHED  # noqa: E402  (events read by eye from the department's printed 2026 table)

tl, parts = level_modules.load("tide_harbour", "timeline", "parts")

TODAY = tl.wall_day(dt.date(2026, 11, 21))

# Sunrise and sunset for Bangkok, as published by timeanddate.com ("Sunrise and sunset times in Bangkok",
# https://www.timeanddate.com/sun/thailand/bangkok?month=M&year=2026, read 2026-11-21), local time.
PUBLISHED_SUN = {
    (2026, 1, 1): ("06:41", "18:01"),
    (2026, 3, 20): ("06:22", "18:28"),
    (2026, 6, 21): ("05:51", "18:47"),
    (2026, 9, 22): ("06:07", "18:14"),
    (2026, 11, 21): ("06:20", "17:47"),
}


def minutes(hhmm: str) -> int:
    return int(hhmm[:2]) * 60 + int(hhmm[3:])


def test_wall_day_matches_the_engine():
    assert TODAY == 9821                      # E1's record: 2026-11-21 is WALL_DAY 9821
    assert tl.EPOCH_DAY == tl.wall_day(dt.date(2026, 1, 1))


def test_the_scene_is_a_pure_function_of_date_time_and_options():
    a = tl.scene(TODAY, 61234.5)
    tl.scene(TODAY + 3, 100.0, {"drift": 1})
    b = tl.scene(TODAY, 61234.5)
    assert a == b


def test_the_director_form_of_the_tide_sum_is_the_plain_sum():
    for k in range(200):
        day, sod = tl.EPOCH_DAY - 400 + 13 * k, (k * 7919.3) % 86400
        assert abs(tl.tide_split_m(day, sod) - tl.tide_m(day, sod)) < 1e-9


def test_the_tide_reproduces_the_departments_printed_table():
    errors = []
    for (y, m, d), hhmm, h in PUBLISHED:
        day = tl.wall_day(dt.date(y, m, d))
        errors.append(abs(tl.tide_m(day, int(hhmm[:2]) * 3600 + int(hhmm[2:]) * 60) - h))
    # the research document's validated error: about 5 cm median, about 22 cm at worst on an unseen year
    assert statistics.median(errors) < 0.08, errors
    assert max(errors) < 0.30, errors


def test_the_water_and_everything_afloat_ride_the_tide():
    for sod in (3600 * 3.0, 3600 * 11.5, 3600 * 20.25):
        sc = tl.scene(TODAY, sod)
        h = sc.tide
        assert sc.poses["gauge_pointer"].z == h
        mean = statistics.mean(sc.poses[f"bar_{k:02d}"].z for k in range(tl.N_BARS))
        assert abs(mean - h) < 0.30
        assert abs(sc.poses["raft"].z - h) < 0.05 and abs(sc.poses["boat_0"].z - h) < 0.1


def test_the_tide_is_evaluated_once_per_whole_second():
    assert tl.scene(TODAY, 4000.0).tide == tl.scene(TODAY, 4000.95).tide
    assert tl.scene(TODAY, 4000.0).tide != tl.scene(TODAY, 4001.0).tide


def test_sunrise_and_sunset_match_five_published_times():
    """D12: no tables; a formula, checked against five published times (rounded to the minute there)."""
    worst = 0.0
    for (y, m, d), (rise, sett) in PUBLISHED_SUN.items():
        r, s = tl.sunrise_sunset(tl.wall_day(dt.date(y, m, d)))
        worst = max(worst, abs(r - minutes(rise)), abs(s - minutes(sett)))
    assert worst < 2.5, worst


def test_the_sun_is_at_the_horizon_at_sunrise_and_sunset():
    r, s = tl.sunrise_sunset(TODAY)
    for minute in (r, s):
        alt = tl.sun(TODAY, minute * 60.0).alt_deg
        assert abs(alt - (90.0 - tl.SUNRISE_ZENITH_DEG)) < 0.05, alt
    assert tl.sun(TODAY, 12 * 3600.0).alt_deg > 50.0 and tl.sun(TODAY, 0.0).alt_deg < -60.0


def test_the_sun_sets_in_the_west_behind_the_far_bank():
    """The camera looks west (+y); the November sun sets south of west, so to the left of the frame's centre."""
    r, s = tl.sunrise_sunset(TODAY)
    sun = tl.sun(TODAY, s * 60.0)
    assert sun.west > 0.9 and sun.north < 0.0
    pose = tl.scene(TODAY, s * 60.0 - 300).poses["sun"]
    assert pose.y == tl.SUN_Y and pose.x < 0.0
    assert tl.scene(TODAY, 9 * 3600.0).visible[tl.VIS["sun"]] == 0           # morning: the sun is behind the camera


def test_the_hands_read_the_time():
    sod = 10 * 3600 + 8 * 60 + 22.0
    p = tl.scene(TODAY, sod).poses
    assert p["hand_h"].b == pytest.approx((10 + 8 / 60 + 22 / 3600) / 12)
    assert p["hand_m"].b == pytest.approx((8 + 22 / 60) / 60)
    assert p["hand_s"].b == pytest.approx(22 / 60)
    assert tl.scene(TODAY, 15 * 3600.0).poses["hand_h"].b == pytest.approx(0.25)        # three o'clock: a quarter turn


WRAPPING = ("cloud_", "bird_", "boat_3")


def test_nothing_jumps_between_frames_except_off_screen_wraps():
    """Every fast motion's period divides the hour, and every slow one the day, so the scene runs on across
    the hour and midnight. Clouds, birds and the long-tail wrap round, but only far off the screen's edge."""
    for day, sod in ((TODAY, 3599.99), (TODAY, 86399.99), (TODAY, 45000.0)):
        scene_a = tl.scene(day, sod)
        a = scene_a.poses
        nxt = (day + 1, 0.0) if sod >= 86399 else (day, sod + 1 / 60)
        scene_b = tl.scene(*nxt)
        b = scene_b.poses
        for name in a:
            dx = max(abs(u - v) for u, v in zip(a[name][:3], b[name][:3]))
            if name.startswith("paper_lantern_") and dx > 1.0:
                # The actor recycles only from far above the sky to below the
                # near foreground. Both ends of the jump are offscreen.
                assert max(a[name].z, b[name].z) >= 99.0
                assert min(a[name].z, b[name].z) <= -54.0
                continue
            if name.startswith(WRAPPING) and dx > 1.0:
                assert min(abs(a[name].x), abs(b[name].x)) > 60.0, (name, a[name], b[name])
                continue
            if name == "sun" or name.startswith("moon_"):
                continue
            assert dx < 0.6, (name, sod, a[name], b[name])


def test_paper_lanterns_stay_enabled_until_they_float_out_of_view():
    period = tl.PAPER_LANTERN_PERIODS[1]
    base = 21 * 3600
    vis = tl.VIS["paper_lantern_0"]
    for phase in (0.0, 0.03, 0.5, 0.95, 0.999):
        frame = tl.scene(TODAY, base + phase * period)
        assert frame.visible[vis] == 1, phase
    first = tl.scene(TODAY, base).poses["paper_lantern_0"]
    last = tl.scene(TODAY, base + 0.999 * period).poses["paper_lantern_0"]
    assert first.y == -10.0 and first.z == -55.0
    assert last.y == 80.0 and last.z == 100.0
    for drift in (0, 1):
        for panel in (0, 1):
            options = {"drift": drift, "panel": panel}
            frames = [tl.scene(TODAY, base + phase * period, options) for phase in (0.0, 0.999)]
            screen_y = []
            for frame in frames:
                poses = frame.poses
                camera = tl.pn.frame_from(poses["cs_wide"], poses["LookAt"])
                screen_y.append(tl.pn.project(camera, tuple(poses["paper_lantern_0"][:3]))[1])
            assert screen_y[0] > 740 and screen_y[1] < -20, (options, screen_y)


def test_every_actor_stays_inside_the_room():
    x0, y0, z0, x1, y1, z1 = tl.ROOM
    for k in range(0, 24 * 12):
        for day in (TODAY, tl.wall_day(dt.date(2026, 6, 21))):
            for name, p in tl.scene(day, k * 300.0 + 0.5).poses.items():
                assert x0 < p.x < x1 and y0 < p.y < y1 and z0 < p.z < z1, (name, k, p)


def test_by_day_the_look_is_the_authored_colours_so_nothing_is_re_coloured():
    """Above LOOK_TOP the director's colours equal the level's own, so the engine keeps every mesh baked by day."""
    sc = tl.scene(TODAY, 11 * 3600.0)
    assert sc.q == tl.LOOK_TOP
    for (name, slot), rgb in sc.colours.items():
        # Blender adds the panel drum glyphs after pure-Python mesh creation.
        key = "p_text" if name.startswith("panel_drum_") else parts.recolour_keys(name)[slot]
        assert rgb == tuple(tl.byte(v) for v in parts.day_colour(key)), (name, slot)


def test_at_night_windows_and_lanterns_are_lit_and_the_rest_is_dark():
    sc = tl.scene(TODAY, 22 * 3600.0)
    assert sc.q == tl.LOOK_BOTTOM
    window = sc.colours[("houses", 2)]
    wall = sc.colours[("houses", 0)]
    assert min(window[:2]) > 180 and max(wall) < 110, (window, wall)
    assert sc.colours[("lantern_0", 0)][0] > 200
    assert max(sc.colours[("sky_5", 0)]) < 40
    assert sc.visible[tl.VIS["moon"]] == 1 and sc.visible[tl.VIS["birds"]] == 0


def test_the_options_change_only_what_they_name():
    sod = 15 * 3600 + 150.0                        # mid drift swing
    base = tl.scene(TODAY, sod)
    off = tl.scene(TODAY, sod, {"drift": 1})
    pn = tl.pn                                      # the panel is in, at the right: the camera is pulled back and shifted for it
    left, vis = pn.slide(sod)
    assert (left, vis) == (False, 1.0)
    dist = tl.CAMERA_R / pn.harbour_scale(vis)
    lx = tl.LOOK_AT[0] + pn.camera_shift_m(left, vis, dist)
    assert off.poses["cs_wide"] == tl.Pose(lx, tl.LOOK_AT[1] - dist, tl.CAMERA_Z)
    assert base.poses["cs_wide"] != off.poses["cs_wide"]
    follows_camera = lambda k: k == "cs_wide" or k.startswith("panel_")        # the panel is posed from the camera's frame
    assert {k: v for k, v in off.poses.items() if not follows_camera(k)} == {k: v for k, v in base.poses.items() if not follows_camera(k)}
    thai = tl.scene(TODAY, sod, {"numerals": 1}).visible
    none = tl.scene(TODAY, sod, {"numerals": 2}).visible
    # Roman is the default (Will, 2026-11-21, reversing Q2): cell 705 is the Thai numerals, 706 the Roman
    assert (base.visible[705], base.visible[706]) == (0, 1) and (thai[705], thai[706]) == (1, 0) and (none[705], none[706]) == (0, 0)
    assert tl.scene(TODAY, sod, {"gauge": 1}).visible[tl.VIS["gauge"]] == 0 and base.visible[tl.VIS["gauge"]] == 1
    life = tl.scene(TODAY, sod, {"life": 1}).visible
    assert life[tl.VIS["boats"]] == 0 and life[tl.VIS["birds"]] == 0 and base.visible[tl.VIS["boats"]] == 1
    assert base.visible[tl.VIS["birds"]] == 1


def test_the_river_panel_setting_off_hides_the_panel_and_gives_the_harbour_the_whole_screen():
    sod = 15 * 3600 + 150.0                        # the panel is fully on screen at the right with the setting On
    on, off = tl.scene(TODAY, sod), tl.scene(TODAY, sod, {"panel": 1})
    assert on.visible[tl.VIS["panel"]] == 1 and off.visible[tl.VIS["panel"]] == 0
    assert off.visible[tl.VIS["arrow_up"]] == 0 and off.visible[tl.VIS["arrow_dn"]] == 0          # the arrows follow the panel
    assert on.visible[tl.VIS["arrow_up"]] + on.visible[tl.VIS["arrow_dn"]] == 1
    drift = tl.DRIFT_DEG / 360.0 * tl.sin_rev(sod / tl.DRIFT_PERIOD)
    assert off.poses["cs_wide"] == tl.Pose(tl.LOOK_AT[0] + tl.CAMERA_R * tl.sin_rev(drift),
                                           tl.LOOK_AT[1] - tl.CAMERA_R * tl.cos_rev(drift), tl.CAMERA_Z)   # no pull-back, no shift
    assert on.poses["cs_wide"] != off.poses["cs_wide"]
    assert parts.visibility_group("panel_map") == "panel" and parts.visibility_group("panel_drum_0_h10") == "panel"
    assert parts.visibility_group("panel_arrow_up") == "arrow_up"


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _angle_deg(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b))))))


@pytest.mark.parametrize("opt", [{}, {"panel": 1}, {"drift": 1}], ids=["panel on", "panel off", "no drift"])
@pytest.mark.parametrize("hh", [15.0, 16.0, 17.0, 17.5, 17.7])
def test_the_sun_is_on_its_true_bearing_as_the_camera_the_shot_really_has_sees_it(hh, opt):
    """The disc is about 150 m away, so a ray from a fixed reference camera puts it 3 to 8 degrees off once the river panel
    pulls the camera back and sideways (found with the panel on, 2026-11-22). The ray starts at the camera's own position."""
    sod = hh * 3600.0 + 300.0
    sc = tl.scene(TODAY, sod, opt)
    if not sc.visible[tl.VIS["sun"]]:
        pytest.skip("the sun is out of frame at this time")
    cam, disc, s = sc.poses["cs_wide"], sc.poses["sun"], sc.sun
    seen = _unit((disc.x - cam.x, disc.y - cam.y, disc.z - cam.z))
    assert _angle_deg(seen, (s.north, s.west, s.up)) < 1e-6


def test_the_old_reference_camera_placement_was_off_with_the_panel_on():
    """The measurement behind the fix: placing the sun from CAMERA_REF, as the level did, is several degrees off at sunset."""
    sod = 17.5 * 3600.0 + 300.0
    sc = tl.scene(TODAY, sod)
    s, cam = sc.sun, sc.poses["cs_wide"]
    k = (tl.SUN_Y - tl.CAMERA_REF[1]) / s.west
    old = (tl.CAMERA_REF[0] + s.north * k - cam.x, tl.SUN_Y - cam.y, tl.CAMERA_REF[2] + s.up * k - cam.z)
    assert _angle_deg(_unit(old), (s.north, s.west, s.up)) > 3.0
