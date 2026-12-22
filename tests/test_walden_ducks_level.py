"""Walden Ducks: the reference timeline against steps 1 to 5 of the plan's Verification.

Plan: docs/plans/2026-12-23-walden-ducks-level.md. The whole-day scans sample the Local setting, where a day is 86400
real seconds, in every season; the Fast day and the fixed times are scanned over their whole loops, whistle included.
"""
from __future__ import annotations

import dataclasses
import math
import multiprocessing
import os

import pytest

import level_modules

tl = level_modules.load("walden_ducks", "timeline")
DAYS = {"Spring": tl.day_of_year(4, 20), "Summer": tl.day_of_year(7, 1), "Autumn": tl.day_of_year(10, 20), "Winter": tl.day_of_year(1, 10)}
LOOP_TIMES = [t for t in tl.TIMES if t != "Local"]
EPS = 1e-6


def clock(season, seconds):
    return tl.Clock(DAYS[season], seconds)


def local(ducklings=12, **more):
    return tl.Settings(time="Local", season="Local", ducklings=ducklings, **more)


def top(actor):
    return tl.ADULT_TOP if actor in tl.ADULTS else tl.DUCKLING_TOP


def on_route(route, p, slack=0.01):
    """Whether p is on the route's line."""
    return min(math.dist((p.x, p.y), route.at(i * 0.02)[:2]) for i in range(int(route.length / 0.02) + 1)) < slack


def speed(actor, at, settings, dt=0.01):
    """m/s over the next hundredth of a second, or None unless the duck is visible throughout."""
    a, b = tl.sample(actor, at, settings), tl.sample(actor, at._replace(seconds_of_day=at.seconds_of_day + dt), settings)
    return math.dist(a[1:4], b[1:4]) / dt if a.visible and b.visible else None


# ---- Step 1. The schedule ---------------------------------------------------------------------------------------------
BROOD = ("roost", "shore feed", "loaf", "rest", "crossing", "shore feed")
WOOD = ("roost", "bank loop", "bank loop", "rest", "bank loop", "bank loop")
MERGANSER = ("raft asleep", "fishing", "rest", "rest", "fishing", "rest")
MIDPOINTS = [(tl.BLOCK_STARTS[b] + tl.LOCAL_LENGTHS[b] / 2) % 86400 for b in range(6)]


def expected(season, actor, block):
    if season == "Winter":
        return "away"
    if actor.startswith("duckling"):
        return BROOD[block] if season == "Summer" else "away"
    if actor == "merganser":
        return "away" if season == "Summer" else MERGANSER[block]
    if season == "Autumn":
        return "raft"
    return BROOD[block] if actor == "hen" else WOOD[block]


def check_behaviour(actor, activity, p, at, settings):
    """The duck is really doing it, not only labelled so."""
    if activity in ("away", "roost", "rest") and (activity == "away" or actor not in ("wood_drake", "wood_hen", "merganser")):
        assert not p.visible
        return
    if activity == "fishing":                           # a dive and a surfacing within a minute either way
        near = [tl.sample(actor, at._replace(seconds_of_day=at.seconds_of_day + s), settings) for s in range(-60, 61)]
        assert any(q.visible for q in near) and any(not q.visible and q.z < -tl.OUT_OF_SIGHT for q in near)
        return
    assert p.visible, activity
    if actor.startswith("duckling"):
        return                                          # its place in the file is step 2's business
    if activity in ("shore feed", "crossing", "bank loop"):
        route = {"shore feed": tl.FEED_ROUTE, "crossing": tl.CROSSING_ROUTE, "bank loop": tl.BANK_ROUTE}[activity]
        assert on_route(route, p)
        near = [tl.sample(actor, at._replace(seconds_of_day=at.seconds_of_day + s), settings) for s in range(-20, 21)]
        assert max(math.dist(a[1:3], b[1:3]) for a in near for b in near) > 2, "going somewhere"
    elif activity == "loaf":
        assert math.dist((p.x, p.y), tl.LOAF_SPOT) < 0.2 and speed(actor, at, settings) == 0
    elif activity in ("rest", "roost", "raft asleep"):
        assert speed(actor, at, settings) < 0.02
        assert (abs(p.joints["head"][2]) > 0.2) == (activity != "rest"), "asleep with the head turned back"
    elif activity == "raft":
        assert any(math.dist((p.x, p.y), tl.RAFT_ROUTE.at(i * 0.05)[:2]) < 0.15 for i in range(int(tl.RAFT_ROUTE.length / 0.05) + 1))


@pytest.mark.parametrize("season", DAYS)
@pytest.mark.parametrize("block", range(6))
def test_schedule_at_each_block_midpoint(season, block):
    settings, at = local(), clock(season, MIDPOINTS[block])
    for actor, p in tl.frame(at, settings).items():
        want = expected(season, actor, block)
        assert p.activity == want, actor
        check_behaviour(actor, want, p, at, settings)


@pytest.mark.parametrize("season", DAYS)
def test_schedule_in_fast_day(season):
    """The same blocks at their midpoints in Fast day. Places are checked outside the 16:00 whistle, which is on there at
    the crossing's midpoint. The default brood of 7: the last of 12 are still swimming in behind the hen for the first
    4.3 s of the 7 s hidden blocks."""
    settings = tl.Settings(season=season)
    for block in range(6):
        loop_time = sum(tl.FAST_LENGTHS[:block]) + tl.FAST_LENGTHS[block] / 2
        at = clock(season, 480 + (loop_time - tl.FAST_PHASE) % 240)
        m = tl.resolve(at, settings)
        assert (m.block, m.t) == (block, pytest.approx(tl.FAST_LENGTHS[block] / 2))
        assert m.look_seconds == pytest.approx(MIDPOINTS[block])
        for actor, p in tl.frame(at, settings).items():
            assert p.activity == expected(season, actor, block), actor
            if actor in tl.DUCKLINGS[settings.ducklings:]:
                assert not p.visible
                continue
            if not p.startled and p.activity not in ("fishing", "roost", "raft asleep"):
                check_behaviour(actor, p.activity, p, at, settings)
            if p.activity == "away":
                assert not p.visible


def test_season_dates():
    for month, day, season in ((3, 19, "Winter"), (3, 20, "Spring"), (5, 14, "Spring"), (5, 15, "Summer"), (9, 15, "Summer"),
                               (9, 16, "Autumn"), (11, 30, "Autumn"), (12, 1, "Winter"), (1, 1, "Winter"), (2, 29, "Winter")):
        assert tl.season_of(tl.day_of_year(month, day)) == season


def test_fast_day_clock_runs_through_one_day_in_a_loop():
    look = [tl.resolve(clock("Summer", s / 10), tl.Settings()).look_seconds for s in range(2400)]
    assert look[0] == 16 * 3600
    steps = [(b - a) % 86400 for a, b in zip(look, look[1:] + look[:1])]
    assert min(steps) > 0 and sum(steps) == pytest.approx(86400)


# ---- Step 2. Single file -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("size", range(13))
def test_single_file_on_the_crossing(size):
    """0.15 m apart along the route, to 1 cm. Scoped to the crossing outside the whistle and with the straggler off,
    because the plan itself has the file bunch to 0.10 m on the hour and the last duckling fall 0.6 m behind."""
    route = tl.CROSSING_ROUTE
    settings = local(size, straggler=False)
    shown = set()
    for second in range(54000, 64800, 7):
        poses = tl.frame(clock("Summer", second + 0.3), settings)
        if poses["hen"].startled:
            continue
        file = [poses[a] for a in tl.DUCKLINGS if poses[a].visible]
        assert not any(poses[a].visible for a in tl.DUCKLINGS[size:])
        shown.add(len(file))
        for p in file:                                  # the distance is where the duckling really is
            assert math.dist((p.x, p.y), route.at(p.distance)[:2]) < 1e-9
        if poses["hen"].visible and file:
            assert poses["hen"].distance - file[0].distance == pytest.approx(tl.LEAD, abs=0.01)
        for a, b in zip(file, file[1:]):
            assert a.distance - b.distance == pytest.approx(0.15, abs=0.01)
    assert max(shown) == size


def test_whistle_bunches_the_file():
    settings = tl.Settings(ducklings=12, straggler=False)
    frozen, bunched = (tl.frame(clock("Summer", s), settings) for s in (1.0, 9.0))
    gap = [math.dist(bunched[a][1:3], bunched[b][1:3]) for a, b in zip(tl.DUCKLINGS, tl.DUCKLINGS[1:])]
    assert all(0.09 < g < 0.101 for g in gap)
    assert bunched["hen"].x - frozen["hen"].x == pytest.approx(tl.DASH_LENGTH, abs=0.05)


def test_no_duckling_runs_into_the_hen():
    settings = tl.Settings(ducklings=12)
    for i in range(2400):
        poses = tl.frame(clock("Summer", i / 10), settings)
        for a in tl.DUCKLINGS if poses["hen"].visible else ():
            assert not poses[a].visible or math.dist(poses["hen"][1:3], poses[a][1:3]) > 0.3, (a, i / 10)


def test_straggler_falls_back_and_sprints():
    settings = tl.Settings(ducklings=7)
    late, fastest = 0.0, 0.0
    for i in range(1700, 2400):
        at = clock("Summer", i / 10)
        poses = tl.frame(at, settings)
        if poses["duckling5"].visible and poses["duckling6"].visible and poses["duckling5"].activity == "crossing":
            late = max(late, poses["duckling5"].distance - poses["duckling6"].distance - tl.SPACING)
            fastest = max(fastest, speed("duckling6", at, settings) or 0)
    assert late == pytest.approx(0.6, abs=0.01) and 1.4 < fastest <= 1.7


# ---- Steps 3 to 5. Scans -----------------------------------------------------------------------------------------------
def scan_speed(job):
    """Step 3: the fastest each duck goes at each whole second."""
    season, settings, first, last = job
    settings = tl.Settings(*settings)
    worst = {}
    for second in range(first, last):
        a, b = (tl.places(clock(season, second + d), settings) for d in (0.0, 0.01))
        for actor in tl.ACTORS:
            if a[actor].visible and b[actor].visible:
                v = math.dist(a[actor][1:4], b[actor][1:4]) / 0.01
                if v > worst.get(actor, (-1,))[0]:
                    worst[actor] = (v, second)
    return worst


def scan_steps(job):
    """Steps 4 and 5: the longest tenth-of-a-second move of each visible duck, and every actor out of the room."""
    season, settings, first, last = job
    settings = tl.Settings(*settings)
    worst, outside = {}, []
    before = tl.places(clock(season, first), settings)
    for tenth in range(first * 10, last * 10):
        now = tl.places(clock(season, (tenth + 1) / 10), settings)
        for actor in tl.ACTORS:
            p, q = before[actor], now[actor]
            if any(not lo + tl.ROOM_MARGIN <= v <= hi - tl.ROOM_MARGIN for v, (lo, hi) in zip(q[1:4], tl.ROOM)):
                outside.append((actor, tenth, q[1:4]))
            if q.z < 0 and actor != "merganser":
                outside.append((actor, tenth, "under water"))
            if p.visible and q.visible:
                d = math.dist(p[1:4], q[1:4])
                if d > worst.get(actor, (-1,))[0]:
                    worst[actor] = (d, tenth / 10)
        before = now
    return worst, outside


def pool_map(work, jobs):
    # The settings travel as a tuple: level_modules leaves no importable "timeline" to unpickle the class from.
    jobs = [(season, dataclasses.astuple(settings), first, last) for season, settings, first, last in jobs]
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        return pool.map(work, jobs, chunksize=1)


def merge(parts):
    worst = {}
    for part in parts:
        for actor, w in part.items():
            worst[actor] = max(w, worst.get(actor, (-1,)))
    return worst


def day_jobs(season):
    return [(season, local(), s, s + 1800) for s in range(0, 86400, 1800)]


def loop_jobs():
    """Every looping Time in every season, over the loop with the hour's whistle and the next; and in summer the Fast day
    for every brood size."""
    jobs = [(season, tl.Settings(time=t, season=season, ducklings=12), 3540, 4080) for t in LOOP_TIMES for season in DAYS]
    return jobs + [("Summer", tl.Settings(ducklings=n), 0, 240) for n in range(12)]


def check_speeds(worst):
    assert all(w[0] <= top(actor) + EPS for actor, w in worst.items()), worst


@pytest.mark.parametrize("season", DAYS)
def test_speeds_at_every_second_of_a_day(season):
    worst = merge(pool_map(scan_speed, day_jobs(season)))
    check_speeds(worst)
    if season == "Summer":                              # the scan did meet the dash and the skimming
        assert worst["hen"][0] > 0.69 and max(worst[a][0] for a in tl.DUCKLINGS) > 1.1


def test_speeds_in_the_loops():
    check_speeds(merge(pool_map(scan_speed, loop_jobs())))


@pytest.mark.parametrize("season", DAYS)
def test_continuity_and_bounds_every_tenth_of_a_day(season):
    parts = pool_map(scan_steps, day_jobs(season))
    assert not [o for _, outside in parts for o in outside][:5]
    worst = merge(p for p, _ in parts)
    assert all(w[0] <= top(actor) * 0.1 + EPS for actor, w in worst.items()), worst
    assert set(worst) == {"Spring": set(tl.ADULTS), "Summer": set(tl.ACTORS) - {"merganser"}, "Autumn": set(tl.ADULTS), "Winter": set()}[season]


def test_continuity_and_bounds_in_the_loops():
    for worst, outside in pool_map(scan_steps, loop_jobs()):
        assert not outside[:5]
        assert all(w[0] <= top(actor) * 0.1 + EPS for actor, w in worst.items()), worst


@pytest.mark.parametrize("time", ("Local", "Fast day"))
def test_brood_appears_and_goes_only_in_the_rushes(time):
    """The plan: a block change happens with the brood inside the rushes, so nobody teleports in view."""
    settings = tl.Settings(time=time, ducklings=12)
    (x0, x1), (y0, y1) = tl.RUSHES
    first, last = (54000 - 700, 54000 + 11200) if time == "Local" else (0, 240)
    before, changes = tl.places(clock("Summer", first), settings), 0
    for i in range(first * 10, last * 10):
        now = tl.places(clock("Summer", (i + 1) / 10), settings)
        for actor in ("hen",) + tl.DUCKLINGS:
            if before[actor].visible != now[actor].visible:
                p = before[actor] if before[actor].visible else now[actor]
                assert x0 < p.x < x1 and y0 < p.y < y1, (actor, i, p)
                changes += 1
        before = now
    assert changes >= (3 if time == "Local" else 4) * 13     # out and in each time; Local's scan ends with the evening feed out


def test_joints_do_not_jump():
    """No joint but the paddling legs turns more than 0.03 turns in a twentieth of a second."""
    for t in tl.TIMES:
        for season in ("Spring", "Summer", "Autumn"):
            settings, before = tl.Settings(time=t, season=season), None
            for i in range(20 * 240):
                now = tl.frame(clock(season, 57600 + i / 20), settings)
                for actor in tl.ACTORS if before else ():
                    p, q = before[actor], now[actor]
                    if p.visible and q.visible:
                        assert abs(tl.frac(q.heading - p.heading + 0.5) - 0.5) < 0.04, (t, season, actor, i / 20)
                        for joint, turn in q.joints.items():
                            if not joint.startswith(("leg", "foot")):
                                assert max(abs(a - b) for a, b in zip(turn, p.joints[joint])) < 0.03, (t, season, actor, joint, i / 20)
                before = now


# ---- Stateless ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("time", tl.TIMES)
def test_a_clock_jump_gives_the_pose_that_stepping_there_gives(time):
    """A fresh copy of the module asked once, against this one after it has stepped there and been thrown about."""
    settings = tl.Settings(time=time, season="Local")
    for target in (57605.0, 30630.5, 81000.25):
        for season in ("Summer", "Autumn"):
            for i in range(200, -1, -1):
                stepped = tl.frame(clock(season, target - i / 10), settings)
            fresh = level_modules.load("walden_ducks", "timeline")
            jumped = fresh.frame(fresh.Clock(DAYS[season], target), fresh.Settings(time=time, season="Local"))
            assert {a: tuple(p) for a, p in stepped.items()} == {a: tuple(p) for a, p in jumped.items()}
            tl.frame(clock("Winter", 5.0), settings)
            tl.frame(clock("Spring", 86399.9), settings)
            assert tl.frame(clock(season, target), settings) == stepped


def test_joint_names_and_settings():
    poses = tl.frame(clock("Summer", 200), tl.Settings(paddle=False))
    for actor, p in poses.items():
        assert tuple(p.joints) == (tl.ADULT_JOINTS if actor in tl.ADULTS else tl.DUCKLING_JOINTS)
        assert 0 <= p.heading < 1
        assert all(v == (0.0, 0.0, 0.0) for j, v in p.joints.items() if j.startswith(("leg", "foot")))
