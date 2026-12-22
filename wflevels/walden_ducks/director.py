#!/usr/bin/env python3
"""Walden Ducks: write the level's zForth director from timeline.py.

    python3 wflevels/walden_ducks/director.py [OUT]     writes build/walden-ducks-level/director.fth
    script(bindings=None) -> str                        the same text, with some binding words replaced

Every number in the Forth comes from timeline.py: its constants, its route tables and its fit() rows. The formulas are
timeline.py's, in float32 (a zForth cell is a float, engine/stubs/zfconf.h). tests/verify_walden_ducks_forth.py runs the
text in the real VM against timeline.sample. Plan: docs/plans/2026-12-23-walden-ducks-level.md.

BINDING POINTS. The director touches the engine only through the words in BINDINGS. Pass script() a dict of replacement
bodies; the words are defined first, so everything after them uses the replacement.

    word              stack effect                               meaning
    wd-in-hour        ( -- h )                                   wall clock, 0 to 23
    wd-in-minute      ( -- m )                                   0 to 59
    wd-in-second      ( -- s )                                   0 up to 60, with its fraction
    wd-in-day         ( -- d )                                   whole days since 2000-01-01, as INDEXOF_WALL_DAY has it
    wd-in-time        ( -- n )                                   timeline.TIMES: Fast day, Local, Dawn, Day, Dusk, Night
    wd-in-season      ( -- n )                                   timeline.SEASONS: Summer, Local, Spring, Autumn, Winter
    wd-in-ducklings   ( -- n )                                   0 to 12
    wd-in-view        ( -- n )                                   Tour, Wide, Brood, Wood ducks, Merganser
    wd-in-paddle      ( -- flag )                                0 leaves every leg at rest
    wd-in-wakes       ( -- flag )
    wd-out-place      ( x y z heading visible actor -- )         level units (life times SCALE), turns 0 to 1, 1 or 0
    wd-out-pose       ( block cells actor -- )                   `block 27 8 actor deform-block`, or 12 for a duckling

`actor` is the position in timeline.ACTORS: 0 the hen, 1 to 12 the ducklings, 13 wood drake, 14 wood hen, 15 merganser.
wd-out-place is called once a tick for every actor. wd-out-pose follows it at once, and only for a visible actor. The
clock bodies default to the engine's mailboxes, the settings to the plan's defaults, and the outputs drop their arguments.
For a settings object the body is, for example, `<who> <field> property@ if else drop 7 then`.

After wd-tick these words answer for the camera, the light and the wakes: wd-view@, wd-wakes@, wd-season@ (never Local),
wd-block@ (0 is the night), wd-whistle@ (seconds into the whistle or -1), wd-look@ (second of the day for the light).
Inside wd-out-place, wd-speed@ is that duck's swimming speed in life m/s.

MAILBOXES 1000 to 1149 are scratch, rewritten every tick and never read before they are written. Nothing is remembered.

THE SOURCE below is Forth with three shorthands, expanded by expand():
    @name  !name     read or write the scratch mailbox of that name
    #NAME  #NAME.2   a number from timeline.py (or from `extras`), or one of a tuple's
    r:col  o:col  q:col     a column of the current route's, outing's or leg's record
"""
from __future__ import annotations

import importlib.util
import math
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "build/walden-ducks-level/director.fth"

if "timeline" in sys.modules and Path(sys.modules["timeline"].__file__).parent == HERE:
    import timeline as tl
else:                            # another level's module of the same name may be loaded
    _spec = importlib.util.spec_from_file_location("walden_ducks_timeline", HERE / "timeline.py")
    tl = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = tl
    _spec.loader.exec_module(tl)

BINDINGS = {
    "wd-in-hour": "INDEXOF_WALL_HOUR read-mailbox",
    "wd-in-minute": "INDEXOF_WALL_MINUTE read-mailbox",
    "wd-in-second": "INDEXOF_WALL_SECOND read-mailbox",
    "wd-in-day": "INDEXOF_WALL_DAY read-mailbox",
    "wd-in-time": "0",
    "wd-in-season": "0",
    "wd-in-ducklings": "7",
    "wd-in-view": "0",
    "wd-in-paddle": "1",
    "wd-in-wakes": "1",
    "wd-out-place": "drop drop drop drop drop drop",
    "wd-out-pose": "drop drop drop",
}

CELLS, CELLS_END = 1000, 1099            # named scratch cells, in order of first use
ADULT_BLOCK = 1100                       # 27 cells: body, leg_l, foot_l, leg_r, foot_r, neck, neck2, head, tail; x y z each
DUCKLING_BLOCK = 1130                    # 12 cells: body, head, leg_l, leg_r

# ---- The tables ---------------------------------------------------------------------------------------------------------
ROUTES = (tl.FEED_ROUTE, tl.CROSSING_ROUTE, tl.BANK_ROUTE, tl.RAFT_ROUTE, tl.DEEP_ROUTE)
GROUPS = ("brood", "wood", "raft", "merganser")
RESTS_ON = (tl.FEED_ROUTE, tl.BANK_ROUTE, tl.RAFT_ROUTE, tl.DEEP_ROUTE)        # each group's route between outings
MAX_LEGS = max(len(r.legs) for r in ROUTES)
LEG = ("length", "in", "out", "long")
ROUTE = ("rows", "count", "length", "cycle", "adult", "duckling", "dwells", "pause", "legs", "xmax") + tuple(
    f"{c}{i}" for i in range(MAX_LEGS) for c in LEG)
OUTING = ("route", "before", "whistle", "laps", "dwell", "cycle", "arrive", "arrive-f", "loaf", "mid", "mid-f", "leave", "leave-f", "stops")
NEVER = 1e9                              # s: an outing without a loaf
LOOP_MODES = [t for t in tl.TIMES if t in tl.FIXED]
FIXED_CASE = 12                          # cases: 0 to 5 Fast day's blocks, 6 to 11 Local's, then each loop without and with its whistle


def moment(time, block, whistles):
    """A Moment of that mode and block, as resolve() makes it."""
    settings = tl.Settings(time=time)
    for second in range(0, 7200 if time in tl.FIXED else 86400, 60 if time in tl.FIXED else 1):
        m = tl.resolve(tl.Clock(180, second), settings)
        if m.block == block and (time not in tl.FIXED or (m.whistle_block >= 0) == whistles):
            return m
    raise AssertionError((time, block, whistles))


def split(x):
    """(whole seconds, the rest): the Forth adds the rest last, so that a long span keeps its fraction."""
    return math.floor(x), x - math.floor(x)


def outing_row(m, group):
    """The OUTING record of the group's swim in this block, or None when it rests."""
    b, loaf, stops = m.block, None, 0
    if group == "brood":
        if b in (tl.REST, tl.NIGHT):
            return None
        early = 0.0 if m.mode == "Fast day" else tl.TAIL_TIME
        if b == tl.CROSSING:
            route, first, last, early = tl.CROSSING_ROUTE, b, b, tl.TAIL_TIME
        elif b == tl.FEED2 or not m.lengths[tl.LOAF]:
            route, first, last, stops = tl.FEED_ROUTE, b, b, int(b != tl.FEED)
        else:
            route, first, last, loaf = tl.FEED_ROUTE, tl.FEED, tl.LOAF, early
    elif group == "merganser":
        if b not in (tl.FEED, tl.CROSSING):
            return None
        route, first, last, early = tl.DEEP_ROUTE, b, b, 0.0
    else:
        if b in (tl.REST, tl.NIGHT):
            return None
        route, early = tl.RAFT_ROUTE if group == "raft" else tl.BANK_ROUTE, 0.0
        first, last = (tl.FEED, tl.LOAF) if b in (tl.FEED, tl.LOAF) else (tl.CROSSING, tl.FEED2)
    before, whistle = tl.span_start(m, first, last)
    assert before == int(before) and whistle == int(whistle)
    available = tl.span(m, first, last)[2]
    if loaf is None:
        f = tl.fit(route, available - early)
        morning = (NEVER, 0, 0, 0, 0, 0, 0)
    else:
        f = tl.fit(route, tl.span(m._replace(block=tl.LOAF, t=0.0), first, last)[0], True)
        home = tl.leg_time(*route.legs[-1])
        arrive, leave = f.end - home - f.dwell, available - loaf - home
        morning = (*split(arrive), leave - arrive, *split(f.end - home - f.dwell / 2), *split(f.end - home - leave))
    dips = f.dwell / tl.DIP_TIME
    assert not route.dwells or abs(dips - round(dips)) > 1e-4, "floor(dwell / DIP_TIME) would depend on rounding"
    return (ROUTES.index(route), before, whistle, f.laps, f.dwell, f.cycle, *morning, stops)


def outings():
    """(distinct OUTING records, a number for every case and group: 0 at rest, else the record's place plus 1)."""
    moments = [moment(t, b, True) for t in ("Fast day", "Local") for b in range(6)]
    moments += [moment(t, tl.FIXED[t][0], whistles) for t in LOOP_MODES for whistles in (False, True)]
    rows, index = [], []
    for m in moments:
        for group in GROUPS:
            row = outing_row(m, group)
            if row is not None and row not in rows:
                rows.append(row)
            index.append(0 if row is None else rows.index(row) + 1)
    assert len(rows) < 128, "the index holds one byte an entry"
    return rows, index


def route_rows():
    records, points = [], []
    for r in ROUTES:
        legs = [v for length, ramp_in, ramp_out in r.legs for v in (length, ramp_in, ramp_out, tl.leg_time(length, ramp_in, ramp_out))]
        records.append((15 * len(points), r.count, r.length, r.cycle_length, *r.stride, r.dwells, r.pause_at_start, len(r.legs), r.x_max,
                        *legs, *[0] * (len(LEG) * MAX_LEGS - len(legs))))
        points += zip(r.xs, r.ys, r.hs)
    return records, points


def number(v):
    """The shortest plain decimal that is the same float32."""
    v = float(v)
    if v == int(v):
        return str(int(v))
    want = struct.pack("f", v)
    return next(s for s in (f"{v:.{d}f}" for d in range(1, 20)) if struct.pack("f", float(s)) == want)


def table(word, rows):
    """Fixed five-byte cells, and a word that answers their address. The address is a literal: no mailbox holds it."""
    return ["here"] + [" ".join(number(v) + " ,j" for v in row) for row in rows] + [f": {word} literal ;"]


def extras():
    """Numbers that need arithmetic or an index, for #NAME."""
    night = tl.resolve(tl.Clock(1, 0), tl.Settings(time="Night"))
    season = {name: i for i, name in enumerate(tl.SEASONS)}
    x = {
        "DAY": 86400, "DUSK_SHIFT": (86400 - tl.BLOCK_STARTS[0]) % 86400, "LOOP_MINUTES": tl.LOOP / 60,
        "FIXED_CASE": FIXED_CASE, "NIGHT_SHIFT": night.t - tl.FIXED_PHASE, "NIGHT_LENGTH": night.lengths[tl.NIGHT],
        "GONE": 1000, "WHISTLE_STEP": 3600 - tl.PAUSE_COST, "RESUME2": 2 * tl.RESUME, "RAMP_K": tl.CRUISE / (2 * tl.RAMP),
        "HALF_RAMP": tl.RAMP / 2, "HALF_CRUISE": tl.CRUISE / 2,
        "BACK_AFTER": tl.RETURN_END - tl.FREEZE, "BACK_TIME": tl.RETURN_END - tl.FREEZE - tl.DASH, "TURNED": tl.FREEZE + tl.DASH,
        "DASH_SLOW": tl.DASH - tl.DASH_RAMP, "DASH_RAMP2": 2 * tl.DASH_RAMP, "DASH_HALF_RAMP": tl.DASH_RAMP / 2,
        "DASH_SPEED": tl.ADULT_TOP / tl.CRUISE, "SKIM_K": 1.5 / tl.SKIM_TIME * tl.DASH_LENGTH / tl.CRUISE,
        "SPRINT_K": tl.STRAGGLE * 1.5 / tl.SPRINT_LENGTH * tl.CRUISE, "CLOSER": tl.SPACING - tl.BUNCHED,
        "PUSH2": 2 * tl.PUSH, "PULL": 1 - tl.PUSH, "TIP_AT": tl.TIP_EVERY - 1,
        "PARK_X": tl.PARK[0] * tl.SCALE, "PARK_Y": tl.PARK[1] * tl.SCALE, "PARK_Z": tl.PARK[2] * tl.SCALE,
        "MERG": GROUPS.index("merganser"), "RAFT": GROUPS.index("raft"), "ON_CROSSING": ROUTES.index(tl.CROSSING_ROUTE),
        "ACTORS": len(tl.ACTORS), "LAST_TIME": len(tl.TIMES) - 1, "LAST_SEASON": len(tl.SEASONS) - 1,
        "ADULT": ADULT_BLOCK, "CHICK": DUCKLING_BLOCK, "ADULT_CELLS": 3 * len(tl.ADULT_JOINTS), "CHICK_CELLS": 3 * len(tl.DUCKLING_JOINTS),
        "HASH_M": 37, "HASH_A": 11, "HASH_D": 64,
        "ROUTE_BYTES": 5 * len(ROUTE), "OUTING_BYTES": 5 * len(OUTING),
        **{name.upper(): i for name, i in season.items() if name != "Local"}, "SEASON_LOCAL": season["Local"],
        "FAST": tl.TIMES.index("Fast day"), "TIME_LOCAL": tl.TIMES.index("Local"), "FIRST_LOOP": tl.TIMES.index(LOOP_MODES[0]),
    }
    assert [tl.TIMES.index(t) for t in LOOP_MODES] == list(range(x["FIRST_LOOP"], len(tl.TIMES)))
    assert all((x["HASH_M"] * i + x["HASH_A"]) / x["HASH_D"] % 1 == tl.hash01(i) for i in range(999)), "timeline.hash01 changed"
    assert tl.ACTORS.index(tl.ADULTS[1]) == tl.MAX_DUCKLINGS + 1 and tl.ACTORS[-3:] == tl.ADULTS[1:]
    for block, joints, names in (("ADULT", tl.ADULT_JOINTS, "body leg_l foot_l leg_r foot_r neck neck2 head tail"),
                                 ("CHICK", tl.DUCKLING_JOINTS, "body head leg_l leg_r")):
        assert set(joints) == set(names.split())
        x.update({f"{block}_{j}_{axis}": x[block] + 3 * k + a for k, j in enumerate(joints) for a, axis in enumerate("xyz")})
    return x


# ---- The words -------------------------------------------------------------------------------------------------------------
WORDS = r"""
: wd@ read-mailbox ; : wd! write-mailbox ;
: wd-frac dup floor - ;
: wd-unit 0 max 1 min ;
: wd-sm wd-unit dup dup * swap 2 * 3 swap - * ;
: wd-bell wd-unit dup 1 swap - * 4 * ;
: wd-rest ( w -- 1-w ) 1 swap - ;
: wd-mix ( a b w -- v ) >r over - r> * + ;
: wd-turn ( a b w -- h ) >r over - .5 + wd-frac .5 - r> * + ;

\ The clock. Whole seconds and the fraction are kept apart, so that hours do not cost the paddling its phase.
: wd-length ( mode block -- s ) swap 6 * + 5 * wd-blocks + @ ;
: wd-walk ( mode -- )
  !lens 0 !block
  begin
    @block 5 < if @t @lens @block wd-length < 0 = else 0 then
    if @t @lens @block wd-length - !t @block 1 + !block 0 else 1 then
  until
  @lens @block wd-length !length ;
: wd-hourly @hs #WHISTLE < if @hs @f + !u then ;
: wd-fast
  @wbeat #FAST_PHASE + #LOOP mod !t 0 wd-walk @block !case
  @t @f + @length / 1 @block wd-length * 2 @block wd-length + dup #DAY < if else #DAY - then !look
  @wbeat #WHISTLE < if @beat !u then ;
: wd-local
  wd-in-hour 3600 * @hs + dup @f + !look
  #DUSK_SHIFT + #DAY mod !t 1 wd-walk @block 6 + !case
  wd-hourly ;
: wd-loop
  @mode #FIRST_LOOP - dup 10 * wd-loops + dup @ !block 5 + @ !look
  2 * #FIXED_CASE + @hs #FIXED_PHASE + 3600 mod #LOOP < if 1 + then !case
  @wbeat #FIXED_PHASE + #LOOP mod !t #LOOP !length
  @block #NIGHT = if @t #NIGHT_SHIFT + !t #NIGHT_LENGTH !length then
  wd-hourly ;
\ 1 to 365 from days since 2000, 29 February counting as 1 March; the 30 cycles keep an unset clock above zero.
: wd-yearday ( days -- d )
  43830 + 1461 mod dup 366 < if dup 60 < if 1 + then else 366 - 365 mod 1 + then ;
: wd-clock
  wd-in-second dup floor dup !ws - !f
  wd-in-minute dup #LOOP_MINUTES mod 60 * @ws + dup !wbeat @f + !beat
  60 * @ws + !hs
  -1 !u
  wd-in-time 0 max #LAST_TIME min floor !mode
  @mode #FAST = if wd-fast else @mode #TIME_LOCAL = if wd-local else wd-loop then then
  wd-in-season 0 max #LAST_SEASON min floor !season
  @season #SEASON_LOCAL = if wd-in-day wd-yearday wd-season !season then
  wd-in-ducklings 0 max #MAX_DUCKLINGS min floor !brood
  wd-in-view !view wd-in-paddle !paddle wd-in-wakes !wakes ;
: wd-edge ( s -- w ) \ 0 at the block's two ends, 1 well inside
  @t @f + @length @t - @f - min swap / wd-sm ;

\ The whistle.
: wd-dash ( u -- share speed )
  #FREEZE - !dt
  @dt 0 > @dt #BACK_AFTER < & if
    @dt #DASH < if
      @dt #DASH_RAMP < if @dt dup * #DASH_RAMP2 / @dt #DASH_RAMP / else
      @dt #DASH_SLOW > if #DASH @dt - dup dup * #DASH_RAMP2 / #DASH_SLOW swap - swap #DASH_RAMP / else
      @dt #DASH_HALF_RAMP - 1 then then
      #DASH_SPEED * swap #DASH_SLOW / swap
    else
      @dt #DASH - #BACK_TIME / dup wd-sm wd-rest swap wd-bell
    then
  else 0 0 then ;
: wd-whistle
  0 !up 0 !bunch 0 !out 0 !outv
  @u 0 < if else
    @u wd-dash !outv !out
    @u #HEADS_UP.0 / wd-sm @u #HEADS_UP.1 - #HEADS_UP.2 / wd-sm wd-rest * !up
    @u #FREEZE - #BUNCH.0 / wd-sm @u #BUNCH.1 - #BUNCH.2 / wd-sm wd-rest * !bunch
  then ;
: wd-skim ( i -- share speed )
  @u #TURNED < if
    @u #SKIM_DELAY - swap #SKIM_STEP * - wd-dash !latev !late
    @u #SKIM_AT - #SKIM_TIME / !run @run wd-sm !w
    @late @out @w wd-mix
    @latev @outv @w wd-mix @out @late - @run wd-bell * #SKIM_K * +
  else drop @out @outv then ;
: wd-reach ( x -- m ) #EAST_LIMIT swap - #DASH_LENGTH min ;
: wd-startle ( h -- h )
  @u #TURN_BACK.0 < if 0 @u #FREEZE - #TURN_EAST / wd-sm wd-turn else
  @u #TURN_BACK.2 < if drop @u #TURN_BACK.0 - #TURN_BACK.1 / wd-sm .5 * else
  .5 swap @u #TURN_ROUTE.0 - #TURN_ROUTE.1 / wd-sm wd-turn then then ;

\ A group's leader: s is its metres into lap `lap` of `laps`, spd its share of cruise.
: wd-r ( col -- v ) 5 * @rt + @ ;
: wd-o ( col -- v ) 5 * @ot + @ ;
: wd-q ( col -- v ) @leg 4 * + wd-r ;
: wd-route ( n -- ) dup !route #ROUTE_BYTES * wd-routes + !rt ;
: wd-idle
  @group 5 * wd-homes + @ wd-route
  0 !lap 0 !laps 0 !s 0 !spd
  @group 0 = if
    1 !laps 1 !spd
    @mode #FAST = if @t @f + #CRUISE * else #GONE then r:cycle + !s
  then ;
: wd-awake \ schedule seconds, whole in a and the rest in g, and their rate: the schedule stands still for a whistle
  @t o:before + !a @f !g 1 !rate o:whistle !first
  @first 0 < @a @first < | if else
    @a @first - 3600 / floor !past
    @a @first - @past 3600 * - !r
    @r #WHISTLE < if
      @first @past #WHISTLE_STEP * + !a
      @r @g + #RETURN_END - 0 max dup #RESUME / !rate dup * #RESUME2 / !g
    else @a @past 1 + #PAUSE_COST * - !a then
  then ;
: wd-morning \ the last lap's last stop is the loaf: hold there, then go home in time
  @a o:arrive - o:arrive-f - @g + !held
  @held 0 < if else
    1 !loaf
    @held o:loaf < if o:mid !a o:mid-f !g else @a o:leave + !a @g o:leave-f + !g then
  then ;
: wd-ramp \ r seconds into the leg
  @r q:long0 min !r
  q:in0 @r #RAMP < & if @r dup * #RAMP_K * @s + !s @r #RAMP / !spd else
  q:long0 @r - 0 max !left
  q:out0 @left #RAMP < & if @s q:length0 + @left dup * #RAMP_K * - !s @left #RAMP / !spd else
  @r q:in0 #HALF_RAMP * - #CRUISE * @s + !s 1 !spd then then ;
: wd-leg ( -- done )
  0 !halt
  r:pause @leg + 0 > if
    @lap r:dwells * @leg + r:pause + 1 - !stop @r !since
    @r @dwell < if 0 !spd 1 !halt else @r @dwell - !r then
  then
  @halt 0 = if
    @r q:long0 < @leg 1 + r:legs = | if wd-ramp 1 !halt else
    @r q:long0 - !r @s q:length0 + !s @leg 1 + !leg then
  then
  @halt ;
: wd-cycle
  o:laps !laps 0 !s 0 !leg
  @a @laps o:cycle * - @g + !left
  @left 0 < if
    @a @g + o:cycle / floor !lap
    @a @lap o:cycle * - @g + !r
    @r 0 < if @lap 1 - !lap @r o:cycle + !r then
    @r o:cycle < if else @lap 1 + !lap @r o:cycle - !r then
    o:dwell !dwell
    begin wd-leg until
  else
    @laps 1 - !lap r:cycle !s
    r:pause if 0 !spd else @left #CRUISE * @s + !s 1 !spd then
  then ;
: wd-outing
  o:route wd-route
  wd-awake wd-morning wd-cycle
  @spd @rate * !spd
  @stop 0 < if else @stop o:stops + !stop then
  @loaf if @held !since o:loaf !dwell then ;
: wd-group ( n -- )
  !group 0 !loaf -1 !stop 0 !since 0 !dwell
  @case 4 * @group + wd-index + @
  dup if 1 - #OUTING_BYTES * wd-outings + !ot wd-outing else drop wd-idle then ;
: wd-out ( m -- flag ) \ m into this lap is after the outing's start and before its end
  dup @lap r:cycle * + 0 > swap @laps @lap - r:cycle * < & ;
: wd-col ( offset -- v ) @at + dup @ swap 15 + @ @part wd-mix ;
: wd-along ( m -- ) \ x, y and h on the route
  r:length / wd-frac r:count * dup floor r:count 1 - min dup >r - !part
  r> 15 * r:rows + wd-points + !at
  0 wd-col !x 5 wd-col !y 10 wd-col !h ;

\ Joints both rigs share.
: wd-look ( own -- turns )
  dup @beat #LOOK.1 / + sin-rev #LOOK.0 * swap 2 * @beat #LOOK.3 / + sin-rev #LOOK.2 * + #HEAD_TURN * ;
: wd-stroke ( phase -- leg foot ) \ a slow push back, then a quick return with the foot trailing
  wd-frac dup #PUSH < if #PUSH2 / cos-rev #LEG_SWING * negate 0 else
  #PUSH - #PULL / dup 2 / cos-rev #LEG_SWING * swap wd-bell #FOOT_TRAIL * then ;
: wd-kick ( stride -- phase ) @dist swap / @v #HALF_CRUISE / 1 min !size ;
: wd-emit ( visible actor -- )
  >r >r @x #SCALE * @y #SCALE * @z #SCALE * @h wd-frac r> r> wd-out-place ;
: wd-park ( actor -- ) >r 0 !v #PARK_X #PARK_Y #PARK_Z 0 0 r> wd-out-place ;
: wd-actor ( adult -- actor ) dup if #MAX_DUCKLINGS + then ;

\ An adult. Its group's leader has been worked out.
: wd-dive
  @s #DIVE_AT - #SINK_LENGTH / !down @s #SINK_FROM_SURFACE - #SINK_LENGTH / !rise
  @rise wd-sm @down wd-sm - #DEPTH * !z
  @down wd-bell #DIVE_PITCH * @rise wd-bell #RISE_PITCH * - !pitch
  @z 0 < @u 0 < 0 = & if
    @u #DIVER_STARTLED.0 / wd-sm @u #DIVER_STARTLED.1 - #DIVER_STARTLED.2 / wd-sm wd-rest * !w
    @z #DEPTH negate @w wd-mix !z @pitch @w wd-rest * !pitch
  then ;
: wd-sway
  #SWAY_EDGE wd-edge #SWAY *
  @u 0 < if else @u #FREEZE / wd-sm @u #RETURN_END - #RESUME / wd-sm wd-rest * wd-rest * then !w
  @adult #SWAY_OWN * !own
  @beat #SWAY_PERIODS.0 / @own + sin-rev @w * @x + !x
  @beat #SWAY_PERIODS.1 / @own + sin-rev @w * @y + !y ;
: wd-dabble ( -- w ) \ head-down weight; tip is on at every third stop
  0 !tip
  @stop 0 < @since @dwell < 0 = | if 0 else
    @stop #TIP_EVERY mod #TIP_AT = !tip
    @dwell @dwell #DIP_TIME / floor 1 max / !dip
    @since @dip / wd-frac @dip * !r
    @r #DIP_RAMP / wd-sm @dip @r - #DIP_RAMP / wd-sm *
  then ;
: wd-preen
  @since #PREEN.0 / wd-sm @dwell @since - #PREEN.0 / wd-sm * !w
  @beat #PREEN.1 / sin-rev @w * dup #PREEN.2 * !neck2z #PREEN.3 * !headz
  @beat #PREEN.5 / wd-frac wd-bell @w * #PREEN.4 * !head ;
: wd-feed
  wd-dabble !w
  @group #MERG = if @w #PEER * dup !head @neck + !neck else
    @tip if
      @w #TIP_UP.0 * @body + !body @w #TIP_UP.1 * @neck + !neck @w #TIP_UP.2 * !neck2 @w #TIP_UP.3 * !head
    else
      @w #DABBLE.0 * @neck + !neck @w #DABBLE.1 * !neck2 @w #DABBLE.2 * !head
    then
    @w wd-rest @look1 * !look1
    @beat #TAIL_WAG.1 / sin-rev @w * #TAIL_WAG.0 * !tail
  then ;
: wd-drowse
  @block #NIGHT = if
    #SETTLE wd-edge !w
    @neck #ASLEEP.0 @w wd-mix !neck @w #ASLEEP.1 * !neck2 @w #ASLEEP.2 * !neck2z @w #ASLEEP.3 * !headz
    @w wd-rest @look1 * !look1
  then
  @block #REST = if @neck #REST_NECK #SETTLE wd-edge wd-mix !neck then ;
: wd-pose-adult
  @paddle if
    r:adult wd-kick
    dup wd-stroke @size * #ADULT_foot_l_y wd! @size * #ADULT_leg_l_y wd!
    .5 + wd-stroke @size * #ADULT_foot_r_y wd! @size * #ADULT_leg_r_y wd!
  then
  @pitch !body @v #CRUISE / #LEAN_LIMIT min #NECK_LEAN * !neck
  0 !neck2 0 !head 0 !tail 0 !headz 0 !neck2z
  @adult #LOOK_OWN * wd-look !look1
  @loaf if wd-preen else wd-feed then
  @group if wd-drowse then
  @u 0 < @z 0 < | if 0 else @up then dup !alert wd-rest !calm
  @body @calm * #ADULT_body_y wd!
  @neck @out #ALERT.1 * #ALERT.0 + @alert wd-mix #ADULT_neck_y wd!
  @neck2 #ALERT.2 @alert wd-mix #ADULT_neck2_y wd! @neck2z @calm * #ADULT_neck2_z wd!
  @head #ALERT.3 @alert wd-mix #ADULT_head_y wd! @headz @look1 + @calm * #ADULT_head_z wd!
  @tail @calm * #ADULT_tail_y wd!
  #ADULT #ADULT_CELLS @adult wd-actor wd-out-pose ;
: wd-adult ( adult -- )
  !adult
  @group if 1 else @s wd-out then if
    @s @adult @group #RAFT = if 4 + then 5 * wd-behind + @ - dup !dist wd-along
    0 !z 0 !pitch @spd #CRUISE * !v
    @group #MERG = @block #FEED = @block #CROSSING = | & if wd-dive then
    @group 0 > @block #REST = @block #NIGHT = | &
    @group #MERG = @block #LOAF = @block #FEED2 = | & | if wd-sway then
    @u 0 < 0 = @z 0 = & if
      @x @group 0 = if dup #FILE_TAIL + r:xmax min max then wd-reach @out * @x + !x
      @u #RETURN_END < if @h wd-startle !h @outv #CRUISE * !v then
    then
    @z #OUT_OF_SIGHT negate > if
      1 @adult wd-actor wd-emit wd-pose-adult
    else 0 @adult wd-actor wd-emit then
  else @adult wd-actor wd-park then ;

\ The ducklings, after the hen: where she is on the route, and how far they are fanned out behind her.
: wd-lead
  @s wd-along @x !henx @y !heny @h !henh
  @henh sincos-rev !henc !hens
  @henx dup #FILE_TAIL + r:xmax min max wd-reach !far
  @stop 0 < if 0 else
    @since #FAN_TIME / wd-sm @since @dwell - #FAN_EARLY + #FAN_TIME / wd-sm wd-rest *
  then !fan ;
: wd-d ( col -- v ) @duckling 5 * + 5 * wd-ducklings + @ ;
: wd-straggle ( -- m ) \ metres the last duckling is late, and its extra speed
  @route #ON_CROSSING = @lap #HASH_M * #HASH_A + #HASH_D / wd-frac #STRAGGLE_SHARE > 0 = &
  @lap 1 + @laps < @s r:cycle < | & if
    @s #SPRINT_AT - #SPRINT_LENGTH / !run
    @run wd-bell #SPRINT_K * @spd * !extra
    @s #FALL_AT - #FALL_LENGTH / wd-sm @run wd-sm - #STRAGGLE *
  else 0 then ;
: wd-pose-duckling
  @paddle if
    r:duckling wd-kick
    dup wd-stroke drop @size * #CHICK_leg_l_y wd!
    .5 + wd-stroke drop @size * #CHICK_leg_r_y wd!
  then
  @up wd-rest !calm
  @beat #CHICK_DIP.0 / 3 wd-d + sin-rev 0 max @fan * !dip
  @dip #CHICK_DIP.1 * @calm * @v #ADULT_TOP - wd-unit #SKIM_PITCH * - #CHICK_body_y wd!
  @dip #CHICK_DIP.2 * #CHICK_ALERT @up wd-mix #CHICK_head_y wd!
  4 wd-d wd-look @calm * #CHICK_head_z wd!
  #CHICK #CHICK_CELLS @duckling 1 + wd-out-pose ;
: wd-fanned
  @x @henx 0 wd-d @henc * - 1 wd-d @hens * - @fan wd-mix !x
  @y @heny 0 wd-d @hens * - 1 wd-d @henc * + @fan wd-mix !y
  @h @henh 2 wd-d + @fan wd-turn !h
  @since #FAN_TIME / wd-bell #CRUISE * @v + !v ;
: wd-duckling ( n -- )
  !duckling 0 !extra 0 !z
  @duckling @brood < if
    @s @duckling #SPACING * - #LEAD - @duckling 1 + @brood = if wd-straggle - then !dist
    @dist wd-out
  else 0 then if
    @dist wd-along
    @spd #CRUISE * @extra + !v
    @u 0 < if else @h @duckling #CLOSER * @bunch * @dist + wd-along !h then
    @fan 0 > if wd-fanned then
    @u 0 < if else
      @duckling wd-skim !w @far * @x + !x
      @u #RETURN_END < if @h wd-startle !h @w #CRUISE * !v then
    then
    1 @duckling 1 + wd-emit wd-pose-duckling
  else @duckling 1 + wd-park then ;

: wd-wipe
  #ADULT_CELLS 0 do 0 i #ADULT + wd! loop
  #CHICK_CELLS 0 do 0 i #CHICK + wd! loop ;
: wd-no-ducklings #MAX_DUCKLINGS 0 do i 1 + wd-park loop ;
: wd-tick
  wd-clock wd-whistle wd-wipe
  @season #WINTER = if #ACTORS 0 do i wd-park loop else
    @season #AUTUMN = if #RAFT wd-group 0 wd-adult wd-no-ducklings else
      0 wd-group 0 wd-adult
      @season #SUMMER = if wd-lead #MAX_DUCKLINGS 0 do i wd-duckling loop else wd-no-ducklings then
      1 wd-group
    then
    1 wd-adult 2 wd-adult
    @season #SUMMER = if 3 wd-actor wd-park else #MERG wd-group 3 wd-adult then
  then ;

\ For the camera, the light and the wakes.
: wd-view@ @view ; : wd-wakes@ @wakes ; : wd-season@ @season ; : wd-block@ @block ;
: wd-whistle@ @u ; : wd-look@ @look ; : wd-speed@ @v ;
wd-tick
"""


def constant(name, more):
    """#NAME or #NAME.2, as text."""
    base, *index = name.split(".")
    v = more[base] if base in more else getattr(tl, base)
    for i in index:
        v = v[int(i)]
    return number(v)


def expand(source):
    """(plain Forth, {cell name: mailbox}). Comments pass through."""
    more, cells, out = extras(), {}, []
    columns = {"r": ROUTE, "o": OUTING, "q": ROUTE}
    used = set()

    def token(t):
        if re.fullmatch(r"[@!][a-z][a-z0-9]*", t):
            cell = cells.setdefault(t[1:], CELLS + len(cells))
            if t[0] == "@":
                used.add(t[1:])
            return f"{cell} wd{t[0]}"
        if t[0] == "#":
            return constant(t[1:], more)
        if re.fullmatch(r"[roq]:[a-z0-9-]+", t):
            return f"{columns[t[0]].index(t[2:])} wd-{t[0]}"
        return t

    for line in source.strip().splitlines():
        code, mark, comment = line.partition("\\ ")
        out.append(re.sub(r"\S+", lambda m: token(m.group()), code) + mark + comment)
    assert CELLS + len(cells) - 1 <= CELLS_END, "too many cells"
    assert used == set(cells), f"written and never read: {set(cells) - used}"
    return "\n".join(out), cells


def season_word():
    """Day of the year to season number."""
    first = tl.SEASONS.index(tl.season_of(1))
    steps = " ".join(f"over {number(day)} < if else drop {tl.SEASONS.index(name)} then" for day, name in tl._SEASON_DAYS)
    return f": wd-season ( d -- season ) {first} {steps} swap drop ;"


def script(bindings=None):
    """The whole director. bindings: replacement bodies for some of the words in BINDINGS."""
    bodies = dict(BINDINGS)
    unknown = set(bindings or ()) - set(bodies)
    assert not unknown, f"not binding words: {unknown}"
    bodies.update(bindings or {})
    words, cells = expand(WORDS)
    outing_records, index = outings()
    route_records, points = route_rows()
    ducklings = [(*tl.fan_slot(i), tl.fan_turn(i), tl.hash01(i), tl.hash01(i + 3)) for i in range(tl.MAX_DUCKLINGS)]
    behind = [[d.get(a, 0.0) for a in tl.ADULTS] for d in (tl.BEHIND, tl.RAFT_BEHIND)]
    actors = [f"{i} {a}" for i, a in enumerate(tl.ACTORS)]
    lines = [
        "\\ Walden Ducks director. Generated by wflevels/walden_ducks/director.py from timeline.py. Do not edit.",
        "\\",
        "\\ BINDING POINTS: the only words that touch the engine. Replace a body through director.script(bindings).",
        "\\   wd-in-hour wd-in-minute wd-in-second ( -- n )   wall clock; the second carries its fraction",
        "\\   wd-in-day ( -- n )                              whole days since 2000-01-01",
        f"\\   wd-in-time ( -- n )                             {', '.join(f'{i} {t}' for i, t in enumerate(tl.TIMES))}",
        f"\\   wd-in-season ( -- n )                           {', '.join(f'{i} {s}' for i, s in enumerate(tl.SEASONS))}",
        "\\   wd-in-ducklings ( -- n )                        0 to 12",
        "\\   wd-in-view ( -- n )                             0 Tour, 1 Wide, 2 Brood, 3 Wood ducks, 4 Merganser",
        "\\   wd-in-paddle wd-in-wakes ( -- flag )",
        "\\   wd-out-place ( x y z heading visible actor -- ) level units, turns, 1 or 0; every actor, every tick",
        "\\   wd-out-pose ( block cells actor -- )            straight after it, for a visible actor only",
        f"\\ Actors: {', '.join(actors[:8])},",
        f"\\   {', '.join(actors[8:])}.",
        f"\\ Pose cells, x y z in turns for each joint: {ADULT_BLOCK} {' '.join(tl.ADULT_JOINTS)}; {DUCKLING_BLOCK} {' '.join(tl.DUCKLING_JOINTS)}.",
        "\\ After wd-tick: wd-view@ wd-wakes@ wd-season@ wd-block@ wd-whistle@ wd-look@. In wd-out-place: wd-speed@ (m/s).",
        "\\",
        f"\\ Scratch mailboxes {CELLS} to 1149, rewritten every tick:",
    ]
    named = [f"{mailbox} {name}" for name, mailbox in cells.items()]
    lines += ["\\   " + ", ".join(named[i:i + 10]) for i in range(0, len(named), 10)]
    lines += [f": {word} {body} ;" for word, body in bodies.items()]
    lines += table("wd-blocks", (tl.FAST_LENGTHS, tl.LOCAL_LENGTHS, tl.BLOCK_STARTS))
    lines += table("wd-loops", [tl.FIXED[t] for t in LOOP_MODES])
    lines += table("wd-homes", [[ROUTES.index(r) for r in RESTS_ON]])
    lines += table("wd-behind", behind)
    lines += table("wd-ducklings", ducklings)
    lines += table("wd-routes", route_records)
    lines += table("wd-outings", outing_records)
    lines += table("wd-points", points)
    lines += ["here"] + [" ".join(f"{v} ," for v in index[i:i + 24]) for i in range(0, len(index), 24)] + [": wd-index literal ;"]
    text = "\n".join(lines + [season_word(), words]) + "\n"
    assert text.isascii()
    return text


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    text = script()
    out.write_text(text)
    print(f"{out}: {len(text)} bytes of source")


if __name__ == "__main__":
    main()
