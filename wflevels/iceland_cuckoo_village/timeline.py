#!/usr/bin/env python3
"""Yule Lads' Cove reference model: every pose as a pure function of the device's local clock (HOWTO T1 to T4).

director.py compiles the same formulas to zForth, and tests/verify_iceland_cuckoo_village_forth.py runs that script
in the engine's VM and compares it with this file. Nothing here keeps state: a start mid-show, a resume or a clock
correction gives the right pose at once, and a missed puffin call is never replayed.

    frame(hour, minute, second, still=0, lights=1, houses=13, numerals=0) -> (writes, cells)
        numerals: the dial's labels, 0 Runes (default), 1 Roman, 2 Arabic (numerals.STYLES)
        writes: {(actor, axis): value}, axis one of x y z a b c (rotations in revolutions) or a mailbox number
        cells:  {global user mailbox: value} (visibility cells)

Plan: docs/plans/2026-12-02-icelandic-cuckoo-village.md, "The show".

    python3 timeline.py        # the self-test
"""
from __future__ import annotations

import math
from pathlib import Path
import random
import sys

import layout as L
import numerals as N
import seasonal

sys.path.append(str(Path(__file__).resolve().parents[1] / 'clock_common'))
import time_of_day as tod  # noqa: E402
DAY_NIGHT = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village/day-night-and-sky'
if str(DAY_NIGHT) not in sys.path:
    sys.path.insert(0, str(DAY_NIGHT))
import day_night as DNS  # noqa: E402  the shared day-night module: sky, lights and windows

TAU = math.tau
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


def rot2(x, y, c):
    """(x, y) turned by heading c (revolutions), as the engine turns a model (x' = x cos - y sin)."""
    return x * cosr(c) - y * sinr(c), x * sinr(c) + y * cosr(c)


def wave(kind, p):
    if kind == 'sin':
        return sinr(p)
    if kind == 'pos':
        return max(0.0, sinr(p))
    if kind == 'abs':
        return abs(sinr(p))
    return 0.5 - 0.5 * cosr(p)                 # lift


# ---- the hour show's shared timing (seconds after the hour) ------------------------------------------------------------
def gate_hour(t):
    """Bay gates: open by :00.8, closing from :22 and shut by :23.5 (plan: gates settle by :24)."""
    return sm(t / 0.8) * (1 - sm((t - 22.0) / 1.5))


def advance(t):
    """The procession's shared advance along the lane: four steps of ADVANCE / 4, one every 3 s from :03.5, each
    walked in the first 1.5 s and held for the gesture in the rest."""
    q = min(4.0, max(0.0, (t - 3.5) / 3))
    return L.ADVANCE / 4 * (math.floor(q) + sm(frac(q) / 0.5))


def envelope_hour(t):
    return sm((t - 3.2) / 0.6) * (1 - sm((t - 15.6) / 0.4))


def walking_hour(t):
    return sm((t - 0.6) / 0.3) * (1 - sm((t - 2.8) / 0.3)) + sm((t - 16.4) / 0.3) * (1 - sm((t - 21.7) / 0.3))


# ---- one lad ------------------------------------------------------------------------------------------------------------
def lad(k, t, solo_s):
    """Body (x, y, z, a, c) and prop (x, y, z, a, b, c) of lad k: in the hour show when t < 24 (t = seconds after the
    hour), in his solo when solo_s is not None (seconds into it), at home otherwise; and his gate's opening, 0 to 1."""
    cast, bay = L.CAST[k], L.BAYS[k]
    hx, hy = L.HOME[k]
    ch = bay['c']
    x, y, c, e, g, walk, ph, tb = hx, hy, ch, 0.0, 0.0, 0.0, 0.0, 0.0
    if t < 24:
        px, py = L.STEP[k]
        ax, ay = L.APPROACH[k]
        mx, my = L.MARKS[k]
        o1, o2 = sm((t - 0.6) / 1.0), sm((t - 1.3) / 1.7)          # home -> doorstep -> mark, by :03
        r1, r2 = sm((t - 16.4) / 3.0), sm((t - 19.8) / 2.1)        # far end -> approach, then back in, by :21.9
        s = advance(t)
        ex = mx - L.ADVANCE                                     # the far end of the advance
        dy = L.lane_y(mx - s) - my
        x = hx + (px - hx) * o1 + (mx - px) * o2 - s + (ax - ex) * r1 + (hx - ax) * r2
        y = hy + (py - hy) * o1 + (my - py) * o2 + dy + (ay - L.lane_y(ex)) * r1 + (hy - ay) * r2
        c = (ch - ch * sm((t - 1.4) / 1.2) - 0.125 * sm((t - 3.2) / 0.6) - 0.375 * sm((t - 16.0) / 1.0)
             + (0.5 + ch) * sm((t - 19.0) / 1.0))
        e = envelope_hour(t)
        ph = (t - 3.2 - L.STAGGER * k) / cast['period']
        walk = walking_hour(t)
        g = gate_hour(t)
        tb = t
    elif solo_s is not None:
        s = solo_s
        f = sm((s - 0.4) / 1.5) * (1 - sm((s - 5.6) / 1.5))
        x, y = hx + bay['nx'] * L.SOLO_STEP * f, hy + bay['ny'] * L.SOLO_STEP * f
        e = sm((s - 1.6) / 0.5) * (1 - sm((s - 5.4) / 0.4))
        ph = (s - 1.6) / cast['period']
        walk = sm((s - 0.4) / 0.3) * (1 - sm((s - 1.9) / 0.3)) + sm((s - 5.6) / 0.3) * (1 - sm((s - 7.1) / 0.3))
        g = sm(s / 0.6) * (1 - sm((s - 7.1) / 0.8))
        tb = s
    w = e * wave(cast['wave'], ph)
    bdz, bda, bdc = cast['body_g']
    z = 0.05 * L.CAST_SCALE * walk * abs(sinr(tb / 0.4)) + bdz * w
    a = bda * w
    c = c + bdc * w
    bx, by, bz = cast['prop_base']
    gdx, gdy, gdz, gda, gdb, gdc = cast['prop_g']
    ox, oy = rot2(bx + gdx * w, by + gdy * w, c)
    prop = (x + ox, y + oy, z + bz + gdz * w, gda * w, gdb * w, c + gdc * w)
    return (x, y, z, a, c), prop, g


def solo_for(minute, second):
    """(lad index, seconds into the solo) during a quarter's 8 s solo, else (None, None). Seconds of the minute, not of
    the hour: in float32 the latter keeps only a quarter of a millisecond near 2700 s (Lantern Bridge's note)."""
    k = L.SOLOS.get(minute)
    if k is not None and second < SOLO_LEN:
        return k, second
    return None, None


# ---- the puffin ----------------------------------------------------------------------------------------------------------
def calls(hour):
    return int(fmod(hour, 12)) or 12


def call_at(hour, t):
    """(call number from 1, phase 0..1) of the bob in progress t seconds after the hour, or (0, 0). A pure function of
    the clock: entering mid-hour shows the bob that is due, and no earlier bob is ever repeated."""
    if t >= 24:
        return 0, 0.0
    k = math.floor((t - L.CALL_FIRST) / L.CALL_GAP)
    u = (t - L.CALL_FIRST - k * L.CALL_GAP) / L.BOB_LEN
    if 0 <= k < calls(hour) and u < 1:
        return k + 1, u
    return 0, 0.0


def puffin(hour, t):
    """Hatch door angle (a, revolutions) and the puffin (y, z, a)."""
    lid, y, z, a = 0.0, L.PUFFIN_HIDDEN_Y, L.SHELF_Z, 0.0
    if t < 24:
        n = calls(hour)
        lid = 0.3 * sm(t / 0.6) * (1 - sm((t - 22.2) / 1.3))
        end = L.CALL_FIRST + (n - 1) * L.CALL_GAP + L.BOB_LEN
        out = sm((t - 0.2) / 0.7) - sm((t - end - 0.4) / 1.2)
        y = L.PUFFIN_HIDDEN_Y + (L.PUFFIN_READY_Y - L.PUFFIN_HIDDEN_Y) * out
        k = math.floor((t - L.CALL_FIRST) / L.CALL_GAP)
        u = (t - L.CALL_FIRST - k * L.CALL_GAP) / L.BOB_LEN
        if 0 <= k < n and u < 1:
            b = 4 * u * (1 - u)
            y -= 0.12 * L.PUFFIN_SCALE * b
            z += 0.08 * L.PUFFIN_SCALE * b
            a = 0.10 * b
    return -lid, y, z, a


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
    so the speed is continuous where legs of different lengths meet."""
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


# ---- the frame -----------------------------------------------------------------------------------------------------------
def frame(hour, minute, second, still=0, lights=1, houses=L.DEFAULT_HOUSES, numerals=N.DEFAULT,
          smoke=1, surf=1, fall=1, grass=1, birds=1, sky=1, sea_motion=1, boat_motion=1, sky_detail=1, time_of_day=0, wind=1,
          wind_cycle=2, smoke_cycle=1, smoke_spacing=31, smoke_drift=160, smoke_rise=240, smoke_opacity=45,
          smoke_size=50, smoke_growth=120, smoke_fade_in=20, smoke_fade_out=55,
          wall_day=0, seasonal_events=1):
    assert numerals in range(len(N.STYLES)), numerals
    w, cells = {}, {}
    t = minute * 60 + second                   # seconds after the hour: the hour show runs while t < 24
    sod = hour * 3600 + t
    sod = tod.SECONDS[time_of_day] or sod      # the setting's hours are the clocks' shared ones

    # the dial
    w['minute_hand', 'b'] = (minute + second / 60) / 60
    w['hour_hand', 'b'] = (fmod(hour, 12) + minute / 60 + second / 3600) / 12

    # the thirteen lads, their props and gates
    solo_k, solo_s = solo_for(minute, second)
    for k in range(L.N):
        n = k + 1
        body, prop, g = lad(k, t, solo_s if k == solo_k else None)
        for axis, v in zip('xyzac', body):
            w[f'Lad{n}', axis] = v
        for axis, v in zip('xyzabc', prop):
            w[f'Prop{n}', axis] = v
        ch = L.BAYS[k]['c']
        w[f'GateL{n}', 'c'] = ch - 0.25 * g
        w[f'GateR{n}', 'c'] = ch + 0.25 * g

    # the puffin and its hatch
    lid, py, pz, pa = puffin(hour, t)
    w['Hatch', 'a'] = lid
    w['Puffin', 'y'], w['Puffin', 'z'], w['Puffin', 'a'] = py, pz, pa

    # life: the boat rocks at its mooring, the sea swells
    w['Boat', 'z'] = L.SEA_Z + boat_motion * 0.04 * sinr(t / L.BOAT_ROCK)
    w['Boat', 'b'] = boat_motion * 0.012 * sinr(t / L.BOAT_ROCK + 0.25)
    w['Sea', 'z'] = L.SEA_Z + sea_motion * 0.05 * sinr(t / L.SEA_SWELL)
    # foam lines run up the black beach and back, each a third of a swell behind the last
    for i in range(L.WAVES_N):
        w[f'Wave{i}', 'y'] = L.WAVE_Y + sea_motion * 0.45 * sinr(t / L.SEA_SWELL + i / 3)
        w[f'Wave{i}', 'z'] = L.SEA_Z + 0.06 + sea_motion * 0.05 * sinr(t / L.SEA_SWELL)
    # the waterfall's streaks fall one pattern step a second (wraps by exactly one step)
    w['FallStreaks', 'z'] = L.FALL_TOP - L.FALL_STEP * frac(t / L.FALL_PERIOD)
    # grass sways in groups; the mechanical puffins on the ledge turn their heads; chimney smoke drifts
    for i in range(len(L.GRASS)):
        w[f'Grass{i}', 'a'] = 0.025 * sinr(t / L.GRASS_PERIODS[0] + i * 0.17)
        w[f'Grass{i}', 'b'] = 0.02 * cosr(t / L.GRASS_PERIODS[1] + i * 0.29)
    for i in range(L.LEDGE_BIRDS):
        w[f'LedgePuffin{i}', 'c'] = 0.12 * sinr(t / L.LEDGE_PERIOD + i * 0.37)
    direction = t * wind / (60, 120, 300, 600)[wind_cycle]
    for i, (wisp, phase) in ((i, wisp) for i in L.SMOKES for wisp in L.WISPS):
        name = f'{wisp}{i + 1:02}'
        x, y, z = L.chimney(i)
        u = frac(t / (6, 9, 12, 18)[smoke_cycle] + i * smoke_spacing / 100 + phase)
        w[name, 'x'] = x + smoke_drift / 100 * u * cosr(direction)
        w[name, 'y'] = y + smoke_drift / 100 * u * sinr(direction)
        w[name, 'z'] = z + smoke_rise / 100 * u
        w[name, 'a'] = -smoke_drift / 4000 * sinr(direction)
        w[name, 'b'] = smoke_drift / 4000 * cosr(direction)
        w[name, 3051] = smoke_opacity / 100 * sm(u * 100 / smoke_fade_in) * (1 - sm((u * 100 - smoke_fade_out) / (100 - smoke_fade_out)))
        for axis in (3040, 3041, 3042):
            w[name, axis] = (smoke_size + smoke_growth * u) / 100

    # day, dusk, night and dawn: the sky domes and the two lights, from the shared day-night module
    # (docs/howto/cuckoo-clock-village/day-night-and-sky.md). Two sets of domes (Sky detail): each takes the opacities;
    # only the chosen one is drawn, and only the layers this moment needs (night alone, day alone, all three while
    # dawn or dusk crossfades them; Lantern Bridge's cast1 lesson)
    day = DNS.daylight(sod, L.DAWN, L.DUSK)
    warm = DNS.warmth(day)
    sky_cells = {}
    for detail, (prefix, layer_cells) in enumerate((('IcelandSky', L.SKY_CELLS), ('IcelandSkyLow', L.LOW_SKY_CELLS))):
        sky_writes, drawn = DNS.sky(day, warm, prefix, layer_cells, drawn=sky and sky_detail == detail)
        w.update(sky_writes)
        sky_cells.update(drawn)
    w.update(DNS.light_writes(L.LIGHTS, day, warm))
    cells.update(sky_cells)

    # houses: the first `houses` sites, and their windows after a fixed dusk stagger
    mod = int(sod // 60)
    for i in range(L.MAX_HOUSES):
        shown = 1 if i < houses else 0
        cells[L.HOUSE_CELL0 + i] = shown
        cells[L.SMOKE_CELL0 + i] = int(bool(shown and smoke))
        cells[L.LIT_CELL0 + i] = DNS.window_lit(i, mod // 60, mod % 60, shown, lights)
    cells[L.LAMP_CELL] = 1 if lights and (mod >= 1040 or mod < 345) else 0
    cells.update({L.SURF_CELL: int(bool(surf)), L.FALL_CELL: int(bool(fall)),
                  L.GRASS_CELL: int(bool(grass)), L.BIRDS_CELL: int(bool(birds))})
    cells[L.YULE_SHOE_CELL] = int(seasonal.shoes_visible(wall_day, seasonal_events))
    # the dial says which half of the day it is (HOWTO D6): the 00-11 ring before noon, the 12-23 ring after, in the
    # Numerals style only; the other two styles' rings are hidden
    cells.update(N.ring_cells(hour, numerals, L.DIAL_CELLS))

    # the camera
    pose = camera(minute, second, still)
    for name in ('Camera', 'cs_wide'):
        w[name, 'x'], w[name, 'y'], w[name, 'z'] = pose[:3]
    w['LookAt', 'x'], w['LookAt', 'y'], w['LookAt', 'z'] = pose[3:]
    return w, cells


# ---- the self-test -------------------------------------------------------------------------------------------------------
BODY_R = 0.42 * L.CAST_SCALE   # a lad's footprint radius, props included at hand height (the widest is 0.42 unscaled)


def positions(w):
    """Every actor's written position (x, y, z), with each parked value filled from the rest pose's fixed axes."""
    out = {}
    for (name, axis), v in w.items():
        if axis in ('x', 'y', 'z'):
            out.setdefault(name, {})[axis] = v
    return out


FIXED = {'Puffin': {'x': L.HATCH['x']}, 'Hatch': {'x': L.HATCH['x'], 'y': L.HATCH['y'], 'z': L.HATCH_HINGE_Z},
         'Boat': {'x': L.BOAT[0], 'y': L.BOAT[1]}, 'Sea': {'x': 0.0, 'y': 0.0}}
FIXED.update({f'Wave{i}': {'x': 0.0} for i in range(L.WAVES_N)})
FIXED.update({'FallStreaks': {'x': L.FALL['x'], 'y': L.RIDGE_Y - 0.12}})
FIXED.update({f'Grass{i}': {'x': g[0], 'y': g[1], 'z': L.ground_z(*g)} for i, g in enumerate(L.GRASS)})
FIXED.update({f'{wisp}{i + 1:02}': dict(zip('xyz', L.chimney(i))) for i in L.SMOKES for wisp, _ in L.WISPS})
FIXED.update({f'Gate{s}{k + 1}': {'x': L.HINGES[k][i][0], 'y': L.HINGES[k][i][1], 'z': 0.0}
              for k in range(L.N) for i, s in enumerate('LR')})


def assert_in_room(w, tag):
    x0, y0, z0, x1, y1, z1 = L.ROOM
    pos = positions(w)
    for name, fixed in FIXED.items():
        pos.setdefault(name, {}).update({k: v for k, v in fixed.items() if k not in pos.get(name, {})})
    for name, p in pos.items():
        for axis, lo, hi in (('x', x0, x1), ('y', y0, y1), ('z', z0, z1)):
            if axis in p:
                assert lo + 0.5 < p[axis] < hi - 0.5, (tag, name, axis, p[axis])


def project(eye, look, point):
    """Screen position (u right, v up, each -1..1 across the 16:9 frame) of a point seen from eye toward look."""
    f = [b - a for a, b in zip(eye, look)]
    fl = math.sqrt(sum(c * c for c in f))
    f = [c / fl for c in f]
    r = [f[1], -f[0], 0.0]
    rl = math.hypot(r[0], r[1])
    r = [c / rl for c in r]
    up = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [b - a for a, b in zip(eye, point)]
    depth = sum(a * b for a, b in zip(d, f))
    half = math.tan(math.radians(L.FOV_V / 2))
    return (sum(a * b for a, b in zip(d, r)) / depth / (half * 16 / 9), sum(a * b for a, b in zip(d, up)) / depth / half)


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    u = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - u * ax, p[1] - a[1] - u * ay)


def selftest():
    assert all(3600 % p == 0 for p in L.PERIODS), 'a repeating pattern whose period does not divide the hour'
    assert all(abs(L.lane_y(x) - y) < 1e-9 for x, y in L.MARKS), 'the plan marks lie on the lane'
    # at rest every lad is home, facing out of his bay, gates shut, puffin in, hatch shut
    rest, _ = frame(10, 8, 0)
    for k in range(L.N):
        assert math.dist((rest[f'Lad{k + 1}', 'x'], rest[f'Lad{k + 1}', 'y']), L.HOME[k]) < 1e-9
        assert abs(rest[f'Lad{k + 1}', 'c'] - L.BAYS[k]['c']) < 1e-12
        assert abs(rest[f'GateL{k + 1}', 'c'] - L.BAYS[k]['c']) < 1e-12
    assert rest['Puffin', 'y'] == L.PUFFIN_HIDDEN_Y and rest['Hatch', 'a'] == 0
    for sec in (0.0, 24.0, 30.0):                           # the show starts and ends at rest
        a, _ = frame(10, 0, sec)
        assert all(abs(a[key] - rest[key]) < 1e-9 for key in a if key[0].startswith(('Lad', 'Prop', 'Gate'))), sec

    # the procession: at :03 every lad is on his own mark; at :16 all have advanced the same distance along the lane
    on3, _ = frame(10, 0, 3.0)
    on16, _ = frame(10, 0, 16.0)
    for k in range(L.N):
        n = k + 1
        mx, my = L.MARKS[k]
        assert math.dist((on3[f'Lad{n}', 'x'], on3[f'Lad{n}', 'y']), (mx, my)) < 0.03, (n, 'not on its mark at :03')
        assert abs(on16[f'Lad{n}', 'x'] - (mx - L.ADVANCE)) < 1e-9, n
        assert abs(on16[f'Lad{n}', 'y'] - L.lane_y(mx - L.ADVANCE)) < 1e-9, n
        back, _ = frame(10, 0, 22.0)
        assert math.dist((back[f'Lad{n}', 'x'], back[f'Lad{n}', 'y']), L.HOME[k]) < 1e-9, (n, 'not home by :22')
        assert frame(10, 0, 23.5)[0][f'GateL{n}', 'c'] == L.BAYS[k]['c'], (n, 'gate open at :23.5')
    # thirteen fixed, non-overlapping marks keeping their order through the whole show
    near, gate_room = 9.9, 9.9
    for i in range(0, 2401):
        t = i / 100
        p, _ = frame(10, 0, t)
        xs = [p[f'Lad{k + 1}', 'x'] for k in range(L.N)]
        assert xs == sorted(xs), (t, 'the line changed order')
        for k in range(L.N):
            a = (p[f'Lad{k + 1}', 'x'], p[f'Lad{k + 1}', 'y'])
            if k + 1 < L.N:
                d = math.dist(a, (p[f'Lad{k + 2}', 'x'], p[f'Lad{k + 2}', 'y'])) - 2 * BODY_R
                near = min(near, d)
                assert d > 0.5, (t, k + 1, d)
            # nobody walks through his own bay's gate leaves
            for side, sgn in (('L', 1), ('R', -1)):
                hx, hy = L.HINGES[k][0 if side == 'L' else 1]
                c = p[f'Gate{side}{k + 1}', 'c']
                tip = (hx + sgn * L.GATE_LEAF * cosr(c), hy + sgn * L.GATE_LEAF * sinr(c))
                room = seg_dist(a, (hx, hy), tip) - BODY_R
                gate_room = min(gate_room, room)
                assert room > 0.02, (t, k + 1, side, room)
    # a lad inside his bay stays clear of its sides (the 2.4 m opening)
    for i in range(0, 2401):
        t = i / 100
        p, _ = frame(10, 0, t)
        for k, bay in enumerate(L.BAYS):
            dx, dy = p[f'Lad{k + 1}', 'x'] - bay['x'], p[f'Lad{k + 1}', 'y'] - bay['y']
            depth = -(dx * bay['nx'] + dy * bay['ny'])         # positive inside the bay
            if depth > -BODY_R:
                side = abs(dx * bay['tx'] + dy * bay['ty'])
                assert side + BODY_R < L.BAY_W / 2, (t, k + 1, round(side, 2))
    # the three solos: out, back home, their own gate only
    for minute, k in L.SOLOS.items():
        n = k + 1
        mid, _ = frame(10, minute, 4.0)
        d = math.dist((mid[f'Lad{n}', 'x'], mid[f'Lad{n}', 'y']), L.HOME[k])
        assert abs(d - L.SOLO_STEP) < 1e-9, (minute, d)
        assert mid[f'GateL{n}', 'c'] < L.BAYS[k]['c'] - 0.2
        others = [j for j in range(L.N) if j != k]
        assert all(mid[f'GateL{j + 1}', 'c'] == L.BAYS[j]['c'] for j in others)
        assert all(math.dist((mid[f'Lad{j + 1}', 'x'], mid[f'Lad{j + 1}', 'y']), L.HOME[j]) < 1e-9 for j in others)
        end, _ = frame(10, minute, 7.95)
        assert math.dist((end[f'Lad{n}', 'x'], end[f'Lad{n}', 'y']), L.HOME[k]) < 1e-9
        assert abs(end[f'GateL{n}', 'c'] - L.BAYS[k]['c']) < 1e-3
    # the puffin: twelve calls at noon and midnight, the last starting at :16.4; one at 13:00; never after the show
    assert [call_at(12, 1.0 + i * 1.4 + 0.1)[0] for i in range(13)] == list(range(1, 13)) + [0]
    assert call_at(12, 16.4 + 0.01)[0] == 12 and call_at(0, 16.5)[0] == 12 and call_at(12, 17.3)[0] == 0
    assert call_at(13, 1.2)[0] == 1 and call_at(13, 2.5)[0] == 0
    assert all(call_at(h, s)[0] == 0 for h in range(24) for s in (24.0, 30.0, 0.5, 900.4, 1801.0))
    assert frame(12, 0, 16.8)[0]['Puffin', 'y'] < L.PUFFIN_READY_Y - 0.05       # mid-bob, leaning out
    assert frame(12, 0, 30)[0]['Puffin', 'y'] == L.PUFFIN_HIDDEN_Y
    assert frame(10, 0, 23.6)[0]['Hatch', 'a'] == 0 and frame(12, 0, 23.6)[0]['Puffin', 'y'] == L.PUFFIN_HIDDEN_Y
    # entry mid-show and clock jumps: the state is the clock's, never a replay. 09:59:59 then 10:00:10 shows call 7 of
    # 10 in progress (calls 1 to 6 are not replayed); a jump back from 10:00:20 to 10:00:04 shows call 3; after a jump
    # past the show nothing calls.
    assert call_at(9, 3599.0)[0] == 0 and call_at(10, 10.0)[0] == 7
    assert call_at(10, 20.0)[0] == 0 and call_at(10, 4.0)[0] == 3
    assert call_at(10, 30.0)[0] == 0
    for h, m, s in ((9, 59, 59.0), (10, 0, 10.0), (10, 30, 4.0), (23, 59, 59.0), (12, 0, 0.0), (0, 0, 0.0)):
        assert frame(h, m, s) == frame(h, m, s)             # pure: same clock, same frame, whatever came before
    p, _ = frame(10, 0, 10.0)
    assert all(abs(p[f'Lad{k + 1}', 'y'] - L.lane_y(p[f'Lad{k + 1}', 'x'])) < 1e-9 for k in range(L.N)), 'on the lane'
    # the dial at 10:08
    assert abs(frame(10, 8, 0)[0]['minute_hand', 'b'] - 48 / 360) < 1e-9
    assert abs(frame(10, 8, 0)[0]['hour_hand', 'b'] - 304 / 360) < 1e-9
    # no figure or prop crosses the dial or the hatch in the held view: their highest points stay below both on screen
    dial_bottom = project(L.FRONT[:3], L.FRONT[3:], (L.DIAL['x'], L.DIAL['y'], L.DIAL['z'] - L.DIAL['r'] - 0.12))[1]
    hatch_bottom = project(L.FRONT[:3], L.FRONT[3:], (L.HATCH['x'], L.HATCH['y'], L.HATCH['z'] - L.HATCH['h'] / 2))[1]
    top = -9.9
    for minute, secs in ((0, [i / 20 for i in range(481)]), (15, [i / 20 for i in range(161)]),
                         (30, [i / 20 for i in range(161)]), (45, [i / 20 for i in range(161)])):
        for sec in secs:
            p, _ = frame(10, minute, sec)
            for k, cast in enumerate(L.CAST):
                n = k + 1
                for pt in ((p[f'Lad{n}', 'x'], p[f'Lad{n}', 'y'], p[f'Lad{n}', 'z'] + cast['height'] + 0.4 * L.CAST_SCALE),
                           (p[f'Prop{n}', 'x'], p[f'Prop{n}', 'y'], p[f'Prop{n}', 'z'] + 1.0 * L.CAST_SCALE)):
                    v = project(L.FRONT[:3], L.FRONT[3:], pt)[1]
                    top = max(top, v)
    assert top < min(dial_bottom, hatch_bottom) - 0.05, (top, dial_bottom, hatch_bottom)
    # and the held view frames the whole stage: every lad, his prop and his gate stay inside the picture's width
    # (the plan's first front eye cut bays 1 and 13 off; found in the first engine capture, 2026-12-09)
    widest = 0.0
    for minute, secs in ((0, [i / 10 for i in range(241)]), (15, [i / 10 for i in range(81)]), (45, [i / 10 for i in range(81)])):
        for sec in secs:
            p, _ = frame(10, minute, sec)
            for k in range(L.N):
                n = k + 1
                pts = [(p[f'Lad{n}', 'x'], p[f'Lad{n}', 'y'], 0.0), (p[f'Prop{n}', 'x'], p[f'Prop{n}', 'y'], 0.5)]
                pts += [(hx + sg * L.GATE_LEAF * cosr(p[f'Gate{sd}{n}', 'c']), hy + sg * L.GATE_LEAF * sinr(p[f'Gate{sd}{n}', 'c']), 0.0)
                        for (hx, hy), sd, sg in ((L.HINGES[k][0], 'L', 1), (L.HINGES[k][1], 'R', -1))]
                for pt in pts:
                    for dx in (-BODY_R, BODY_R):
                        widest = max(widest, abs(project(L.FRONT[:3], L.FRONT[3:], (pt[0] + dx, pt[1], pt[2]))[0]))
    assert widest < 0.98, ('a lad leaves the held view', widest)
    assert L.dial_fraction() >= 0.10, L.dial_fraction()
    # Numerals: in every style and hour exactly one label ring is drawn, the style's own ring for that half of the day,
    # and the runes and Roman rings fit the dial clear of each other, the minute ticks and the boss
    rings = list(N.ring_cells(0, 0, L.DIAL_CELLS))
    assert len(set(rings)) == 5 and not set(rings) & ({L.LAMP_CELL, *L.SKY_CELLS} | set(range(L.HOUSE_CELL0, L.HOUSE_CELL0 + 24))
                                                      | set(range(L.LIT_CELL0, L.LIT_CELL0 + 24))), rings
    for numerals, style in enumerate(N.STYLES):
        for hour in range(24):
            cells = frame(hour, 7, 30.0, numerals=numerals)[1]
            assert [c for c in rings if cells[c]] == [(L.DIAL_CELLS[style] if style == 'roman' else L.DIAL_CELLS[style][hour >= 12])], (style, hour)
    assert frame(3, 0, 0.0)[1] == frame(3, 0, 0.0, numerals=0)[1], 'Runes is the default'
    for style in ('runes', 'roman'):
        assert N.label_fit(style, N.SIZES[style], 0.86 * L.DIAL['r'], 0.1, N.FIT_MARGIN) is None, N.label_fit(style, N.SIZES[style], 0.86 * L.DIAL['r'], 0.1, N.FIT_MARGIN)
    # every actor stays inside the room, parked or not, at random times and all through the shows (Cloudgate pitfall)
    rng = random.Random(1225)
    samples = [(rng.randrange(24), rng.randrange(60), rng.uniform(0, 60)) for _ in range(3000)]
    samples += [(h, m, s / 10) for h in (0, 12) for m in (0, 15, 30, 45) for s in range(0, 250)]
    for h, m, s in samples:
        for still in (0, 1):
            assert_in_room(frame(h, m, s, still=still, houses=rng.randrange(25))[0], (h, m, s, still))
    for houses in (0, L.MAX_HOUSES):                       # both ends of the Houses slider, explicitly
        for h, m, s in samples[::7]:
            for still in (0, 1):
                assert_in_room(frame(h, m, s, still=still, houses=houses)[0], (h, m, s, still, houses))
    # continuity: no pose jumps anywhere in the shows, across the hour and the quarters, or along the Journey
    def jump(a, b):
        worst = 0.0
        for key, v in a.items():
            # A wisp resets to its chimney only after fading away. Its
            # position is not visible across that reset; opacity is.
            if key[0].startswith('Smoke') and key[1] in ('x', 'y', 'z'):
                opacity = (key[0], 3051)
                if max(a[opacity], b[opacity]) < 0.001:
                    continue
            if key in L.SAWTOOTH:
                step = L.SAWTOOTH[key]
                worst = max(worst, abs((b[key] - v + step / 2) % step - step / 2))
            elif key[1] in ('x', 'y', 'z'):
                worst = max(worst, abs(b[key] - v))
            elif key[1] in ('a', 'b', 'c'):
                d = abs((b[key] - v + 0.5) % 1.0 - 0.5)        # a whole turn (the hands at the hour) is no jump
                worst = max(worst, d * 2)                      # a revolution of a 2 m thing: 12 m of travel, roughly
        return worst
    for steps in [[(h, 0, i / 50) for i in range(1501)] for h in (10, 12)] + [[(10, m, i / 50) for i in range(501)]
                                                                              for m in (15, 30, 45)]:
        for (h0, m0, s0), (h1, m1, s1) in zip(steps, steps[1:]):
            assert jump(frame(h0, m0, s0)[0], frame(h1, m1, s1)[0]) < 0.12, (h1, m1, s1)
    for (h0, m0, s0), (h1, m1, s1) in (((9, 59, 59.98), (10, 0, 0.0)), ((10, 14, 59.98), (10, 15, 0.0)),
                                       ((10, 29, 59.98), (10, 30, 0.0)), ((23, 59, 59.98), (0, 0, 0.0)),
                                       ((11, 59, 59.98), (12, 0, 0.0))):
        assert jump(frame(h0, m0, s0)[0], frame(h1, m1, s1)[0]) < 0.12, (h1, m1, s1)
    prev = camera(0, 24.0, 0)
    fastest = 0.0
    for i in range(1, 8761):
        t = 24 + i * 0.1
        cur = camera(int(t // 60), t % 60, 0)
        step = math.dist(prev[:3], cur[:3])
        fastest = max(fastest, step / 0.1)
        assert step < 0.35, i
        prev = cur
    print(f'timeline selftest: OK (closest neighbours {near:.2f} m apart, tightest gate {gate_room:.2f} m, '
          f'Journey up to {fastest:.2f} m/s, lap {(900 - L.HOLD_QUARTER) / L.LAPS_PER_QUARTER:.0f} s, '
          f'widest u={widest:.2f}; figures top out at v={top:.2f} below the dial {dial_bottom:.2f} and hatch {hatch_bottom:.2f}; '
          f'dial {L.dial_fraction() * 100:.1f} % of picture height)')


if __name__ == '__main__':
    selftest()
