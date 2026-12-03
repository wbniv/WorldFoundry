"""The camera reference model (wflevels/advent_24_buildings/timeline.py): orbit, tour, steering and the release glide."""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402

DAY = tl.day_number(2026, 12, 12)
SOD = 64800.0                          # 18:00: second of the hour 0, so no tour pass at the start of an idle test... see below


def run(app, seconds, raw=0, sod=SOD):
    f = None
    for k in range(int(seconds * 60)):
        f = app.step(DAY, sod + k / 60, 1 / 60, raw)
    return f


def test_still_is_the_old_wide_shot_and_orbit_sweeps_thirty_degrees():
    assert tl.wide_cam(123.0, still=True) == (L.WIDE_EYE, L.WIDE_LOOK)
    xs = [tl.wide_cam(t * 0.5, mode=L.CAM_ORBIT)[0][0] for t in range(0, 144)]
    assert max(xs) == pytest.approx(L.ORBIT_R * math.sin(math.radians(30)), abs=0.1)
    assert min(xs) == pytest.approx(-max(xs), abs=0.1)
    eye, look = tl.wide_cam(18.0, mode=L.CAM_ORBIT)
    assert math.hypot(eye[0] - look[0], eye[1] - look[1]) == pytest.approx(L.ORBIT_R)       # a true orbit: constant distance


def test_drift_is_the_old_eight_metres_as_a_small_arc():
    xs = [tl.wide_cam(t * 0.25, mode=L.CAM_DRIFT)[0][0] for t in range(0, 121)]
    assert max(xs) == pytest.approx(L.DRIFT_X, abs=0.05) and min(xs) == pytest.approx(-L.DRIFT_X, abs=0.05)


def test_every_automatic_wide_path_keeps_all_buildings_on_screen():
    assert tl.wide_margin() < 1.0


def test_a_tap_does_not_steer_but_a_hold_does_and_clamps():
    a = App = tl.App()
    run(a, 0.1)
    run(a, 0.3, raw=L.BTN_RIGHT)                      # shorter than HOLD_START: no steering
    assert a.az == 0.0
    run(a, 3.0, raw=L.BTN_RIGHT)
    assert 0 < a.az <= L.STEER_AZ_MAX + 1e-6
    run(a, 20.0, raw=L.BTN_RIGHT)
    assert a.az == pytest.approx(L.STEER_AZ_MAX, abs=1e-6)
    run(a, 20.0, raw=L.BTN_UP)
    assert a.dist == pytest.approx(L.STEER_D_MIN, abs=1e-4)
    run(a, 20.0, raw=L.BTN_DOWN)
    assert a.dist == pytest.approx(L.STEER_D_MAX, abs=1e-4)


def test_the_camera_glides_back_four_seconds_after_release():
    a = tl.App(mode=L.CAM_ORBIT)
    run(a, 0.1)
    run(a, 2.0, raw=L.BTN_RIGHT)
    held = a.az
    run(a, 3.9)
    assert a.az == pytest.approx(held, abs=1e-6), 'it stays put for RETURN_DELAY'
    run(a, 12.0)
    assert a.az == 0.0 and a.dist == 0.0


def test_no_steering_when_the_control_setting_is_off():
    a = tl.App(control=0)
    run(a, 5.0, raw=L.BTN_LEFT)
    assert a.az == 0.0


def test_the_tour_starts_only_after_sixty_idle_seconds_and_eases_in():
    start = 3600.0 * 20                                # a pass window is the first 26 s of each 90 s from the top of the hour
    a = tl.App()
    ws = []
    for k in range(int(200 * 60)):
        a.step(DAY, start + k / 60, 1 / 60, 0)
        ws.append(a.tw)
    first = next(i for i, w in enumerate(ws) if w > 0)
    assert first / 60 >= L.APP_IDLE and first / 60 >= 90.0, 'the first pass window ends before 60 s of idle: the second one tours'
    assert max(ws) == 1.0 and any(0.0 < w < 1.0 for w in ws), 'eased in, not a jump'


def test_a_key_press_cancels_the_tour_smoothly():
    a = tl.App()
    for k in range(int(70 * 60)):
        a.step(DAY, 3600.0 * 20 + 60 + k / 60 - 70 + 70, 1 / 60, 0)
    before = a.tw
    a.step(DAY, 3600.0 * 20 + 130, 1 / 60, L.BTN_LEFT)
    assert a.tw <= before and a.tw >= before - 1 / 60 / L.TOUR_RAMP - 1e-6


def test_the_dream_tour_pass_blends_in_and_out_from_the_clock():
    w0 = tl.tour_pass(3600.0 * 5 + 0.0)[0]
    w_mid = tl.tour_pass(3600.0 * 5 + 13.0)[0]
    w_off = tl.tour_pass(3600.0 * 5 + 50.0)[0]
    assert w0 == 0.0 and w_mid == 1.0 and w_off == 0.0
    eye, _ = tl.wide_cam(3600.0 * 5 + 13.0)
    assert eye[2] == pytest.approx(L.TOUR_EYE_Z)       # at the middle of a pass the camera is down on the front shelf
