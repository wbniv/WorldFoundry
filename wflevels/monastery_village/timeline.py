#!/usr/bin/env python3
"""Cloudgate Gompa: every pose as a pure function of the device's local clock (HOWTO T1 to T4).

The programme is written once with clockexpr (shared with the other villages' tooling): `program()` returns the
statement list, `frame()` evaluates it in Python (the reference) and director.py compiles the very same list to
zForth. tests/verify_monastery_village_forth.py runs that script in the engine's VM against `frame`.

Plan: docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'clock_common'))
from clockexpr import Program, X, absx, cosr, floor, frac, fmod, ite, mn, mx, prop, sinr, sm  # noqa: E402
import layout as L  # noqa: E402

TAU = math.tau
SETTINGS = (('Camera motion', 0), ('Window lights', 1), ('Snowfall', 0))      # label, default
SHOW = 24.0
SOLO = 8.0


def knots():
    n = len(L.JOURNEY)
    d = [math.dist(L.JOURNEY[i][:3], L.JOURNEY[(i + 1) % n][:3]) for i in range(n)]
    total = sum(d)
    out, acc = [], 0.0
    for di in d:
        out.append(acc / total)
        acc += di
    return out + [1.0]


def coefficients(leg):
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


def chain(var, values, edges):
    """values[i] while var < edges[i] (edges has len(values) - 1 entries); the last value otherwise."""
    e = X('c', values[-1])
    for v, edge in zip(reversed(values[:-1]), reversed(edges)):
        e = ite(var < edge, v, e)
    return e


def solo(s):
    return sm(s / 1.5) * (1 - sm((s - 6) / 1.5))


def program():
    P = Program('mg')
    hr, mi, sc, day = (X('v', k) for k in ('hr', 'mi', 'sc', 'day'))
    set_, w = P.set, P.write
    tm = P.var('t')
    set_('t', mi * 60 + sc)
    set_('sod', hr * 3600 + tm)
    set_('mday', hr * 60 + mi)
    t, sod, mday = tm, P.var('sod'), P.var('mday')
    show = t < SHOW
    in15 = (mi > 14.5) & (mi < 15.5) & (sc < SOLO)
    in30 = (mi > 29.5) & (mi < 30.5) & (sc < SOLO)
    in45 = (mi > 44.5) & (mi < 45.5) & (sc < SOLO)

    # the dial
    w('minute_hand', 'b', (mi + sc / 60) / 60)
    w('hour_hand', 'b', (fmod(hr, 12) + mi / 60 + sc / 3600) / 12)

    # the long horns slide out and lift on the hour and at a quarter past
    set_('hornf', ite(show, sm(t / 2) * (1 - sm((t - 20) / 2)), ite(in15, solo(sc), 0)))
    for name, (_, _, _, d) in L.HORNS.items():
        w(name, 3040, L.HORN_REST + (1 - L.HORN_REST) * P.var('hornf'))
        w(name, 'b', d * 0.06 * P.var('hornf'))

    # the masked dancers: out of the door, once round the courtyard, spinning, and back; one dances alone at :45
    cx, cy = L.DANCE_C
    dx, dy = L.DOOR
    set_('ts', mn(t, 30))                          # the show's own clock: frozen once it is over, so nothing grows
    set_('go', sm((t - 1.5) / 3) * (1 - sm((t - 18) / 3)))
    set_('sf', solo(sc))
    for k in range(L.DANCERS):
        a = k / L.DANCERS + P.var('ts') * 0.03
        px, py = cx + 3.0 * cosr(a), cy + 2.4 * sinr(a)
        spin = (1.5 if k % 2 == 0 else -1.5) * P.var('ts')
        name = f'Dancer{k}'
        if k == 0:
            w(name, 'x', ite(show, dx + (px - dx) * P.var('go'), cx))
            w(name, 'y', ite(show, dy + (py - dy) * P.var('go'), cy))
            w(name, 'c', ite(show, spin, 1.7 * sc))
        else:
            w(name, 'x', dx + (px - dx) * P.var('go'))
            w(name, 'y', dy + (py - dy) * P.var('go'))
            w(name, 'c', spin)
        w(name, 'z', L.COURT_Z + .04 + 0.05 * absx(sinr(P.var('ts') / 0.6 + k * .13)))
    P.cell(L.DANCER_CELL, ite(show, 1, 0))
    P.cell(L.SOLO_CELL, ite(show | in45, 1, 0))

    # the drummer plays on his mark on the hour and at half past
    mx_, my_ = 10.5, 4.0
    set_('dgo', ite(show, P.var('go'), solo(sc)))
    w('Drummer', 'x', dx + (mx_ - dx) * P.var('dgo'))
    w('Drummer', 'y', dy + (my_ - dy) * P.var('dgo'))
    w('Drummer', 'z', L.COURT_Z + .04)
    w('Drummer', 'a', P.var('dgo') * 0.025 * sinr(ite(show, P.var('ts'), sc) * 1.9))
    P.cell(L.DRUM_CELL, ite(show | in30, 1, 0))

    # the stable yak calls the hour: n lifts of the head, the first at :01, 1.4 s apart
    n = ite(fmod(hr, 12) < 0.5, 12, fmod(hr, 12))
    set_('k', floor((t - L.YAK_CALL_FIRST) / L.YAK_CALL_GAP))
    set_('u', (t - L.YAK_CALL_FIRST - P.var('k') * L.YAK_CALL_GAP) / L.YAK_CALL_LEN)
    pulse = ite(show & (P.var('k') > -.5) & (P.var('k') < n) & (P.var('u') < 1), sinr(P.var('u') / 2), 0)
    w('Yak0Head', 'a', -0.14 * pulse)
    # the herd grazes: each head dips on its own phase
    for i in range(len(L.HERD)):
        w(f'HerdYak{i}Head', 'a', 0.10 * (0.5 - 0.5 * cosr(t / (32 + 5 * i) + 0.21 * i)))
    # prayer wheels turn
    for i in range(len(L.WHEELS)):
        w(f'Wheel{i}', 'c', (0.08 + 0.01 * i) * t)
    # clouds drift
    for i, (x, y, z, r) in enumerate(L.CLOUDS):
        w(f'Cloud{i}', 'x', x + 4.0 * sinr(t / (150 + 20 * i) + .3 * i))
        w(f'Cloud{i}', 'y', y + 2.0 * cosr(t / (190 + 15 * i)))
    # prayer flags ripple, harder on the hour
    gust = sm(t / 2) * (1 - sm((t - 20) / 3))
    for i in range(len(L.STRINGS)):
        P.fin(f'String{i}', t * 0.9 + 0.19 * i, 0.16 + 0.10 * gust)

    # snow: the winter months (December to February) by default, always, or never
    doy = fmod(day, 365.25)
    mode = prop(None, 'Snowfall', 0)
    set_('snow', ite(mode < 0.5, ite((doy < 59.5) | (doy > 334.5), 1, 0), ite(mode < 1.5, 1, 0)))
    for g in range(L.SNOW_GROUPS):
        period = 13 + (g % 3) * 2.5
        u = frac(t / period + g / L.SNOW_GROUPS)
        w(f'SnowFlight{g:02}', 'z', L.SNOW_TOP - u * L.SNOW_FALL)
        w(f'SnowFlight{g:02}', 'x', 3.0 * sinr(t / 17 + g * .13) - 8.0 * u)
        P.cell(L.SNOW_CELL0 + g, ite(P.var('snow') > .5, 1, 0))

    # day, dusk, night and dawn
    set_('daylight', sm((sod - L.DAWN) / 3600) * (1 - sm((sod - L.DUSK) / 3600)))
    dl = P.var('daylight')
    set_('warm', dl * (1 - dl) * 4)
    wm = P.var('warm')
    w('GompaSkyDay', 3051, dl)
    w('GompaSkyWarm', 3051, 0.45 * wm)
    for actor, night, full, glow in L.LIGHTS:
        for cell, a, b, g in zip((3048, 3049, 3050), night, full, glow):
            w(actor, cell, a + dl * (b - a) + wm * g)
    for c in L.SKY_CELLS:
        P.cell(c, 1)
    lights = prop(None, 'Window lights', 1)
    for i in range(L.LIT_GROUPS):
        stagger = (i * 5 % 8) * 7.5
        P.cell(L.LIT_CELL0 + i, ite((lights > .5) & ((mday >= 1050 + stagger) | (mday < 330 + stagger)), 1, 0))

    # the camera: the Journey (three laps a quarter, held at the front for each show) or Still
    H = P.var('hold')
    set_('tq', fmod(mi, 15) * 60 + sc)
    tq = P.var('tq')
    set_('hold', ite(mi < 15, L.HOLD_HOUR, L.HOLD_QUARTER))
    e = L.LAP_EASE
    v = 1 / (1 - e)
    g = P.var('g')
    set_('g', frac(mx(tq - H, 0) / (900 - H) * L.LAPS_PER_QUARTER))
    set_('U', ite(tq < H, 0, ite(g < e, g * g * v / (2 * e), ite(g > 1 - e, 1 - (1 - g) * (1 - g) * v / (2 * e),
                                                                  (g - e / 2) * v))))
    U = P.var('U')
    tau = knots()
    legs = len(L.JOURNEY)
    set_('tau0', chain(U, tau[:legs], tau[1:legs]))
    set_('dtau', chain(U, [tau[i + 1] - tau[i] for i in range(legs)], tau[1:legs]))
    set_('uu', (U - P.var('tau0')) / P.var('dtau'))
    uu = P.var('uu')
    set_('qi', floor(mi / 15))
    set_('qn', ite(tq < 450, P.var('qi'), fmod(P.var('qi') + 1, 4)))
    qn = P.var('qn')
    set_('shotw', ite(tq < 450, 1 - sm((tq - H) / L.SHOT_RELEASE), sm((tq - (900 - L.SHOT_LEAD)) / L.SHOT_LEAD)))
    still = prop(None, 'Camera motion', 0)
    coefs = [coefficients(i) for i in range(legs)]
    names = ('x', 'y', 'z')
    for k in range(6):
        cub = []
        for ci in range(4):
            cub.append(chain(U, [coefs[i][k][ci] for i in range(legs)], tau[1:legs]))
        journey = ((cub[0] * uu + cub[1]) * uu + cub[2]) * uu + cub[3]
        shot = ite(qn < .5, L.FRONT[k], ite(qn < 1.5, L.SHOTS[15][k], ite(qn < 2.5, L.SHOTS[30][k], L.SHOTS[45][k])))
        pose = journey + (shot - journey) * P.var('shotw')
        set_(f'cam{k}', ite(still > .5, L.FRONT[k], pose))
    for k in range(3):
        for actor in ('Camera', 'cs_wide'):
            w(actor, names[k], P.var(f'cam{k}'))
        w('LookAt', names[k], P.var(f'cam{k + 3}'))
    return P


PROGRAM = program()


def frame(hour, minute, second, day=8000, still=0, lights=1, snow=0):
    settings = {'Camera motion': still, 'Window lights': lights, 'Snowfall': snow}
    return PROGRAM.run({'hr': hour, 'mi': minute, 'sc': second, 'day': day}, settings)


def selftest():
    w, cells = frame(10, 8, 0)
    assert abs(w['minute_hand', 'b'] - 48 / 360) < 1e-9 and abs(w['hour_hand', 'b'] - 304 / 360) < 1e-9
    assert cells[L.DANCER_CELL] == 0 and cells[L.SOLO_CELL] == 0 and cells[L.DRUM_CELL] == 0
    assert abs(w['HornL', 3040] - L.HORN_REST) < 1e-9
    # the hour show at noon: dancers visible, the horns out, twelve head lifts and none after
    for sec in (0.0, 12.0, 23.9):
        assert frame(12, 0, sec)[1][L.DANCER_CELL] == 1
    assert frame(12, 0, 12.0)[0]['HornL', 3040] > 0.99 and frame(12, 0, 30.0)[1][L.DANCER_CELL] == 0

    def lifts(h):
        up = False
        count = 0
        for i in range(0, 2400):
            lifted = frame(h, 0, i / 100)[0]['Yak0Head', 'a'] < -0.07
            count += lifted and not up
            up = lifted
        return count
    assert lifts(12) == 12 and lifts(13) == 1 and lifts(0) == 12, (lifts(12), lifts(13))
    assert frame(12, 0, 30.0)[0]['Yak0Head', 'a'] == 0
    # solos
    assert frame(10, 15, 3.0)[0]['HornL', 3040] > 0.9 and frame(10, 30, 3.0)[1][L.DRUM_CELL] == 1
    assert frame(10, 45, 3.0)[1][L.SOLO_CELL] == 1 and frame(10, 45, 3.0)[1][L.DANCER_CELL] == 0
    # dancers never closer than half a metre to one another through the show
    near = 9.9
    for i in range(600, 1600, 5):
        p = frame(10, 0, i / 100)[0]
        for a in range(L.DANCERS):
            for b in range(a + 1, L.DANCERS):
                d = math.dist((p[f'Dancer{a}', 'x'], p[f'Dancer{a}', 'y']), (p[f'Dancer{b}', 'x'], p[f'Dancer{b}', 'y']))
                near = min(near, d)
    assert near > 1.2, near
    # day and night
    assert frame(12, 0, 0)[0]['GompaSkyDay', 3051] > .99 and frame(0, 0, 0)[0]['GompaSkyDay', 3051] < .01
    assert frame(21, 40, 0)[1][L.LIT_CELL0] == 1 and frame(12, 0, 0)[1][L.LIT_CELL0] == 0
    assert frame(21, 40, 0, lights=0)[1][L.LIT_CELL0] == 0
    # snow: winter months by default (Dec 2026 is day 9833 from 2000-01-01), never in July; On and Off override
    dec, jul = 9833, 9833 - 150
    assert frame(12, 0, 0, day=dec)[1][L.SNOW_CELL0] == 1 and frame(12, 0, 0, day=jul)[1][L.SNOW_CELL0] == 0
    assert frame(12, 0, 0, day=jul, snow=1)[1][L.SNOW_CELL0] == 1 and frame(12, 0, 0, day=dec, snow=2)[1][L.SNOW_CELL0] == 0
    # the camera: the front view for each show, still holds it, the Journey moves and is continuous
    fr = L.FRONT
    cam = lambda h, m, s, **k: tuple(frame(h, m, s, **k)[0][a, ax] for a, ax in (('Camera', 'x'), ('Camera', 'y'), ('Camera', 'z')))
    assert math.dist(cam(10, 0, 10), fr[:3]) < 1e-6 and math.dist(cam(10, 7, 0), fr[:3]) > 1
    assert math.dist(cam(10, 7, 0, still=1), fr[:3]) < 1e-6
    assert math.dist(cam(10, 15, 3), L.SHOTS[15][:3]) < 1e-6
    prev = cam(10, 0, 0)
    step = 0.0
    for i in range(1, 18001):
        cur = cam(10 + (i // 36000), int(i / 20 // 60) % 60, (i / 20) % 60)
        step = max(step, math.dist(prev, cur))
        prev = cur
    assert step < 0.2, step
    print(f'timeline selftest: OK (closest dancers {near:.2f} m; dial {L.dial_fraction() * 100:.1f} % of picture height; '
          f'camera moves at most {step * 20:.2f} m/s)')


if __name__ == '__main__':
    selftest()
