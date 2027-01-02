#!/usr/bin/env python3
"""Cloudgate Gompa: every pose as a pure function of the device's local clock (HOWTO T1 to T4).

The programme is written once with clockexpr (shared with the other villages' tooling): `program()` returns the
statement list, `frame()` evaluates it in Python (the reference) and director.py compiles the very same list to
zForth. tests/verify_monastery_village_forth.py runs that script in the engine's VM against `frame`.

Plans: docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md; layout 2, the walkers' paths and portals, and the
Houses, Prayer wheels and Cloud sea settings: docs/plans/2026-12-03-gompa-layout-and-paths.md. The walkers follow the
trips of paths.py (the same timetable the plan's mockup checks), stored as tables, and are never scaled: each appears and
disappears only behind a door, below the stable well or in the tunnel.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'clock_common'))
WATER_MODULE = HERE.parents[1] / 'docs/howto/cuckoo-clock-village/water'
SMOKE_MODULE = HERE.parents[1] / 'docs/howto/cuckoo-clock-village/smoke-and-translucency'
DAY_NIGHT_MODULE = HERE.parents[1] / 'docs/howto/cuckoo-clock-village/day-night-and-sky'
for _module in (WATER_MODULE, SMOKE_MODULE, DAY_NIGHT_MODULE):
    if str(_module) not in sys.path:
        sys.path.insert(0, str(_module))
import time_of_day as TOD  # noqa: E402  the clocks' Time of day setting: the moment each choice shows
import translucency as TR  # noqa: E402  the shared smoke module: smoke_pose and snow_drop, with clockexpr's frac, sm, sinr
import water as W  # noqa: E402  the shared water module: scroll_offset, with clockexpr's frac
import day_night as DNS  # noqa: E402  the shared day-night module: daylight with clockexpr's sm, sky with its ite, the lights
from clockexpr import Program, X, absx, asinr, cosr, floor, frac, fmod, ite, mn, mx, prop, sinr, sm, sqrtx, trow, tseg, tval  # noqa: E402
import layout as L  # noqa: E402
import mani  # noqa: E402
import paths as PA  # noqa: E402

TAU = math.tau
SETTINGS = (('Camera motion', 0), ('Window lights', 1), ('Snowfall', 0), ('Houses', L.HOUSES_DEFAULT),
            ('Prayer wheels', L.PRAYER_WHEELS_DEFAULT), ('Cloud sea', 0))      # label, default (the director reads these)
SHOW = 24.0
SOLO = 8.0
HORN_HOUR_END = 28.0                                    # the long horns are back on their stands
HORN_HOUR_SWELLS, HORN_SOLO_SWELLS = (2.0, 20), (1.2, 4)   # the first swell's second, how many follow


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
    e = values[-1] if isinstance(values[-1], X) else X('c', values[-1])
    for v, edge in zip(reversed(values[:-1]), reversed(edges)):
        e = ite(var < edge, v, e)
    return e


OPEN = .22                      # the door leaves swing 79 degrees
YAK_ARCH = 24.0                  # the hour dolly's extra height at mid-flight (4 x 6 m), to clear the wheel row
YAK_OUT = 3.2                   # how far the stable yak walks out
# ... and when, in seconds from the hour (smoothsteps). It leaves the stable 8 s before the hour and stands in the courtyard
# as the hour strikes, a second before its first call: 0.40 m/s on average (the caravan's 0.35 to 0.44), 0.60 m/s at most,
# so its shortest swing is 0.38 s (cattle: 0.45 s). It backs in after the last of twelve calls (17.2 s) and is home by the
# show's end at 24 s: 0.49 m/s on average. Until 2026-12-03 it was 2.6 s out (1.85 m/s at most, a 0.12 s swing) and 3.5 s back.
YAK_LEAVE, YAK_OUT_SECONDS = -8.0, 8.0
YAK_RETURN, YAK_BACK_SECONDS = 17.5, 6.5
YAK_BOB = .065                  # the body's rise twice a gait cycle at mid-walk (the caravan's .05 at size 1, for size 1.3)
NIGHT_DROP = 1.0                # the Journey flies this much lower at night
LAMP_PERIODS = (1.8, 2.4, 3.6)  # all divide 3600 s, so a flicker is continuous across the hour


def ease(g):
    e = L.LAP_EASE
    v = 1 / (1 - e)
    if g < e:
        return g * g * v / (2 * e)
    if g > 1 - e:
        return 1 - (1 - g) * (1 - g) * v / (2 * e)
    return (g - e / 2) * v


# The yaks' walk (plan docs/plans/2026-12-03-yak-gait-study.md, "Planted hooves"). Each leg is a rigid column pivoting at
# its hip. In stance (DUTY of the cycle) its hoof stays exactly where it landed: the hoof's offset ahead of the hip falls
# linearly with the distance walked, so the leg's angle is the arcsine of that offset over the leg's length, and the hip
# rides at L cos(angle) above the ground (the hoof neither slides nor lifts). In swing the hoof travels back to the front
# on a cubic whose end slopes match the stance's, so it leaves and meets the ground at ground speed zero, and lifts on a
# sine-squared arc. The phase is distance over stride, never time, so a hoof stays planted at any speed, however the
# walk accelerates. Duty factor 0.75 and a 0.70 m stride at size 1 (a 26 degree reach either side of the vertical):
# measured cattle walk at 0.66 with a 0.45 s swing (Tijssen et al. 2021); our yaks amble at about 0.43 m/s, and at a
# slower walk the swing keeps its length while the stance grows, so a 1.6 s cycle with a 0.4 s swing.
DUTY = .75                      # the fraction of the cycle a hoof is on the ground
STRIDE = .70                    # metres walked in one gait cycle by a yak of size 1 (a yak of size s strides STRIDE * s)
REACH = DUTY * STRIDE / (2 * L.YAK_HIP)        # sine of the leg's angle at touchdown and lift-off (0.4375: 25.9 degrees)
LIFT = .06                      # how high a swinging foot lifts, in metres at size 1
GAIT = .07                      # the swing of a person's legs, in revolutions
_R = (1 - DUTY) / DUTY          # the swing cubic, from behind (-1) to ahead (+1) with end slopes matching the stance's
SWING = (-4 - 4 * _R, 6 + 6 * _R, -2 * _R, -1.0)                 # cubic coefficients, highest power first
YAK_SY = {'F': -.55, 'R': .6}


# tag, x, y, touchdown phase: the bovine lateral-sequence walk, each hind foot followed by the fore foot on its side a
# quarter cycle later (LH, LF, RH, RF)
YAK_LEGS = (('RL', -.3, .6, 0.0), ('FL', -.3, -.55, .25), ('RR', .3, .6, .5), ('FR', .3, -.55, .75))


def rest_stride(distance, s):
    """The stride, near STRIDE * s, that walks `distance` in a whole number of quarter cycles. A yak that stops after it
    then stands at a quarter phase, where (DUTY being 3/4) one hoof has just landed and the next not yet lifted: all four
    are on the ground and none needs to move while it stands."""
    return distance / (round(distance / (STRIDE * s) * 4) / 4)


def leg_pose(cyc, reach=REACH):
    """Plain-Python twin of yak_legs' leg, for previews and tests: (sine of the hoof's offset ahead of the hip over the
    leg length, lift over LIFT) at a phase `cyc` (cycles since touchdown)."""
    cyc %= 1.0
    if cyc < DUTY:
        return reach * (1 - 2 * cyc / DUTY), 0.0
    g = (cyc - DUTY) / (1 - DUTY)
    a, b, c, d = SWING
    return reach * (((a * g + b) * g + c) * g + d), (1 - math.cos(TAU * g)) / 2


def yak_legs(P, body, s, bx, by, gz, c, csin, ccos, dist, scale=None, stride=None, grade=None):
    """Pose a walking yak's four legs about their own hips (see DUTY): `dist` is how far it has walked (metres; it may run
    backwards), `gz` the ground under it, `s` its size and `scale` its grow-in (the gait itself ignores the grow-in).
    `grade` is how steeply the ground rises ahead of it: each hip is where the pitched body carries it, and each hoof
    stands on the slope under it."""
    w, set_ = P.write, P.set
    k = s * (1.0 if scale is None else scale)
    stride = STRIDE * s if stride is None else stride
    reach = DUTY * stride / (2 * L.YAK_HIP * s)
    a3, a2, a1, a0 = SWING
    set_(f'{body}gp', dist / stride)                                # gait phase, in cycles
    for tag, sx, sy, lag in YAK_LEGS:
        name = f'{body}Legs{tag}'
        back = sy * k + (0 if grade is None else L.YAK_HIP * k * grade)        # the hip, behind the body's centre
        w(name, 'x', bx + sx * k * ccos - back * csin)
        w(name, 'y', by + sx * k * csin + back * ccos)
        set_(f'{name}q', frac(P.var(f'{body}gp') - lag))           # cycles since this hoof's touchdown
        q = P.var(f'{name}q')
        g = (q - DUTY) / (1 - DUTY)                                  # swing progress, 0 to 1
        set_(f'{name}r', ite(q < DUTY, reach * (1 - q * (2 / DUTY)), reach * (((a3 * g + a2) * g + a1) * g + a0)))
        r = P.var(f'{name}r')                                        # the hoof's offset ahead of the hip, over the leg length
        slope = 0 if grade is None else grade * (L.YAK_HIP * k * r - back)
        w(name, 'z', gz + slope + L.YAK_HIP * k * sqrtx(1 - r * r) + ite(q < DUTY, 0, LIFT * k * .5 * (1 - cosr(g))))
        w(name, 'a', -asinr(r))                                      # a positive pitch swings the hoof back
        w(name, 'c', c)
        if scale is not None:
            for cell in (3040, 3041, 3042):
                w(name, cell, scale)


def leg_routine(P):
    """The zForth word that works out one leg of a yak on a route (route_legs sets its parameters, and writes the leg).

    Each stance of each leg owns one fixed point in the world, where the hoof belongs when the body is half way through
    the stance. A planted hoof stays on it; a swinging hoof glides from one to the next (a smoothstep, so it leaves and
    lands at ground speed zero). The leg pitches and rolls from its hip to the hoof, so nothing slides on a bend, in a
    turn or while backing out of a stall. Straight ahead this is yak_legs' walk exactly."""
    set_, v, b = P.set, P.var, L.BRIDGE

    def spot(k, later):
        """The fixed point of the stance after `later` more: rl{k}x, y, z, and the body's heading there, rl{k}h."""
        set_('rlu', (v('rln') + later + v('rllag') + DUTY / 2) * v('rlstride'))          # metres walked at mid-stance
        u, end = v('rlu'), v('rlend')
        # where that is along the route: the caravan turns back at its end; the pack yak turns round out of sight (rlway
        # 1 up, 2 down), so a spot beyond the end just carries on
        set_('rls', ite(v('rlway') < .5, end - absx(u - end), ite(v('rlway') < 1.5, u, 2 * end - u)))
        at, table = v('rls'), v('rltable')
        set_('rlk', tseg(table, at))
        col = lambda c: tval(table, v('rlk'), at, c)
        set_('rlx', col(0))
        x = v('rlx')
        set_('rlw', mn(mx((x - b['x0']) / (b['x1'] - b['x0']), 0), 1))          # on the bridge: the deck, its sag and its dip
        on = sm((x - b['x0'] + .3) / .6) * (1 - sm((x - b['x1'] + .3) / .6))
        set_(f'rl{k}h', col(3) + v('rlround') * sm((u - end - v('rlback')) / v('rlease')) + v('rlflip'))
        set_('rlsin', sinr(v(f'rl{k}h')))
        set_('rlcos', cosr(v(f'rl{k}h')))
        # how steeply the ground rises ahead of the yak, and how far behind the body's centre the hoof belongs: under the
        # hip, which a pitched body carries
        set_('rlg', col(4) * ite(v('rlway') < .5, ite(u < end, 1, -1), 3 - 2 * v('rlway')))
        set_('rlb', v('rlsy') + v('rlpitch') * v('rlhip') * v('rlg'))
        set_(f'rl{k}x', x + v('rlsx') * v('rlcos') - v('rlb') * v('rlsin'))
        set_(f'rl{k}y', col(1) + v('rlsx') * v('rlsin') + v('rlb') * v('rlcos'))
        set_(f'rl{k}z', col(2) + (.1 - .14 * v('load')) * on - 4 * b['sag'] * v('rlw') * (1 - v('rlw')) - v('rlb') * v('rlg'))

    with P.routine('leg'):
        set_('rlp', v('rlwalked') / v('rlstride') - v('rllag'))
        set_('rln', floor(v('rlp')))
        set_('rlq', mx((v('rlp') - v('rln') - DUTY) / (1 - DUTY), 0))               # swing progress, 0 while planted
        spot('A', 0)
        with P.when(v('rlq') > 0):
            spot('B', 1)
            set_('rle', sm(v('rlq')))
            for ax in 'xyzh':
                set_(f'rlA{ax}', v(f'rlA{ax}') + (v(f'rlB{ax}') - v(f'rlA{ax}')) * v('rle'))
            set_('rlAz', v('rlAz') + LIFT / L.YAK_HIP * v('rlhip') * .5 * (1 - cosr(v('rlq'))))
        back = v('rlsy') + v('rlhip') * v('rllean')                                # the hip, behind the body's centre
        set_('rlhx', v('rlbx') + v('rlsx') * v('rlbcos') - back * v('rlbsin'))
        set_('rlhy', v('rlby') + v('rlsx') * v('rlbsin') + back * v('rlbcos'))
        set_('rlsin', sinr(v('rlAh')))
        set_('rlcos', cosr(v('rlAh')))
        dx, dy = v('rlAx') - v('rlhx'), v('rlAy') - v('rlhy')
        set_('rlf', (dy * v('rlcos') - dx * v('rlsin')) / v('rlhip'))             # the hoof behind its hip, and to its side,
        set_('rll', (dx * v('rlcos') + dy * v('rlsin')) / v('rlhip'))             # over the leg's length
        set_('rlr', sqrtx(1 - v('rlf') * v('rlf')))


def route_legs(P, body, s, u, stride, table, end, bx, by, csin, ccos, turn=(0, 1, 0), way=0, flip=0, lean=None):
    """Pose the four legs of a yak that walks a route (leg_routine). `u` is how far it has walked, out and back: it only ever
    rises. `table` holds the route (s, x, y, z, heading, climb), `end` its length, `turn` how it turns round after `end`
    (TURN_OUT), `way` and `flip` the pack yak's direction, `lean` its body's pitch, as a climb."""
    w, set_, v = P.write, P.set, P.var
    for name, value in (('walked', u), ('stride', stride), ('table', table), ('end', end), ('back', turn[0]), ('ease', turn[1]),
                        ('round', turn[2]), ('way', way), ('flip', flip), ('hip', L.YAK_HIP * s), ('bx', bx), ('by', by),
                        ('bsin', csin), ('bcos', ccos), ('pitch', 0 if lean is None else 1), ('lean', 0 if lean is None else lean)):
        set_('rl' + name, value)
    for tag, sx, sy, lag in YAK_LEGS:
        name = f'{body}Legs{tag}'
        set_('rlsx', sx * s)
        set_('rlsy', sy * s)
        set_('rllag', lag)
        P.call('leg')
        w(name, 'x', v('rlhx'))
        w(name, 'y', v('rlhy'))
        w(name, 'z', v('rlAz') + v('rlhip') * sqrtx(v('rlr') * v('rlr') - v('rll') * v('rll')))
        w(name, 'a', asinr(v('rlf')))
        w(name, 'b', -asinr(v('rll') / v('rlr')))
        w(name, 'c', v('rlAh'))


def person_legs(P, body, bx, by, bz, c, csin, ccos, phase, amp, scale=None):
    w = P.write
    k = 1.0 if scale is None else scale
    for tag, sx, sign in (('L', -.09, 1), ('R', .09, -1)):
        name = f'{body}Leg{tag}'
        w(name, 'x', bx + sx * k * ccos)
        w(name, 'y', by + sx * k * csin)
        w(name, 'z', bz + (L.PERSON_HEM + .03) * k)
        w(name, 'a', sign * GAIT * 1.1 * amp * sinr(phase))
        w(name, 'c', c)
        if scale is not None:
            for cell in (3040, 3041, 3042):
                w(name, cell, scale)


def hoof(w, name, s):
    """World (x, y, z) of a yak leg's hoof sole from a frame's writes: the leg pivots about its hip by its pitch `a`
    (positive swings the hoof back, towards the tail) and its roll `b`, then turns with its heading `c` (the yak faces
    local -y): the engine's Euler order, Matrix34::ConstructEuler."""
    k = L.YAK_HIP * s * w.get((name, 3040), 1.0)  # walkers are never scaled (layout 2); the stable yak's legs carry 1
    a, b, c = TAU * w[name, 'a'], TAU * w.get((name, 'b'), 0.0), TAU * w[name, 'c']
    side, back = -k * math.cos(a) * math.sin(b), k * math.sin(a)
    return (w[name, 'x'] + side * math.cos(c) - back * math.sin(c), w[name, 'y'] + side * math.sin(c) + back * math.cos(c),
            w[name, 'z'] - k * math.cos(a) * math.cos(b))


def planted_slip(body, s, stride, walked, instants, ground):
    """The fastest a planted hoof moves over the ground (m/s) across `instants` (h, m, s; evenly spaced), the phase taken
    from the distance walked (`walked(writes)`); planted means more than 2 % of the cycle from touchdown and lift-off.
    With `ground`, a planted hoof must also be at that height."""
    worst, prev = 0.0, None
    for when in instants:
        w = dict(frame(*when)[0])
        w['_t'] = when[1] * 60 + when[2]                    # seconds into the hour, for walkers whose distance is a formula
        phase = walked(w) / stride
        feet = {tag: hoof(w, f'{body}Legs{tag}', s) for tag, *_ in YAK_LEGS}
        planted = {tag: .02 < (phase - lag) % 1.0 < DUTY - .02 for tag, _, _, lag in YAK_LEGS}
        t_ = when[0] * 3600 + when[1] * 60 + when[2]
        if prev is not None:
            dt = t_ - prev[0]
            for tag in feet:
                if planted[tag] and prev[2][tag]:
                    worst = max(worst, math.dist(feet[tag][:2], prev[1][tag][:2]) / dt)
                    if ground is not None:
                        assert abs(feet[tag][2] - ground) < 1e-6, (body, when, tag, feet[tag][2])
        prev = (t_, feet, planted)
    return worst


def walked_on_route(body, t):
    """Metres the caravan yak or the pack yak has walked of its trip out and back at `t` seconds into the hour, worked out
    from the timetable alone (None while it is not on a trip)."""
    quarter, tq = divmod(t, 900)
    if body == 'PackYak':
        R = COMMON['pk']
        up, back = L.PACK[0], L.PACK[0] + R['time'][-1][0] + L.PACK[1]
        tau = tq - up if tq < back else R['time'][-1][0] - (tq - back)
        if not 0 < tau < R['time'][-1][0]:
            return None
        s = next(a[1] + (b[1] - a[1]) * (tau - a[0]) / (b[0] - a[0]) for a, b in zip(R['time'], R['time'][1:]) if tau <= b[0])
        return s if tq < back else 2 * R['L'] - s
    R, k = CARAVAN_ROUTES[body], sum(tq >= c for c in L.CROSSINGS) - 1
    if k < 0:
        return None
    coming = (quarter * 3 + k) % 2 == 0
    d = min(R['L'], max(0.0, V_YAK * (tq - L.CROSSINGS[k] - R['off_in' if coming else 'off_out'])))
    return d if coming else R['L'] + d


def route_slip(body, s, length, cell, t0, t1, dt=.1, at=None):
    """(stances, the furthest a planted hoof gets from where it landed in metres, the most a leg leans in degrees) for a yak
    on its route, over every moment it is in view from t0 to t1 seconds into the 10:00 hour: bends, turns and stalls included."""
    stride, landed, worst, lean, n_ = rest_stride(length, s), {}, 0.0, 0.0, 0
    for i in range(int((t1 - t0) / dt)):
        t = t0 + i * dt
        w, cells = (at or frame)(10, int(t // 60), t % 60)
        u = walked_on_route(body, t)
        if cells[cell] != 1 or u is None:
            landed = {}
            continue
        for tag, _, _, lag in YAK_LEGS:
            name = f'{body}Legs{tag}'
            stance = math.floor(u / stride - lag)
            lean = max(lean, math.degrees(math.acos(math.cos(TAU * w[name, 'a']) * math.cos(TAU * w.get((name, 'b'), 0.0)))))
            if u / stride - lag - stance < DUTY - .001:
                foot = hoof(w, name, s)
                if (tag, stance) not in landed:
                    landed[tag, stance] = foot
                    n_ += 1
                worst = max(worst, math.dist(foot[:2], landed[tag, stance][:2]))
    return n_, worst, lean


# ---- the walkers: the trips of paths.py, compiled to tables ------------------------------------------------
# Plans docs/plans/2026-12-15-gompa-village-climb.md and docs/plans/2026-12-03-gompa-layout-and-paths.md. Every walker is a
# distance s along its route, a function of the time in the quarter; the route's table gives its feet and heading at s,
# and its visible stretches give its cell. Nobody is ever scaled: a walker is switched off only once it is inside a
# door, below the stable well or in the tunnel, and a trip starts only in daylight (villagers, the pack yak) and is
# never cut part-way.
CARAVAN = ('CaravanYak0', 'CaravanYak1', 'CaravanYak2', 'Herder')
STALL_OF = {'CaravanYak0': 'SS0', 'CaravanYak1': 'SS1', 'CaravanYak2': 'SS2', 'Herder': 'HSs'}
OUT_ORDER = ('CaravanYak2', 'CaravanYak1', 'CaravanYak0', 'Herder')     # outbound the order is reversed: nobody passes
V_YAK = L.SPEED['yak']
GAP_T = L.CARAVAN_GAP / V_YAK
# A caravan yak leaving its stall backs out this far (m), then turns round over this many metres, this way (turns). In the
# corridor the first two turn straight into their way out; the third, with the well straight behind it, turns right round.
TURN_OUT = {'CaravanYak0': (.8, 2.2, -.5), 'CaravanYak1': (.8, 2.2, -.5), 'CaravanYak2': (.2, 3.6, -.5)}
DAY_GATE = .3                   # a villager or the pack yak sets out only while daylight is above this
# The bridge shot of a crossing, coming in and going out: seconds after the crossing starts that it is fully in, and how long it
# holds. The lead yak is on the bridge 14 to 71 s after the start coming in, 177 to 234 s going out. The camera eases over
# from the Journey for 45 s and back for 45 s, and these are times when neither move comes within 3 m of the hall or a
# cliff; clearance.whole_hours fails the build when a change of pace or of CROSSINGS breaks that.
BRIDGE_SHOT = ((38.0, 37.0), (210.0, 12.0))
WHEEL_REACH = 1.3               # distance from a person's centre to the wheel centre
WHEEL_TURN = 3.5                # ... once round, clockwise, eased over this many seconds; each pass adds a turn
SWITCH = .8                     # a villager changes from its house's table to the climb's this far up the lane from the join


def _same_way_back(there, start, back, end):
    assert PA.nodes_of(back, end) == list(reversed(PA.nodes_of(there, start))), (start, end)


def to_well_top(legs):
    return PA.dist_to(legs, 'WLt') + .3


def _caravan():
    legs_out = {w: PA.route(STALL_OF[w], 'BEY') for w in CARAVAN}
    to_well = {w: PA.dist_to(legs_out[w], 'WLt') for w in CARAVAN}
    far = max(to_well.values())
    out = {}
    for j, w in enumerate(CARAVAN):
        legs = PA.route('BEY', STALL_OF[w])
        _same_way_back(legs, 'BEY', legs_out[w], STALL_OF[w])
        out[w] = {'legs': legs, 'rows': PA.route_rows(legs), 'L': PA.route_length(legs), 'spans': PA.visible_spans(legs, w),
                  'turn': TURN_OUT.get(w, (.2, .8, .5)), 'off_in': j * GAP_T, 'off_out': OUT_ORDER.index(w) * GAP_T + (far - to_well[w]) / V_YAK}
        if w != 'Herder':                                            # the stable's narrow corridor
            R = out[w]
            R['rows'] = PA.with_grade(PA.softened(R['rows'], to_well_top(legs), R['L']))
    return out


def _sites():
    """The house sites a villager can ever leave or reach: its quarter's pick modulo every Houses value 1 to 24."""
    picks = list(L.VILLAGER_UP[1]) + list(L.VILLAGER_DOWN[1])
    sites = sorted({p % n for p in picks for n in range(1, L.HOUSES_MAX + 1)})
    return sites


CARAVAN_ROUTES = _caravan()
SITES = _sites()
# The climb is one table for every villager, from the foot of the lane; each house adds its own short path, and joins the
# climb `join` metres up it. A house's table runs on a little way up the lane, so its walker turns onto it.
CLIMB_LEGS = PA.route('Pfoot', 'PT')
HOUSE_ROUTES = {}
for _k in SITES:
    _name = L.HOUSES[_k][0]
    _legs, _up = PA.route(_name + 'i', _name + 'j'), PA.route(_name + 'j', 'PT')
    _same_way_back(_legs + _up, _name + 'i', PA.route('PT', _name + 'i'), 'PT')
    _long = PA.route_length(_legs)
    _on = [r for r in PA.route_rows(_legs + _up) if r[0] <= _long + 4.0]
    HOUSE_ROUTES[_k] = {'legs': _legs, 'rows': PA.pruned(_on), 'L': _long, 'time': PA.time_rows(_legs, 'person'),
                        'spans': PA.visible_spans(_legs, 'Villager0'), 'join': PA.route_length(CLIMB_LEGS) - PA.route_length(_up)}
    assert len(HOUSE_ROUTES[_k]['spans']) == 1 and abs(HOUSE_ROUTES[_k]['spans'][0][0] - HOUSE_ROUTES[0]['spans'][0][0]) < 1e-9
    assert _on[-1][0] > _long + SWITCH + .1, (_name, _on[-1][0] - _long)
C0_LEGS = CLIMB_LEGS + PA.route_via(PA.KORA_WAY) + PA.route('CN', 'HDi')      # up the lane, round the kora, in
C1_LEGS = PA.route('HDi', 'Pfoot')                                              # out of the hall and the gate, down the lane
PACK_LEGS = PA.route('BYi', 'HDi')
_same_way_back(PACK_LEGS, 'BYi', PA.route('HDi', 'BYi'), 'HDi')
COMMON = {}
for _tag, _legs in (('c0', C0_LEGS), ('c1', C1_LEGS), ('pk', PACK_LEGS)):
    _kind = 'yak' if _tag == 'pk' else 'person'
    _rows = PA.route_rows(_legs)
    if _tag == 'pk':
        _rows = PA.softened(_rows, 2.6, 5.4)                             # the sharp corner outside the byre
    COMMON[_tag] = {'legs': _legs, 'rows': PA.pruned(PA.with_grade(_rows) if _tag == 'pk' else _rows, .012), 'L': PA.route_length(_legs),
                    'time': PA.time_rows(_legs, _kind), 'spans': PA.visible_spans(_legs, 'PackYak' if _tag == 'pk' else 'Villager0')}
for _k in SITES:                                     # the villagers' trips are exactly paths.py's routes
    _home, _n = L.HOUSES[_k][0], len(PA.route(L.HOUSES[_k][0] + 'j', 'PT'))
    assert (PA.route(_home + 'i', 'PT') + PA.route_via(PA.KORA_WAY) + PA.route('CN', 'HDi')
            == HOUSE_ROUTES[_k]['legs'] + CLIMB_LEGS[-_n:] + C0_LEGS[len(CLIMB_LEGS):])
    assert PA.route('HDi', _home + 'j') == C1_LEGS[:len(PA.route('HDi', _home + 'j'))]


def _spans_test(sv, spans, end):
    """1 while s is on a visible stretch; a stretch that reaches the route's end stays visible at rest there."""
    e = None
    for a, b in spans:
        hi = b + 1.0 if abs(b - end) < 1e-6 else b
        t = (sv > a) & (sv < hi)
        e = t if e is None else (e | t)
    return e


def _daylight(sod_x):
    return DNS.daylight(sod_x, L.DAWN, L.DUSK, smooth=sm)


def _table_time(P, tab, tv):
    """s at time tv from a (time, s) table."""
    return tval(tab, tseg(tab, tv), tv, 0)


def _entries(rows, spans, wheel):
    """Distances along a route (rows: s, x, y, z, ... with no turn ramps) at which it comes within WHEEL_REACH of the
    wheel on its own level, on a visible stretch: the circle is solved exactly on each segment."""
    wx, wy, wz = wheel[:3]
    out, inside = [], False
    for a, b in zip(rows, rows[1:]):
        dx, dy = b[1] - a[1], b[2] - a[2]
        fx, fy = a[1] - wx, a[2] - wy
        A, B, Cc = dx * dx + dy * dy, 2 * (fx * dx + fy * dy), fx * fx + fy * fy - WHEEL_REACH ** 2
        inside = Cc <= 0
        if A > 1e-12:
            disc = B * B - 4 * A * Cc
            if disc >= 0 and not inside:
                u = (-B - math.sqrt(disc)) / (2 * A)
                if 0 <= u <= 1:
                    sv = a[0] + (b[0] - a[0]) * u
                    z = a[3] + (b[3] - a[3]) * u
                    if abs(z - wz) <= 1.0 and any(lo <= sv <= hi for lo, hi in spans):
                        out.append(sv)
    return out


def _time_at(trows, sv):
    for (ta, sa), (tb, sb) in zip(trows, trows[1:]):
        if sv <= sb or (tb, sb) == trows[-1]:
            return ta + (sv - sa) * (tb - ta) / (sb - sa)


def _site_time(tag, k):
    """Seconds along the climb's own time table ('c0' up, 'c1' down) at which site k's villager is at its join."""
    C = COMMON[tag]
    return _time_at(C['time'], HOUSE_ROUTES[k]['join'] if tag == 'c0' else C['L'] - HOUSE_ROUTES[k]['join'])


def wheel_passes():
    """Every time a villager comes within WHEEL_REACH of a prayer wheel: {wheel: [(villager, seconds)]}, the seconds
    counted along the climb's table for that way ('c0' or 'c1'), the same for every house: a villager makes the passes
    after it joins the lane (or before it leaves it). A pass within WHEEL_TURN of the last one (a walker leaving the
    circle at a corner and coming back) is the same pass."""
    out = {}
    for who, tag in (('Villager0', 'c0'), ('Villager1', 'c1')):
        rows = PA.route_rows(COMMON[tag]['legs'], turn=0)
        for i, wl in enumerate(L.WHEELS):
            last = None
            for sv in _entries(rows, COMMON[tag]['spans'], wl):
                tv = _time_at(COMMON[tag]['time'], sv)
                if last is None or tv - last >= WHEEL_TURN:
                    out.setdefault(i, []).append((who, round(tv, 3)))
                last = tv
    return out


WHEEL_PASSES = wheel_passes()


def wheel_schedule():
    """The passes as the turning drums read them: {villager: rows}, rows (seconds along the climb's table, wheel slot) in
    time order, passes at the same moment 1 ms apart so that the keys increase. Asserts that WHEEL_TURNERS drums are
    always enough, and that the two villagers' trips (with a turn's length after each) never overlap, so one set of
    drums serves both."""
    out = {}
    for i, passes in WHEEL_PASSES.items():
        for who, u_ in passes:
            out.setdefault(who, []).append((u_, i))
    for who, rows in out.items():
        rows.sort()
        fixed, last = [], None
        for u_, i in rows:
            if last is not None and u_ <= last + 5e-4:
                u_ = last + 1e-3
            fixed.append((u_, i))
            last = u_
        out[who] = fixed
        busy = max(sum(1 for v, _ in fixed if 0 <= u_ - v < WHEEL_TURN) for u_, _ in fixed)
        assert busy <= L.WHEEL_TURNERS, (who, busy)
    for k0 in SITES:                     # villager 0 (up) and 1 (down): their trips, as quarter-second spans
        up = (L.VILLAGER_UP[0], L.VILLAGER_UP[0] + HOUSE_ROUTES[k0]['time'][-1][0] + COMMON['c0']['time'][-1][0] - _site_time('c0', k0))
        for k1 in SITES:
            dn = (L.VILLAGER_DOWN[0], L.VILLAGER_DOWN[0] + _site_time('c1', k1) + HOUSE_ROUTES[k1]['time'][-1][0])
            assert up[1] + WHEEL_TURN + 1 < dn[0] and dn[1] + WHEEL_TURN + 1 < up[0] + 900, (k0, k1, up, dn)
    return out


WHEEL_SCHEDULE = wheel_schedule()
GATE_TIME = _time_at(COMMON['c0']['time'], PA.route_length(CLIMB_LEGS))      # when the villager going up walks in at the gate


def walkers(P, tq, sod, t, mi):
    """The caravan, the pack yak and the villagers, and the prayer wheels they turn. Each walker's pose is worked out
    only while it moves (a `when` block): a hidden walker is not written, and the caravan at its stalls writes its
    at-rest pose (clockexpr finish())."""
    set_, w = P.set, P.write
    N = P.var('nh')
    set_('q4', floor(mi / 15))
    q4 = P.var('q4')

    # -- the caravan: three crossings a quarter at L.CROSSINGS; crossing n of the hour (3 x quarter + k) is inbound when
    # n is even. Each walker keeps one pace, 3 m apart; outbound they leave so as to meet the well 3 m apart.
    c = L.CROSSINGS
    set_('ck', chain(tq, [-1, 0, 1, 2], list(c)))
    set_('cin', ite(fmod(q4 * 3 + P.var('ck'), 2) < .5, 1, 0))
    set_('ce', tq - chain(tq, [c[2] - 900, c[0], c[1], c[2]], list(c)))
    ce, cin = P.var('ce'), P.var('cin')
    b, tabs = L.BRIDGE, {}
    for j, name in enumerate(CARAVAN):
        R = CARAVAN_ROUTES[name]
        Lw = R['L']
        tag = f'cv{j}'
        # metres walked, out and back as one journey: 0 to L coming in, L to 2 L going out, so it only ever rises
        set_(tag + 'u_', ite(cin > .5, mn(mx(V_YAK * (ce - R['off_in']), 0), Lw), Lw + mn(mx(V_YAK * (ce - R['off_out']), 0), Lw)))
        set_(tag + 's', Lw - absx(P.var(tag + 'u_') - Lw))
        sv = P.var(tag + 's')
        set_(tag + 'vis', ite(_spans_test(sv, R['spans'], Lw), 1, 0))
        P.cell(L.CARAVAN_CELLS[j], P.var(tag + 'vis'))
        set_(tag + 'mv', ite((sv > .01) & (sv < Lw - .01), 1, 0))     # on the way (else at its stall, or away and hidden)
    for j, name in enumerate(CARAVAN):
        R = CARAVAN_ROUTES[name]
        tab = tabs[name] = P.table(R['rows'])
        tag = f'cv{j}'
        sv = P.var(tag + 's')
        with P.when(P.var(tag + 'mv') > .5):
            set_(tag + 'k', tseg(tab, sv))
            for col, ax in enumerate('xyzh'):
                set_(tag + ax, tval(tab, P.var(tag + 'k'), sv, col))
            x_ = P.var(tag + 'x')
            set_(tag + 'onb', sm((x_ - b['x0'] + .3) / .6) * (1 - sm((x_ - b['x1'] + .3) / .6)))
    # the bridge dips under the caravan's load (a walker at its stall or away is off the bridge)
    set_('load', mn(1, .5 * sum((ite(P.var(f'cv{j}mv') > .5, P.var(f'cv{j}onb'), 0) for j in range(len(CARAVAN))),
                              X('c', 0.0))))
    load = P.var('load')
    leg_routine(P)
    w('Bridge', 'z', L.BRIDGE['z'] - .14 * load)
    w('Bridge', 'a', .005 * load * sinr(t / 1.3))
    for j, name in enumerate(CARAVAN):
        R = CARAVAN_ROUTES[name]
        tag = f'cv{j}'
        sv = P.var(tag + 's')
        person = name == 'Herder'
        at_stall = P.var(tag + 's') > R['L'] - .01
        with P.when((P.var(tag + 'mv') > .5) & (P.var(tag + 'vis') > .5), rest=True, rest_at=at_stall):      # hidden: not worked out
            set_(tag + 'u', mn(mx((P.var(tag + 'x') - b['x0']) / (b['x1'] - b['x0']), 0), 1))
            uu = P.var(tag + 'u')
            # on the deck: its sag (paths.deck_drop), its 0.1 m planks, and the dip under the load
            set_(tag + 'gz', P.var(tag + 'z') + (.1 - .14 * load) * P.var(tag + 'onb') - 4 * b['sag'] * uu * (1 - uu))
            size = 1.0 - .05 * j
            stride = .9 if person else rest_stride(R['L'], size)
            # the body rises twice a cycle, in step with the legs
            set_(tag + 'bz', P.var(tag + 'gz') + .05 * absx(sinr(P.var(tag + 'u_') / stride)))
            back, ease_, round_ = R['turn']                                 # outbound: back out of the stall, turning
            set_(tag + 'c', P.var(tag + 'h') + ite(cin > .5, 0, round_ * sm((R['L'] - sv - back) / ease_)))
            bx, by, cc = P.var(tag + 'x'), P.var(tag + 'y'), P.var(tag + 'c')
            w(name, 'x', bx)
            w(name, 'y', by)
            w(name, 'z', P.var(tag + 'bz'))
            w(name, 'c', cc)
            if person:
                person_legs(P, name, bx, by, P.var(tag + 'bz'), cc, sinr(cc), cosr(cc), sv / .9, 1.0)
            else:
                route_legs(P, name, size, P.var(tag + 'u_'), stride, tabs[name], R['L'], bx, by, sinr(cc), cosr(cc), R['turn'])

    # -- the pack yak: up from the byre to the hall's west door at PACK[0], inside for PACK[1] s, and back; out of sight
    # (in the byre or the hall) whenever it is not on the way
    R = COMMON['pk']
    ptab, ttab = P.table(R['rows']), P.table(R['time'])
    t_up = R['time'][-1][0]
    start_up, start_dn = L.PACK[0], L.PACK[0] + t_up + L.PACK[1]
    set_('pkmv', ite(((tq > start_up) & (tq < start_up + t_up)) | ((tq > start_dn) & (tq < start_dn + t_up)), 1, 0))
    with P.when(P.var('pkmv') > .5):
        set_('pkd', ite(tq < start_dn, 0, 1))
        set_('pktau', ite(P.var('pkd') > .5, t_up - mn(mx(tq - start_dn, 0), t_up), mn(mx(tq - start_up, 0), t_up)))
        set_('pks', _table_time(P, ttab, P.var('pktau')))
        sv = P.var('pks')
        set_('pkgate', ite(_daylight(sod - (tq - ite(P.var('pkd') > .5, start_dn, start_up))) > DAY_GATE, 1, 0))
        set_('pkvis', ite(_spans_test(sv, R['spans'], R['L']) & (P.var('pkgate') > .5), 1, 0))
    P.cell(L.PACK_CELL, ite(P.var('pkmv') > .5, P.var('pkvis'), 0))
    with P.when((P.var('pkmv') > .5) & (P.var('pkvis') > .5)):
        sv = P.var('pks')
        set_('pkk', tseg(ptab, sv))
        for col, ax in enumerate('xyzhg'):
            set_('pk' + ax, tval(ptab, P.var('pkk'), sv, col))
        set_('pkup', P.var('pkg') * (1 - 2 * P.var('pkd')))              # how steeply the lane rises ahead of it
        set_('pkc', P.var('pkh') + .5 * P.var('pkd'))
        set_('pku', ite(P.var('pkd') > .5, 2 * R['L'] - sv, sv))         # metres walked, up and back down
        stride = rest_stride(R['L'], .9)
        set_('pkbz', P.var('pkz') + .05 * absx(sinr(P.var('pku') / stride)))
        pc = P.var('pkc')
        w('PackYak', 'x', P.var('pkx'))
        w('PackYak', 'y', P.var('pky'))
        w('PackYak', 'z', P.var('pkbz'))
        w('PackYak', 'c', pc)
        up = P.var('pkup')
        w('PackYak', 'a', -asinr(up / sqrtx(1 + up * up)))               # its body pitches with the lane
        route_legs(P, 'PackYak', .9, P.var('pku'), stride, ptab, R['L'], P.var('pkx'), P.var('pky'), sinr(pc), cosr(pc),
                   way=1 + P.var('pkd'), flip=.5 * P.var('pkd'), lean=up)          # it turns round inside the hall, out of sight

    # -- the villagers: one goes up at VILLAGER_UP[0] (house, the lane, the gate, the kora, the hall's west door), one comes
    # down at VILLAGER_DOWN[0] (the hall, the gate, the lane, a house); the house is the quarter's pick modulo Houses. Its
    # trip (and a turn's length after, for the wheels it set turning) is worked out only while it is under way.
    # `J` is where the house joins the climb's table, `Tj` the table's time there.
    htab = {k: P.table(HOUSE_ROUTES[k]['rows']) for k in SITES}
    httab = {k: P.table(HOUSE_ROUTES[k]['time']) for k in SITES}
    edges = [(a + b) / 2 for a, b in zip(SITES, SITES[1:])]
    door_in = HOUSE_ROUTES[0]['spans'][0][0]                       # visible once this far out of its own door
    for i, (start, picks) in enumerate((L.VILLAGER_UP, L.VILLAGER_DOWN)):
        tag, way = f'vl{i}', f'c{i}'
        C = COMMON[way]
        ctab, cttab = P.table(C['rows']), P.table(C['time'])
        Lc, Tc = C['L'], C['time'][-1][0]
        longest = max(HOUSE_ROUTES[k]['time'][-1][0] for k in SITES) + Tc
        set_(tag + 'tau', mx(tq - start, 0))
        tau = P.var(tag + 'tau')
        set_(tag + 'act', ite((tau > 0) & (tau < longest + WHEEL_TURN + 1) & (N > .5)
                              & (_daylight(sod - (tq - start)) > DAY_GATE), 1, 0))
        with P.when(P.var(tag + 'act') > .5):
            set_(tag + 'h', fmod(chain(q4, [float(p) for p in picks], [.5, 1.5, 2.5]), mx(N, 1)))
            hv = P.var(tag + 'h')
            set_(tag + 'T', chain(hv, [HOUSE_ROUTES[k]['time'][-1][0] for k in SITES], edges))
            set_(tag + 'L', chain(hv, [HOUSE_ROUTES[k]['L'] for k in SITES], edges))
            set_(tag + 'J', chain(hv, [HOUSE_ROUTES[k]['join'] if i == 0 else Lc - HOUSE_ROUTES[k]['join'] for k in SITES], edges))
            set_(tag + 'Tj', chain(hv, [_site_time(way, k) for k in SITES], edges))
            set_(tag + 'tt', chain(hv, [float(httab[k]) for k in SITES], edges))
            Th, Lh, J, Tj = P.var(tag + 'T'), P.var(tag + 'L'), P.var(tag + 'J'), P.var(tag + 'Tj')
            if i == 0:              # its own path first (house table coordinate = s), then the climb, the kora and the hall
                set_(tag + 'sf', tau - Th + Tj)                                 # seconds along the climb's table
                set_(tag + 's', ite(tau < Th, _table_time(P, P.var(tag + 'tt'), tau),
                                    Lh - J + _table_time(P, cttab, mn(P.var(tag + 'sf'), Tc))))
                sv = P.var(tag + 's')
                vis = (sv > door_in) & (sv < Lh - J + C['spans'][-1][1])
            else:                   # down the climb first, then its own path backwards (house table coordinate from the house)
                set_(tag + 'sf', tau)
                set_(tag + 's', ite(tau < Tj, _table_time(P, cttab, tau),
                                    J + Lh - _table_time(P, P.var(tag + 'tt'), mx(Th - (tau - Tj), 0))))
                sv = P.var(tag + 's')
                vis = (sv > C['spans'][0][0]) & (sv < J + Lh - door_in)
            set_(tag + 'vis', ite(vis, 1, 0))
        P.cell(L.VILLAGER_CELL0 + i, ite(P.var(tag + 'act') > .5, P.var(tag + 'vis'), 0))
        with P.when((P.var(tag + 'act') > .5) & (P.var(tag + 'vis') > .5)):
            sv, Lh, hv, J = P.var(tag + 's'), P.var(tag + 'L'), P.var(tag + 'h'), P.var(tag + 'J')
            set_(tag + 'ht', chain(hv, [float(htab[k]) for k in SITES], edges))
            if i == 0:
                set_(tag + 'u', ite(sv < Lh + SWITCH, 1, 0))
                set_(tag + 'p', ite(P.var(tag + 'u') > .5, sv, sv - Lh + J))       # coordinate on the table in use
                flip = 0
            else:
                set_(tag + 'u', ite(sv < J - SWITCH, 0, 1))
                set_(tag + 'p', ite(P.var(tag + 'u') > .5, J + Lh - sv, sv))
                flip = .5
            u, pv = P.var(tag + 'u'), P.var(tag + 'p')
            ht = P.var(tag + 'ht')
            set_(tag + 'k', ite(u > .5, tseg(ht, pv), tseg(ctab, pv)))
            for col, ax in enumerate('xyz'):
                set_(tag + ax, ite(u > .5, tval(ht, P.var(tag + 'k'), pv, col), tval(ctab, P.var(tag + 'k'), pv, col)))
            set_(tag + 'c', ite(u > .5, tval(ht, P.var(tag + 'k'), pv, 3) + flip, tval(ctab, P.var(tag + 'k'), pv, 3)))
            name = f'Villager{i}'
            set_(tag + 'bz', P.var(tag + 'z') + .03 * absx(sinr(sv / .9)))
            cc = P.var(tag + 'c')
            w(name, 'x', P.var(tag + 'x'))
            w(name, 'y', P.var(tag + 'y'))
            w(name, 'z', P.var(tag + 'bz'))
            w(name, 'c', cc)
            person_legs(P, name, P.var(tag + 'x'), P.var(tag + 'y'), P.var(tag + 'bz'), cc, sinr(cc), cosr(cc), sv / .9, 1.0)

    # -- prayer wheels. Every slot is drawn by its chunk's static mesh, a cell per chunk, shown while the whole chunk is
    # below the Prayer wheels setting; the part-filled chunk's slots are shown by the movable wheels WheelPart0..18.
    # A wheel rests until a villager passes within WHEEL_REACH, then makes one clockwise turn eased over WHEEL_TURN s:
    # that turn is drawn by a turning drum (WheelTurn0..15) placed on the wheel, whose own drum it covers. The drums
    # read the villager's pass table: row k - i is the i-th latest pass begun, on for WHEEL_TURN s after it.
    NW = P.var('nw')
    slots = P.table([(x, y, z) for x, y, z, fx, fy, run in L.WHEELS], keyed=False)     # row k: slot k's x, y, z
    bases = P.table([(b_, b_) for b_ in L.WHEEL_CHUNKS] + [(L.WHEEL_CHUNKS[-1] + 1, 0)])
    set_('wc', tseg(bases, NW))                                   # whole chunks below the setting
    P.cells_below(L.WHEEL_CHUNK_CELL0, len(L.WHEEL_CHUNKS) - 1, P.var('wc'))
    set_('wb', trow(bases, P.var('wc'), -1))                      # the first slot of the part-filled chunk
    set_('wr', NW - P.var('wb'))                                  # how many of its slots are shown
    P.cells_below(L.WHEEL_PART_CELL0, L.WHEEL_PARTS, P.var('wr'))

    def parts(j):                   # nested, so that only one test is made when no movable wheel is out
        with P.when(P.var('wr') > j + .5):
            for col, ax in enumerate('xyz'):
                w(f'WheelPart{j}', ax, trow(slots, P.var('wb') + j, col - 1))
            if j + 1 < L.WHEEL_PARTS:
                parts(j + 1)
    if L.WHEEL_PARTS:
        parts(0)
    big = 1e5
    ptabs = {who: P.table([(-big, 0)] + rows + [(big, 0)]) for who, rows in WHEEL_SCHEDULE.items()}
    v0, v1 = P.var('vl0act') > .5, P.var('vl1act') > .5
    set_('wact', ite(v0 | v1, 1, 0))
    with P.when(P.var('wact') > .5):
        set_('wsf', ite(v0, P.var('vl0sf'), P.var('vl1sf')))
        set_('wlo', ite(v0, P.var('vl0Tj'), 0))                          # its own passes only: after it joins the lane going up,
        set_('whi', ite(v0, big, P.var('vl1Tj')))                        # ... and before it turns off to its house coming down
        set_('wt', ite(v0, ptabs['Villager0'], ptabs['Villager1']))
        tab = P.var('wt')
        set_('wk', tseg(tab, P.var('wsf')))
        for i in range(L.WHEEL_TURNERS):
            row = mx(P.var('wk') - i, 0)
            set_(f'wp{i}', trow(tab, row, -1))                           # when the i-th latest pass began
            set_(f'wu{i}', P.var('wsf') - P.var(f'wp{i}'))
            set_(f'ws{i}', trow(tab, row, 0))                           # the wheel it turns
            set_(f'won{i}', ite((P.var(f'wu{i}') >= 0) & (P.var(f'wu{i}') < WHEEL_TURN) & (P.var(f'wp{i}') > P.var('wlo'))
                                & (P.var(f'wp{i}') < P.var('whi')) & (P.var(f'ws{i}') < NW - .5), 1, 0))
    for i in range(L.WHEEL_TURNERS):
        P.cell(L.WHEEL_TURN_CELL0 + i, ite(P.var('wact') > .5, P.var(f'won{i}'), 0))
        with P.when((P.var('wact') > .5) & (P.var(f'won{i}') > .5)):
            for col, ax in enumerate('xyz'):
                w(f'WheelTurn{i}', ax, trow(slots, P.var(f'ws{i}'), col - 1))
            w(f'WheelTurn{i}', 'c', -sm(P.var(f'wu{i}') / WHEEL_TURN))


def house_shown(cells, k):
    """House site k is drawn: on its own, or in its block of four."""
    return bool(cells[L.HOUSE_CELL0 + k] or cells[L.HOUSE_BLOCK_CELL0 + k // L.HOUSE_BLOCK])


def lit_shown(cells, k):
    """House site k's lit windows are drawn: on their own, or in their block's lit mesh."""
    return bool(cells[L.LIT_CELL0 + k] or cells[L.LIT_BLOCK_CELL0 + k // L.HOUSE_BLOCK])


def wheel_state(frame_out, setting=L.PRAYER_WHEELS_DEFAULT):
    """What a frame shows of the prayer wheels: (the set of slots shown, {slot: turn in revolutions mod 1 for each
    wheel turning}). From the chunk cells, the movable wheels and the turning drums, as the tests and the mockup read it."""
    w, cells = frame_out
    shown = set()
    for ch, (a, b_) in enumerate(zip(L.WHEEL_CHUNKS, L.WHEEL_CHUNKS[1:])):
        if cells[L.WHEEL_CHUNK_CELL0 + ch]:
            shown.update(range(a, b_))
    where = {tuple(round(v, 3) for v in wl[:3]): k for k, wl in enumerate(L.WHEELS)}
    for j in range(L.WHEEL_PARTS):
        if cells[L.WHEEL_PART_CELL0 + j]:
            shown.add(where[tuple(round(w[f'WheelPart{j}', ax], 3) for ax in 'xyz')])
    turning = {}
    for i in range(L.WHEEL_TURNERS):
        if cells[L.WHEEL_TURN_CELL0 + i]:
            k = where[tuple(round(w[f'WheelTurn{i}', ax], 3) for ax in 'xyz')]
            turning[k] = w[f'WheelTurn{i}', 'c'] % 1.0
    return shown, turning


def solo(s):
    return sm(s / 1.5) * (1 - sm((s - 6) / 1.5))


def show_inputs(hour, minute, second, day):
    """Inputs for a freshly started show scheduler at the given wall time."""
    q = day * 96 + hour * 4 + minute // 15
    phase = (minute % 15) * 60 + second
    if phase >= 855:
        q, elapsed = q + 1, phase - 900
    elif phase <= 50:
        elapsed = phase
    else:
        q, elapsed = -1, -1000
    em = (q % 4) * 15 - (elapsed < 0)
    eh = (q % 96) // 4 - (em < 0)
    return {'eq': q, 'et': elapsed, 'el': 45, 'eh': eh % 24, 'em': em % 60,
            'es': max(0, min(59.999, elapsed + (60 if elapsed < 0 else 0)))}


def program():
    P = Program('mg', cells_max=320, extra_inputs=('fp', 'rh', 'rm', 'rs', 'eq', 'et', 'el', 'eh', 'em', 'es'))
    hr, mi, sc, day = (X('v', k) for k in ('hr', 'mi', 'sc', 'day'))
    set_, w = P.set, P.write
    tm = P.var('t')
    set_('t', mi * 60 + sc)
    set_('sod', hr * 3600 + tm)
    t, sod = tm, P.var('sod')
    # Time of day: the second of the day that the sky, the lights, the windows, the lamps, the smoke and the vultures show.
    # Local is the scene's own. The hands, the shows, the walkers and the snow's months do not ask.
    look = prop(None, TOD.FIELD, TOD.LOCAL)
    moment = TOD.SECONDS[TOD.NIGHT]
    for choice in (TOD.DUSK, TOD.DAY, TOD.DAWN):
        moment = ite(look < choice + .5, TOD.SECONDS[choice], moment)
    set_('lsod', ite(look < .5, sod, moment))
    set_('mday', ite(look < .5, hr * 60 + mi, floor(moment / 60)))
    lsod, mday = P.var('lsod'), P.var('mday')
    wind = X('v', 'fp')  # accumulated elapsed wind time; speed changes do not reset phase
    set_('nh', prop(None, 'Houses', L.HOUSES_DEFAULT))          # the settings, read once a frame (each read is a call)
    set_('nw', ite(prop(None, 'Prayer wheels', L.PRAYER_WHEELS_DEFAULT) > .5, L.PRAYER_WHEELS_MAX, 0))
    set_('wl', prop(None, 'Window lights', 1))
    for setting, (cell, _) in L.PERFORMANCE_VISIBILITY.items():
        if setting == 'Terraces':
            enabled = prop(None, setting, 1) > .5
            earth = prop(None, 'Smaller terrace earth', 0)
            stone = prop(None, 'Smaller terrace stone', 0)
            P.cell(cell, ite(enabled & (earth < .5), 1, 0))
            P.cell(L.TERRACE_OPT_CELL, ite(enabled & (earth > .5), 1, 0))
            P.cell(L.TERRACE_SIDE_CELL, ite(enabled & (stone < .5), 1, 0))
            P.cell(L.TERRACE_SIDE_SMALL_CELL, ite(enabled & (stone > .5), 1, 0))
        elif setting == 'Waterfall streaks':
            enabled = (prop(None, 'Waterfall', 1) > .5) & (prop(None, setting, 1) > .5)
            simplified = prop(None, 'Simplified waterfall', 1)
            P.cell(cell, ite(enabled, 1, 0))
            P.cell(L.FALL_ORIGINAL_CELL, ite(enabled & (simplified < .5), 1, 0))
            P.cell(L.FALL_SIMPLIFIED_CELL, ite(enabled & (simplified > .5), 1, 0))
        else:
            P.cell(cell, ite(prop(None, setting, 1) > .5, 1, 0))
    # Village motion uses the paused scene clock; the performance clock is
    # independently scheduled against real quarter hours by the director.
    scene_t, scene_hr, scene_mi, scene_sc = t, hr, mi, sc
    event_q, event_time = X('v', 'eq'), X('v', 'et')
    hr, mi, sc = (X('v', k) for k in ('eh', 'em', 'es'))
    t = mi * 60 + sc
    event_active = event_q >= 0
    show = event_active & (t < SHOW)
    in15 = event_active & (mi > 14.5) & (mi < 15.5) & (sc < SOLO)
    in30 = event_active & (mi > 29.5) & (mi < 30.5) & (sc < SOLO)
    in45 = event_active & (mi > 44.5) & (mi < 45.5) & (sc < SOLO)

    # one clock for everything: the time within the quarter, the camera's lap, and daylight
    set_('tq', fmod(scene_mi, 15) * 60 + scene_sc)
    tq = P.var('tq')
    set_('hold', ite(scene_mi < 15, L.HOLD_HOUR, L.HOLD_QUARTER))
    H = P.var('hold')
    set_('cs', mx(tq - H, 0) / (900 - H) * L.LAPS_PER_QUARTER)
    set_('lapk', floor(P.var('cs')))
    set_('g', frac(P.var('cs')))
    set_('daylight', _daylight(lsod))
    dl = P.var('daylight')

    # the dial
    real_hr, real_mi, real_sc = (X('v', k) for k in ('rh', 'rm', 'rs'))
    set_('clockface', prop(None, 'Clockface', 1))
    digital = P.var('clockface') > .5
    P.cell(L.RACK_CELL, ite(digital, 1, 0))
    P.cell(L.DIAL_CELL, ite(digital, 0, 1))
    mani.animate(P, real_hr, real_mi, real_sc, digital)
    w('minute_hand', 'b', (real_mi + real_sc / 60) / 60)
    w('hour_hand', 'b', (fmod(real_hr, 12) + real_mi / 60 + real_sc / 3600) / 12)

    # the long horns slide out and lift every quarter; on the hour they stay out until the camera has come back from the yak
    horn_hour = event_active & (t < HORN_HOUR_END)
    horn_solo = in15 | in30 | in45
    set_('hornf', ite(horn_hour, sm(t / 2) * (1 - sm((t - HORN_HOUR_END + 2) / 2)), ite(horn_solo, solo(sc), 0)))
    # the swell: one bulge after another from beyond the mouthpiece to beyond the bell, a whole number of them per call
    for what, call, now, (start, count) in (('hour', horn_hour, t, HORN_HOUR_SWELLS), ('solo', horn_solo, sc, HORN_SOLO_SWELLS)):
        beat = (now - start) / L.HORN_SWELL_SECONDS
        set_('swell_' + what, ite(call & (beat >= 0) & (beat < count), -.2 + 1.4 * fmod(beat, 1), -1))
    set_('swell', mx(P.var('swell_hour'), P.var('swell_solo')))
    for k, place in enumerate(L.HORN_SWELL_AT):
        near = mx(0, 1 - absx(P.var('swell') - place) / .2)
        P.cell(L.HORN_MORPH_CELL0 + k, near * (1 + .568 * (1 - near)))     # between two places the bulge keeps its height
    for k in range(6, 10):
        P.cell(L.HORN_MORPH_CELL0 + k, 1)                                  # no tint: the mesh's own colours
    for name, (_, _, _, d) in L.HORNS.items():
        w(name, 3040, L.HORN_REST + (1 - L.HORN_REST) * P.var('hornf'))
        w(name, 'b', -d * 0.06 * P.var('hornf'))             # the bell rises (a positive roll turns +x down)
        P.morph(name, L.HORN_MORPH_CELL0)

    # the temple doors swing open before anyone steps out, and close behind them
    set_('dsolo', ite(in30 | in45, sm(sc) * (1 - sm(sc - 7)), 0))
    set_('doorf', ite(show, sm((t - .3) / 1.4) * (1 - sm((t - 22.6) / 1.4)), P.var('dsolo')))
    for name, (_, _, way) in L.DOOR_LEAVES.items():
        w(name, 'c', -way * OPEN * P.var('doorf'))

    # the masked dancers: out of the doorway one by one, once round the courtyard, spinning, and back; one dances alone at :45
    cx, cy = L.DANCE_C
    dx, dy = L.DOOR
    set_('ts', mn(t, 30))                          # the show's own clock: frozen once it is over, so nothing grows
    set_('go', sm((t - 1.5) / 3) * (1 - sm((t - 18) / 3)))
    set_('rot', .0145 * mx(mn(t, 13.5) - 8, 0))        # the ring turns a little while all are out, then holds so each can leave in order
    set_('sf', solo(sc))
    set_('sf2', sm((sc - 1) / 2.5) * (1 - sm((sc - 5.5) / 2.5)))       # a solo's own walk out and back
    ex, ey = cx, cy + 2.4                           # the entry point on the ring, straight out from the doorway
    set_('split', prop(None, 'Dancer models', 1))
    split = P.var('split') > .5
    original = P.var('split') < .5
    for k in range(L.DANCERS):
        off = (5 - 2 * (k // 2)) / 12.0 * (1 if k % 2 == 0 else -1)      # the ring slot, counted from the entry (+ CCW, - CW)
        arc = abs(off) * 8.5                                              # seconds of arc at 2 m/s
        so, sr = .8 + .7 * k, 13.5 + .7 * (L.DANCERS - 1 - k)
        name = f'Dancer{k}'
        pl, pa = f'pl{k}', f'pa{k}'
        with P.when((show | in45) if k == 0 else show):          # out of sight otherwise (their cells): not posed
            set_(pl, mn(mx((t - so) / 2, 0), 1) * (1 - mn(mx((t - sr - arc) / 2, 0), 1)))
            set_(pa, mn(mx((t - so - 2) / arc, 0), 1) * (1 - mn(mx((t - sr) / arc, 0), 1)))
            ang = .25 + (off + P.var('rot')) * P.var(pa)
            px = ite(P.var(pa) > 0, cx + 3.0 * cosr(ang), dx + (ex - dx) * P.var(pl))
            py = ite(P.var(pa) > 0, cy + 2.4 * sinr(ang), dy + (ey - dy) * P.var(pl))
            spin = (1.5 if k % 2 == 0 else -1.5) * P.var('ts')
            if k == 0:
                px = ite(show, px, dx + (cx - dx) * P.var('sf2'))
                py = ite(show, py, dy + (cy - dy) * P.var('sf2'))
                spin = ite(show, spin, 1.7 * sc)
            z = L.COURT_Z + .04 + 0.05 * absx(sinr(P.var('ts') / 0.6 + k * .13))
            # One pose per performer. Write the active actors in the same tick as visibility.
            for axis, value in zip('xycz', (px, py, spin, z)):
                set_('dance' + axis, value)
            with P.when(original):
                for axis in 'xycz':
                    w(name, axis, P.var('dance' + axis))
            with P.when(split):
                for axis in 'xycz':
                    for part in ('DancerBody', 'Mask'):
                        w(f'{part}{k}', axis, P.var('dance' + axis))
    P.cell(L.DANCER_CELL, ite(show & original, 1, 0))
    P.cell(L.SOLO_CELL, ite((show | in45) & original, 1, 0))
    P.cell(L.SPLIT_DANCER_CELL, ite(show & split, 1, 0))
    P.cell(L.SPLIT_SOLO_CELL, ite((show | in45) & split, 1, 0))

    # the drummer plays on his mark on the hour and at half past
    mx_, my_ = 10.5, 4.0
    P.cell(L.DRUM_CELL, ite(show | in30, 1, 0))
    with P.when(show | in30):                                  # out of sight otherwise: not posed
        set_('dgo', ite(show, P.var('go'), P.var('sf2')))
        w('Drummer', 'x', dx + (mx_ - dx) * P.var('dgo'))
        w('Drummer', 'y', dy + (my_ - dy) * P.var('dgo'))
        w('Drummer', 'z', L.COURT_Z + .04)
        w('Drummer', 'a', P.var('dgo') * 0.025 * sinr(ite(show, P.var('ts'), sc) * 1.9))
        # a cymbal player joins him: the cymbals clash twice a second, opening wide and rising between
        cmx = mx_ - 1.7
        pace = ite(show, P.var('ts'), sc)
        w('Cymbalist', 'x', dx + (cmx - dx) * P.var('dgo'))
        w('Cymbalist', 'y', dy + (my_ - dy) * P.var('dgo'))
        w('Cymbalist', 'z', L.COURT_Z + .04)
        w('Cymbalist', 'a', P.var('dgo') * 0.02 * sinr(pace / 1.2))
        set_('clash', absx(sinr(pace / 2.4)))
        for tag, sgn in (('L', -1), ('R', 1)):
            w(f'Cymbal{tag}', 'x', dx + (cmx - dx) * P.var('dgo') + sgn * (.1 + .38 * P.var('clash')))
            w(f'Cymbal{tag}', 'y', dy + (my_ - dy) * P.var('dgo') - .28)
            w(f'Cymbal{tag}', 'z', L.COURT_Z + .04 + 1.0 + .22 * P.var('clash'))
            w(f'Cymbal{tag}', 'c', sgn * .04 * P.var('clash'))

    # the stable yak calls the hour: n lifts of the head, the first at :01, 1.4 s apart
    n = ite(fmod(hr, 12) < 0.5, 12, fmod(hr, 12))
    set_('k', floor((t - L.YAK_CALL_FIRST) / L.YAK_CALL_GAP))
    set_('u', (t - L.YAK_CALL_FIRST - P.var('k') * L.YAK_CALL_GAP) / L.YAK_CALL_LEN)
    pulse = ite(show & (P.var('k') > -.5) & (P.var('k') < n) & (P.var('u') < 1), sinr(P.var('u') / 2), 0)
    w('Yak0Head', 'a', -0.14 * pulse)
    # ... after stepping out of the stable into the courtyard before the hour, and backing in once the count is done
    set_('th', ite(t > 3500, t - 3600, t))                         # seconds from the nearest hour (the camera uses it too)
    th = P.var('th')
    with P.when((th > YAK_LEAVE - .01) & (th < YAK_RETURN + YAK_BACK_SECONDS + .01), rest=True):   # in its stall otherwise
        set_('gy', sm((th - YAK_LEAVE) / YAK_OUT_SECONDS) * (1 - sm((th - YAK_RETURN) / YAK_BACK_SECONDS)))
        gy = P.var('gy')
        set_('ywalk', gy * (1 - gy) * 4)
        stable_stride = rest_stride(YAK_OUT, 1.3)
        bob = YAK_BOB * P.var('ywalk') * absx(sinr(YAK_OUT * gy / stable_stride))     # locked to the gait, not the clock
        yx = L.YAK_STABLE[0] - YAK_OUT * gy
        w('Yak0', 'x', yx)
        w('Yak0', 'y', L.YAK_STABLE[1])
        w('Yak0', 'z', L.COURT_Z + bob)
        w('Yak0Head', 'x', yx + L.YAK_HEAD_DX)
        w('Yak0Head', 'y', L.YAK_STABLE[1])
        w('Yak0Head', 'z', L.COURT_Z + L.YAK_HEAD_DZ + bob)
        yak_legs(P, 'Yak0', 1.3, yx, L.YAK_STABLE[1], L.COURT_Z, .75, math.sin(TAU * .75), math.cos(TAU * .75),
                 YAK_OUT * gy, 1.0, stable_stride)
    t, hr, mi, sc = scene_t, scene_hr, scene_mi, scene_sc
    # the herd grazes: each head dips on its own phase
    for i in range(len(L.HERD)):
        w(f'HerdYak{i}Head', 'a', 0.10 * (0.5 - 0.5 * cosr(t / (32 + 5 * i) + 0.21 * i)))
    # clouds drift
    for i, (x, y, z, r) in enumerate(L.CLOUDS):
        w(f'Cloud{i}', 'x', x + 4.0 * sinr(t / (150 + 20 * i) + .3 * i))
        w(f'Cloud{i}', 'y', y + 2.0 * cosr(t / (190 + 15 * i)))
    # prayer flags ripple, harder on the hour
    gust = ite(event_active, sm(event_time / 2) * (1 - sm((event_time - 20) / 3)), 0)
    with P.when(prop(None, 'Prayer flags', 1) > .5):
        for i in range(len(L.STRINGS)):
            P.fin(f'String{i}', wind * 0.9 + 0.19 * i, 0.16 + 0.10 * gust)

    walkers(P, tq, sod, t, mi)

    # two vultures circle on the updraught by day; their periods divide an hour, so they never jump
    with P.when(dl > .3):                                        # by day only (their cell): not posed at night
        for i, ((vx, vy), r, vz, period) in enumerate(L.VULTURES):
            a = frac(t / period + i * .37)
            w(f'Vulture{i}', 'x', vx + r * cosr(a))
            w(f'Vulture{i}', 'y', vy + r * sinr(a))
            w(f'Vulture{i}', 'z', vz + 1.2 * sinr(t / 90 + i * .21))
            w(f'Vulture{i}', 'c', a + .5)
            w(f'Vulture{i}', 'b', .06)
    P.cell(L.VULTURE_CELL, ite(dl > .3, 1, 0))

    # chimney smoke in the mornings and evenings, the snow plume off the summit, the waterfall and its wheel
    smoky = ((lsod > 18000) & (lsod < 36000)) | ((lsod > 57600) & (lsod < 79200))
    houses = P.var('nh')
    set_('smoky', ite(smoky & (prop(None, 'Chimney smoke', 1) > .5), 1, 0))
    for i, k in enumerate(L.CHIMNEYS):
        P.cell(L.SMOKE_CELLS[i], ite((P.var('smoky') > .5) & (houses > k + .5), 1, 0))      # its house has to be there
        with P.when(P.var('smoky') > .5):                        # out of sight otherwise: not posed
            pose = TR.smoke_pose(t, i, L.chimney(k), frac=frac, sm=sm)
            name = f'Smoke{i}'
            w(name, 'x', pose['x'])
            w(name, 'y', pose['y'])
            w(name, 'z', pose['z'])
            w(name, 3051, pose['opacity'])
            for cell in (3040, 3041, 3042):
                w(name, cell, pose['scale'])
    px, py, pz = L.PLUME
    for i in range(2):
        u = frac(t / 10 + i * .5)
        name = f'Plume{i}'
        w(name, 'x', px + 7 * u)
        w(name, 'y', py)
        w(name, 'z', pz + 1.2 * u)
        w(name, 3051, .8 * sm(u * 6) * (1 - sm((u - .5) / .5)))
        for cell in (3040, 3041, 3042):
            w(name, cell, .6 + 1.4 * u)
    with P.when(prop(None, 'Waterfall', 1) > .5):
        with P.when(prop(None, 'Waterfall streaks', 1) > .5):
            with P.when(prop(None, 'Simplified waterfall', 1) < .5):
                for gi in range(L.FALL_GROUPS):
                    w(f'Fall{gi}', 'z', W.scroll_offset(t, L.FALL_PERIODS[gi], L.FALL_SPACING, gi / L.FALL_GROUPS, frac))
            with P.when(prop(None, 'Simplified waterfall', 1) > .5):
                for gi in range(L.FALL_GROUPS):
                    w(f'FallFast{gi}', 'z', W.scroll_offset(t, L.FALL_PERIODS[gi], L.FALL_SPACING, gi / L.FALL_GROUPS, frac))
            w('FallSheet1', 'z', W.scroll_offset(t, L.FALL_SHEET_PERIOD, L.FALL_SHEET_SPACING, .5, frac))
        for cell in (3040, 3041, 3042):
            w('Spray', cell, .85 + .25 * sinr(t / .72))
        w('Spray', 3051, .7)
    w('WaterWheel', 'b', .06 * t)      # +b: the turn Will confirmed on cast1 for the overshot wheel fed by its flume (2026-12-04,
    w('MillWheel', 'b', .06 * t)       # after a -b round he first asked for: "i was wrong before and now the wheel is turning the wrong way")

    # butter lamps flicker and the dial glows from dusk; washing and bunting flap
    lights_on = P.var('wl') > .5
    night = dl < .5
    for i in range(len(L.LAMPS)):
        P.cell(L.LAMP_CELL0 + i, ite(lights_on & night & (frac(t / LAMP_PERIODS[i] + .13 * i) < .88), 1, 0))
    P.cell(L.DIALLIT_CELL, ite((P.var('clockface') < .5) & lights_on & ((mday >= 1050) | (mday < 330)), 1, 0))
    for i in range(len(L.LINES)):
        P.fin(f'Line{i}', wind * 1.1 + .3 * i, (.22 if L.LINES[i][7] == 'cloth' else .14) + .10 * gust)

    # snow: the winter months (December to February) by default, always, or never
    doy = fmod(day, 365.25)
    mode = prop(None, 'Snowfall', 0)
    set_('snow', ite(mode < 0.5, ite((doy < 59.5) | (doy > 334.5), 1, 0), ite(mode < 1.5, 1, 0)))
    for g in range(L.SNOW_GROUPS):
        with P.when(P.var('snow') > .5):                        # hidden when it is not snowing: not posed
            x, z = TR.snow_drop(t, g, L.SNOW_GROUPS, L.SNOW_TOP, L.SNOW_FALL, frac=frac, sin_rev=sinr)
            w(f'SnowFlight{g:02}', 'z', z)
            w(f'SnowFlight{g:02}', 'x', x)
        P.cell(L.SNOW_CELL0 + g, ite(P.var('snow') > .5, 1, 0))

    # day, dusk, night and dawn, from the shared day-night module (docs/howto/cuckoo-clock-village/day-night-and-sky.md).
    # The warmth stays written here: DNS.warmth multiplies in another order (4 d (1 - d)), the same number but another
    # Forth expression, and the level's script must not change
    set_('warm', dl * (1 - dl) * 4)
    wm = P.var('warm')
    # draw only the dome layers each moment needs (each is a full-screen layer at 1080p): night alone, day alone, or all
    # three while crossfading, at Gompa's own thresholds and twilight opacity (with its painted dusk)
    sky_writes, sky_cells = DNS.sky(dl, wm, 'GompaSky', L.SKY_CELLS, L.WARM_OPACITY, DNS.THRESHOLDS_GOMPA, ite=ite)
    for (actor, mailbox), value in {**sky_writes, **DNS.light_writes(L.LIGHTS, dl, wm)}.items():
        w(actor, mailbox, value)
    for cell, value in sky_cells.items():
        P.cell(cell, value)
    # the village and the galleries: the Houses and Prayer wheels settings show the first N sites (no house or wheel moves);
    # a house's windows light at dusk, staggered in four groups as before, while the house is there
    # (the cost cut: a whole block of four houses, and its lit windows once all four are lit, is one mesh; a house of the
    # part-filled block, and the lit windows of a block not yet all lit, are their own actors)
    lights = P.var('wl')
    hb = L.HOUSE_BLOCK
    staggers = [((i % 4) * 5 % 8) * 7.5 for i in range(hb)]
    set_('hfull', floor(houses / hb) * hb)                       # the houses in whole blocks
    hfull = P.var('hfull')
    P.cells_below(L.HOUSE_BLOCK_CELL0, L.HOUSES_MAX // hb, hfull / hb)
    set_('alllit', ite((lights > .5) & ((mday >= 1050 + max(staggers)) | (mday < 330 + min(staggers))), 1, 0))
    for b in range(L.HOUSES_MAX // hb):
        P.cell(L.LIT_BLOCK_CELL0 + b, ite((P.var('alllit') > .5) & (hfull > hb * b + .5), 1, 0))
    P.cells_range(L.HOUSE_CELL0, L.HOUSES_MAX, hfull, houses)    # the part-filled block's houses, on their own
    for g, stagger in enumerate(staggers):                       # the four stagger groups' lights, once each
        set_(f'litg{g}', ite((lights > .5) & ((mday >= 1050 + stagger) | (mday < 330 + stagger)), 1, 0))
    for i in range(L.HOUSES_MAX):
        P.cell(L.LIT_CELL0 + i, ite((P.var(f'litg{i % hb}') > .5) & (houses > i + .5)
                                    & ((hfull < i + .5) | (P.var('alllit') < .5)), 1, 0))
    for i, pair in enumerate(L.LINE_HOUSES):
        P.cell(L.LINE_CELL0 + i, ite(houses > max(pair) + .5, 1, 0))
    # the Cloud sea setting: Translucent (mist layers over a floor) or Opaque (one solid sea, the first release's look)
    cloudsea = prop(None, 'Cloud sea', 0)
    P.cell(L.CLOUD_TRANSLUCENT_CELL, ite(cloudsea < .5, 1, 0))
    P.cell(L.CLOUD_OPAQUE_CELL, ite(cloudsea > .5, 1, 0))

    # the camera: the Journey (three laps a quarter, held at the front for each show) or Still
    e = L.LAP_EASE
    v = 1 / (1 - e)
    g = P.var('g')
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
    set_('qn', fmod(event_q, 4))
    qn = P.var('qn')
    lead = mx(X('v', 'el'), 1)
    set_('shotw', ite(event_active, sm((event_time + lead) / lead) * (1 - sm((event_time - 28) / 22)), 0))
    # the hour call: the camera eases in on the stable yak from the last seconds before the hour, to a raised shot over the
    # courtyard and then a close low three-quarter view of its head for the first calls, then eases back to the wide view
    set_('tout', ite(n * L.YAK_CALL_GAP < 8.5, 9.0, ite(n * L.YAK_CALL_GAP < 9.5, L.YAK_CALL_FIRST + n * L.YAK_CALL_GAP, 10.0)))
    active = (th > -20) & (th < SHOW)
    set_('push', ite(active, sm((th + 18) / 20.0) * (1 - sm((th - P.var('tout')) / 13.5)), 0))
    set_('close', ite(active, sm((th + 6) / 10.0), 0))
    # ... and pulls back to the raised show view over the courtyard front, not to the front view 6 m below the courtyard,
    # whose line to the dancers the courtyard's front wheel rows and edge cut (Will, 2026-12-03). The base the push
    # starts from and returns to switches from the front view to the raised one while the camera is on the yak (push 1).
    set_('rb', sm((th - 2) / 6.0))
    # Feature the actual walkers, rather than hoping the free-running orbit meets them.
    # Ease in before the lead yak reaches the bridge and out after it leaves.
    bridge_shots = []
    for i, start in enumerate(L.CROSSINGS):
        inbound = fmod(P.var('q4') * 3 + i, 2) < .5
        bridge_time = tq - start - ite(inbound, BRIDGE_SHOT[0][0], BRIDGE_SHOT[1][0])
        bridge_shots.append(sm((bridge_time + 45) / 45) * (1 - sm((bridge_time - ite(inbound, BRIDGE_SHOT[0][1], BRIDGE_SHOT[1][1])) / 45)))
    set_('bridge_shot', mx(bridge_shots[0], mx(bridge_shots[1], bridge_shots[2])))
    # The villager going up: ease over to the gate before it gets there, and away once it is in.
    at_gate = P.var('vl0sf') - GATE_TIME
    set_('gate_shot', ite(P.var('vl0act') > .5,
         sm((tq - L.VILLAGER_UP[0]) / 35) * sm((at_gate + 49) / 35) * (1 - sm((at_gate - 8) / 35)), 0))
    still = prop(None, 'Camera motion', 0)
    coefs = [coefficients(i) for i in range(legs)]
    names = ('x', 'y', 'z')
    for k in range(6):
        cub = []
        for ci in range(4):
            cub.append(chain(U, [coefs[i][k][ci] for i in range(legs)], tau[1:legs]))
        journey = ((cub[0] * uu + cub[1]) * uu + cub[2]) * uu + cub[3]
        arch = YAK_ARCH * P.var('push') * (1 - P.var('push')) if k == 2 else 0      # the dolly arcs over the courtyard's front wheel row
        base = L.FRONT[k] + (L.SHOW_RAISED[k] - L.FRONT[k]) * P.var('rb')
        shot = ite(qn < .5, base + (L.YAK_SHOT[k] + (L.YAK_CLOSE[k] - L.YAK_SHOT[k]) * P.var('close') - base) * P.var('push') + arch, ite(qn < 1.5, L.SHOTS[15][k], ite(qn < 2.5, L.SHOTS[30][k], L.SHOTS[45][k])))
        pose = journey + (shot - journey) * P.var('shotw')
        bridge_view = (36.0, -15.0, 10.0, 36.0, .5, 5.0)[k]
        gate_view = L.GATE_VIEW[k]
        feature = P.var('bridge_shot') * (1 - P.var('shotw'))
        pose = pose + (bridge_view - pose) * feature
        if k == 1:
            pose = pose - L.BRIDGE_BOW * 4 * feature * (1 - feature)           # ... swinging out in front of the cliff
        feature = P.var('gate_shot') * (1 - P.var('shotw')) * (1 - P.var('bridge_shot'))
        pose = pose + (gate_view - pose) * feature
        if k in (0, 2):
            pose = pose + (L.GATE_BOW[0] if k == 0 else L.GATE_BOW[1]) * 4 * feature * (1 - feature)   # ... round the hall
        if k == 2:
            pose = pose - NIGHT_DROP * (1 - dl) * (1 - P.var('shotw'))        # at night the Journey flies a little lower
        if k == 5:
            pose = pose + 4.0 * P.var('warm') * (1 - P.var('shotw'))          # at dawn and dusk it looks up to the pink peaks
        at = L.STILL[k] if not L.FOLLOW else L.STILL[k] + P.var(L.FOLLOW + 'xyz'[k % 3])
        set_(f'cam{k}', ite(still > .5, at, pose))
    for k in range(3):
        for actor in ('Camera', 'cs_wide'):
            w(actor, names[k], P.var(f'cam{k}'))
        w('LookAt', names[k], P.var(f'cam{k + 3}'))
    # the at-rest poses of the caravan at its stalls and the stable yak in its stall, from the reference itself
    P.finish([{'hr': h, 'mi': m, 'sc': s_, 'rh': h, 'rm': m, 'rs': s_, 'day': 8000, 'fp': 0,
               **show_inputs(h, m, s_, 8000)} for h in (2, 10, 13, 21) for m in range(60) for s_ in (5.3, 34.9)])
    return P


PROGRAM = program()


def frame(hour, minute, second, day=8000, still=0, lights=1, snow=0, houses=L.HOUSES_DEFAULT,
          wheels=L.PRAYER_WHEELS_DEFAULT, cloud=0, flag_speed=100, flag_phase=None, smoke=1, effects=None):
    settings = {'Camera motion': still, 'Window lights': lights, 'Snowfall': snow, 'Houses': houses, 'Prayer wheels': wheels,
                'Cloud sea': cloud, 'Flag flapping speed': flag_speed, 'Chimney smoke': smoke}
    settings.update(effects or {})
    fp = (minute * 60 + second) * flag_speed / 100 if flag_phase is None else flag_phase
    return PROGRAM.run({'hr': hour, 'mi': minute, 'sc': second, 'rh': hour, 'rm': minute, 'rs': second,
                        'day': day, 'fp': fp, **show_inputs(hour, minute, second, day)}, settings)


def hour_frame(hour, sec, **k):
    """frame() at `sec` seconds from the start of `hour` (negative: in the minute before it)."""
    return frame((hour - 1) % 24, 59, 60 + sec, **k) if sec < 0 else frame(hour, 0, sec, **k)


def selftest():
    w, cells = frame(10, 8, 0)
    assert abs(w['minute_hand', 'b'] - 48 / 360) < 1e-9 and abs(w['hour_hand', 'b'] - 304 / 360) < 1e-9
    assert cells[L.SPLIT_DANCER_CELL] == 0 and cells[L.SPLIT_SOLO_CELL] == 0 and cells[L.DRUM_CELL] == 0
    assert abs(w['HornL', 3040] - L.HORN_REST) < 1e-9
    # the hour show at noon: dancers visible, the horns out, twelve head lifts and none after
    for sec in (0.0, 12.0, 23.9):
        assert frame(12, 0, sec)[1][L.SPLIT_DANCER_CELL] == 1
    assert frame(12, 0, 12.0)[0]['HornL', 3040] > 0.99 and frame(12, 0, 30.0)[1][L.SPLIT_DANCER_CELL] == 0

    def lifts(h):
        up = False
        count = 0
        for i in range(0, 480):
            w_ = frame(h, 0, i / 20)[0]
            lifted = w_['Yak0Head', 'a'] < -0.07
            assert w_['Yak0Head', 'a'] == 0 or abs(w_['Yak0', 'x'] - (L.YAK_STABLE[0] - YAK_OUT)) < 1e-9, (h, i)   # calls standing
            count += lifted and not up
            up = lifted
        return count
    assert lifts(12) == 12 and lifts(13) == 1 and lifts(0) == 12, (lifts(12), lifts(13))
    assert frame(12, 0, 30.0)[0]['Yak0Head', 'a'] == 0
    # solos
    assert frame(10, 15, 3.0)[0]['HornL', 3040] > 0.9 and frame(10, 30, 3.0)[1][L.DRUM_CELL] == 1
    assert frame(10, 45, 3.0)[1][L.SPLIT_SOLO_CELL] == 1 and frame(10, 45, 3.0)[1][L.SPLIT_DANCER_CELL] == 0
    # dancers never closer than half a metre to one another through the show
    near = 9.9
    for i in range(1100, 1400, 5):
        p = frame(10, 0, i / 100)[0]
        for a in range(L.DANCERS):
            for b in range(a + 1, L.DANCERS):
                d = math.dist((p[f'DancerBody{a}', 'x'], p[f'DancerBody{a}', 'y']), (p[f'DancerBody{b}', 'x'], p[f'DancerBody{b}', 'y']))
                near = min(near, d)
    assert near > 1.2, near
    walk = 9.9
    for i in range(150, 2350, 5):
        p = frame(10, 0, i / 100)[0]
        out = [a for a in range(L.DANCERS) if p[f'DancerBody{a}', 'y'] < 10.8]          # those not still inside the hall wall
        walk = min([walk] + [math.dist((p[f'DancerBody{a}', 'x'], p[f'DancerBody{a}', 'y']), (p[f'DancerBody{b}', 'x'], p[f'DancerBody{b}', 'y']))
                             for a in out for b in out if a < b])
    assert walk > .9, walk
    # day and night
    assert frame(12, 0, 0)[0]['GompaSkyDay', 3051] > .99 and frame(0, 0, 0)[0]['GompaSkyDay', 3051] < .01
    assert lit_shown(frame(21, 40, 0)[1], 0) and not lit_shown(frame(12, 0, 0)[1], 0)
    assert not lit_shown(frame(21, 40, 0, lights=0)[1], 0)
    # snow: winter months by default (Dec 2026 is day 9833 from 2000-01-01), never in July; On and Off override
    dec, jul = 9833, 9833 - 150
    assert frame(12, 0, 0, day=dec)[1][L.SNOW_CELL0] == 1 and frame(12, 0, 0, day=jul)[1][L.SNOW_CELL0] == 0
    assert frame(12, 0, 0, day=jul, snow=1)[1][L.SNOW_CELL0] == 1 and frame(12, 0, 0, day=dec, snow=2)[1][L.SNOW_CELL0] == 0
    # the camera: the hour show eases in from the front view and ends at the raised view over the courtyard front; still holds
    # it, the Journey moves and is continuous
    fr, up = L.FRONT, L.SHOW_RAISED
    cam = lambda h, m, s, **k: tuple(frame(h, m, s, **k)[0][a, ax] for a, ax in (('Camera', 'x'), ('Camera', 'y'), ('Camera', 'z')))
    assert math.dist(cam(10, 0, 25), up[:3]) < 1e-3 and math.dist(cam(10, 7, 0), up[:3]) > 1
    assert math.dist(cam(10, 7, 0, still=1), L.STILL[:3]) < 1e-6
    # the hour call: the camera pushes in on the stable yak while it calls, and pulls back to the raised view afterwards
    assert math.dist(cam(10, 0, 0), L.YAK_SHOT[:3]) < math.dist(cam(10, 0, 0), fr[:3])          # already easing in at the hour
    for hour in (12, 13, 3):                                         # the close shot is reached by 5 s, however many calls
        assert math.dist(cam(hour, 0, 5), L.YAK_CLOSE[:3]) < 1e-6, hour
    assert math.dist(cam(12, 0, 25.9), up[:3]) < 1e-3 and math.dist(cam(1, 0, 25.9), up[:3]) < 1e-3
    assert math.dist(cam(10, 15, 3), L.SHOTS[15][:3]) < 1e-6
    # the temple doors open for a show or a solo that walks out, and are shut otherwise
    assert abs(frame(12, 0, 4.0)[0]['DoorL', 'c'] + OPEN) < 1e-6 and abs(frame(12, 0, 4.0)[0]['DoorR', 'c'] - OPEN) < 1e-6
    assert frame(10, 8, 0)[0]['DoorL', 'c'] == 0 and frame(12, 0, 30)[0]['DoorR', 'c'] == 0 and abs(frame(10, 30, 3.5)[0]['DoorL', 'c']) > .2
    # dancers wait inside the hall wall, so nobody stands in a closed doorway
    assert frame(12, 0, 0.5)[0]['DancerBody3', 'y'] > 11.5 and frame(12, 0, 23.9)[0]['DancerBody3', 'y'] > 11.5
    # the stable yak walks out in the 8 s before the hour, stands at its mark for the count, and is back in by the show's end
    out_x, home_x = L.YAK_STABLE[0] - YAK_OUT, L.YAK_STABLE[0]
    yak_x = lambda hour, sec: hour_frame(hour, sec)[0]['Yak0', 'x']
    for hour in (12, 1, 0):
        assert yak_x(hour, YAK_LEAVE - .05) == home_x and yak_x(hour, YAK_LEAVE + .3) < home_x, hour
        assert abs(yak_x(hour, 0.0) - out_x) < 1e-9 and abs(yak_x(hour, YAK_RETURN) - out_x) < 1e-9, hour
        assert yak_x(hour, YAK_RETURN + .3) > out_x and yak_x(hour, SHOW) == home_x, hour
    assert abs(frame(12, 0, 10.0)[0]['Yak0', 'x'] - out_x) < 1e-6
    assert frame(12, 0, 30.0)[0]['Yak0', 'x'] == home_x and frame(10, 8, 0)[0]['Yak0Head', 'x'] == home_x + L.YAK_HEAD_DX
    # ... at a walk, not a hurry: out at the caravan's pace on average, and never so fast that a swing is under 0.35 s
    # (cattle swing a leg in about 0.45 s); back after the last of twelve calls, no swing under 0.3 s, and home by 24 s
    stable_stride = rest_stride(YAK_OUT, 1.3)

    def peak_speed(t0, seconds):
        xs = [yak_x(12, t0 + i / 50) for i in range(int(seconds * 50) + 1)]
        return max(abs(b - a) for a, b in zip(xs, xs[1:])) * 50
    v_out, v_back = peak_speed(YAK_LEAVE, YAK_OUT_SECONDS), peak_speed(YAK_RETURN, YAK_BACK_SECONDS)
    swing_out, swing_back = (1 - DUTY) * stable_stride / v_out, (1 - DUTY) * stable_stride / v_back
    assert .35 <= YAK_OUT / YAK_OUT_SECONDS <= .45 and swing_out > .35, (v_out, swing_out)
    assert YAK_RETURN > L.YAK_CALL_FIRST + 11 * L.YAK_CALL_GAP + L.YAK_CALL_LEN and YAK_RETURN + YAK_BACK_SECONDS <= SHOW
    assert swing_back > .3, (v_back, swing_back)
    # ... and stops on a quarter of its gait cycle, where all four hooves are down (the stride is chosen for it)
    quarters = YAK_OUT / stable_stride * 4
    assert abs(quarters - round(quarters)) < 1e-9, quarters
    # ... in the picture: the hour camera keeps its body and head in frame while it walks out and back
    half = math.tan(math.radians(30))
    for sec in [YAK_LEAVE + i / 4 for i in range(int(YAK_OUT_SECONDS * 4) + 1)] + [YAK_RETURN + i / 4 for i in range(int(YAK_BACK_SECONDS * 4) + 1)]:
        w_ = hour_frame(12, sec)[0]
        eye = [w_['Camera', a] for a in 'xyz']
        fwd = [w_['LookAt', a] - e for a, e in zip('xyz', eye)]
        n_ = math.sqrt(sum(c * c for c in fwd))
        fwd = [c / n_ for c in fwd]
        rt = [fwd[1] / math.hypot(fwd[0], fwd[1]), -fwd[0] / math.hypot(fwd[0], fwd[1]), 0.0]
        up = [rt[1] * fwd[2] - rt[2] * fwd[1], rt[2] * fwd[0] - rt[0] * fwd[2], rt[0] * fwd[1] - rt[1] * fwd[0]]
        for p in ((w_['Yak0', 'x'], w_['Yak0', 'y'], w_['Yak0', 'z'] + 1.0), tuple(w_['Yak0Head', a] for a in 'xyz')):
            d = [a - e for a, e in zip(p, eye)]
            depth = sum(a * b for a, b in zip(d, fwd))
            sx = sum(a * b for a, b in zip(d, rt)) / depth / (half * 16 / 9)
            sy = sum(a * b for a, b in zip(d, up)) / depth / half
            assert depth > 1 and abs(sx) < .8 and abs(sy) < .8, (sec, p, sx, sy)
    # the caravan crosses three times in every quarter, and the direction alternates: in its stalls at :15 and :45, away
    # (beyond the far gate) for the hour show
    at_stall = lambda h, m, sec: (frame(h, m, sec)[1][L.CARAVAN_CELLS[0]] == 1 and      # (away, it is hidden: its pose
                                  math.dist((frame(h, m, sec)[0]['CaravanYak0', 'x'],     # is not worked out)
                                             frame(h, m, sec)[0]['CaravanYak0', 'y']), L.STALLS[0]) < .05)
    assert at_stall(10, 15, 0) and at_stall(10, 45, 0) and not at_stall(10, 0, 0) and not at_stall(10, 30, 0)
    assert frame(10, 0, 0)[1][L.CARAVAN_CELLS[0]] == 0 and frame(10, 15, 0)[1][L.CARAVAN_CELLS[0]] == 1
    mid = (L.BRIDGE['x0'] + L.BRIDGE['x1']) / 2
    for quarter in (15, 0):
        crossings, ways, prev = 0, [], None
        for i in range(0, 1800):
            sec = i / 2
            w_, c_ = frame(10, quarter + int(sec // 60), sec % 60)
            if not c_[L.CARAVAN_CELLS[3]]:
                continue                                    # away or in the tunnel: out of sight, and not posed
            east = w_['Herder', 'x'] > mid                                                   # the herder, last in or out
            if prev is not None and east != prev:
                crossings += 1
                ways.append(east)
                assert c_[L.CARAVAN_CELLS[3]] == 1, 'in view on the bridge'
            prev = east
        assert crossings == 3 and ways[0] != ways[1] != ways[2], (quarter, crossings, ways)
    # the pack yak climbs from the byre to the hall and comes back; villagers by day only
    assert frame(10, 6, 30)[1][L.PACK_CELL] == 1 and frame(10, 2, 0)[1][L.PACK_CELL] == 0
    assert frame(12, 3, 0)[1][L.VILLAGER_CELL0] == 1 and frame(2, 3, 0)[1][L.VILLAGER_CELL0] == 0
    assert frame(12, 3, 0, houses=0)[1][L.VILLAGER_CELL0] == 0
    # vultures by day, smoke in the mornings and evenings, lamps and the glowing dial at night, the wheel turning
    assert frame(12, 0, 0)[1][L.VULTURE_CELL] == 1 and frame(0, 0, 0)[1][L.VULTURE_CELL] == 0
    assert frame(7, 0, 0)[1][L.SMOKE_CELLS[0]] == 1 and frame(12, 0, 0)[1][L.SMOKE_CELLS[0]] == 0
    assert frame(7, 0, 0, houses=0)[1][L.SMOKE_CELLS[0]] == 0
    assert frame(21, 40, 0)[1][L.DIALLIT_CELL] == 0
    assert frame(21, 40, 0, effects={'Clockface': 0})[1][L.DIALLIT_CELL] == 1
    assert frame(21, 40, 0, lights=0, effects={'Clockface': 0})[1][L.DIALLIT_CELL] == 0
    assert sum(frame(21, 40, i / 3)[1][L.LAMP_CELL0 + 1] for i in range(60)) in range(40, 60) and frame(12, 0, 0)[1][L.LAMP_CELL0] == 0
    # legs swing while a yak walks out (and are still in its stable), cymbals clash, the mill drum turns with the water wheel
    walk = {t: [hour_frame(12, YAK_LEAVE + i / 10)[0][f'Yak0Legs{t}', 'a'] for i in range(0, int(YAK_OUT_SECONDS * 10))]
            for t, *_ in YAK_LEGS}
    assert all(max(v) > .04 and min(v) < -.04 for v in walk.values()), {t: (max(v), min(v)) for t, v in walk.items()}
    # the four legs are independent: no two swing in step (a lateral-sequence walk puts each a quarter cycle from the next)
    for i, (ta, *_) in enumerate(YAK_LEGS):
        for tb, *_ in YAK_LEGS[i + 1:]:
            assert any(abs(a - b) > .02 for a, b in zip(walk[ta], walk[tb])), (ta, tb)
    # a swinging foot lifts, a planted one does not
    rise = [hour_frame(12, YAK_LEAVE + 1 + i / 10)[0]['Yak0LegsFL', 'z'] - L.COURT_Z for i in range(60)]
    assert max(rise) - min(rise) > .03, (max(rise), min(rise))
    # standing (in its stable, just before leaving it, just arrived at its mark as the hour strikes, or out for the count)
    # all four hooves are on the ground and keep still
    for when in ((12, 0, 30.0), (10, 8, 0), (11, 59, 50.0), (12, 0, 0.0), (12, 0, 10.0)):
        stand, later = frame(*when)[0], frame(when[0], when[1], when[2] + 1.5)[0]
        for t_, *_ in YAK_LEGS:
            assert abs(hoof(stand, f'Yak0Legs{t_}', 1.3)[2] - L.COURT_Z) < 1e-9, (when, t_)
            assert math.dist(hoof(stand, f'Yak0Legs{t_}', 1.3), hoof(later, f'Yak0Legs{t_}', 1.3)) < 1e-9, (when, t_)
    # walking, a hoof on the ground does not slide: the stable yak out and back, and the lead caravan yak on the bridge
    worst = planted_slip('Yak0', 1.3, stable_stride, lambda w: L.YAK_STABLE[0] - w['Yak0', 'x'],
                         [(11, 59, 60 + YAK_LEAVE - .2 + i / 200) for i in range(int((.2 - YAK_LEAVE) * 200))]
                         + [(12, 0, i / 200) for i in range(41)]
                         + [(12, 0, YAK_RETURN - .2 + i / 200) for i in range(int((YAK_BACK_SECONDS + .4) * 200))], L.COURT_Z)
    assert worst < .01, worst
    # ... and every yak on a route, there and back, round every bend and in and out of its stall (the caravan's two directions
    # take half an hour). Until 2026-12-15 only a straight stretch was checked, and the way back walked with its legs reversed.
    worst_c, steps = 0.0, 0
    for body, size, length, cell, until in [(f'CaravanYak{j}', 1 - .05 * j, CARAVAN_ROUTES[f'CaravanYak{j}']['L'], L.CARAVAN_CELLS[j], 1800)
                                            for j in range(3)] + [('PackYak', .9, COMMON['pk']['L'], L.PACK_CELL, 900)]:
        count, slid, lean = route_slip(body, size, length, cell, 0, until)
        assert count > 500 and slid < .001 and lean < 52, (body, count, slid, lean)
        worst_c, steps = max(worst_c, slid), steps + count
    gap = [abs(frame(10, 30, 3 + i / 20)[0]['CymbalR', 'x'] - frame(10, 30, 3 + i / 20)[0]['CymbalL', 'x']) for i in range(0, 60)]
    assert max(gap) > .7 and min(gap) < .3, (max(gap), min(gap))
    assert frame(10, 8, 0)[0]['MillWheel', 'b'] == frame(10, 8, 0)[0]['WaterWheel', 'b']
    # prayer wheels rest at a whole turn, and turn as a villager passes on the climb (the highest, which every trip passes)
    top = max(i for i in WHEEL_PASSES if L.WHEELS[i][5] == L.CLIMB_RUN)
    angles = [wheel_state(frame(10, 2 + i // 60, i % 60))[1].get(top, 0.0) for i in range(0, 600)]
    assert any(.1 < a < .9 for a in angles) and angles[0] == 0.0
    # the Journey flies lower at night and looks up at dawn and dusk
    day_z, night_z = cam(10, 7, 0)[2], cam(23, 7, 0)[2]
    assert abs(night_z - (day_z - NIGHT_DROP)) < .3, (day_z, night_z)
    # nothing, hidden or not, ever leaves the room: the engine aborts an actor that does (found on cast: 10:15:10)
    import random
    rng = random.Random(5)
    for _ in range(400):
        h, m, sec = rng.randrange(24), rng.randrange(60), rng.uniform(0, 60)
        for (name, axis), v in frame(h, m, sec)[0].items():
            if axis in ('x', 'y', 'z') and not name.startswith(('Camera', 'cs_wide', 'LookAt', 'Fall', 'Dancer', 'Drummer')):
                lo, hi = {'x': (-60, 70), 'y': (-60, 60), 'z': (-8, 60)}[axis]
                assert lo < v < hi, (h, m, sec, name, axis, v)
    prev = cam(10, 0, 0)
    step = 0.0
    for i in range(1, 9001):
        cur = cam(10, int(i / 10 // 60) % 60, (i / 10) % 60)
        step = max(step, math.dist(prev, cur))
        prev = cur
    assert step < 0.5, step
    for hour in (12, 1, 3):                                          # the hour call, from before the hour, for short and long counts
        prev = cam(hour - 1, 59, 30.0)
        for i in range(1, 700):
            sec = 30.0 + i / 10
            cur = cam(hour - 1, 59, sec) if sec < 60 else cam(hour, 0, sec - 60)
            assert math.dist(prev, cur) < 0.5, (hour, sec, math.dist(prev, cur))
            prev = cur
    print(f'timeline selftest: OK (closest dancers {near:.2f} m; dial {L.dial_fraction() * 100:.1f} % of picture height; '
          f'camera moves at most {step * 10:.2f} m/s; planted hooves slide at most {worst * 1000:.4f} mm/s (stable yak), '
          f'{worst_c * 1000:.4f} mm in {steps} steps on the routes; the stable yak walks out in {YAK_OUT_SECONDS:.1f} s at '
          f'{YAK_OUT / YAK_OUT_SECONDS:.2f} m/s, peak {v_out:.2f} m/s, shortest swing {swing_out:.2f} s, and back in '
          f'{YAK_BACK_SECONDS:.1f} s, shortest swing {swing_back:.2f} s)')


if __name__ == '__main__':
    selftest()
