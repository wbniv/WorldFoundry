#!/usr/bin/env python3
"""Walden Ducks: every duck's place and pose as a pure function of the clock.

The single source for routes, schedule, seasons and poses. Plan: docs/plans/2026-12-23-walden-ducks-level.md.
Standard library only, no Blender. Nothing is remembered between calls: a late start or a clock jump is right at once.

    pose = sample("hen", Clock(day_of_year(7, 1), 9.5 * 3600), Settings())
    poses = frame(clock, settings)              # all 16 actors, sharing the work

Units are life-size metres and seconds of WALL time; x east, y north (into the picture), z up, water at z = 0. Headings
and joint angles are turns; heading 0 faces +X. Callers multiply positions by SCALE; nothing in here does.

HOW THE CLOCK WORKS. Ducks always swim at life speed in wall seconds. The Time setting only picks which schedule block
is on and how long it lasts, so the same code serves a 4-hour block in Local and a 51-second one in Fast day.

  Fast day   One whole day every 240 s, but NOT at one uniform rate. At a uniform 360 times, the 15:00 to 18:00 block is
             30 s and one long loop at 0.5 m/s takes 69 s, so the brood would have to teleport. Each block therefore gets
             the wall time its movement needs (FAST_LENGTHS) and the hours in between are stretched to fit: the night,
             with the brood hidden, is short. Moment.look_seconds is the time of day the light should show. The loop is
             phased so that its 16:00 falls on every fourth wall minute, hence also on minute 0: the hourly whistle and
             the fast clock's 16:00 whistle are one event and can never overlap.
  Dawn, Day, Dusk, Night   A 240 s wall-time loop of one block (morning feed, crossing, evening feed, roost), with the
             light held at 06:00, 16:00, 19:30 and 00:00. A loop, so the brood's outing repeats for ever at life speed.
             Day is 16:00 and not noon because at noon the brood is out of sight in the rushes.
  Local      The real time of day.

PORTING NOTES: the formulas the Forth has to reproduce
  Numbers    a zForth cell is a float32 (engine/stubs/zfconf.h) and so is a mailbox, not 16.16. director.py writes the Forth.
  Clock      wall = second of the day; with its fraction it is only good to 8 ms in float32. Every loop divides the hour, so
             beat = (minute mod 4) * 60 + second, and Local's t = (hours, minutes since the block began) in seconds; the
             longest block or span used is 27000 s. The span "awake" time is exact in whole seconds: subtract
             PAUSE_COST * whistles and k * cycle from the whole part first and add the fraction of the second last, or
             a float32 clock loses the duckling's leg phase.
  sm(x)      u = clamp(x, 0, 1); u * u * (3 - 2 * u).   bell(x) = 4 * u * (1 - u).   frac(x) = x - floor(x)
  awake      t - PAUSE_COST * floor((t - w0) / 3600) - pause(remainder): the schedule stands still during a whistle.
  cycle      one lap: legs at CRUISE with 1 s parabolic ramps at the stops, and equal dwells. Cycle times are whole
             multiples of 1/64 s so that k * cycle is exact in float32. fit() is run at build time only: emit
             its (laps, dwell, cycle) rows.
  Route      i = floor(s / step), f = the rest; x, y and heading by linear interpolation in a table of n + 1 rows. The
             heading column is atan2 of the tangent, computed here and unwrapped, so no trig and no wrap at run time.
  File       duckling i is at the hen's route distance minus LEAD + i * SPACING.
  Fan        one sin and one cos of the hen's heading place a slot; the duckling is a lerp between file and slot.
  Whistle    dash(u) trapezoid out and smoothstep back; skim(u, i) a duckling's delayed dash and catch-up; times reach; headings lerp by the shortest arc.
  Paddle     p = frac(route distance / stride), stride a whole fraction of the route; cosines for push and return.
  Hash       frac((37 * i + 11) / 64).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math
from typing import NamedTuple

TAU = math.tau
SCALE = 4.0                      # life to level: the engine's near plane is fixed at 1 m. Applied by callers only

# ---- The study's numbers (docs/reference/duck-research.md) ----------------------------------------------------------
CRUISE = 0.5                     # m/s, study: the speed free ducks choose
ADULT_TOP = 0.7                  # m/s, study: the measured ceiling; the dash
DUCKLING_TOP = 1.73              # m/s, study: hydroplaning ducklings; a limit, not a target
SPACING = 0.15                   # m, study: one wavelength at cruise
MAX_DUCKLINGS = 12               # study: the largest Massachusetts brood
PUSH = 2 / 3                     # study: share of the stroke spent pushing
SEASON_STARTS = ((3, 20, "Spring"), (5, 15, "Summer"), (9, 16, "Autumn"), (12, 1, "Winter"))   # study, via the plan

# ---- The plan's numbers ---------------------------------------------------------------------------------------------
LEAD = 0.35                      # m, hen to first duckling
BUNCHED = 0.10                   # m, spacing during the whistle
STRAGGLE = 0.6                   # m the last duckling falls behind
STRIDE_ADULT = 0.25              # m, tuning (the plan says so)
STRIDE_DUCKLING = 0.06           # m, tuning (the plan says so)
WHISTLE = 24.0                   # s
FREEZE = 1.5                     # s frozen before the dash
DASH = 7.0                       # s out
HEAD_TURN = 0.04                 # turns, the slow look round
DIVE_TIME = 30.0                 # s under water, Thoreau's forty pulse-beats

# ---- Design tuning --------------------------------------------------------------------------------------------------
RAMP = 1.0                       # s to start or stop
DASH_RAMP = 0.6                  # s to reach the dash's speed
RESUME = 2.0                     # s at the whistle's end in which the schedule gets going again
RETURN_END = WHISTLE - RESUME    # the offset is back to zero here
PAUSE_COST = WHISTLE - RESUME / 2    # s of schedule each whistle costs
SKIM_DELAY, SKIM_STEP = 0.6, 0.04    # s the first duckling waits after the hen, and each one more
SKIM_AT, SKIM_TIME = 5.0, 1.2    # s into the whistle at which they skim to catch her up, and for how long
FILE_TAIL = LEAD + (MAX_DUCKLINGS - 1) * SPACING      # m from the hen to the twelfth duckling
TAIL_TIME = 5.0                  # s allowed for the file to follow the hen into the rushes
FAN_TIME = 2.0                   # s to fan out, and to close up again
FAN_EARLY = 0.5                  # s before the hen leaves that the ducklings start closing up
FALL_AT, FALL_LENGTH = 6.0, 5.0  # m of the crossing's lap where the straggler starts to drop back, and for how long
SPRINT_AT, SPRINT_LENGTH = 13.0, 0.43    # m of the lap where it sprints; hen's travel meanwhile
DIVE_AT, SINK_LENGTH, DEPTH = 3.0, 1.5, 0.9  # m of the merganser's cycle, m of travel to go down, m
OUT_OF_SIGHT = 0.45              # m under water at which the merganser stops being drawn
SWAY = 0.06                      # m, drift of a resting duck
DIP_TIME = 5.0                   # s, about one dabble
LEG_SWING, FOOT_TRAIL = 0.09, 0.10   # turns
NECK_LEAN = 0.02                 # turns forward at cruise
SKIM_PITCH = 0.05                # turns, bill up, at the duckling's top speed

# The small numbers of the poses. Named so that director.py can write them into the Forth: the formulas below and the
# Forth's must read the same ones. Turns unless the comment says otherwise.
TURN_EAST = 1.5                  # s to turn into the dash
TURN_BACK = (8.5, 2.0, 14.0)     # s into the whistle: begins to turn west, for how long, no longer turning
TURN_ROUTE = (19.0, 3.0)         # s: begins to turn to the route's heading, for how long
HEADS_UP = (0.8, 18.0, 4.0)      # s: up in, begin to settle at, settle in
BUNCH = (3.0, 9.0, 10.0)         # s: close up in, open out from, open out in
DIVER_STARTLED = (3.0, 21.0, 3.0)    # s: a diver caught half under goes down in, comes up again from, in
STRAGGLE_SHARE = 0.65            # share of laps with a straggler
DIVE_PITCH, RISE_PITCH = 0.14, 0.07
SWAY_EDGE, SWAY_PERIODS, SWAY_OWN = 10.0, (40, 60), 0.3      # s to begin and end, s east and north, phase from duck to duck
LOOK = (0.6, 20, 0.4, 12)        # share and s of the slow look round, share and s of the quicker one
LOOK_OWN = 0.27                  # phase from adult to adult
LEAN_LIMIT = 1.4                 # times cruise, beyond which the neck leans no further
DIP_RAMP = 0.9                   # s down, and s up
TIP_EVERY = 3                    # every third stop is a tip-up
DABBLE = (0.18, 0.11, 0.04)      # neck, neck2, head
TIP_UP = (0.20, 0.09, 0.05, 0.02)    # body, neck, neck2, head
TAIL_WAG = (0.02, 1.5)           # turns, s
PREEN = (1.5, 24, 0.12, 0.24, 0.05, 1.5)     # s to begin and end, s both flanks, neck2 z, head z, nibble, s a nibble
PEER = 0.05                      # merganser looking under: neck, and head
SETTLE = 2.5                     # s to fall asleep or to draw the neck in
ASLEEP = (-0.03, 0.02, 0.15, 0.27)   # neck, neck2, neck2 z, head z
REST_NECK = -0.02
ALERT = (-0.02, 0.05, -0.015, 0.02)  # neck, more of it in the dash, neck2, head
CHICK_DIP = (4, 0.03, 0.12)      # s, body, head
CHICK_ALERT = -0.03              # head

# ---- The room -------------------------------------------------------------------------------------------------------
ROOM = ((-12.0, 12.0), (-8.0, 8.0), (-1.5, 4.0))     # the cove; z reaches below the dive
ROOM_MARGIN = 0.5                # m every actor's origin keeps from the walls
EAST_LIMIT = 11.0                # m, the furthest east a dash may carry anyone
PARK = (-1.4, 4.4, 0.0)          # hidden actors wait here, in the rushes
HOME = (-1.4, 4.2)               # where both brood routes pass through the rushes
RUSHES = ((-4.2, 1.0), (3.9, 5.4))   # the clump, from the mockup

ADULTS = ("hen", "wood_drake", "wood_hen", "merganser")
DUCKLINGS = tuple(f"duckling{i}" for i in range(MAX_DUCKLINGS))
ACTORS = ("hen",) + DUCKLINGS + ADULTS[1:]
ADULT_JOINTS = ("body", "leg_l", "foot_l", "leg_r", "foot_r", "neck", "neck2", "head", "tail")
DUCKLING_JOINTS = ("body", "head", "leg_l", "leg_r")

# ---- Schedule: six blocks from 21:00 ----------------------------------------------------------------------------------
NIGHT, FEED, LOAF, REST, CROSSING, FEED2 = range(6)
BLOCK_STARTS = (75600, 16200, 30600, 39600, 54000, 64800)        # second of the day
LOCAL_LENGTHS = (27000, 14400, 9000, 14400, 10800, 10800)
FAST_LENGTHS = (7, 51, 15, 7, 99, 61)                             # wall s, tuning: what each block's movement needs
ACTIVITY = {
    "brood": ("roost", "shore feed", "loaf", "rest", "crossing", "shore feed"),
    "wood": ("roost", "bank loop", "bank loop", "rest", "bank loop", "bank loop"),
    "merganser": ("raft asleep", "fishing", "rest", "rest", "fishing", "rest"),
    "raft": ("raft", "raft", "raft", "raft", "raft", "raft"),
}
LOOP = 240.0
FAST_WHISTLE = FAST_LENGTHS[CROSSING] / 3                         # s into the crossing: 16:00 is a third of 15:00 to 18:00
FAST_PHASE = sum(FAST_LENGTHS[:CROSSING]) + FAST_WHISTLE          # loop time at wall second 0
FIXED = {"Dawn": (FEED, 21600), "Day": (CROSSING, 57600), "Dusk": (FEED2, 70200), "Night": (NIGHT, 0)}   # block, light
FIXED_PHASE = 60.0                                                # block time at wall second 0, so the brood is out
TIMES = ("Fast day", "Local", "Dawn", "Day", "Dusk", "Night")
SEASONS = ("Summer", "Local", "Spring", "Autumn", "Winter")


class Clock(NamedTuple):
    """The real wall clock. day_of_year: 1 to 365 on a year without 29 February (see day_of_year())."""
    day_of_year: int
    seconds_of_day: float


@dataclass(frozen=True)
class Settings:
    """The level's settings that change a pose. straggler is for tests: the level always has it on."""
    time: str = "Fast day"
    season: str = "Summer"
    ducklings: int = 7
    paddle: bool = True
    straggler: bool = True


class Moment(NamedTuple):
    """The effective clock."""
    season: str
    block: int
    t: float             # wall s since the block began
    lengths: tuple       # wall s of each block in this mode
    u: float             # s into the whistle, or -1
    whistle_block: int   # loops: the block holding the whistle, -1 for none, -2 for Local's every hour
    whistle_at: float    # loops: s into that block
    beat: float          # wall s modulo 240, for the small idle movements
    look_seconds: float  # the time of day the light should show
    mode: str


class Pose(NamedTuple):
    visible: bool
    x: float
    y: float
    z: float
    heading: float       # turns, 0 to 1
    joints: dict         # joint -> (x, y, z) turns
    activity: str        # what the schedule has the duck doing, "away" when it is not on the pond
    startled: bool       # the whistle is on
    distance: float      # m along the duck's route since its outing began, less its place in the file


def sm(x):
    u = min(1.0, max(0.0, x))
    return u * u * (3 - 2 * u)


def bell(x):
    u = min(1.0, max(0.0, x))
    return 4 * u * (1 - u)


def frac(x):
    return x - math.floor(x)


def mix(a, b, w):
    return a + (b - a) * w


def turn_to(a, b, w):
    """From heading a toward b by the shortest arc."""
    return a + (frac(b - a + 0.5) - 0.5) * w


def sin_turns(x):
    return math.sin(TAU * x)


def hash01(i):
    return frac((37 * i + 11) / 64)


# ---- Routes ---------------------------------------------------------------------------------------------------------
# Life metres, x east, y north; smoothed as closed quadratic curves through the segments' midpoints. The camera is south.
ROUTES = {
    "feed": [(-1, 4.2), (3, 3.8), (6.5, 3.4), (8.5, 1.2), (5, 0.8), (1, 1.6), (-4, 2.6), (-3.2, 4.3)],
    "crossing": [(-2, 4.2), (-6, 0), (-3, -3.2), (2, -3.8), (7.5, -2.2), (9.5, 1.5), (5.5, 3.6), (0.5, 4.3)],
    "bank": [(-9.6, 4), (-7.8, 1), (-8.8, -2.4), (-9.8, -5), (-10.2, -1), (-10.2, 2.6)],
    "deep": [(3.5, -5.2), (7, -4.4), (10, -5.4), (8, -6.9), (5, -6.6)],
    "raft": [(-2, -1.2), (1.5, -0.4), (3, -2), (0, -2.8), (-2.6, -2)],
}
TACK_WIDTH, TACKS = 0.18, 4      # m each side and zigzags per lap, tuning: the autumn raft "tacks and veers"
TABLE_STEP = 0.2                 # m, about one table row


def _curve(points, start, tack):
    """A dense closed polyline beginning at the point nearest `start`."""
    dense, n, fine = [], len(points), 400
    for i in range(n):
        a, b, c = points[i - 1], points[i], points[(i + 1) % n]
        p, q = [(a[k] + b[k]) / 2 for k in (0, 1)], [(b[k] + c[k]) / 2 for k in (0, 1)]
        for j in range(fine):
            t = j / fine
            dense.append(tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in (0, 1)))
    if tack:
        total = sum(math.dist(dense[i - 1], dense[i]) for i in range(len(dense)))
        done, out = 0.0, []
        for i, (x, y) in enumerate(dense):
            (ax, ay), (bx, by) = dense[i - 1], dense[(i + 1) % len(dense)]
            size, side = math.hypot(bx - ax, by - ay), tack * math.sin(TAU * TACKS * done / total)
            out.append((x - (by - ay) / size * side, y + (bx - ax) / size * side))
            done += math.dist((x, y), dense[(i + 1) % len(dense)])
        dense = out
    first = min(range(len(dense)), key=lambda i: math.dist(dense[i], start))
    return dense[first:] + dense[:first]


class Route:
    """A closed route as a table of equally spaced points, with its stops.

    stops: (x, y) places to pause. pause_at_start: the start is a stop too, and the duck rests there between outings.
    laps: laps to one cycle. shortest: the least a dwell may last."""

    def __init__(self, name, start, stops=(), pause_at_start=False, laps=1, shortest=4.0, tack=0.0):
        dense = _curve(ROUTES[name], start, tack)
        lengths = [0.0]
        for a, b in zip(dense, dense[1:] + dense[:1]):
            lengths.append(lengths[-1] + math.dist(a, b))
        # Scaled by a hair so that a lap at cruise is a whole number of 64ths of a second.
        self.length = math.floor(lengths[-1] * 128) / 128
        grow = self.length / lengths[-1]
        cx, cy = dense[0]
        dense = [(cx + (x - cx) * grow, cy + (y - cy) * grow) for x, y in dense]
        lengths = [v * grow for v in lengths]
        self.name, self.laps, self.shortest, self.pause_at_start = name, laps, shortest, pause_at_start
        self.count = round(self.length / TABLE_STEP)
        self.step = self.length / self.count
        self.xs, self.ys, self.hs = [], [], []
        k, total = 0, len(dense)
        for i in range(self.count):
            want = i * self.step
            while lengths[k + 1] <= want:
                k += 1
            a, b = dense[k], dense[(k + 1) % total]
            f = (want - lengths[k]) / (lengths[k + 1] - lengths[k])
            self.xs.append(mix(a[0], b[0], f))
            self.ys.append(mix(a[1], b[1], f))
            before, after = dense[(k - 20) % total], dense[(k + 21) % total]
            h = math.atan2(after[1] - before[1], after[0] - before[0]) / TAU
            self.hs.append(turn_to(self.hs[-1], h, 1) if self.hs else h)
        self.xs.append(self.xs[0])
        self.ys.append(self.ys[0])
        self.hs.append(turn_to(self.hs[-1], self.hs[0], 1))
        self.x_max = max(self.xs)
        self.cycle_length = self.length * laps
        marks = [min(range(total), key=lambda i: math.dist(dense[i], p)) for p in stops]
        self.stops = tuple(lengths[m] for m in marks)
        assert list(self.stops) == sorted(self.stops)
        # legs: (length, ramp at its start, ramp at its end)
        ends = ((0.0,) if pause_at_start else ()) + self.stops
        edges = (() if pause_at_start else (0.0,)) + ends + (self.cycle_length,)
        self.legs = tuple((b - a, pause_at_start or i > 0, pause_at_start or i < len(edges) - 2)
                          for i, (a, b) in enumerate(zip(edges, edges[1:])))
        self.dwells = len(ends)
        self.travel = sum(leg_time(*leg) for leg in self.legs)
        self.stride = [self.length / round(self.length / s) for s in (STRIDE_ADULT, STRIDE_DUCKLING)]

    def at(self, s):
        """x, y and heading (unwrapped, turns) at route distance s, any lap."""
        v = s / self.length
        v = (v - math.floor(v)) * self.count
        i = min(int(v), self.count - 1)
        f = v - i
        xs, ys, hs = self.xs, self.ys, self.hs
        return xs[i] + (xs[i + 1] - xs[i]) * f, ys[i] + (ys[i + 1] - ys[i]) * f, hs[i] + (hs[i + 1] - hs[i]) * f


def leg_time(length, ramp_in, ramp_out):
    return length / CRUISE + (ramp_in + ramp_out) * RAMP / 2


def leg_at(t, length, ramp_in, ramp_out):
    """(distance, speed as a share of cruise) t seconds into a leg."""
    if ramp_in and t < RAMP:
        return CRUISE * t * t / (2 * RAMP), t / RAMP
    left = leg_time(length, ramp_in, ramp_out) - t
    if ramp_out and left < RAMP:
        left = max(left, 0.0)
        return length - CRUISE * left * left / (2 * RAMP), left / RAMP
    return CRUISE * (t - ramp_in * RAMP / 2), 1.0


LOAF_SPOT = (-3.4, 2.75)         # tuning: just off the rushes, on the feed route's way home
FEED_ROUTE = Route("feed", HOME, stops=((5.0, 1.0), LOAF_SPOT))
CROSSING_ROUTE = Route("crossing", HOME)
BANK_ROUTE = Route("bank", (-10.1, 0.5), stops=((-8.6, -1.5),), pause_at_start=True)
DEEP_ROUTE = Route("deep", (5.0, -4.9), pause_at_start=True, laps=2, shortest=1.0)
RAFT_ROUTE = Route("raft", (-1.8, -2.4), stops=((1.8, -1.0),), pause_at_start=True, tack=TACK_WIDTH)
SINK_FROM_SURFACE = DIVE_AT + DIVE_TIME * CRUISE - SINK_LENGTH    # m of the cycle where the merganser starts to rise
# Where each adult keeps in its group: m behind the leader along the route
BEHIND = {"hen": 0.0, "wood_hen": 0.0, "wood_drake": 0.8, "merganser": 0.0}
RAFT_BEHIND = {"hen": 0.0, "wood_hen": 1.0, "wood_drake": 1.8}


class Fit(NamedTuple):
    laps: int            # cycles in the outing
    dwell: float         # s of each pause
    cycle: float         # s, a whole number of 64ths
    end: float           # s: laps * cycle


@lru_cache(maxsize=None)
def fit(route, available, to_loaf=False):
    """Whole cycles that fill `available` seconds, the spare time shared among the pauses. Build time only.
    to_loaf: the time is up when the hen reaches her last stop on the last lap, not the route's end."""
    last = leg_time(*route.legs[-1]) if to_loaf else 0.0
    skip = 1 if to_loaf else 0                          # the last lap's last pause is the loaf itself
    laps = max(1, math.floor((available + last + skip * route.shortest) / (route.travel + route.dwells * route.shortest)))
    pauses = laps * route.dwells - skip
    dwell = (available + last - laps * route.travel) / pauses if pauses else 0.0
    cycle = math.floor((route.travel + route.dwells * dwell) * 64 + 1e-6) / 64
    if route.dwells:
        dwell = (cycle - route.travel) / route.dwells
        assert dwell >= route.shortest - 1 / 32, f"{route.name}: {available} s is too short for one lap"
    assert laps * cycle - last - skip * dwell <= available + 1e-6, f"{route.name}: {available} s is too short"
    return Fit(laps, dwell, cycle, laps * cycle)


class Travel(NamedTuple):
    """A group leader's place on its route."""
    route: Route
    s: float             # m since the outing began
    total: float         # m of the whole outing
    speed: float         # share of cruise
    lap_s: float         # m into this cycle
    lap: int
    stop: int            # stops so far in the outing, counting the latest; -1 before the first
    since: float         # s since the latest stop began
    dwell: float         # s that stop lasts
    loaf: bool = False   # that stop is the morning's loaf


def cycle_at(route, f, t):
    """t seconds into an outing of f.laps cycles."""
    if t >= f.end:
        s = route.cycle_length * f.laps
        over = 0.0 if route.pause_at_start else CRUISE * (t - f.end)      # the hen's place goes on, for the file
        return Travel(route, s + over, s, 0.0 if route.pause_at_start else 1.0, route.cycle_length, f.laps, -1, 0.0, 0.0)
    lap = math.floor(t / f.cycle)
    r = t - lap * f.cycle
    s, stop, since, speed = 0.0, -1, 0.0, 0.0
    for i, leg in enumerate(route.legs):
        if route.pause_at_start or i:
            stop, since = lap * route.dwells + i - (not route.pause_at_start), r
            if r < f.dwell:
                speed = 0.0
                break
            r -= f.dwell
        long = leg_time(*leg)
        if r < long or i == len(route.legs) - 1:
            d, speed = leg_at(min(r, long), *leg)
            s += d
            break
        r -= long
        s += leg[0]
    return Travel(route, lap * route.cycle_length + s, f.laps * route.cycle_length, speed, s, lap, stop, since, f.dwell)


# ---- The clock --------------------------------------------------------------------------------------------------------
def day_of_year(month, day):
    """1 to 365; 29 February counts as 1 March."""
    return (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)[month - 1] + day


_SEASON_DAYS = tuple((day_of_year(m, d), name) for m, d, name in SEASON_STARTS)


def season_of(day):
    name = "Winter"
    for first, season in _SEASON_DAYS:
        if day >= first:
            name = season
    return name


def _block_at(t, lengths):
    block = 0
    while block < 5 and t >= lengths[block]:
        t -= lengths[block]
        block += 1
    return block, t


def resolve(clock, settings):
    """The effective clock for the Time and Season settings. See the module docstring for what each choice means."""
    wall = clock.seconds_of_day % 86400
    season = season_of(clock.day_of_year) if settings.season == "Local" else settings.season
    assert season in SEASONS
    beat = wall % LOOP
    if settings.time == "Local":
        block, t = _block_at((wall - BLOCK_STARTS[0]) % 86400, LOCAL_LENGTHS)
        u = wall % 3600
        return Moment(season, block, t, LOCAL_LENGTHS, u if u < WHISTLE else -1.0, -2, 0.0, beat, wall, "Local")
    if settings.time == "Fast day":
        block, t = _block_at((beat + FAST_PHASE) % LOOP, FAST_LENGTHS)
        look = (BLOCK_STARTS[block] + t / FAST_LENGTHS[block] * LOCAL_LENGTHS[block]) % 86400
        return Moment(season, block, t, FAST_LENGTHS, beat if beat < WHISTLE else -1.0, CROSSING, FAST_WHISTLE, beat, look, "Fast day")
    block, look = FIXED[settings.time]
    t = (beat + FIXED_PHASE) % LOOP
    lengths = tuple(LOOP if b == block else 0.0 for b in range(6))
    whistles = (wall + FIXED_PHASE) % 3600 < LOOP       # only the loop that holds minute 0
    u = wall % 3600
    if block == NIGHT:                                  # asleep all the way round the loop: no falling asleep and waking
        t, lengths = t + 1000, (27000.0, 0, 0, 0, 0, 0)
    return Moment(season, block, t, lengths, u if u < WHISTLE else -1.0, block if whistles else -1, FIXED_PHASE, beat, look, settings.time)


def awake(t, first):
    """(schedule seconds, their rate) t seconds into a span whose first whistle is at `first` (negative: none)."""
    if first < 0 or t < first:
        return t, 1.0
    past = math.floor((t - first) / 3600)
    r = t - first - 3600 * past
    if r >= WHISTLE:
        return t - PAUSE_COST * (past + 1), 1.0
    g = max(0.0, r - RETURN_END)
    return t - PAUSE_COST * past - r + g * g / (2 * RESUME), g / RESUME


def span_start(m, first, last):
    """(wall seconds of blocks first..last gone before this block, the span's first whistle or -1)."""
    before = sum(m.lengths[first:m.block])
    if m.whistle_block == -2:
        return before, 0 if BLOCK_STARTS[first] % 3600 == 0 else 1800
    if first <= m.whistle_block <= last:
        return before, sum(m.lengths[first:m.whistle_block]) + m.whistle_at
    return before, -1


def span(m, first, last):
    """(schedule seconds into blocks first..last, their rate, the schedule seconds in the whole span)."""
    before, w = span_start(m, first, last)
    t, rate = awake(before + m.t, w)
    return t, rate, awake(sum(m.lengths[first:last + 1]), w)[0]


# ---- Where the groups are ---------------------------------------------------------------------------------------------
def outing(m, route, first, last, early=0.0):
    t, rate, available = span(m, first, last)
    g = cycle_at(route, fit(route, available - early), t)
    return g._replace(speed=g.speed * rate)


def resting(route):
    """At the route's start, between outings."""
    return Travel(route, 0.0, 0.0, 0.0, 0.0, 0, -1, 0.0, 0.0)


def _brood(m):
    """The hen of the brood. Out of the rushes at distance 0, back in at `total`; the file follows through the same point."""
    fast = m.mode == "Fast day"
    if m.block in (REST, NIGHT):
        # Only Fast day lets the file's tail run into the hidden block; elsewhere it is already in.
        over = CRUISE * m.t if fast else 1000.0
        return Travel(FEED_ROUTE, FEED_ROUTE.length + over, FEED_ROUTE.length, 1.0, FEED_ROUTE.length, 1, -1, 0.0, 0.0)
    if m.block == CROSSING:
        return outing(m, CROSSING_ROUTE, CROSSING, CROSSING, TAIL_TIME)
    early = 0.0 if fast else TAIL_TIME
    if m.block == FEED2 or not m.lengths[LOAF]:
        g = outing(m, FEED_ROUTE, m.block, m.block, early)
        return g if m.block == FEED or g.stop < 0 else g._replace(stop=g.stop + 1)
    # Morning: feed laps, then the loaf at the last lap's last stop until it is time to go in.
    t, rate, available = span(m, FEED, LOAF)
    to_loaf = span(m._replace(block=LOAF, t=0.0), FEED, LOAF)[0]
    f = fit(FEED_ROUTE, to_loaf, True)
    home = leg_time(*FEED_ROUTE.legs[-1])
    arrive = f.end - home - f.dwell
    if t < arrive:
        g = cycle_at(FEED_ROUTE, f, t)
    else:
        leave = available - early - home
        g = cycle_at(FEED_ROUTE, f, f.end - home - f.dwell / 2 if t < leave else f.end - home + (t - leave))
        g = g._replace(since=t - arrive, dwell=leave - arrive, loaf=True)
    return g._replace(speed=g.speed * rate)


def group(m, actor):
    """The place of the actor's leader, whether the actor's kind is on the pond, and its activity row."""
    season = m.season
    if season == "Winter":
        return None, None
    if actor == "merganser":
        if season == "Summer":
            return None, None
        g = outing(m, DEEP_ROUTE, m.block, m.block) if m.block in (FEED, CROSSING) else resting(DEEP_ROUTE)
        return g, "merganser"
    if actor.startswith("duckling"):
        return (_brood(m), "brood") if season == "Summer" else (None, None)
    if actor == "hen" and season != "Autumn":
        return _brood(m), "brood"
    route = RAFT_ROUTE if season == "Autumn" else BANK_ROUTE
    if m.block in (FEED, LOAF):
        g = outing(m, route, FEED, LOAF)
    elif m.block in (CROSSING, FEED2):
        g = outing(m, route, CROSSING, FEED2)
    else:
        g = resting(route)
    return g, "raft" if season == "Autumn" else "wood"


# ---- The whistle --------------------------------------------------------------------------------------------------------
DASH_LENGTH = ADULT_TOP * (DASH - DASH_RAMP)            # m, 4.48


def come_back(u):
    return 1 - sm((u - FREEZE - DASH) / (RETURN_END - FREEZE - DASH))


def dash(u):
    """(share of the dash's length an adult is out, speed as a share of cruise), a trapezoid out and a smoothstep back."""
    t = u - FREEZE
    if t <= 0 or u >= RETURN_END:
        return 0.0, 0.0
    if t >= DASH:
        return come_back(u), bell((t - DASH) / (RETURN_END - FREEZE - DASH))
    if t < DASH_RAMP:
        d, v = t * t / (2 * DASH_RAMP), t / DASH_RAMP
    elif t > DASH - DASH_RAMP:
        left = DASH - t
        d, v = DASH - DASH_RAMP - left * left / (2 * DASH_RAMP), left / DASH_RAMP
    else:
        d, v = t - DASH_RAMP / 2, 1.0
    return d / (DASH - DASH_RAMP), v * ADULT_TOP / CRUISE


def skim(u, i):
    """The same for duckling i: it sets off after the hen, then skims to be level with her again before she turns."""
    out, v = dash(u)
    if u >= FREEZE + DASH:
        return out, v
    late, late_v = dash(u - SKIM_DELAY - SKIM_STEP * i)
    run = (u - SKIM_AT) / SKIM_TIME
    w = sm(run)
    return (mix(late, out, w),
            mix(late_v, v, w) + (out - late) * 1.5 * bell(run) / SKIM_TIME * DASH_LENGTH / CRUISE)


def reach(x):
    """How far a duck, or a file whose eastmost bird is at x, can dash and stay in the room."""
    return min(DASH_LENGTH, EAST_LIMIT - x)


def whistle_heading(h, u):
    """East for the dash, west for the way back, then the route's heading again."""
    if u < TURN_BACK[0]:
        return turn_to(h, 0.0, sm((u - FREEZE) / TURN_EAST))
    if u < TURN_BACK[2]:
        return 0.5 * sm((u - TURN_BACK[0]) / TURN_BACK[1])
    return turn_to(0.5, h, sm((u - TURN_ROUTE[0]) / TURN_ROUTE[1]))


def heads_up(u):
    return sm(u / HEADS_UP[0]) * (1 - sm((u - HEADS_UP[1]) / HEADS_UP[2])) if u >= 0 else 0.0


# ---- One duck -------------------------------------------------------------------------------------------------------------
class Place(NamedTuple):
    visible: bool
    x: float
    y: float
    z: float
    heading: float
    distance: float
    speed: float         # m/s, for the legs and the skimming body
    fan: float           # 0 in file, 1 in the duckling's slot
    pitch: float         # merganser's dive, turns


def edge(m, seconds):
    """0 at a block's two ends, 1 well inside it."""
    return sm(min(m.t, m.lengths[m.block] - m.t) / seconds)


def fan_slot(i):
    """(m behind the hen, m to her left): three loose rows of four, bowed like an arc."""
    side = (i % 4 - 1.5) * 0.3
    return (0.42 + 0.28 * (i // 4) - 0.5 * side * side + 0.10 * hash01(i), side + 0.10 * (hash01(i + 5) - 0.5))


def fan_turn(i):
    """Turns a fanned-out duckling faces off the hen's heading."""
    return 0.12 * (hash01(i + 9) - 0.5)


def fan_weight(g):
    if g.stop < 0:
        return 0.0
    return sm(g.since / FAN_TIME) * (1 - sm((g.since - g.dwell + FAN_EARLY) / FAN_TIME))


def straggle(g):
    """(m the last duckling is behind its place, its extra speed in m/s): on the crossing, about two laps in three."""
    if g.route is not CROSSING_ROUTE or hash01(g.lap) > STRAGGLE_SHARE or g.s >= g.total:
        return 0.0, 0.0
    run = (g.lap_s - SPRINT_AT) / SPRINT_LENGTH
    return (STRAGGLE * (sm((g.lap_s - FALL_AT) / FALL_LENGTH) - sm(run)),
            STRAGGLE * 1.5 * bell(run) / SPRINT_LENGTH * CRUISE * g.speed)


HIDDEN = Place(False, *PARK, 0.0, 0.0, 0.0, 0.0, 0.0)


def place_adult(actor, m, g, row):
    behind = (RAFT_BEHIND if row == "raft" else BEHIND)[actor]
    if row == "brood" and not 0 < g.s < g.total:
        return HIDDEN
    s = g.s - behind
    x, y, h = g.route.at(s)
    z = pitch = 0.0
    u, speed = m.u, g.speed * CRUISE
    if row == "merganser" and m.block in (FEED, CROSSING):
        down, up = (g.lap_s - DIVE_AT) / SINK_LENGTH, (g.lap_s - SINK_FROM_SURFACE) / SINK_LENGTH
        z = -DEPTH * (sm(down) - sm(up))
        pitch = DIVE_PITCH * bell(down) - RISE_PITCH * bell(up)
        if z < 0 and u >= 0:                            # a diver caught half under goes on down until it is over
            startled = sm(u / DIVER_STARTLED[0]) * (1 - sm((u - DIVER_STARTLED[1]) / DIVER_STARTLED[2]))
            z, pitch = mix(z, -DEPTH, startled), pitch * (1 - startled)
    if row != "brood" and m.block in (REST, NIGHT) or row == "merganser" and m.block in (LOAF, FEED2):
        still = 1 - sm(u / FREEZE) * (1 - sm((u - RETURN_END) / RESUME)) if u >= 0 else 1.0
        w, own = SWAY * edge(m, SWAY_EDGE) * still, SWAY_OWN * ADULTS.index(actor)
        x += w * sin_turns(m.beat / SWAY_PERIODS[0] + own)
        y += w * sin_turns(m.beat / SWAY_PERIODS[1] + own)
    if u >= 0 and z == 0:
        out, v = dash(u)
        x_east = min(x + FILE_TAIL, g.route.x_max) if row == "brood" else x
        far = reach(max(x, x_east))
        x += out * far
        if u < RETURN_END:
            h, speed = whistle_heading(h, u), v * CRUISE
    return Place(z > -OUT_OF_SIGHT, x, y, z, h, s, speed, 0.0, pitch)


def place_duckling(i, m, g, settings):
    """Duckling i of the file led by g."""
    if i >= settings.ducklings:
        return HIDDEN
    behind, extra = LEAD + i * SPACING, 0.0
    if settings.straggler and i == settings.ducklings - 1:
        late, extra = straggle(g)
        behind += late
    s = g.s - behind
    if not 0 < s < g.total:
        return HIDDEN
    u, route = m.u, g.route
    x, y, h = route.at(s)
    speed = g.speed * CRUISE + extra
    if u >= 0:
        # The bunched place replaces the file place; the heading does not, so that it never turns the long way.
        x, y, _ = route.at(s + i * (SPACING - BUNCHED) * sm((u - FREEZE) / BUNCH[0]) * (1 - sm((u - BUNCH[1]) / BUNCH[2])))
    fan = fan_weight(g)
    hen_x, _, hen_h = 0.0, 0.0, 0.0
    if fan > 0 or u >= 0:
        hen_x, hen_y, hen_h = route.at(g.s)
    if fan > 0:
        back, side = fan_slot(i)
        c, n = sin_turns(hen_h + 0.25), sin_turns(hen_h)
        x = mix(x, hen_x - back * c - side * n, fan)
        y = mix(y, hen_y - back * n + side * c, fan)
        h = turn_to(h, hen_h + fan_turn(i), fan)
        speed += CRUISE * bell(g.since / FAN_TIME)
    if u >= 0:
        out, v = skim(u, i)
        far = reach(max(hen_x, min(hen_x + FILE_TAIL, route.x_max)))
        x += out * far
        if u < RETURN_END:
            h = whistle_heading(h, u)
            speed = v * CRUISE
    return Place(True, x, y, 0.0, h, s, speed, fan, 0.0)


def stroke(p):
    """Leg and foot angle at phase p of a stroke: a slow push back, then a quick return with the foot trailing."""
    p = frac(p)
    if p < PUSH:
        return -LEG_SWING * math.cos(TAU * p / (2 * PUSH)), 0.0
    r = (p - PUSH) / (1 - PUSH)
    return LEG_SWING * math.cos(TAU * r / 2), FOOT_TRAIL * bell(r)


def look_round(m, own):
    return HEAD_TURN * (LOOK[0] * sin_turns(m.beat / LOOK[1] + own) + LOOK[2] * sin_turns(m.beat / LOOK[3] + 2 * own))


def dabble(g, seconds=DIP_TIME):
    """(head-down weight, tip-up?) at a stop: one dip or more, every third stop with the tail in the air."""
    if g.stop < 0 or g.since >= g.dwell:
        return 0.0, False
    dip = g.dwell / max(1, math.floor(g.dwell / seconds))
    r = frac(g.since / dip) * dip
    return sm(r / DIP_RAMP) * sm((dip - r) / DIP_RAMP), g.stop % TIP_EVERY == TIP_EVERY - 1


def legs(p, stride, settings, joints, feet):
    if settings.paddle:
        size = min(1.0, p.speed / (0.5 * CRUISE))       # at rest the legs hang still, whatever the phase
        for side, half in (("l", 0.0), ("r", 0.5)):
            leg, foot = stroke(p.distance / stride + half)
            joints["leg_" + side] = (0.0, leg * size, 0.0)
            if feet:
                joints["foot_" + side] = (0.0, foot * size, 0.0)


def pose_adult(actor, m, g, row, p, settings):
    joints = dict.fromkeys(ADULT_JOINTS, (0.0, 0.0, 0.0))
    own = LOOK_OWN * ADULTS.index(actor)
    up = heads_up(m.u)
    calm = 1 - up
    legs(p, g.route.stride[0], settings, joints, True)
    body, look = p.pitch, look_round(m, own)
    neck = NECK_LEAN * min(LEAN_LIMIT, p.speed / CRUISE)
    neck2 = head = tail = head_z = neck2_z = 0.0
    if g.loaf:                                           # preening: the bill works along one flank, then the other
        w = sm(g.since / PREEN[0]) * sm((g.dwell - g.since) / PREEN[0])
        side = sin_turns(m.beat / PREEN[1])
        neck2_z, head_z, head = PREEN[2] * side * w, PREEN[3] * side * w, PREEN[4] * w * bell(frac(m.beat / PREEN[5]))
    elif row == "merganser":                            # looking under the surface for fish
        w, _ = dabble(g)
        neck, head = neck + PEER * w, PEER * w
    else:
        w, tip = dabble(g)
        if tip:
            body, neck, neck2, head = body + TIP_UP[0] * w, neck + TIP_UP[1] * w, TIP_UP[2] * w, TIP_UP[3] * w
        else:
            neck, neck2, head = neck + DABBLE[0] * w, DABBLE[1] * w, DABBLE[2] * w
        look *= 1 - w
        tail = TAIL_WAG[0] * w * sin_turns(m.beat / TAIL_WAG[1])
    if row != "brood" and m.block == NIGHT:             # asleep, the head turned back
        w = edge(m, SETTLE)
        neck, neck2, neck2_z, head_z, look = mix(neck, ASLEEP[0], w), ASLEEP[1] * w, ASLEEP[2] * w, ASLEEP[3] * w, look * (1 - w)
    elif row != "brood" and m.block == REST:            # neck drawn in
        neck = mix(neck, REST_NECK, edge(m, SETTLE))
    if m.u < 0 or p.z < 0:
        up, calm = 0.0, 1.0
    if p.z == 0:
        body *= calm
    joints["body"] = (0.0, body, 0.0)
    joints["neck"] = (0.0, mix(neck, ALERT[0] + ALERT[1] * dash(m.u)[0], up), 0.0)
    joints["neck2"] = (0.0, mix(neck2, ALERT[2], up), neck2_z * calm)
    joints["head"] = (0.0, mix(head, ALERT[3], up), (head_z + look) * calm)
    joints["tail"] = (0.0, tail * calm, 0.0)
    return joints


def pose_duckling(i, m, g, p, settings):
    joints = dict.fromkeys(DUCKLING_JOINTS, (0.0, 0.0, 0.0))
    legs(p, g.route.stride[1], settings, joints, False)
    calm = 1 - heads_up(m.u)
    dip = p.fan * max(0.0, sin_turns(m.beat / CHICK_DIP[0] + hash01(i)))
    lift = SKIM_PITCH * min(1.0, max(0.0, p.speed - ADULT_TOP))
    joints["body"] = (0.0, CHICK_DIP[1] * dip * calm - lift, 0.0)
    joints["head"] = (0.0, mix(CHICK_DIP[2] * dip, CHICK_ALERT, 1 - calm), look_round(m, hash01(i + 3)) * calm)
    return joints


def _sample(actor, m, settings, groups):
    kind = "duckling" if actor.startswith("duckling") else actor
    if kind not in groups:
        groups[kind] = group(m, actor)
    g, row = groups[kind]
    if g is None:
        return g, row, HIDDEN
    if kind == "duckling":
        return g, row, place_duckling(int(actor[8:]), m, g, settings)
    return g, row, place_adult(actor, m, g, row)


def places(clock, settings, actors=ACTORS):
    """{actor: Place}: where everyone is, without the joints."""
    m, groups = resolve(clock, settings), {}
    return {a: _sample(a, m, settings, groups)[2] for a in actors}


def _pose(actor, m, settings, groups):
    g, row, p = _sample(actor, m, settings, groups)
    if p.visible:
        joints = pose_duckling(int(actor[8:]), m, g, p, settings) if actor in DUCKLINGS else pose_adult(actor, m, g, row, p, settings)
    else:
        joints = dict.fromkeys(DUCKLING_JOINTS if actor in DUCKLINGS else ADULT_JOINTS, (0.0, 0.0, 0.0))
    return Pose(p.visible, p.x, p.y, p.z, frac(p.heading), joints, ACTIVITY[row][m.block] if row else "away", m.u >= 0, p.distance)


def sample(actor, clock, settings=Settings()):
    """The actor's Pose at the wall clock under the settings. A hidden actor waits at PARK, inside the room; a merganser
    under water keeps its own place."""
    return _pose(actor, resolve(clock, settings), settings, {})


def frame(clock, settings=Settings()):
    """{actor: Pose} for all 16 actors."""
    m, groups = resolve(clock, settings), {}
    return {a: _pose(a, m, settings, groups) for a in ACTORS}
