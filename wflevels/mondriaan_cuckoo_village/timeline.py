"""Closed, eased Hermite tour following the village camera convention."""

from __future__ import annotations

import math

import layout as L
import season_calendar as season

EVENTS = (season.Event("Birthday", season.Annual((3, 7), (3, 8)), "design choice"),)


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
    blocks = [(x, y, w / 2, d / 2, h + 1.5) for x, y, w, d, h, *_ in L.D["houses"]]
    blocks.extend([(0, 1.5, 5, 2, 11), (0, -2, 6.3, 2.1, 3.6)])
    closest = 100
    for i in range(2001):
        x, y, z, u, v, _ = journey(i / 2000)
        assert math.hypot(x - u, y - v) > 1
        for a, b, w, d, h in blocks:
            closest = min(
                closest,
                math.hypot(
                    max(0, abs(x - a) - w), max(0, abs(y - b) - d), max(0, z - h)
                ),
            )
    print("Minimum sampled Journey clearance", closest)
    assert closest >= 3


def keeper(i, minute, t, parade=True):
    from day_night import sm

    def bump(start, rise, end, fall):
        return sm((t - start) / rise) * (1 - sm((t - end) / fall))

    x, y, _ = L.D["marks"][i]
    step = lift = slide = 0
    if parade and minute == 0:
        step = bump((3 - i) * 0.4, 2.8, 18 + i * 0.7, 3.9)
        lift = bump(4 + i * 0.55, 1.5, 16, 2)
        slide = 0.4 * bump(7, 4, 12, 4)
    elif parade and minute == (i + 1) * 15:
        step = bump(0, 2, 6, 2)
        lift = bump(2, 1, 5, 1)
    return x + slide, -0.88 + (y + 0.88) * step, lift


if __name__ == "__main__":
    selftest()
