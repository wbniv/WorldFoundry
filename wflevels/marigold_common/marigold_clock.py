"""Marigold kit: the clock, as a pure function of the local wall clock: the hands, the dial's label ring, the sun and
moon aperture, the hatch and the Xoloitzcuintli's hour calls. Both villages show the same clock.

The director (marigold_director.py) is compiled from these formulas one for one, and tests/verify_marigold_forth.py
runs it in the engine's real zForth VM against them (HOWTO T4). Plan docs/plans/2026-12-12-mexican-cuckoo-village.md,
"The show" and "Time, dial and numerals" (Phase 2). The troupe's promenade and solos are Phase 3.

    clock = Clock(D)                          D: layout_data (CLOCK, HATCH, DAYNIGHT)
    clock.writes(hour, minute, second)        (actor, axis) -> value
    clock.cells(hour, numerals)               visibility mailbox -> 0 or 1
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

DIAL_MODULE = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village/numerals-and-dial'
if str(DIAL_MODULE) not in sys.path:
    sys.path.insert(0, str(DIAL_MODULE))
import dial_numerals as DN  # noqa: E402  the shared dial module: labels, strokes, aperture, hand_revs

# The Numerals setting's values in order (the settings holder is Phase 6; until then the desktop override
# layout.NUMERALS_MAILBOX): Roman I-XII, the default, or Arabic 00-11 and 12-23.
NUMERALS = ('roman', 'arabic')

# Visibility mailboxes the director writes, the same in both villages.
SUN_CELL, MOON_CELL = 730, 731
RING_CELLS = {'roman': (732,), 'arabic': (733, 734)}         # arabic: 00-11, 12-23

# The dial's drawing, metres, on the 1.6 m dial: minute ticks outside TICK_R, labels centred LABEL_R out.
TICK_R0, TICK_R1 = 0.845, 0.90                               # fractions of the dial's radius
FIELD, EDGE = 0.92, 1.85                                     # the painted face: where its cream field ends (fraction), its gold edge (m)
BOSS_R = 0.10
SIZES = {'roman': dict(h=0.31, t=0.16, gap=0.10, r=1.05), 'arabic': dict(h=0.28, r=1.055)}
HOUR_HAND, MINUTE_HAND = 0.55, 0.82                          # lengths, fractions of the radius

# The hour: seconds after it. The dog's first call is at :01 and the next ones 1.4 s apart, each bob 0.8 s (twelve
# calls end at :17.2); it goes back in after the last one and the doors shut behind it, by :20.1 at the latest.
SHOW_LEN = 24.0
CALL_FIRST, CALL_GAP, BOB_LEN = 1.0, 1.4, 0.8
DOOR_OPEN = 0.42                                             # revolutions each leaf swings out
DOORS, OUT, IN, SHUT = (0.0, 0.6), (0.3, 0.6), (0.3, 1.2), (1.7, 1.2)      # (start, length); IN and SHUT after the last bob
XOLO_HIDDEN, XOLO_READY = 0.85, -0.15                        # the dog's place, metres behind the facade's face
XOLO_LUNGE, XOLO_RISE, XOLO_NOD = 0.12, 0.08, 0.09           # one bob: forward, up, and the head's nod (revolutions)
XOLO_NECK = (-0.06, 0.74)                                    # the head's pivot in the body: y, z
NICHE_DEPTH = 1.6

ACTORS = ['DialHourHand', 'DialMinuteHand', 'HatchL', 'HatchR', 'XoloBody', 'XoloHead']


def sm(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def calls(hour):
    return hour % 12 or 12


class Clock:
    def __init__(self, D):
        self.face = D.CLOCK['face_y']
        self.floor = D.HATCH['z'] - D.HATCH['h'] / 2 + 0.01      # the dog stands on the niche's floor
        self.half_w = D.HATCH['w'] / 2

    @staticmethod
    def last_bob_ends(hour):
        return CALL_FIRST + (calls(hour) - 1) * CALL_GAP + BOB_LEN

    @staticmethod
    def call(hour, minute, second):
        """(call number from 1, phase 0 to 1) of the bob in progress, or (0, 0.0). A start in the middle of the hour
        shows the call that is due; an earlier one is never repeated (HOWTO T3)."""
        if minute == 0 and second < SHOW_LEN:
            k = math.floor((second - CALL_FIRST) / CALL_GAP)
            u = (second - CALL_FIRST - k * CALL_GAP) / BOB_LEN
            if 0 <= k < calls(hour) and u < 1:
                return k + 1, u
        return 0, 0.0

    def hatch(self, hour, minute, second):
        """(how far the doors are open, how far the dog is out, its bob), each 0 to 1."""
        if not (minute == 0 and second < SHOW_LEN):
            return 0.0, 0.0, 0.0
        end = self.last_bob_ends(hour)
        doors = sm((second - DOORS[0]) / DOORS[1]) * (1 - sm((second - end - SHUT[0]) / SHUT[1]))
        out = sm((second - OUT[0]) / OUT[1]) - sm((second - end - IN[0]) / IN[1])
        k, u = self.call(hour, minute, second)
        return doors, out, 4 * u * (1 - u) if k else 0.0

    def writes(self, hour, minute, second):
        w = {}
        w['DialHourHand', 'b'], w['DialMinuteHand', 'b'] = DN.hand_revs(hour, minute, second)
        doors, out, bob = self.hatch(hour, minute, second)
        w['HatchL', 'c'], w['HatchR', 'c'] = -DOOR_OPEN * doors, DOOR_OPEN * doors       # both toward the square (-y)
        y = self.face + XOLO_HIDDEN + (XOLO_READY - XOLO_HIDDEN) * out - XOLO_LUNGE * bob
        z = self.floor + XOLO_RISE * bob
        w['XoloBody', 'y'], w['XoloBody', 'z'] = y, z
        w['XoloHead', 'y'], w['XoloHead', 'z'] = y + XOLO_NECK[0], z + XOLO_NECK[1]
        w['XoloHead', 'a'] = XOLO_NOD * bob                                              # positive a: nose down, forward
        return w

    @staticmethod
    def cells(hour, numerals=0):
        sun = DN.aperture(hour) == 'sun'
        late = hour >= 12
        return {SUN_CELL: int(sun), MOON_CELL: int(not sun), RING_CELLS['roman'][0]: int(numerals == 0),
                RING_CELLS['arabic'][0]: int(numerals == 1 and not late), RING_CELLS['arabic'][1]: int(numerals == 1 and late)}

    def selftest(self):
        """The call count at every hour, doors that never strike the dog, and everything settled when the show ends."""
        for hour in range(24):
            seen, prev = [], None
            for i in range(int(SHOW_LEN * 100) + 100):
                t = i / 100
                minute, second = (0, t)
                k, _ = self.call(hour, minute, second)
                if k and k != (seen[-1] if seen else 0):
                    seen.append(k)
                doors, out, bob = self.hatch(hour, minute, second)
                assert not bob or out > 0.999 and doors > 0.999, (hour, t, 'calls from indoors')
                # the dog's nose is 0.5 m before its origin, its chest 0.3 m either side: a leaf's edge must be clear of it
                nose = XOLO_HIDDEN + (XOLO_READY - XOLO_HIDDEN) * out - XOLO_LUNGE * bob - 0.5
                edge = self.half_w * (1 - math.cos(math.tau * DOOR_OPEN * doors))       # how far the leaf's edge has drawn back
                assert nose > 0.05 or edge > 0.32, (hour, t, 'a door strikes the dog')
                pose = self.writes(hour, minute, second)
                if prev:
                    assert abs(pose['XoloBody', 'y'] - prev['XoloBody', 'y']) < 0.035, (hour, t, 'the dog jumps')
                prev = pose
            assert seen == list(range(1, calls(hour) + 1)), (hour, seen)
            assert self.hatch(hour, 0, 21.0) == (0.0, 0.0, 0.0), hour
        assert [calls(h) for h in (0, 1, 12, 13, 23)] == [12, 1, 12, 1, 11]
        DN.require_cue('roman', DN.aperture)
        print('clock selftest: OK (1 to 12 calls at every hour, doors clear of the dog, shut by :21)')


# ---- does everything on the dial fit? -----------------------------------------------------------------------------------
def ring_boxes(style, late=False):
    """Each label's box on the dial (x0, z0, x1, z1), from the dial's centre."""
    size = SIZES[style]
    if style == 'roman':
        return DN.label_boxes(style, late, size)
    out = []
    for i, text in enumerate(DN.labels(style, late)):
        a, w = math.tau * i / 12, DN.seven_segment_width(text, size['h'])
        half = size['h'] * 1.14 / 2                          # the segments' half thickness past the nominal height
        x, z = size['r'] * math.sin(a), size['r'] * math.cos(a)
        out.append((x - w / 2, z - half, x + w / 2, z + half))
    return out


def dial_problems(D, margin=DN.FIT_MARGIN):
    """Labels clear of each other, of the ticks, the boss and the aperture, by `margin`."""
    bad = []
    C, A = D.CLOCK, D.DAYNIGHT
    tick, ap = C['dial_r'] * TICK_R0, (A['x'] - C['x'], A['z'] - C['dial_z'], A['r'])
    for style, late in (('roman', False), ('arabic', False), ('arabic', True)):
        boxes = ring_boxes(style, late)
        for i, (x0, z0, x1, z1) in enumerate(boxes):
            tag = f'{style} {DN.labels(style, late)[i]}'
            if max(math.hypot(x, z) for x in (x0, x1) for z in (z0, z1)) > tick - margin:
                bad.append(f'{tag} reaches the ticks')
            for what, (cx, cz, r) in (('boss', (0, 0, BOSS_R)), ('aperture', ap)):
                if math.hypot(max(x0, min(cx, x1)) - cx, max(z0, min(cz, z1)) - cz) < r + margin:
                    bad.append(f'{tag} touches the {what}')
            for u0, w0, u1, w1 in boxes[i + 1:]:
                if x0 < u1 + margin and u0 < x1 + margin and z0 < w1 + margin and w0 < z1 + margin:
                    bad.append(f'{tag} touches its neighbour')
    return bad
