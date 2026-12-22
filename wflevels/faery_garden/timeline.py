"""Closed, eased Hermite tour following the village camera convention."""

from __future__ import annotations

import math

import layout as L


def frac(a):
    return a - math.floor(a)


def fmod(a, b):
    return a - math.floor(a / b) * b


# ---- the camera ------------------------------------------------------------------------------------------------------
def knots(route=L.JOURNEY):
    """Normalised start of each Journey leg along the lap, from the eye's chord lengths (closed route)."""
    n = len(route)
    d = [math.dist(route[i][:3], route[(i + 1) % n][:3]) for i in range(n)]
    total = sum(d)
    out, acc = [], 0.0
    for di in d:
        out.append(acc / total)
        acc += di
    return out + [1.0]


def coefficients(leg, route=L.JOURNEY):
    """Cubic coefficients (a, b, c, d) per component (6: eye, look) of a Hermite leg with tangents for the knot times,
    so the speed is continuous where legs of different lengths meet (Yule Lads' Cove's spline)."""
    n = len(route)
    tau = knots(route)

    def t(i):
        return tau[i % n] + math.floor(i / n)

    def p(i):
        return route[i % n]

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


def journey(U, route=L.JOURNEY):
    tau = knots(route)
    for leg in range(len(route)):
        if tau[leg] <= U < tau[leg + 1] or leg == len(route) - 1:
            u = (U - tau[leg]) / (tau[leg + 1] - tau[leg])
            return tuple(
                ((a * u + b) * u + c) * u + d for a, b, c, d in coefficients(leg, route)
            )
    raise AssertionError("unreachable")


def camera(minute, second, still, route=L.JOURNEY, *, bench_active=False):
    """Journey: three eased laps a quarter, each from and back to the front view, which holds for the show (24 s on the
    hour, 8 s at the quarters), so the camera is always at the front before an event (HOWTO D2). Still: the front."""
    if still:
        return L.FRONT
    tq = fmod(minute, 15) * 60 + second
    hold = L.HOLD_HOUR if minute < 15 else L.HOLD_QUARTER
    if tq < hold:
        return L.FRONT
    phase = (minute * 60 + second) % 120
    if bench_active and L.HANDOFF_START <= phase < L.HANDOFF_END:
        t = (phase - L.HANDOFF_START) / (L.HANDOFF_END - L.HANDOFF_START)
        u = t * t * (3 - 2 * t)
        return tuple(a + u * (b - a) for a, b in zip(L.HANDOFF_WIDE, L.HANDOFF_TIGHT))
    return journey(ease(frac((tq - hold) / (900 - hold) * L.LAPS_PER_QUARTER)), route)


def selftest():
    for minute in (0, 15, 30, 45):
        assert camera(minute, 7, False) == L.FRONT
    assert camera(0, 23, False) == L.FRONT
    for i in range(2001):
        x, y, z, u, v, _ = journey(i / 2000)
        assert math.hypot(x - u, y - v) > 10
        assert z > 2.5
        for hx, hy, w, _ in L.SITES:
            assert math.hypot(x - hx, y - hy) > w / 2 + 3
