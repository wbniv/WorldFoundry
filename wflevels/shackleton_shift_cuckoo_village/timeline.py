"""Closed, eased Hermite tour following the village camera convention."""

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
            return tuple(
                ((a * u + b) * u + c) * u + d for a, b, c, d in coefficients(leg)
            )
    raise AssertionError("unreachable")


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


def selftest():
    for minute in (0, 15, 30, 45):
        assert camera(minute, 7, False) == L.FRONT
    assert camera(0, 23, False) == L.FRONT
    for i in range(2001):
        x, y, z, u, v, _ = journey(i / 2000)
        assert math.hypot(x - u, y - v) > 10
        for a, b, *_ in L.D["houses"] + L.D["arrays"]:
            assert math.hypot(x - a, y - b) > 8, (x, y, a, b)

        # Check the whole swept volume even if a clock jump changes vehicle phase.
        for u, v, w, d, top in [(0, -15, 29.65, 1.5, 2.95), (-82, -16, 13, 1.5, 2.05)]:
            gap = math.hypot(
                max(0, abs(x - u) - w), max(0, abs(y - v) - d), max(0, z - top)
            )
            assert gap >= 3, (i, x, y, z, gap)
