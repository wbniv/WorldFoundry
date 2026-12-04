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


def test_a_touch_drag_steers_at_once_and_a_spread_dollies():
    a = tl.App()
    run(a, 0.1)
    run(a, 0.1, raw=L.BTN_TURN_R)                     # a tenth of a second: a D-pad key would still be waiting out HOLD_START
    assert a.az > 0, 'touch skips the wait'
    b = tl.App()
    run(b, 0.1)
    run(b, 0.1, raw=L.BTN_RIGHT)
    assert b.az == 0.0
    run(a, 5.0, raw=L.BTN_IN)
    assert a.dist < 0, 'a spread dollies in, like Up'
    run(a, 20.0, raw=L.BTN_OUT)
    assert a.dist == pytest.approx(L.STEER_D_MAX, abs=1e-4)


def test_a_touch_turn_is_six_times_as_fast_as_a_held_key_once_eased_in():
    key, touch = tl.App(), tl.App()
    run(key, 0.1)
    run(touch, 0.1)
    run(key, 1.3, raw=L.BTN_RIGHT)                    # past HOLD_START + HOLD_RAMP: fully eased in
    run(touch, 0.3, raw=L.BTN_TURN_R)                 # past TOUCH_EASE, and well short of the +-40 degree stop
    a0, b0 = key.az, touch.az
    run(key, 0.1, raw=L.BTN_RIGHT, sod=SOD + 1.5)
    run(touch, 0.1, raw=L.BTN_TURN_R, sod=SOD + 0.7)
    assert (touch.az - b0) == pytest.approx((key.az - a0) * L.TOUCH_AZ_GAIN, rel=1e-3)
    assert 0 < touch.az < L.STEER_AZ_MAX
    # and a short drag already turns the camera a visible way: 0.3 s of touch is over ten degrees
    assert touch.az * 360 > 10


def test_a_touch_dolly_is_three_times_as_fast_as_a_held_key_once_eased_in():
    key, touch = tl.App(), tl.App()
    run(key, 0.1)
    run(touch, 0.1)
    run(key, 1.3, raw=L.BTN_DOWN)
    run(touch, 0.25, raw=L.BTN_OUT)                   # short of the 12 m stop
    a0, b0 = key.dist, touch.dist
    run(key, 0.1, raw=L.BTN_DOWN, sod=SOD + 1.5)
    run(touch, 0.1, raw=L.BTN_OUT, sod=SOD + 0.7)
    assert (touch.dist - b0) == pytest.approx((key.dist - a0) * L.TOUCH_GAIN, rel=1e-3)


def test_a_touch_steer_never_moves_the_door_focus_or_opens_a_door():
    a = tl.App()
    run(a, 0.1)
    focus = a.focus
    for raw in (L.BTN_TURN_L, 0, L.BTN_TURN_R, 0, L.BTN_IN, 0, L.BTN_OUT, 0):
        run(a, 0.05, raw=raw)
    assert a.focus == focus and a.phase == L.PH_WIDE


def test_a_touch_drag_to_the_right_moves_the_eye_left_so_the_scene_follows_the_finger():
    # BTN_TURN_L is what the host sends for a finger dragged to the right (level_gestures.h)
    a = tl.App(mode=L.CAM_STILL)
    run(a, 0.1)
    f = run(a, 2.0, raw=L.BTN_TURN_L, sod=SOD + 0.1)
    assert f.eye[0] < -1.0, 'the camera moved left, so the scene moved right on screen'
    f = run(tl.App(mode=L.CAM_STILL), 0.1)
    g = run(a, 8.0, raw=L.BTN_TURN_R, sod=SOD + 2.1)
    assert g.eye[0] > 1.0


def test_touch_steering_is_off_when_the_control_setting_is_off():
    a = tl.App(control=0)
    run(a, 3.0, raw=L.BTN_TURN_L | L.BTN_IN)
    assert a.az == 0.0 and a.dist == 0.0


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


def test_the_close_up_arcs_and_pushes_in_and_joins_the_fly_in_and_fly_out_without_a_jump():
    start, _ = tl.close_cam(12, 0.0)
    end, _ = tl.close_cam(12, L.T_ARC)
    mid, _ = tl.close_cam(12, L.T_ARC / 2)
    c = L.plaque_centre(12)
    dist = lambda e: math.hypot(e[0] - c[0], e[1] - c[1])
    assert dist(end) == pytest.approx(dist(start) * (1 - L.CLOSE_PUSH), rel=1e-6)           # the push-in
    assert dist(mid) == pytest.approx(dist(start) * (1 - L.CLOSE_PUSH / 2), rel=1e-6)
    ang = lambda e: math.degrees(math.atan2(e[0] - c[0], -(e[1] - c[1])))
    assert ang(end) - ang(start) == pytest.approx(2 * L.CLOSE_ARC_DEG, abs=1e-6)             # the swing, +-12 degrees
    assert tl.close_cam(12, 0.0, arc=0.0)[0] == tuple(c[i] + L.CLOSE_OFFSET[i] for i in range(3))   # Still: the old fixed shot
    # eased: no speed at either end, so it joins the fly-in and the fly-out smoothly
    step = lambda t: math.dist(tl.close_cam(12, t)[0], tl.close_cam(12, t + 0.01)[0])
    assert step(0.0) < step(L.T_ARC / 2) / 20 and step(L.T_ARC - 0.01) < step(L.T_ARC / 2) / 20


def test_the_app_flies_out_from_where_the_arc_had_got_to():
    a = tl.App(mode=L.CAM_ORBIT)
    run(a, 0.1)
    a.step(DAY, SOD, 1 / 60, L.BTN_A)
    a.step(DAY, SOD, 1 / 60, 0)                       # select door 12
    run(a, L.T_FLY + 0.2)
    assert a.phase == L.PH_OPEN
    run(a, 6.0)
    f_before = a.step(DAY, SOD, 1 / 60, 0)
    a.step(DAY, SOD, 1 / 60, L.BTN_A)
    f_out = a.step(DAY, SOD, 1 / 60, 0)               # close: the fly-out begins
    assert a.phase == L.PH_OUT and a.open_end > 6.0
    assert math.dist(f_out.eye, f_before.eye) < 0.2, 'the camera leaves from where it was, not from the arc\'s start'


def test_the_tour_pan_steps_evenly_when_the_wall_clock_is_sampled_unevenly():
    """Will, 2026-12-04: "the camera is jittery on pan of first row". The tablet's recording of the tour pass (60 fps, steady) showed the picture
    advancing 1.2, 1.5 and 2.6 px in a repeating three-frame cycle: the wall clock is sampled when a frame starts, 12.5, 12.5 and 25 ms apart,
    while the frames are shown 16.7 ms apart. The camera's own clock (App._camclock) must smooth that: the steps of the eye along the pass stay
    within 10 % of each other where the raw clock's differ by 100 %."""
    model = tl.App()
    model.idle, model.tw, model.started = 100.0, 1.0, True
    pattern = (0.0125, 0.0125, 0.025)
    sod, xs, raw_xs = 64800.0 + 8.0, [], []
    for i in range(900):
        sod += pattern[i % 3]
        f = model.step(DAY, sod, pattern[i % 3], 0)
        xs.append(f.eye[0])
        raw_xs.append(tl.tour_pass(sod)[1][0])
    steps = [b - a for a, b in zip(xs[300:], xs[301:])]
    raw_steps = [b - a for a, b in zip(raw_xs[300:], raw_xs[301:])]
    assert (max(steps) - min(steps)) / (sum(steps) / len(steps)) < 0.10, (min(steps), max(steps))
    assert (max(raw_steps) - min(raw_steps)) / (sum(raw_steps) / len(raw_steps)) > 0.7, 'the raw clock would have stepped unevenly'
