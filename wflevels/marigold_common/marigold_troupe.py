"""Marigold kit: the troupe's choreography, a pure function of the local wall clock: the hourly promenade and the three
quarter-hour solos. Both villages play the same show on the same square.

  on the hour   the catrina steps out first, the others 0.3 s later, each straight ahead to its place on the loop; one
                lap in single file behind her, all playing, she turning four times with her skirt flaring; a last turn in
                place, and each steps straight back into its arch, she last, by :23.6
  :15 :30 :45   the guitarist, the violinist or the trumpeter steps out, plays alone for 8 s and steps back, by :13.6

Feet: the walk is driven by the distance travelled, so a sole on the ground stays where it is. Every formula is in
marigold_expr, which gives the Python model and the zForth from one text. Bones: marigold_cast.py, in the exporter's
order (channel_order). Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, "The show" (Phase 3).
"""
from __future__ import annotations

import math

import numpy as np

import marigold_cast as cast
import marigold_expr as X
from marigold_expr import bone, bump, cos, floor, frac, less, let, rise, sin, sm, sqrt, var, write

HOUR_LEN, SOLO_LEN = 24.0, 14.0                  # the camera holds the front view through each (the layout's HOLD_*)
OUT_LEN = 3.3                                    # the hour: out of the arch
LAP = (3.7, 14.7)                                # start, length
BACK_LEN = 4.2
STARTS = {'catrina dancer': (0.0, 19.4)}         # out, back; the others:
START = (0.3, 18.7)
LAP_EASE = 0.10                                  # the first and last tenth of the lap gather and lose speed
WALK_EASE = 0.20
SOLO_OUT, SOLO_BACK = (0.0, 2.7), (10.9, 2.7)    # start, length
SOLO_PLAY = (2.7, 0.5, 10.4, 0.5)                # up, over; down, over: 8 s from the first note to the last
TWIRLS = [(4.6, 2.4), (8.0, 2.4), (11.4, 2.4), (14.8, 2.4), (18.2, 1.5)]      # the catrina's turns: start, length
STEP = 0.84                                      # a stride, metres
DROP, DIP, LIFT = 0.13, 0.02, 0.13               # how far the hips sink walking, sink more with the feet apart, and a foot's lift
FLARE = 0.036                                    # turns each gore swings out at the top of a twirl
STROKE, STROKE_TIME = 0.12, 1.6                  # the bow: metres each way, seconds there and back
TOES = 0.05                                      # turns the violinist's feet tip, standing on the toes
THIGH, SHIN = cast.HIP - cast.KNEE, cast.KNEE - cast.ANKLE
BLOCK = 800                                      # the bones' mailboxes: 54 from here, filled afresh for each performer
CELLS = ['hour', 'quarter', 'sent0', 'sent1', 'sent2', 'sent3', 'bad']


def channel_order(f):
    """The exporter's order: parents first, sisters by name (wftools/wf_blender/pose_chunk.py, joint_order)."""
    out = []

    def visit(parent):
        for name in sorted(k for k, (_, p) in f.joints.items() if p == parent):
            out.append(name)
            visit(name)
    visit(None)
    return out


def glide(u, ease):
    """0 to 1 with a constant speed between a soft start and a soft stop. u is used several times: pass a cell."""
    v = 1 / (1 - ease)
    return less(u, 0, 0, less(u, ease, u * u * (v / (2 * ease)),
                              less(u, 1 - ease, (u - ease / 2) * v,
                                   less(u, 1, 1 - (1 - u) * (1 - u) * (v / (2 * ease)), 1))))


# Fitted numbers are rounded: two machines' linear algebra differs in the last digits, and the script must not.
class Loop:
    """The promenade's oval by distance: turn(u) is the ellipse's angle after the fraction u of its length."""

    def __init__(self, D, terms=6):
        (self.cx, self.cy), self.rx, self.ry = D.LOOP_C, D.LOOP_RX, D.LOOP_RY
        t = np.linspace(0, 1, 20001)
        x, y = self.rx * np.sin(2 * np.pi * t), self.ry * np.cos(2 * np.pi * t)
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        self.length, self.t, self.u = float(s[-1]), t, s / s[-1]
        u = np.linspace(0, 1, 4001)
        A = np.array([np.sin(4 * np.pi * k * u) for k in range(1, terms + 1)]).T
        self.waves = [round(float(c), 7) for c in np.linalg.lstsq(A, np.interp(u, self.u, self.t) - u, rcond=None)[0]]

    def at(self, turn):
        return self.cx + self.rx * math.sin(math.tau * turn), self.cy + self.ry * math.cos(math.tau * turn)

    def fraction(self, turn):
        """The fraction of the length at an angle, -0.5 to 0.5."""
        return float(np.interp(turn % 1, self.t, self.u)) - (1 if turn % 1 > .5 else 0)


def legs(ch, s):
    """Both legs from the signed distance s and the walk's weight W: a foot is planted for half a cycle, moving back
    under the body as fast as the body goes forward, then swings. Cell `curve` is how the way turns, in turns a metre:
    the outside foot steps longer, and each leg turns so that the planted sole keeps its place and its direction."""
    out = [let('p', frac(s / (2 * STEP))),
           let('sink', var('W') * (DROP + DIP * cos(var('p') * 2)))]
    for side, shift in (('L', 0.0), ('R', 0.5)):
        u = var('u')
        out += [
            let('q', frac(var('p') + shift)),
            let('u', (var('q') - .5) * 2),                                    # the swing's phase, below 0 while planted
            let('f', var('W') * STEP * less(u, 0, .5 - 2 * var('q'), sm(u) - .5)),
            let('yaw', var('curve') * var('f') * .5),
            let('f', var('f') * (1 - var('curve') * (math.tau * cast.HIP_X * (1 if side == 'L' else -1)))),
            let('d', (THIGH + SHIN) - var('sink') - var('W') * LIFT * less(u, 0, 0, 4 * u * (1 - u))),
            let('knee', X.acos((var('f') * var('f') + var('d') * var('d') - THIGH ** 2 - SHIN ** 2) / (2 * THIGH * SHIN))),
            let('hip', X.atan2(var('f'), var('d')) + X.atan2(SHIN * sin(var('knee')), THIGH + SHIN * cos(var('knee')))),
            bone(ch['Thigh' + side, 'x'], -var('hip')),
            bone(ch['Thigh' + side, 'z'], var('yaw')),
            bone(ch['Shin' + side, 'x'], var('knee')),
            bone(ch['Foot' + side, 'z'], var('yaw')),
            bone(ch['Foot' + side, 'x'], var('hip') - var('knee') + var('toes')),
        ]
    return out


def bow_fit(f, degree=3):
    """The right arm's channels as polynomials of the bow's travel, fitted to cast.bow_stroke."""
    s = np.linspace(-STROKE, STROKE, 17)
    poses = [cast.bow_stroke(f, x)[0] for x in s]
    return {ch: [round(float(c), 6) for c in np.linalg.lstsq(np.array([s ** k for k in range(1, degree + 1)]).T, np.array([p[ch] for p in poses]), rcond=None)[0]]
            for ch in poses[0]}


class Performer:
    def __init__(self, k, bay, mark, loop, pivot):
        self.k, self.who, self.actor, self.loop = k, bay['who'], f'Performer{bay["n"]}', loop
        self.x, self.y0, self.z = pivot
        self.figure = cast.PERFORMERS[self.who]()
        self.bones = channel_order(self.figure)
        self.ch = {(b, a): 3 * i + j for i, b in enumerate(self.bones) for j, a in enumerate('xyz')}
        self.solo_y = mark[1]
        self.turn0 = math.asin((self.x - loop.cx) / loop.rx) / math.tau
        self.u0 = round(loop.fraction(self.turn0), 7)
        self.start_y = loop.at(self.turn0)[1]
        self.bow = bow_fit(self.figure) if self.who == 'violinist' else {}
        self.programs = {'hour': self.hour() + self.pose(), 'rest': self.rest()}
        if k < 3:
            self.programs['solo'] = self.solo() + self.pose()
        self.model = {part: X.compiled(program) for part, program in self.programs.items()}

    def rest(self):
        """In its arch. Every bone at zero holds the instrument (sent once, then the mesh is left alone)."""
        return [write(self.actor, a, v) for a, v in zip('xyzc', (self.x, self.y0, self.z, 0))]

    def hour(self):
        t, g = var('sc'), var('g')
        out_at, back_at = STARTS.get(self.who, START)
        far, L = self.y0 - self.start_y, self.loop.length
        lap0, lap_len = LAP
        theta = var('th')
        program = [
            let('u', (t - out_at) / OUT_LEN), let('go', glide(var('u'), WALK_EASE)),
            let('u', (t - lap0) / lap_len), let('g', glide(var('u'), LAP_EASE)),
            let('u', (t - back_at) / BACK_LEN), let('home', glide(var('u'), WALK_EASE)),
            # the walk's weight: in and out at each start and stop, so every walk begins and ends with the feet together
            let('W', bump(t, out_at, .5, out_at + OUT_LEN - .5, .5) + bump(t, lap0, .7, lap0 + lap_len - .7, .7)
                + bump(t, back_at, .5, back_at + BACK_LEN - .5, .5)),
            let('s', var('go') * far + g * L - var('home') * far),
            let('th', g + self.u0), let('thw', theta * 2),
            let('th', theta + sum((c * sin(var('thw') * k) for k, c in enumerate(self.loop.waves, 1)), X.e(0))),
            # straight out, round, straight back
            let('x', less(t, lap0, self.x, less(t, lap0 + lap_len, self.loop.cx + self.loop.rx * sin(theta), self.x))),
            let('y', less(t, lap0, self.y0 - var('go') * far, less(t, lap0 + lap_len, self.loop.cy + self.loop.ry * cos(theta),
                                                                     self.start_y + var('home') * far))),
            # the way the loop runs, unwound, so the lap turns it once round: +h at the start, h - 1 at the end
            let('h', X.atan2(self.loop.rx * cos(theta), self.loop.ry * sin(theta)) - floor(theta + .25)),
            # the loop runs clockwise from above: its heading falls
            let('pace', sqrt((self.loop.rx * cos(theta)) * (self.loop.rx * cos(theta)) + (self.loop.ry * sin(theta)) * (self.loop.ry * sin(theta)))),
            let('curve', less(t, lap0, 0, less(t, lap0 + lap_len, -self.loop.rx * self.loop.ry / math.tau / (var('pace') * var('pace') * var('pace')), 0))),
            let('c', less(t, lap0 + lap_len / 2, var('h') * rise(t, lap0 - .5, 1.0),
                          (var('h') + 1) * (1 - rise(t, lap0 + lap_len - .7, 1.2)) - 1)),
            let('P', bump(t, 3.2, .6, lap0 + lap_len - .2, .6)), let('S', 0), let('toes', 0),
        ]
        if self.who == 'catrina dancer':
            program += [let('fl', sum((4 * X.higher(0, X.lower(1, (t - a) / b)) * (1 - X.higher(0, X.lower(1, (t - a) / b))) for a, b in TWIRLS), X.e(0))),
                        let('c', var('c') + sum((rise(t, a, b) for a, b in TWIRLS), X.e(0)))]
        return program

    def solo(self):
        t, far = var('sc'), self.y0 - self.solo_y
        program = [
            let('u', (t - SOLO_OUT[0]) / SOLO_OUT[1]), let('go', glide(var('u'), WALK_EASE)),
            let('u', (t - SOLO_BACK[0]) / SOLO_BACK[1]), let('home', glide(var('u'), WALK_EASE)),
            let('W', bump(t, SOLO_OUT[0], .5, sum(SOLO_OUT) - .5, .5) + bump(t, SOLO_BACK[0], .5, sum(SOLO_BACK) - .5, .5)),
            let('s', (var('go') - var('home')) * far),
            let('x', self.x), let('y', self.y0 - var('s')), let('c', 0), let('curve', 0),
            let('P', bump(t, *SOLO_PLAY)), let('S', var('P')),
            let('toes', var('S') * TOES * (.5 - .5 * cos((t - SOLO_PLAY[0]) / (2 * STROKE_TIME))) if self.who == 'violinist' else 0),
        ]
        return program

    def pose(self):
        """The bones and the place, from s, W (walking), P (playing), S (alone) and the cells hour() or solo() left."""
        t, ch, P, S, W = var('sc'), self.ch, var('P'), var('S'), var('W')
        step = sin(var('p'))                     # once over two strides: the side the weight is on
        if self.who == 'catrina dancer':
            out = [let('p', frac(var('s') / (2 * STEP))),
                   bone(ch['Chest', 'y'], W * .008 * step), bone(ch['Head', 'y'], P * .018 * sin(t / 3.7)),
                   bone(ch['Head', 'x'], var('fl') * -.02),
                   bone(ch['UpperArmL', 'z'], P * .05), bone(ch['UpperArmL', 'y'], P * .025 * sin(t / 2.4)),
                   bone(ch['HandL', 'y'], P * .04 * sin(t / 1.2)), bone(ch['HandR', 'z'], P * .05 * sin(t / .8))]
            for i in range(cast.SKIRT_BONES):
                a = i / cast.SKIRT_BONES
                flare = var('fl') * FLARE + W * .006 * (1 - sin(var('p') * 2 + a))         # the hem ripples with her steps
                out.append(let('q', flare))
                out += [bone(ch[f'Skirt{i}', axis], var('q') * -v) for axis, v in (('x', math.cos(math.tau * a)), ('y', math.sin(math.tau * a))) if abs(v) > 1e-9]
            return out + self.place(0)
        out = legs(ch, var('s'))
        sway = W * .010 * step
        if self.who == 'guitarist':
            strum = sin(t * 2.5)                 # five strokes in two seconds
            out += [let('q', sway + S * .020 * sin(t / 2)), bone(ch['Chest', 'y'], var('q')), bone(ch['Head', 'y'], var('q') * -1.2),
                    bone(ch['Head', 'x'], S * .02), bone(ch['ForearmR', 'y'], P * .020 * strum), bone(ch['HandR', 'y'], P * .045 * strum),
                    bone(ch['HandL', 'x'], P * .03 * sin(t / 1.6))]
        elif self.who == 'violinist':
            out += [let('q', P * STROKE * sin(t / STROKE_TIME))]
            out += [bone(ch[c], ((X.e(c3) * var('q') + c2) * var('q') + c1) * var('q')) for c, (c1, c2, c3) in self.bow.items()]
            out += [bone(ch['Chest', 'y'], sway), bone(ch['Head', 'y'], P * .025 + S * .012 * sin(t / 3.2) - sway)]
        else:
            # alone: two long notes, the bell to the sky; in the promenade a shorter lift twice round
            high = S * (bump(t, 3.4, .8, 5.9, .6) + bump(t, 6.9, .8, 9.7, .7)) + (P - S) * .45 * (bump(t, 6.5, .7, 8.5, .6) + bump(t, 13.0, .7, 15.0, .6))
            out += [let('q', high), bone(ch['Raise', 'x'], var('q') * -.085), bone(ch['Chest', 'x'], var('q') * -.03),
                    bone(ch['Chest', 'y'], sway), bone(ch['HandR', 'x'], P * .015 * sin(t * 2))]
        ankle = cast.ANKLE
        toe = 0.19                               # the toe cap, ahead of the ankle: what the body rises on
        rise_up = toe * sin(var('toes')) - ankle * (1 - cos(var('toes'))) if self.who == 'violinist' else X.e(0)
        return out + self.place(rise_up - var('sink'))

    def place(self, up):
        return [write(self.actor, 'x', var('x')), write(self.actor, 'y', var('y')), write(self.actor, 'z', X.e(self.z) + up),
                write(self.actor, 'c', var('c'))]


class Troupe:
    def __init__(self, D, pivot):
        """pivot(bay) -> where a performer stands in its arch (marigold_kit.performer_pivot)."""
        self.loop = Loop(D)
        self.performers = [Performer(k, b, m, self.loop, pivot(b)) for k, (b, m) in enumerate(zip(D.BAYS, D.MARKS))]
        self.cells = [*CELLS, *X.cells_of(*(p for q in self.performers for p in q.programs.values()))]
        self.actors = [p.actor for p in self.performers]

    @staticmethod
    def part(k, minute, second):
        if minute == 0 and second < HOUR_LEN:
            return 'hour'
        return 'solo' if k < 3 and minute == 15 * (k + 1) and second < SOLO_LEN else 'rest'

    def frame(self, minute, second, parade=1):
        """(actor, axis) -> value, and actor -> its bones' channels (all zero at rest)."""
        writes, poses = {}, {}
        for p in self.performers:
            _, w, b = p.model[self.part(p.k, minute, second) if parade else 'rest']({'sc': second})
            writes.update(w)
            poses[p.actor] = [b.get(i, 0.0) for i in range(3 * len(p.bones))]
        return writes, poses

    def words(self, cells, ix):
        """The zForth: a word a performer and part, and mc-troupe, which picks them."""
        get, put = cells.get, cells.put
        out = []
        for p in self.performers:
            size = 3 * len(p.bones)
            send = f'  {BLOCK} {size} 8 {ix[p.actor]} deform-block {get("bad")} + {put("bad")} ;'
            for part, program in p.programs.items():
                # channels this part leaves alone are zero: written first, because the block is shared
                used = {s[1] for s in program if s[0] == 'bone'}
                word = X.forth(f'{part}{p.k}', program, get, put, ix, BLOCK)
                if part == 'rest':
                    word[-1:] = [f'  {get(f"sent{p.k}")} if 0 {put(f"sent{p.k}")} mc-still{p.k} then ;']
                    out.append(f': mc-still{p.k} {size} 0 do 0 {BLOCK} i + mc! loop')
                    out.append(send)
                else:
                    idle = [i for i in range(size) if i not in used]
                    word[1:1] = ['  ' + ' '.join(f'0 {BLOCK + i} mc!' for i in idle)]
                    word[-1:] = [f'  1 {put(f"sent{p.k}")}', send]
                out += word
        out += [': mc-troupe',
                f'  {get("mi")} 0 = {get("sc")} {X.n(HOUR_LEN)} < & {get("parade")} & {put("hour")}',
                f'  {get("sc")} {X.n(SOLO_LEN)} < {get("parade")} & if {get("mi")} 15 / else 0 then {put("quarter")}']
        for p in self.performers:
            solo = f'{get("quarter")} {p.k + 1} = if mc-solo{p.k} else mc-rest{p.k} then' if 'solo' in p.programs else f'mc-rest{p.k}'
            out.append(f'  {get("hour")} if mc-hour{p.k} else {solo} then')
        return [*out, ' ;']
