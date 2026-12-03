#!/usr/bin/env python3
"""Yak gait study: Cloudgate Gompa's caravan yak walking on a plain ground, its four legs in the village's
lateral-sequence walk, filmed by a camera that tracks it. Every pose is a pure function of the wall clock.

The programme is written once with clockexpr: `frame()` evaluates it in Python (the reference) and `script()`
compiles the same statements to the level's zForth director; tests/verify_yak_gait_study_forth.py runs that
script in the engine's VM against `frame`. The gait is not copied: `gompa.yak_legs` is the village's own function
(wflevels/monastery_village/timeline.py), so the study shows exactly what the village does.

The walk loops seamlessly. The yak crosses a TRACK of nine strides in LAP seconds and jumps back; the camera jumps
with it, and the ground's stripes repeat every stride, so the footfalls and the ground repeat exactly (only the sky box's
far corners shift on the horizon). The two shots alternate lap by lap, side-on then three-quarter front, so in the
running level the jump always falls on the cut.

    python3 wflevels/yak_gait_study/gait.py        # self-test, and the gait's measurements (duty factor, slide, swing)
"""
from __future__ import annotations

import importlib
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
VILLAGE = HERE.parent / 'monastery_village'
sys.path.insert(0, str(HERE.parent / 'clock_common'))
from clockexpr import Program, X, absx, floor, fmod, ite, sinr  # noqa: E402


def village(*names):
    """Import Cloudgate Gompa's modules by their plain names from its directory (they import one another that way),
    then forget the names again so no other level picks them up (the same discipline as tests/level_modules.py)."""
    for name in names:
        sys.modules.pop(name, None)
    sys.path.insert(0, str(VILLAGE))
    try:
        mods = [importlib.import_module(name) for name in names]
        for name, mod in zip(names, mods):
            assert Path(mod.__file__).parent == VILLAGE, (name, mod.__file__)
    finally:
        sys.path.remove(str(VILLAGE))
        for name in ('layout', 'timeline', 'yaks', 'yaktex', 'town', 'materials', *names):
            mod = sys.modules.get(name)
            if mod is not None and Path(getattr(mod, '__file__', '') or '.').parent == VILLAGE:
                sys.modules.pop(name)
    return mods


L, gompa = village('layout', 'timeline')

YAK = 'CaravanYak0'                       # the village's lead caravan yak: the same name gives the same mesh and fur
LEGS = [f'{YAK}Legs{tag}' for tag, *_ in gompa.YAK_LEGS]
HEADING = .25                             # revolutions: the yak faces +x (screen-right in the side shot)
CYCLE = 1.6                               # seconds per gait cycle; divides 3600 (the caravan's is 1.61 s)
SPEED = gompa.STRIDE / CYCLE              # 0.4375 m/s (the caravan walks at 0.434 m/s)
CYCLES_PER_LAP = 9
TRACK = CYCLES_PER_LAP * gompa.STRIDE     # 6.3 m
LAP = CYCLES_PER_LAP * CYCLE              # 14.4 s; two laps (one per shot) divide 3600
BOB = .04                                 # the body rises this much twice a cycle
STRIPE = gompa.STRIDE / 4                 # the ground's stripes (17.5 cm): two tones, period 2 * STRIPE, a marker every stride
# Eye and look-at, relative to the yak's ground point. The desktop view is a fixed 60 degree vertical field with a 1 m near
# plane (gfx/authored_view.hp, gfx/gl/display.cc; the camshot's FOV and Hither are not used), so the side shot, kept low
# to see the hooves under the fur skirt, loses the ground within 1 m of the lens: a black band along the frame's bottom,
# below the hooves, which capture.py crops away.
SHOTS = {
    'side': ((0.0, -2.8, .36), (0.0, 0.0, .40)),
    'three-quarter': ((2.6, -2.7, .9), (.2, 0.0, .42)),
}
ROOM = (-20.0, -15.0, -5.0, 20.0, 45.0, 15.0)
ACTORS = [YAK, *LEGS, 'Camera', 'cs_wide', 'LookAt']
INPUTS = {'hr': 'INDEXOF_WALL_HOUR', 'mi': 'INDEXOF_WALL_MINUTE', 'sc': 'INDEXOF_WALL_SECOND'}


def program():
    P = Program('yg', cells_max=40)
    mi, sc = X('v', 'mi'), X('v', 'sc')
    set_, w = P.set, P.write
    set_('t', mi * 60 + sc)
    t = P.var('t')
    set_('lt', fmod(t, LAP))                                     # time within the lap
    lt = P.var('lt')
    set_('bx', lt * SPEED - TRACK / 2)                           # the yak's ground point runs -3.15 m to +3.15 m
    set_('ph', lt / CYCLE)                                       # gait phase in cycles (0 to 9), for the body's bob
    set_('bz', BOB * absx(sinr(P.var('ph'))))
    set_('shot', fmod(floor(t / LAP), 2))                        # 0 side, 1 three-quarter
    bx, ph, bz, shot = P.var('bx'), P.var('ph'), P.var('bz'), P.var('shot')
    w(YAK, 'x', bx)
    w(YAK, 'y', 0.0)
    w(YAK, 'z', bz)
    w(YAK, 'c', HEADING)
    for cell in (3040, 3041, 3042):
        w(YAK, cell, 1.0)
    gompa.yak_legs(P, YAK, 1.0, bx, 0.0, 0.0, HEADING, math.sin(math.tau * HEADING), math.cos(math.tau * HEADING),
                   bx + TRACK / 2, 1.0)                          # on the ground at z = 0, having walked bx + 3.15 m
    side, tq = SHOTS['side'], SHOTS['three-quarter']
    for k, axis in enumerate('xyz'):
        base = bx if axis == 'x' else 0.0
        eye = base + ite(shot < .5, side[0][k], tq[0][k])
        look = base + ite(shot < .5, side[1][k], tq[1][k])
        w('Camera', axis, eye)
        w('cs_wide', axis, eye)
        w('LookAt', axis, look)
    return P


PROGRAM = program()


def frame(hour, minute, second):
    return PROGRAM.run({'hr': hour, 'mi': minute, 'sc': second, 'day': 0}, {})


def at(seconds):
    """frame() at a number of seconds past 10:00 (the study only reads the minute and second)."""
    return frame(10, int(seconds // 60) % 60, seconds % 60)[0]


def script(ix):
    return PROGRAM.forth(ix, INPUTS, ix['Director'], 'Yak gait study director (generated by wflevels/yak_gait_study/gait.py; do not edit)', {})


def hooves(p):
    """World (x, z) of each hoof's sole for a pose: the leg pivots about its hip by its pitch `a` (revolutions)."""
    out = {}
    for name in LEGS:
        a = math.tau * p[name, 'a']
        hip_z = p[name, 'z']
        # the yak faces +x, so the leg's local +y (towards the tail) is world -x; a positive pitch swings the foot back
        out[name] = (p[name, 'x'] - L.YAK_HIP * math.sin(a), hip_z - L.YAK_HIP * math.cos(a))
    return out


def selftest():
    # the yak walks forward at SPEED and stays in its lane
    p0, p1 = at(1.0), at(2.0)
    assert abs((p1[YAK, 'x'] - p0[YAK, 'x']) - SPEED) < 1e-9 and p0[YAK, 'y'] == 0
    # seamless loop: a whole lap later the legs, the bob and the camera relative to the yak are exactly the same, and the
    # yak has moved back by the track length; two laps later the shot is the same too
    for s in (0.3, 5.7, 13.9):
        a, b = at(s), at(s + 2 * LAP)
        for key, v in a.items():
            assert abs(b[key] - v) < 1e-6, (s, key, v, b[key])
    a, b = at(LAP - 1e-4), at(LAP + 1e-4)
    for name in LEGS:
        assert abs(a[name, 'a'] - b[name, 'a']) < 1e-4 and abs(a[name, 'z'] - b[name, 'z']) < 1e-4
    assert abs((a[YAK, 'x'] - b[YAK, 'x']) - TRACK) < 1e-3
    # the ground's stripes repeat every stride, so a jump of TRACK is invisible
    assert abs(TRACK / (2 * STRIPE) - round(TRACK / (2 * STRIPE))) < 1e-9 and abs(gompa.STRIDE / (2 * STRIPE) % 1) < 1e-9
    assert all(abs(3600 / p - round(3600 / p)) < 1e-9 for p in (CYCLE, 2 * LAP))       # continuous across the hour
    # the shots alternate lap by lap
    assert abs(at(1.0)['Camera', 'y'] - SHOTS['side'][0][1]) < 1e-9
    assert abs(at(LAP + 1.0)['Camera', 'y'] - SHOTS['three-quarter'][0][1]) < 1e-9
    # all four legs swing, a quarter cycle apart (lateral sequence: LH, LF, RH, RF)
    lag = {f'{YAK}Legs{tag}': lg for tag, _, _, lg in gompa.YAK_LEGS}
    for name in LEGS:
        swing = [at(i * CYCLE / 40)[name, 'a'] for i in range(40)]
        assert max(swing) > .06 and min(swing) < -.06, (name, max(swing), min(swing))
        for i in range(12):
            s = .37 + i * .29
            shifted = at(s + lag[name] * CYCLE)[name, 'a']
            assert abs(shifted - at(s)[LEGS[0], 'a']) < 1e-9, name
    # the gait as measured on the hooves over one cycle: duty factor, no planted slide, footfall order, lift, swing speed
    m = measure()
    for name in LEGS:
        assert abs(m['duty'][name] - gompa.DUTY) < 2 / SAMPLES, (name, m['duty'][name])
        assert m['slide'][name] < .01, (name, m['slide'][name])                 # m/s: a planted hoof keeps still
        assert m['sink'][name] < 1e-6, (name, m['sink'][name])                  # ... and stays on the ground
        assert abs(m['lift'][name] - gompa.LIFT) < 1e-3, (name, m['lift'][name])
        assert m['swing_speed'][name] < min(3.0, 7 * SPEED), (name, m['swing_speed'][name])
        assert m['angle'][name] < 27, (name, m['angle'][name])                  # degrees either side of the vertical
    order = sorted(LEGS, key=lambda n_: m['touchdown'][n_])
    k = order.index(f'{YAK}LegsRL')
    assert order[k:] + order[:k] == [f'{YAK}Legs{t_}' for t_ in ('RL', 'FL', 'RR', 'FR')], order      # LH, LF, RH, RF
    gaps = sorted(m['touchdown'][n_] for n_ in LEGS)
    assert all(abs(b_ - a_ - .25) < 2 / SAMPLES for a_, b_ in zip(gaps, gaps[1:])), gaps
    # the four legs are independent: no two share a pose for more than a passing instant
    for i, a_ in enumerate(LEGS):
        for b_ in LEGS[i + 1:]:
            same = sum(abs(at(1 + j * .05)[a_, 'a'] - at(1 + j * .05)[b_, 'a']) < 1e-3
                       and abs(at(1 + j * .05)[a_, 'z'] - at(1 + j * .05)[b_, 'z']) < 1e-4 for j in range(64))
            assert same <= 1, (a_, b_, same)
    # no hoof sinks below the ground, and everything stays inside the room
    x0, y0, z0, x1, y1, z1 = ROOM
    for i in range(2 * 288):
        p = at(i * 2 * LAP / 576)
        assert min(z for _, z in hooves(p).values()) > -1e-9
        for name in ACTORS:
            assert x0 < p[name, 'x'] < x1 and y0 < p[name, 'y'] < y1 and z0 < p[name, 'z'] < z1, (name, i)


SAMPLES = 1600                              # per cycle, for measure()


def measure(start=.5):
    """The gait measured on the hooves over one cycle from `start` seconds, per leg: duty factor (fraction of the cycle
    on the ground), the fastest a planted hoof moves over the ground (m/s), how far below the ground a planted hoof's sole
    sits (m), the highest lift (m), the fastest swinging hoof over the ground (m/s), the largest leg angle (degrees),
    touchdown (fraction of the cycle after `start`), and the total distance a planted hoof slides per step (m)."""
    dt = CYCLE / SAMPLES
    poses = [at(start + i * dt) for i in range(SAMPLES + 1)]
    out = {key: {} for key in ('duty', 'slide', 'sink', 'lift', 'swing_speed', 'angle', 'touchdown', 'slip')}
    for name in LEGS:
        feet = [hooves(p)[name] for p in poses]
        down = [z < 1e-9 for _, z in feet]
        speed = [abs(b[0] - a[0]) / dt for a, b in zip(feet, feet[1:])]
        planted = [speed[i] for i in range(SAMPLES) if down[i] and down[i + 1]]
        out['duty'][name] = sum(down[:SAMPLES]) / SAMPLES
        out['slide'][name] = max(planted)
        out['slip'][name] = sum(planted) * dt                    # one stance a cycle
        out['sink'][name] = max(-z for _, z in feet)
        out['lift'][name] = max(z for _, z in feet)
        out['swing_speed'][name] = max(speed)
        out['angle'][name] = max(abs(p[name, 'a']) for p in poses) * 360
        out['touchdown'][name] = next(i for i in range(1, SAMPLES + 1) if down[i] and not down[i - 1]) / SAMPLES
    return out


if __name__ == '__main__':
    selftest()
    print('gait.py selftest: OK')
    m = measure()
    print(f'stride {gompa.STRIDE * 100:.0f} cm, cycle {CYCLE} s, {SPEED:.4f} m/s; swing {(1 - gompa.DUTY) * CYCLE:.2f} s')
    for name in LEGS:
        print(f"{name}: duty factor {m['duty'][name]:.4f}; planted hoof slides {m['slip'][name] * 100:.4f} cm per step "
              f"(fastest {m['slide'][name] * 1000:.4f} mm/s); touchdown at {m['touchdown'][name]:.4f} of the cycle; "
              f"lift {m['lift'][name] * 100:.1f} cm; swing peak {m['swing_speed'][name]:.2f} m/s; "
              f"angle up to {m['angle'][name]:.1f} degrees")
