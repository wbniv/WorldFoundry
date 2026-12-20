#!/usr/bin/env python3
"""Lantern Bridge reference model: every pose as a pure function of the device's local clock (HOWTO T1 to T4).

director.py compiles the same formulas to zForth, and tests/test_lantern_bridge.py runs that script in the
engine's VM and compares it with this file. Nothing here keeps state: a start mid-show, a resume or a clock
correction gives the right pose at once, and a missed carp leap is never replayed.

    frame(hour, minute, second, still=0, lights=1) -> (writes, cells)
        writes: {(actor, axis): value}, axis one of x y z a b c (rotations in revolutions) or a mailbox number
        cells:  {global user mailbox: value} (visibility cells)

Plan: docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md, "Cast and show".
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

import layout as L

WATER_MODULE = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village/water'
if str(WATER_MODULE) not in sys.path:
    sys.path.insert(0, str(WATER_MODULE))
import water as W  # noqa: E402  the shared water module: the glints' sway
DAY_NIGHT = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village/day-night-and-sky'
if str(DAY_NIGHT) not in sys.path:
    sys.path.insert(0, str(DAY_NIGHT))
import day_night as DNS  # noqa: E402  the shared day-night module: sky, lights and windows

TAU = math.tau
LOOP = L.path_length()
T0, T1, RAMP = 1.0, 21.0, 2.0             # the dragon's loop: starts, arrives home, speeds up and slows over 2 s
SPEED = LOOP / (T1 - T0 - RAMP)
SOLO_LEN = 8.0


def sm(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def sinr(r):
    return math.sin(TAU * r)


def cosr(r):
    return math.cos(TAU * r)


def fmod(a, b):
    return a - b * math.floor(a / b)


def frac(a):
    return a - math.floor(a)


def solo(s):
    """Step-out fraction of an 8 s solo, 0 outside it."""
    if 0 <= s < SOLO_LEN:
        return sm(s / 1.5) * (1 - sm((s - 6) / 1.5))
    return 0.0


# ---- the dragon's loop --------------------------------------------------------------------------------------------
def path(s):
    """(x, y, heading in revolutions) at distance s along the closed loop."""
    s = fmod(s, LOOP)
    for p in L.PATH:
        if p[0] == 'arc':
            _, cx, cy, r, a0, sweep = p
            n = abs(r * sweep)
            if s < n or p is L.PATH[-1]:
                sign = 1 if sweep > 0 else -1
                a = a0 / TAU + sign * s / (TAU * r)
                return cx + r * cosr(a), cy + r * sinr(a), a + sign * 0.25
        else:
            _, x0, y0, x1, y1 = p
            n = math.dist((x0, y0), (x1, y1))
            if s < n or p is L.PATH[-1]:
                ux, uy = (x1 - x0) / n, (y1 - y0) / n
                return x0 + ux * s, y0 + uy * s, math.atan2(uy, ux) / TAU
        s -= n
    raise AssertionError('unreachable')


def head_distance(t):
    """How far the dragon's head has gone round its loop, t seconds after the hour: a trapezoidal speed profile."""
    u = t - T0
    span = T1 - T0
    if u <= 0:
        return 0.0
    if u < RAMP:
        return SPEED * u * u / (2 * RAMP)
    if u < span - RAMP:
        return SPEED * (u - RAMP / 2)
    if u < span:
        return LOOP - SPEED * (span - u) ** 2 / (2 * RAMP)
    return LOOP


def rot2(x, y, c):
    """(x, y) turned by heading c (revolutions), as the engine turns a model (row vectors, x' = x cos - y sin)."""
    return x * cosr(c) - y * sinr(c), x * sinr(c) + y * cosr(c)


# ---- the camera ---------------------------------------------------------------------------------------------------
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
    """Cubic coefficients (a, b, c, d) per component (6: eye, look) of a Hermite leg with tangents for the knot
    times, so the speed is continuous where legs of different lengths meet."""
    n = len(L.JOURNEY)
    tau = knots()

    def t(i):  # knot time, extended periodically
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


def camera(minute, second, still):
    if still:
        return L.FRONT
    tq = fmod(minute, 15) * 60 + second
    hold = L.HOLD_HOUR if minute < 15 else L.HOLD_QUARTER
    if tq < hold:
        return L.FRONT
    U = ease(frac((tq - hold) / (900 - hold) * L.LAPS_PER_QUARTER))
    tau = knots()
    for leg in range(len(L.JOURNEY)):
        if tau[leg] <= U < tau[leg + 1] or leg == len(L.JOURNEY) - 1:
            u = (U - tau[leg]) / (tau[leg + 1] - tau[leg])
            return tuple(((a * u + b) * u + c) * u + d for a, b, c, d in coefficients(leg))
    raise AssertionError('unreachable')


# ---- the frame ----------------------------------------------------------------------------------------------------
def frame(hour, minute, second, still=0, lights=1, trees=1):
    w, cells = {}, {}
    tm = minute * 60 + second
    sod = hour * 3600 + tm
    t = tm                                   # seconds after the hour: the hour show runs while t < 24

    # the dial
    w['minute_hand', 'b'] = (minute + second / 60) / 60
    w['hour_hand', 'b'] = (fmod(hour, 12) + minute / 60 + second / 3600) / 12

    # the dragon and its carriers
    sh = head_distance(t) if t < 24 else LOOP
    wave = sm((t - 2) / 1.5) * (1 - sm((t - 18.5) / 1.5)) if t < 24 else 0.0
    for k in range(L.DRAGON_SEGMENTS):
        x, y, th = path(sh - k * L.DRAGON_SPACING)
        ph = t / 1.3 - k * 0.17
        for name, z in ((f'Dragon{k}', L.DRAGON_Z + wave * 0.30 * sinr(ph)),
                        (f'Carrier{k}', wave * 0.05 * abs(sinr(t / 0.55 + k * 0.5)))):
            w[name, 'x'], w[name, 'y'], w[name, 'z'], w[name, 'c'] = x, y, z, th + 0.25
        w[f'Dragon{k}', 'a'] = wave * 0.035 * cosr(ph)

    # the pearl bearer: leads the dragon on the hour, lifts and circles the pearl at a quarter past
    hx, hy = L.HOME['pearl']
    bx, by, bc, tilt, spin, bz = hx, hy, 0.0, 0.0, 0.0, 0.0
    if t < 24:
        # out of its own bay to PEARL_STEP (a), from there onto the loop just ahead of the head (b); the reverse at the end
        a = sm(t / 1.2) * (1 - sm((t - 21.8) / 1.0))
        b = sm((t - 1) / 1.2) * (1 - sm((t - 20.6) / 1.2))
        px, py, pth = path(sh + L.PEARL_LEAD)
        sx, sy = L.PEARL_STEP
        bx, by, bc = hx + (sx - hx) * a + (px - sx) * b, hy + (sy - hy) * a + (py - sy) * b, (pth + 0.25) * b
        bz = wave * 0.04 * abs(sinr(t / 0.55))
        tilt, spin = 0.06 * b, 0.6 * t
    elif 900 <= tm < 900 + SOLO_LEN:
        f = solo(tm - 900)
        by = hy - L.SOLO_STEP['pearl'] * f
        tilt, spin = 0.07 * f, 0.6 * (tm - 900)
    w['PearlBearer', 'x'], w['PearlBearer', 'y'], w['PearlBearer', 'z'], w['PearlBearer', 'c'] = bx, by, bz, bc
    ox, oy = rot2(0.32, -0.12, bc)
    w['PearlPole', 'x'], w['PearlPole', 'y'], w['PearlPole', 'z'] = bx + ox, by + oy, bz + 1.05
    w['PearlPole', 'a'], w['PearlPole', 'c'] = tilt, bc + spin

    # the lions: dance on their marks on the hour; one steps out at half past, left on even hours
    for side, name in ((-1, 'lion_left'), (1, 'lion_right')):
        act = 'LionL' if side < 0 else 'LionR'
        hx, hy = L.HOME[name]
        x, y, z, c, nod, shake = hx, hy, 0.0, 0.0, 0.0, 0.0
        if t < 24:
            # out to the mark; home: turn, walk to the square in front of the bay, turn back, and back in facing the
            # camera (turning inside the 2.6 m bay swept its sides)
            mx, my = L.LION_MARKS[name]
            o, r1, r2 = sm((t - 0.5) / 3.5), sm((t - 17) / 2.8), sm((t - 21.5) / 2)
            x = hx + (mx - hx) * o + (hx - mx) * r1
            y = hy + (my - hy) * o + (L.PRE_HOME_Y - my) * r1 + (hy - L.PRE_HOME_Y) * r2
            u = t - 4
            dance = sm(u / 0.8) * (1 - sm((t - 15.2) / 0.8))
            walk = (sm((t - 0.5) / 0.6) * (1 - sm((t - 3.4) / 0.6)) + sm((t - 17) / 0.6) * (1 - sm((t - 19.2) / 0.6))
                    + sm((t - 21.5) / 0.5) * (1 - sm((t - 23) / 0.5)))
            z = -0.16 * dance * (0.5 - 0.5 * cosr(u / 1.5)) + 0.06 * walk * abs(sinr(t / 0.45))
            c = -side * (0.5 * sm(t - 16) + 0.5 * sm((t - 19.8) / 1.5) + 0.05 * dance * sinr(u / 3))
            nod, shake = 0.05 * dance * sinr(u / 0.75), 0.07 * dance * sinr(u / 1.1)
        elif 1800 <= tm < 1800 + SOLO_LEN and (hour % 2 == 0) == (side < 0):
            s = tm - 1800
            f = solo(s)
            y = hy - L.SOLO_STEP['lion'] * f
            nod, shake = 0.06 * f * sinr(s / 0.7), 0.08 * f * sinr(s / 1.0)
        w[act, 'x'], w[act, 'y'], w[act, 'z'], w[act, 'c'] = x, y, z, c
        ox, oy = rot2(0.0, -0.95, c)
        w[act + 'Head', 'x'], w[act + 'Head', 'y'], w[act + 'Head', 'z'] = x + ox, y + oy, 0.95 + z
        w[act + 'Head', 'a'], w[act + 'Head', 'c'] = nod, c + shake

    # the drummer: plays on its mark on the hour, a short pattern at a quarter to
    hx, hy = L.HOME['drummer']
    x, y, c, strike, rock = hx, hy, 0.0, 0.0, 0.0
    if t < 24:
        mx, my = L.DRUMMER_MARK
        o, r1, r2 = sm((t - 1) / 3), sm((t - 17.3) / 1.8), sm((t - 20.3) / 1.8)
        x = hx + (mx - hx) * o + (hx - mx) * r1
        y = hy + (my - hy) * o + (L.PRE_HOME_Y - my) * r1 + (hy - L.PRE_HOME_Y) * r2
        c = 0.5 * sm((t - 16.5) / 0.8) + 0.5 * sm(t - 19.1)
        u = t - 4
        play = sm(u / 0.6) * (1 - sm((t - 15.5) / 0.6))
        strike, rock = play * (0.10 + 0.10 * sinr(u / 0.5)), play * 0.06 * sinr(u)
    elif 2700 <= tm < 2700 + SOLO_LEN:
        s = tm - 2700
        f = solo(s)
        y = hy - L.SOLO_STEP['drummer'] * f
        strike = f * (0.12 + 0.12 * sinr(s / 0.4))
    w['Drummer', 'x'], w['Drummer', 'y'], w['Drummer', 'c'] = x, y, c
    w['Sticks', 'x'], w['Sticks', 'y'], w['Sticks', 'z'] = x, y, 1.32
    w['Sticks', 'a'], w['Sticks', 'b'], w['Sticks', 'c'] = strike, rock, c

    # the carp counts the hour: n leaps, the first at :01, 1.4 s apart, each 0.8 s; the lids open and close
    n = fmod(hour, 12) or 12
    lid, cx, cz, cb = 0.0, L.POOL['x'], L.CARP_HIDDEN_Z, 0.0
    if t < 24:
        lid = 0.3 * sm(t / 0.8) * (1 - sm((t - 18) / 1.5))
        end = L.CALL_FIRST + (n - 1) * L.CALL_GAP + L.LEAP_LEN
        cz = L.CARP_HIDDEN_Z + (L.CARP_READY_Z - L.CARP_HIDDEN_Z) * (sm(t) - sm((t - end - 0.4) / 1.2))
        k = math.floor((t - L.CALL_FIRST) / L.CALL_GAP)
        u = (t - L.CALL_FIRST - k * L.CALL_GAP) / L.LEAP_LEN
        if 0 <= k < n and u < 1:
            cz += L.CARP_APEX * 4 * u * (1 - u)
            cx += (u - 0.5) * 0.8
            cb = (u - 0.5) * 0.32
    w['LidL', 'b'], w['LidR', 'b'] = -lid, lid
    w['Carp', 'x'], w['Carp', 'z'], w['Carp', 'b'] = cx, cz, cb

    # the boat: moored at the landing, west under the bridge, turns, back; six round trips an hour
    q = fmod(tm, L.BOAT_PERIOD)
    if q < 30:
        bx = L.BOAT_EAST
    elif q < 270:
        g = (q - 30) / 240
        bx = L.BOAT_EAST + (L.BOAT_WEST - L.BOAT_EAST) * (g - sinr(g) / TAU)
    elif q < 330:
        bx = L.BOAT_WEST
    elif q < 570:
        g = (q - 330) / 240
        bx = L.BOAT_WEST + (L.BOAT_EAST - L.BOAT_WEST) * (g - sinr(g) / TAU)
    else:
        bx = L.BOAT_EAST
    w['Boat', 'x'] = bx
    w['Boat', 'z'] = L.WATER_Z + 0.03 * sinr(tm / 3.1)
    w['Boat', 'c'] = 0.5 + 0.5 * sm((q - 270) / 60) + 0.5 * sm((q - 570) / 30)

    # life: the willow sways in three pieces, the lanterns swing, the water glints drift
    for tree in range(len(L.WILLOWS)):
        cells[L.WILLOW_CELL0 + tree] = int(tree < trees)
        if tree < trees:
            for i, name in enumerate(L.willow_groups(tree)):
                w[name, 'a'] = .010 * sinr(tm / 7 + i * .31 + tree * .17)
                w[name, 'b'] = .008 * cosr(tm / 9 + i * .23 + tree * .17)
    for i in range(len(L.LANTERNS)):
        a, b = 0.02 * sinr(tm / 2.3 + i * 0.37), 0.015 * cosr(tm / 2.9 + i * 0.21)
        for name in (f'Lantern{i}', f'LanternLit{i}'):
            w[name, 'a'], w[name, 'b'] = a, b
    w['WaterGlints', 'x'] = W.water_sway(tm)        # 0.13 m: the director's since cb6e40bef (this said 0.12)
    w['LanternReflections', 'x'] = 0.06 * sinr(tm / 5)

    # day, dusk, night and dawn: the sky domes and the two lights, from the shared day-night module
    # (docs/howto/cuckoo-clock-village/day-night-and-sky.md). Draw only the dome layers this moment needs: on cast1 the
    # three stacked full-screen domes cost 6 to 7 fps (plan "Built", Device). By day the day dome alone, by night the
    # night dome alone; all three only while dawn or dusk crossfades them.
    day = DNS.daylight(sod, L.DAWN, L.DUSK)
    warm = DNS.warmth(day)
    sky_writes, sky_cells = DNS.sky(day, warm, 'LanternSky', L.SKY_CELLS)
    w.update(sky_writes)
    w.update(DNS.light_writes(L.LIGHTS, day, warm))
    cells.update(sky_cells)
    mod = hour * 60 + minute
    for i in range(L.LIT_GROUPS):                   # the window groups' fixed stagger (the module's window_lit)
        cells[L.LIT_CELL0 + i] = DNS.window_lit(i, hour, minute, lights=lights)
    cells[L.LANTERN_CELL] = 1 if lights and (mod >= 1040 or mod < 345) else 0

    # the camera: Journey (four laps a quarter, held at the front for each show) or Still
    pose = camera(minute, second, still)
    for name in ('Camera', 'cs_wide'):
        w[name, 'x'], w[name, 'y'], w[name, 'z'] = pose[:3]
    w['LookAt', 'x'], w['LookAt', 'y'], w['LookAt', 'z'] = pose[3:]
    return w, cells


def selftest():
    # the loop closes and its heading is continuous (up to whole turns)
    x0, y0, c0 = path(0)
    x1, y1, c1 = path(LOOP - 1e-9)
    assert math.dist((x0, y0), (x1, y1)) < 1e-6 and abs(frac(c1 - c0 + 0.5) - 0.5) < 1e-6
    prev = path(0)
    for i in range(1, 3142):
        cur = path(i * LOOP / 3141)
        assert math.dist(prev[:2], cur[:2]) < 0.011, i
        assert abs(frac(cur[2] - prev[2] + 0.5) - 0.5) < 0.003, i     # a 0.7 m turn: 0.0022 rev per step
        prev = cur
    assert abs(head_distance(T1) - LOOP) < 1e-9 and abs(head_distance(T1 - RAMP) - (LOOP - SPEED * RAMP / 2)) < 1e-9
    # at rest the dragon lies folded along its bay, the head at its home
    w, _ = frame(10, 8, 0)
    assert math.dist((w['Dragon0', 'x'], w['Dragon0', 'y']), L.HEAD_HOME) < 1e-6
    assert math.dist((w['Dragon4', 'x'], w['Dragon4', 'y']), path(LOOP - 4 * L.DRAGON_SPACING)[:2]) < 1e-6
    for t in (0.0, 24.0, 30.0):
        a, _ = frame(10, 0, t)
        assert all(abs(a[k] - w[k]) < 1e-9 for k in a if k[0].startswith(('Dragon', 'Carrier', 'Lion', 'Drummer'))), t
    # paths never cross: every pair of performers stays apart through the hour show and the solos
    bodies = {'Dragon%d' % k: .45 for k in range(5)} | {'PearlBearer': .35, 'LionL': .95, 'LionR': .95, 'Drummer': .4}
    near = 9.9
    for i in range(0, 2401):
        t = i / 100
        p, _ = frame(10, 0, t)
        names = list(bodies)
        for a in range(len(names)):
            for b in range(a + 1, len(names)):
                na, nb = names[a], names[b]
                if na.startswith('Dragon') and nb.startswith('Dragon'):
                    continue
                d = math.dist((p[na, 'x'], p[na, 'y']), (p[nb, 'x'], p[nb, 'y'])) - bodies[na] - bodies[nb]
                near = min(near, d)
                assert d > 0.05, (t, na, nb, d)
    # nobody walks through a wall: whatever reaches past the back wall's face stays inside a bay opening (Will,
    # 2026-12-02: the first loop's dragon "entered thru a wall, missed the door by a little")
    openings = [(cx - w / 2 + 0.12, cx + w / 2 - 0.12) for _, cx, w, _ in L.BAYS]

    def outline(p, name):
        x, y = p[name, 'x'], p[name, 'y']
        c = p.get((name, 'c'), 0.0)
        if name.startswith('Dragon'):
            return [(x + dx, y + dy, 0.28) for dx, dy in (rot2(0, -0.56, c), rot2(0, 0.56, c))]
        if name.startswith('Carrier'):
            dx, dy = rot2(-0.32, 0.05, c)
            return [(x + dx, y + dy, 0.25)]
        if name in ('LionL', 'LionR'):
            # the 1.74 m by 0.94 m body: three circles along it, reaching its ends and sides
            return [(x + dx, y + dy, 0.5) for dx, dy in (rot2(0, -0.37, c), rot2(0, 0, c), rot2(0, 0.37, c))]
        if name == 'Drummer':
            dx, dy = rot2(0, -0.5, c)
            return [(x, y, 0.3), (x + dx, y + dy, 0.32)]
        return [(x, y, 0.3)]

    walls = 9.9
    movers = ['Dragon%d' % k for k in range(5)] + ['Carrier%d' % k for k in range(5)] + ['PearlBearer', 'LionL', 'LionR', 'Drummer']
    times = [(10, 0, i / 50) for i in range(1201)] + [(h, m, i / 20) for h, m in ((10, 15), (10, 30), (11, 30), (10, 45)) for i in range(161)]
    for h, m, sec in times:
        p, _ = frame(h, m, sec)
        for name in movers:
            for x, y, r in outline(p, name):
                if y + r > L.WALL_Y0:
                    room = max(min(x - r - a, b - (x + r)) for a, b in openings)
                    room = min(room, L.WALL_Y1 - (y + r))                           # and short of the bay's back
                    walls = min(walls, room)
                    assert room > 0, (h, m, sec, name, round(x, 2), round(y, 2))
    # the carp: twelve leaps at noon, the last starting at :16.4; one at 13:00; none replayed after the show
    def leaping(h, s):
        return frame(h, 0, s)[0]['Carp', 'z'] > L.CARP_READY_Z + 0.05
    assert leaping(12, 16.8) and not leaping(12, 18.0) and leaping(13, 1.4) and not leaping(13, 2.8)
    assert sum(leaping(12, 1.4 + k * 1.4) for k in range(13)) == 12
    assert frame(12, 0, 30)[0]['Carp', 'z'] == L.CARP_HIDDEN_Z
    # the dial and the camera
    assert abs(frame(10, 8, 0)[0]['minute_hand', 'b'] - 48 / 360) < 1e-9
    assert abs(frame(10, 8, 0)[0]['hour_hand', 'b'] - 304 / 360) < 1e-9
    assert frame(10, 0, 10)[0]['cs_wide', 'y'] == L.FRONT[1] and frame(10, 7, 0)[0]['cs_wide', 'y'] != L.FRONT[1]
    assert frame(10, 7, 0, still=1)[0]['cs_wide', 'y'] == L.FRONT[1]
    prev = camera(0, 24.0, 0)
    for i in range(1, 8761):
        t = 24 + i * 0.1                     # through the first quarter, after the hour's hold
        cur = camera(int(t // 60), t % 60, 0)
        assert math.dist(prev[:3], cur[:3]) < 0.25, i
        prev = cur
    print(f'timeline selftest: OK (loop {LOOP:.2f} m at up to {SPEED:.2f} m/s; closest performers {near:.2f} m apart; tightest door {walls:.2f} m; '
          f'dial {L.dial_fraction() * 100:.1f} % of picture height)')


if __name__ == '__main__':
    selftest()
