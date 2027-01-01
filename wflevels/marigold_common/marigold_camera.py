"""Marigold kit: the camera as a pure function of the local wall clock, for a village's own route.

Journey, a closed tour through the layout's keyframes, eased laps each from and back to the front view, which holds
through the show (HOWTO D2); Still, the front view; and the self-test both villages run. The route is the layout's:
L.JOURNEY, L.FRONT, L.REVIEW, L.LAPS_PER_QUARTER, L.LAP_EASE, L.HOLD_HOUR, L.HOLD_QUARTER and L.ROOM. The director
(marigold_director.py) is compiled from these formulas one for one.

    cam = Camera(layout)
    cam.camera(minute, second, still) -> (eye x, y, z, look x, y, z)
"""
from __future__ import annotations

import math


def frac(a):
    return a - math.floor(a)


def fmod(a, b):
    return a - math.floor(a / b) * b


class Camera:
    def __init__(self, layout):
        self.L = layout
        self.review = list(layout.REVIEW.values())

    def view(self, view, minute, second, still):
        """The pose with the desktop override: view 0 is the level's own camera, 1 Still, 2 + k the k-th review view."""
        if view == 1:
            return self.L.FRONT
        if view >= 2:
            return self.review[view - 2]
        return self.camera(minute, second, still)

    @staticmethod
    def writes(pose):
        """The director's camera writes for a pose: (actor, axis) -> value."""
        w = {}
        for name in ('Camera', 'cs_main'):
            w[name, 'x'], w[name, 'y'], w[name, 'z'] = pose[:3]
        w['LookAt', 'x'], w['LookAt', 'y'], w['LookAt', 'z'] = pose[3:]
        return w

    def knots(self):
        """Normalised start of each Journey leg along the lap, from the eye's chord lengths (closed route)."""
        n = len(self.L.JOURNEY)
        d = [math.dist(self.L.JOURNEY[i][:3], self.L.JOURNEY[(i + 1) % n][:3]) for i in range(n)]
        total = sum(d)
        out, acc = [], 0.0
        for di in d:
            out.append(acc / total)
            acc += di
        return out + [1.0]

    def coefficients(self, leg):
        """Cubic coefficients (a, b, c, d) per component (6: eye, look) of a Hermite leg with tangents for the knot times,
        so the speed is continuous where legs of different lengths meet (Yule Lads' Cove's spline)."""
        n = len(self.L.JOURNEY)
        tau = self.knots()

        def t(i):
            return tau[i % n] + math.floor(i / n)

        def p(i):
            return self.L.JOURNEY[i % n]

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

    def ease(self, f):
        e = self.L.LAP_EASE
        v = 1 / (1 - e)
        if f < e:
            return v * f * f / (2 * e)
        if f > 1 - e:
            return 1 - v * (1 - f) ** 2 / (2 * e)
        return v * (f - e / 2)

    def journey(self, U):
        tau = self.knots()
        for leg in range(len(self.L.JOURNEY)):
            if tau[leg] <= U < tau[leg + 1] or leg == len(self.L.JOURNEY) - 1:
                u = (U - tau[leg]) / (tau[leg + 1] - tau[leg])
                return tuple(((a * u + b) * u + c) * u + d for a, b, c, d in self.coefficients(leg))
        raise AssertionError('unreachable')

    def keyframe_time(self, k, minute_of_quarter=0):
        """Seconds into the quarter at which the first lap of a quarter starting at minute 15 * q passes keyframe k
        (used by capture.py to freeze the clock on a keyframe). Inverts the ease numerically."""
        target = self.knots()[k]
        hold = self.L.HOLD_HOUR if minute_of_quarter == 0 else self.L.HOLD_QUARTER
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if self.ease(mid) < target:
                lo = mid
            else:
                hi = mid
        return hold + lo * (900 - hold) / self.L.LAPS_PER_QUARTER

    def camera(self, minute, second, still):
        """Journey: four eased laps a quarter, each from and back to the front view, which holds for the show (24 s on the
        hour, 14 s at the quarters), so the camera is always at the front before an event (HOWTO D2). Still: the front."""
        if still:
            return self.L.FRONT
        tq = fmod(minute, 15) * 60 + second
        hold = self.L.HOLD_HOUR if minute < 15 else self.L.HOLD_QUARTER
        if tq < hold:
            return self.L.FRONT
        return self.journey(self.ease(frac((tq - hold) / (900 - hold) * self.L.LAPS_PER_QUARTER)))



    def assert_in_room(self, w, tag):
        x0, y0, z0, x1, y1, z1 = self.L.ROOM
        for (name, axis), v in w.items():
            if axis not in ('x', 'y', 'z'):              # a turn, not a place
                continue
            lo, hi = {'x': (x0, x1), 'y': (y0, y1), 'z': (z0, z1)}[axis]
            assert lo + 0.5 < v < hi - 0.5, (tag, name, axis, v)

    def selftest(self, frame):
        import random
        rng = random.Random(1)
        for _ in range(4000):
            h, m, s = rng.randrange(24), rng.randrange(60), rng.uniform(0, 60)
            for still in (0, 1):
                self.assert_in_room(frame(h, m, s, still=still)[0], (h, m, s, still))
        for view in range(2 + len(self.review)):
            self.assert_in_room(frame(10, 0, 0, view=view)[0], ('view', view))
        # the hold: the front view before and through each event
        for m, s in ((0, 0.0), (0, 23.9), (15, 0.0), (15, 13.9), (30, 4.0), (45, 13.9), (59, 59.99), (14, 59.99)):
            pose = self.camera(m, s, 0)
            assert math.dist(pose[:3], self.L.FRONT[:3]) < 0.05, (m, s, pose)
        # continuity along the Journey and across the quarters and the hour
        prev = self.camera(0, 0.0, 0)
        fastest = turn = 0.0
        for i in range(1, 36001):
            t = i * 0.1
            cur = self.camera(int(t // 60) % 60, t % 60, 0)
            step = math.dist(prev[:3], cur[:3])
            fastest = max(fastest, step / 0.1)
            assert step < 0.25, (t, step)
            fa = [b - a for a, b in zip(prev[:3], prev[3:])]
            fb = [b - a for a, b in zip(cur[:3], cur[3:])]
            cosang = sum(a * b for a, b in zip(fa, fb)) / math.hypot(*fa) / math.hypot(*fb)
            turn = max(turn, math.degrees(math.acos(max(-1.0, min(1.0, cosang)))) / 0.1)
            prev = cur
        lap_q = (900 - self.L.HOLD_QUARTER) / self.L.LAPS_PER_QUARTER
        lap_h = (900 - self.L.HOLD_HOUR) / self.L.LAPS_PER_QUARTER
        assert 200 < lap_h <= lap_q < 260, (lap_h, lap_q)      # "about four minutes" (HOWTO D4)
        route = sum(math.dist(self.L.JOURNEY[i][:3], self.L.JOURNEY[(i + 1) % len(self.L.JOURNEY)][:3]) for i in range(len(self.L.JOURNEY)))
        print(f'timeline selftest: OK (every actor inside the room; front view held through each show; Journey of '
              f'{len(self.L.JOURNEY)} keyframes, {route:.0f} m of chords, lap {lap_h:.0f} to {lap_q:.0f} s, up to {fastest:.2f} m/s '
              f'and {turn:.0f} deg/s of turn)')
        return {'fastest': fastest, 'turn': turn, 'route': route, 'lap': (lap_h, lap_q)}
