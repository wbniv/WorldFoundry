"""Seasonal events for a cuckoo clock village: date windows as pure functions of the local date and clock.

The standard is docs/howto/cuckoo-clock-village/seasonal-events.md. Plain Python, no dependencies.

Time is what the engine gives a script: WALL_DAY (whole local calendar days since 2000-01-01, day 0) and the local
second of the day (WALL_HOUR, WALL_MINUTE, WALL_SECOND). Every function here takes (day, sod) and keeps no state,
so a start inside a window, a resume, a clock correction, a time-zone or DST change and a midnight crossing all give
the right answer at once.

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/seasonal-events')
    import season_calendar as SC
    christmas = SC.Annual((12, 1), (1, 7))                  # 1 Dec 00:00 up to, not including, 7 Jan 00:00
    SC.Annual.active(christmas, SC.wall_day(date(2026, 12, 25)), 12 * 3600)   # True

Windows are half-open: [start, end). A plan's "to 6 Jan 23:59:59" is end (1, 7).

    python3 season_calendar.py        prints this year's windows of the example tables (event_tables.py)
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional, Sequence, Tuple

DAY0 = dt.date(2000, 1, 1)
DAY_S = 86400


# --- the engine's day number ------------------------------------------------------------------------------------

def days_from_civil(y, m, d):
    """Days from 1970-01-01 to a proleptic Gregorian date (Howard Hinnant's algorithm, as the engine's wallclock.hp)."""
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def day_number(y, m, d):
    """WALL_DAY of a date: whole days since 2000-01-01 (the engine's DayNumber)."""
    return days_from_civil(y, m, d) - 10957


def wall_day(date):
    return (date - DAY0).days


def date_of(day):
    return DAY0 + dt.timedelta(days=int(day))


def instant(day, sod):
    """Seconds since 2000-01-01 00:00 local: one number to compare windows with."""
    return day * DAY_S + sod


def at(date, hour=0, minute=0, second=0.0):
    return instant(wall_day(date), hour * 3600 + minute * 60 + second)


# --- movable dates ---------------------------------------------------------------------------------------------

def easter(year):
    """Easter Sunday, Gregorian (the anonymous Gregorian computus, Meeus/Jones/Butcher)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    return dt.date(year, month, (h + l - 7 * m + 114) % 31 + 1)


def weekday_after(date, weekday, strictly=True):
    """The first date on or (strictly) after `date` that falls on `weekday` (Monday 0 ... Sunday 6)."""
    n = (weekday - date.weekday()) % 7
    if n == 0 and strictly:
        n = 7
    return date + dt.timedelta(days=n)


def nth_weekday(year, month, weekday, n=1):
    """The n-th `weekday` of a month (n = 1 is the first)."""
    first = weekday_after(dt.date(year, month, 1), weekday, strictly=False)
    return first + dt.timedelta(days=7 * (n - 1))


# --- windows ---------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Annual:
    """The same calendar window every year, [start, end), each (month, day) or (month, day, hour, minute). A window
    whose end comes before its start in the year wraps the year end (1 Dec to 7 Jan)."""
    start: Tuple[int, ...]
    end: Tuple[int, ...]

    def _bounds(self, year):
        s = at(dt.date(year, *self.start[:2]), *self.start[2:])
        wraps = tuple(self.end) <= tuple(self.start)
        e = at(dt.date(year + (1 if wraps else 0), *self.end[:2]), *self.end[2:])
        return s, e

    def active(self, day, sod, is_night=None):
        t, y = instant(day, sod), date_of(day).year
        return any(s <= t < e for s, e in (self._bounds(y - 1), self._bounds(y)))

    def windows(self, year):
        return [self._bounds(year)]


@dataclass(frozen=True)
class Movable:
    """A window that moves each year: `rule(year)` returns [(start instant, end instant), ...] for the windows that
    start in that year (an Easter-based carnival season, Oktoberfest)."""
    rule: Callable[[int], Sequence[Tuple[float, float]]]

    def active(self, day, sod, is_night=None):
        t, y = instant(day, sod), date_of(day).year
        return any(s <= t < e for yy in (y - 1, y) for s, e in self.rule(yy))

    def windows(self, year):
        return list(self.rule(year))


@dataclass(frozen=True)
class Nights:
    """Listed nights from an explicit date table (a lunar festival whose Gregorian date moves, such as Loy Krathong):
    active while `is_night` and the evening's date is listed. After midnight the evening's date is yesterday's,
    until `noon` seconds. Outside the table it is never active: a date is never guessed."""
    dates: Tuple[dt.date, ...]
    noon: float = 43200.0

    @property
    def days(self):
        return tuple(wall_day(d) for d in self.dates)

    def active(self, day, sod, is_night=True):
        if not is_night:
            return False
        return evening_day(day, sod, self.noon) in self.days

    def covered(self, year):
        return any(d.year == year for d in self.dates)

    def windows(self, year):
        return [(at(d, 12), at(d + dt.timedelta(days=1), 12)) for d in self.dates if d.year == year]


def evening_day(day, sod, noon=43200.0):
    """The date a night belongs to: before `noon`, the night began yesterday evening."""
    return day - (1 if sod % DAY_S < noon else 0)


# --- the event table -------------------------------------------------------------------------------------------

STATUSES = ('candidate, unverified', 'source read', 'design choice', 'forecast')


@dataclass(frozen=True)
class Event:
    """One row of a village's seasonal table. `status` stays 'candidate, unverified' until someone has read the
    source and recorded what it says ('source read'); a window that is a look rather than a custom is a 'design
    choice'; a future date from a forecast calendar is a 'forecast'. `cells` are the visibility mailboxes the event
    shows (1 inside the window, 0 outside); `hides` the ones it swaps out."""
    name: str
    window: object
    status: str
    sources: Tuple[str, ...] = ()
    shows: str = ''
    cells: Tuple[int, ...] = ()
    hides: Tuple[int, ...] = ()
    region: str = ''
    window_text: str = ''


def active(events: Iterable[Event], day, sod, enabled=True, is_night=None):
    """The names of the events on at this local instant; none when the Seasonal events setting is Off."""
    if not enabled:
        return set()
    return {e.name for e in events if e.window.active(day, sod, is_night)}


def cells(events: Sequence[Event], day, sod, enabled=True, is_night=None):
    """{cell: 0 or 1} for every event's cells: an event's own cells show inside its window; a swapped-out cell
    (`hides`) shows only while no event that hides it is on. A cell both shown and hidden by different events is
    shown (the event wins over the plain look)."""
    on = active(events, day, sod, enabled, is_night)
    out = {}
    for e in events:
        for c in e.hides:
            out[c] = 1
    for e in events:
        if e.name in on:
            for c in e.hides:
                out[c] = 0
    for e in events:
        for c in e.cells:
            out[c] = max(out.get(c, 0), 1 if e.name in on else 0)
    return out


def problems(events: Sequence[Event]):
    """What is wrong with a table: an unknown status, a custom with no source, a cell claimed by two events."""
    bad, seen = [], {}
    for e in events:
        if e.status not in STATUSES:
            bad.append(f'{e.name}: status {e.status!r} is not one of {STATUSES}')
        if e.status != 'design choice' and not e.sources:
            bad.append(f'{e.name}: no source')
        for c in e.cells:
            if c in seen and seen[c] != e.name:
                bad.append(f'cell {c} shown by both {seen[c]} and {e.name}')
            seen[c] = e.name
    return bad


def boundary_instants(events: Sequence[Event], year):
    """Every window edge in a year, with the second before it: the instants a test must check."""
    out = []
    for e in events:
        for s, t in e.window.windows(year):
            out += [(e.name, s - 1, False), (e.name, s, True), (e.name, t - 1, True), (e.name, t, False)]
    return out


def split(t):
    """An instant back to (day, sod)."""
    day = int(t // DAY_S)
    return day, t - day * DAY_S


def markdown_rows(events: Sequence[Event]):
    """The plan's table rows: | Event | Window | What the village shows | Source | Status |"""
    rows = ['| Event | Window, local date | What the village shows | Source | Status |', '|---|---|---|---|---|']
    for e in events:
        rows.append(f'| {e.name} | {e.window_text} | {e.shows} | {", ".join(e.sources) or "none"} | {e.status} |')
    return '\n'.join(rows)


# --- the Forth side: a wrapping day-of-year window, as the German village's cv-season ----------------------------

def leap_doy(day):
    """(leap, day of year from 0) the way the German village's Forth computes them: WALL_DAY mod 1461, a leap year
    then three common years. Right from 2000 to 2099 only (2100 is not a leap year)."""
    k = day % 1461
    return (1, k) if k < 366 else (0, (k - 366) % 365)


def doy_window_active(day, start, end):
    """The Forth's test for a wrapping all-day window [start, end) of (month, day) pairs, from leap_doy."""
    leap, doy = leap_doy(day)
    common = dt.date(2001, 1, 1)
    s = (dt.date(2001, *start) - common).days + (leap if start[0] > 2 else 0)
    e = (dt.date(2001, *end) - common).days + (leap if end[0] > 2 else 0)
    return doy >= s or doy < e if e <= s else s <= doy < e


def doy_window_forth(prefix, start, end, word='season'):
    """Forth for a wrapping all-day window that starts after February and ends in January or February (1 Dec to
    7 Jan), in the German village's form: leaves 1 or 0. `prefix` is the level's word prefix (`cv`)."""
    s = (dt.date(2001, *start) - dt.date(2001, 1, 1)).days
    e = (dt.date(2001, *end) - dt.date(2001, 1, 1)).days
    assert start[0] > 2 and end[0] <= 2 and e < s, 'only a window that wraps the year end, ending by February'
    p = prefix
    return [
        f": {p}-{word}",
        f"  INDEXOF_WALL_DAY {p}@ 1461 {p}-mod {p}-day {p}!",
        f"  {p}-day {p}@ 366 < if {p}-day {p}@ {p}-doy {p}!  1 else {p}-day {p}@ 366 - 365 {p}-mod {p}-doy {p}!  0 then",
        f"  {s} + {p}-doy {p}@ swap >=  {p}-doy {p}@ {e} <  + if 1 else 0 then ;",
    ]


if __name__ == '__main__':
    import event_tables as T
    year = dt.date.today().year
    for name, table in (('German village (Bavaria mode)', T.GERMAN), ('Marigold Plaza', T.MARIGOLD),
                        ('Tide Harbour', T.TIDE_HARBOUR)):
        print(name)
        for e in table:
            for s, t in e.window.windows(year):
                (d0, s0), (d1, s1) = split(s), split(t)
                hm = lambda x: f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}'
                print(f'  {e.name:28s} {date_of(d0)} {hm(s0)}  up to  {date_of(d1)} {hm(s1)}  [{e.status}]')
