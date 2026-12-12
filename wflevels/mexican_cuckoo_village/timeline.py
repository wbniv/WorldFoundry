"""Marigold Plaza's reference model: every pose the director writes, as a pure function of the local wall clock.

Phase 1 (the grey-box) has only the cameras: Journey, a closed tour through the plan's 14 keyframes, four eased laps
a quarter, each from and back to the front view, which holds through the show (24 s on the hour, 8 s at the
quarters; HOWTO D2); Still, the front view. The director (director.py) is compiled from these formulas one for one;
Phase 2 adds the clock and the real-VM test against this module.

    frame(hour, minute, second, still=0, view=0, backdrop=0) -> (writes, cells)
        writes: (actor, axis) -> value;  cells: visibility mailbox -> 0 or 1
    python3 timeline.py          the self-test (every actor inside the room, no jumps, lap length)
"""
from __future__ import annotations

import math

import layout as L


def frac(a):
    return a - math.floor(a)


def fmod(a, b):
    return a - math.floor(a / b) * b


# ---- the camera ------------------------------------------------------------------------------------------------------
def knots():
    """Normalised start of each Journey leg along the lap, from the eye's chord lengths (closed route)."""
    n = len(L.JOURNEY)
    d = [math.dist(L.JOURNEY[i][:3], L.JOURNEY[(i + 1) % n][:3]) for i in range(n)]
    total = sum(d)
    out, acc = [], 0.0
    for di in d:
        out.append(acc / total)
        acc += di
    return out + [1.0]


def coefficients(leg):
    """Cubic coefficients (a, b, c, d) per component (6: eye, look) of a Hermite leg with tangents for the knot times,
    so the speed is continuous where legs of different lengths meet (Yule Lads' Cove's spline)."""
    n = len(L.JOURNEY)
    tau = knots()

    def t(i):
        return tau[i % n] + math.floor(i / n)

    def p(i):
        return L.JOURNEY[i % n]

    def tangent(i):
        return [(b - a) / (t(i + 1) - t(i - 1)) for a, b in zip(p(i - 1), p(i + 1))]

    dt = t(leg + 1) - t(leg)
    m0, m1 = tangent(leg), tangent(leg + 1)
    out = []
    for k in range(6):
        p0, p1 = p(leg)[k], p(leg + 1)[k]
        v0, v1 = dt * m0[k], dt * m1[k]
        out.append((2 * p0 + v0 - 2 * p1 + v1, -3 * p0 - 2 * v0 + 3 * p1 - v1, v0, p0))
    return out


def ease(f):
    e = L.LAP_EASE
    v = 1 / (1 - e)
    if f < e:
        return v * f * f / (2 * e)
    if f > 1 - e:
        return 1 - v * (1 - f) ** 2 / (2 * e)
    return v * (f - e / 2)


def journey(U):
    tau = knots()
    for leg in range(len(L.JOURNEY)):
        if tau[leg] <= U < tau[leg + 1] or leg == len(L.JOURNEY) - 1:
            u = (U - tau[leg]) / (tau[leg + 1] - tau[leg])
            return tuple(((a * u + b) * u + c) * u + d for a, b, c, d in coefficients(leg))
    raise AssertionError('unreachable')


def keyframe_time(k, minute_of_quarter=0):
    """Seconds into the quarter at which the first lap of a quarter starting at minute 15 * q passes keyframe k
    (used by capture.py to freeze the clock on a keyframe). Inverts the ease numerically."""
    target = knots()[k]
    hold = L.HOLD_HOUR if minute_of_quarter == 0 else L.HOLD_QUARTER
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if ease(mid) < target:
            lo = mid
        else:
            hi = mid
    return hold + lo * (900 - hold) / L.LAPS_PER_QUARTER


def camera(minute, second, still):
    """Journey: four eased laps a quarter, each from and back to the front view, which holds for the show (24 s on the
    hour, 8 s at the quarters), so the camera is always at the front before an event (HOWTO D2). Still: the front."""
    if still:
        return L.FRONT
    tq = fmod(minute, 15) * 60 + second
    hold = L.HOLD_HOUR if minute < 15 else L.HOLD_QUARTER
    if tq < hold:
        return L.FRONT
    return journey(ease(frac((tq - hold) / (900 - hold) * L.LAPS_PER_QUARTER)))


REVIEW = list(L.REVIEW.values())


def frame(hour, minute, second, still=0, view=0, backdrop=0):
    """The director's writes at a local time. view and backdrop are the desktop overrides (layout.VIEW_MAILBOX,
    layout.BACKDROP_MAILBOX): view 1 is Still, 2 + k the k-th review view; zero on the device."""
    w, cells = {}, {}
    if view == 1:
        pose = L.FRONT
    elif view >= 2:
        pose = REVIEW[view - 2]
    else:
        pose = camera(minute, second, still)
    for name in ('Camera', 'cs_main'):
        w[name, 'x'], w[name, 'y'], w[name, 'z'] = pose[:3]
    w['LookAt', 'x'], w['LookAt', 'y'], w['LookAt', 'z'] = pose[3:]
    for k, key in enumerate(L.BACKDROPS):
        if key in L.BACKDROP_CELLS:
            cells[L.BACKDROP_CELLS[key]] = 1 if backdrop == k else 0
    return w, cells


# ---- the self-test -------------------------------------------------------------------------------------------------------
def assert_in_room(w, tag):
    x0, y0, z0, x1, y1, z1 = L.ROOM
    for (name, axis), v in w.items():
        lo, hi = {'x': (x0, x1), 'y': (y0, y1), 'z': (z0, z1)}[axis]
        assert lo + 0.5 < v < hi - 0.5, (tag, name, axis, v)


def selftest():
    import random
    rng = random.Random(1)
    for _ in range(4000):
        h, m, s = rng.randrange(24), rng.randrange(60), rng.uniform(0, 60)
        for still in (0, 1):
            assert_in_room(frame(h, m, s, still=still)[0], (h, m, s, still))
    for view in range(2 + len(REVIEW)):
        assert_in_room(frame(10, 0, 0, view=view)[0], ('view', view))
    # the hold: the front view before and through each event
    for m, s in ((0, 0.0), (0, 23.9), (15, 0.0), (15, 7.9), (30, 4.0), (45, 7.9), (59, 59.99), (14, 59.99)):
        pose = camera(m, s, 0)
        assert math.dist(pose[:3], L.FRONT[:3]) < 0.05, (m, s, pose)
    # continuity along the Journey and across the quarters and the hour
    prev = camera(0, 0.0, 0)
    fastest = turn = 0.0
    for i in range(1, 36001):
        t = i * 0.1
        cur = camera(int(t // 60) % 60, t % 60, 0)
        step = math.dist(prev[:3], cur[:3])
        fastest = max(fastest, step / 0.1)
        assert step < 0.25, (t, step)
        fa = [b - a for a, b in zip(prev[:3], prev[3:])]
        fb = [b - a for a, b in zip(cur[:3], cur[3:])]
        cosang = sum(a * b for a, b in zip(fa, fb)) / math.hypot(*fa) / math.hypot(*fb)
        turn = max(turn, math.degrees(math.acos(max(-1.0, min(1.0, cosang)))) / 0.1)
        prev = cur
    lap_q = (900 - L.HOLD_QUARTER) / L.LAPS_PER_QUARTER
    lap_h = (900 - L.HOLD_HOUR) / L.LAPS_PER_QUARTER
    assert 200 < lap_h <= lap_q < 260, (lap_h, lap_q)      # "about four minutes" (HOWTO D4)
    route = sum(math.dist(L.JOURNEY[i][:3], L.JOURNEY[(i + 1) % len(L.JOURNEY)][:3]) for i in range(len(L.JOURNEY)))
    print(f'timeline selftest: OK (every actor inside the room; front view held through each show; Journey of '
          f'{len(L.JOURNEY)} keyframes, {route:.0f} m of chords, lap {lap_h:.0f} to {lap_q:.0f} s, up to {fastest:.2f} m/s '
          f'and {turn:.0f} deg/s of turn)')
    return {'fastest': fastest, 'turn': turn, 'route': route, 'lap': (lap_h, lap_q)}


if __name__ == '__main__':
    selftest()
