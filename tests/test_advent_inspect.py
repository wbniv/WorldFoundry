"""Inspect houses (docs/plans/2026-12-17-advent-inspect-houses.md): every house on every date, in every view, for as long as you like."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import level_modules  # noqa: E402

L, tl = level_modules.load('advent_24_buildings', 'layout', 'timeline')
DT = 1 / 60


class Remote:
    def __init__(self, date=(2026, 12, 17), inspect=1):
        self.app, self.day, self.sod = tl.App(inspect=inspect), tl.day_number(*date), 64800.0
        self.hold(0, .5)

    def hold(self, raw, seconds):
        for _ in range(round(seconds * 60)):
            self.sod += DT
            self.frame = self.app.step(self.day, self.sod, DT, raw)

    def tap(self, raw, wait=2.6):
        self.hold(raw, .1)
        self.hold(0, wait)


@pytest.mark.parametrize('date', [(2026, 12, 1), (2026, 12, 17), (2026, 12, 24), (2026, 7, 1)])
def test_every_house_in_every_view_on_any_date(date):
    r = Remote(date)
    r.tap(L.BTN_A)
    n = tl.eligible(r.day)
    for _ in L.INSPECT_VIEWS:
        seen = set()
        for _ in range(24):
            seen.add(r.app.active)
            eye, look = tl.unpolar(tl.inspect_pose(r.app.active, r.app.view))
            assert r.app.phase == L.PH_INSPECT and math.dist(r.frame.eye, eye) < 1e-3 and math.dist(r.frame.look, look) < 1e-3
            assert not any(r.frame.swing[d] for d in range(n + 1, 25)), 'a future door opened'
            if r.app.view == L.VIEW_DOOR:
                assert r.frame.swing[r.app.active] == 0, 'the door view shows the door shut on its ring'
            r.tap(L.BTN_RIGHT)
        assert seen == set(range(1, 25))
        r.tap(L.BTN_UP)


def test_the_camera_stays_until_ok_and_leaves_the_marker_on_the_house():
    r = Remote()
    r.tap(L.BTN_A)
    r.tap(L.BTN_RIGHT)
    eye = r.frame.eye
    r.hold(0, 300)
    assert r.app.phase == L.PH_INSPECT and r.frame.eye == eye
    r.tap(L.BTN_A)
    assert r.app.phase == L.PH_WIDE and r.frame.focus == 18 and not r.frame.lock


def test_a_hold_turns_and_zooms_and_never_changes_the_house():
    r = Remote()
    r.tap(L.BTN_A)
    before = (r.app.active, r.app.view)
    for key in (L.BTN_LEFT, L.BTN_RIGHT, L.BTN_UP, L.BTN_DOWN):
        eye = r.frame.eye
        r.hold(key, 1.5)
        r.hold(0, 1)
        assert (r.app.active, r.app.view) == before and math.dist(eye, r.frame.eye) > 1
    r.hold(L.BTN_LEFT, 20)
    assert math.isclose(tl.polar(r.frame.eye, r.frame.look)[3], -L.INSPECT_AZ_MAX, abs_tol=1e-5)


def test_a_long_ok_is_the_settings_forms_and_the_setting_off_goes_back():
    r = Remote()
    r.tap(L.BTN_A)
    r.hold(L.BTN_A, 1.1)
    r.hold(0, 1)
    assert r.app.phase == L.PH_INSPECT
    r.app.inspect = 0
    r.hold(0, 3)
    assert r.app.phase == L.PH_WIDE


def test_with_the_setting_off_nothing_changes():
    r = Remote(inspect=0)
    r.tap(L.BTN_RIGHT)
    r.hold(L.BTN_A, .1)
    r.hold(0, .1)
    assert r.app.phase == L.PH_SHAKE and r.frame.lock


def test_most_of_every_part_is_in_sight_and_every_place_fits_the_directors_number():
    for n in range(1, 25):
        for v, name in enumerate(L.INSPECT_VIEWS):
            az, el, dist, seen = L.SHOTS[n][1][name]
            assert seen >= .5 and abs(az) <= 90, (n, name)
            packed = L.inspect_packed(n, v)
            assert packed < 2 ** 24 and (packed // 32768 - 180, packed // 256 % 128, packed % 256 / 10) == (az, el, dist)


def test_no_open_door_next_door_stands_in_the_sight_line():
    """Day 4's right side was once seen through day 5's open door: the search had only known the doors shut."""
    for n in range(1, 25):
        for v, name in enumerate(L.INSPECT_VIEWS):
            eye, look = tl.unpolar(tl.inspect_pose(n, v))
            for d in set(range(1, 25)) - {n}:
                hx, hy, hz = L.plaque_hinge(d)
                a = L.OPEN_REV * math.tau
                leaf = (hx + L.PLAQUE_R * math.cos(a), hy + L.PLAQUE_R * math.sin(a), hz)
                line = [look[i] - eye[i] for i in range(3)]
                u = max(0, min(1, sum((leaf[i] - eye[i]) * line[i] for i in range(3)) / sum(c * c for c in line)))
                off = math.dist(leaf, [eye[i] + u * line[i] for i in range(3)])
                assert off > L.PLAQUE_R, f"day {d}'s open door hides day {n}, {name} ({off:.2f} m from the sight line)"


def test_the_cells_are_free():
    cells = [*range(L.C_SHOT0, L.C_SHOT0 + 120), *range(L.C_TOP0, L.C_TOP0 + 24), L.C_INSP, L.C_VIEW, L.C_IAZ, L.C_IZOOM, L.C_HOPT, L.C_LIFT, L.C_SHUT,
             *range(L.C_FROM, L.C_FROM + 6), *range(L.C_TO, L.C_TO + 6), *range(L.C_IHOLD, L.C_IHOLD + 4), *range(L.C_ITAP, L.C_ITAP + 4), *range(L.C_ITMP, L.C_ITMP + 8)]
    assert len(cells) == len(set(cells)) and min(cells) > L.C_STAR_HOUR and max(cells) <= 1900      # GLOBAL_USER_MAX
