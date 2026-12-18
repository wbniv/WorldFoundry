"""Tests for season_calendar.py and the example tables, and that they reproduce the German village's Christmas season
(Python and Forth) and Tide Harbour's Loy Krathong nights.

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/seasonal-events/test_season_calendar.py
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'tests'))

import event_tables as T  # noqa: E402
import season_calendar as SC  # noqa: E402
import level_modules  # noqa: E402


def d(y, m, dd):
    return SC.wall_day(dt.date(y, m, dd))


def h(hour, minute=0, second=0.0):
    return hour * 3600 + minute * 60 + second


# --- the day number ------------------------------------------------------------------------------------------

def test_day_number_is_the_engines():
    assert SC.day_number(2000, 1, 1) == 0
    for date in (dt.date(2000, 2, 29), dt.date(2026, 12, 12), dt.date(2100, 3, 1), dt.date(2399, 12, 31)):
        assert SC.day_number(date.year, date.month, date.day) == SC.wall_day(date)
    assert SC.date_of(SC.wall_day(dt.date(2031, 7, 9))) == dt.date(2031, 7, 9)


def test_the_engine_source_still_defines_wall_day_as_this():
    src = (ROOT / 'wfsource/source/game/wallclock.hp').read_text()
    assert 'WALL_DAY is whole calendar days since 2000-01-01' in src
    assert 'kDaysFrom1970To2000 = 10957' in src
    assert 'latches' in src and 'day, hour, minute, second and offset together' in src


# --- windows -------------------------------------------------------------------------------------------------

def test_an_annual_window_is_half_open_and_wraps_the_year():
    xmas = SC.Annual((12, 1), (1, 7))
    assert not xmas.active(d(2026, 11, 30), h(23, 59, 59.999))
    assert xmas.active(d(2026, 12, 1), 0)
    assert xmas.active(d(2027, 1, 6), h(23, 59, 59.9))
    assert not xmas.active(d(2027, 1, 7), 0)
    assert xmas.active(d(2027, 1, 1), h(12)) and not xmas.active(d(2027, 6, 15), h(12))


def test_a_window_with_a_time_starts_at_that_time():
    grito = SC.Annual((9, 15, 18, 0), (9, 17))
    assert not grito.active(d(2026, 9, 15), h(17, 59, 59)) and grito.active(d(2026, 9, 15), h(18))
    assert grito.active(d(2026, 9, 16), h(23, 59)) and not grito.active(d(2026, 9, 17), 0)


def test_easter_and_shrove_tuesday_match_the_german_plans_table():
    shrove = {y: SC.easter(y) - dt.timedelta(days=47) for y in (2026, 2027, 2028)}
    assert shrove == {2026: dt.date(2026, 2, 17), 2027: dt.date(2027, 2, 9), 2028: dt.date(2028, 2, 29)}
    # Easter Sundays from a published table (2026 to 2040)
    known = {2026: (4, 5), 2027: (3, 28), 2028: (4, 16), 2029: (4, 1), 2030: (4, 21), 2031: (4, 13), 2032: (3, 28),
             2033: (4, 17), 2034: (4, 9), 2035: (3, 25), 2036: (4, 13), 2037: (4, 5), 2038: (4, 25), 2039: (4, 10),
             2040: (4, 1)}
    for y, md in known.items():
        assert SC.easter(y) == dt.date(y, *md), y


def test_the_movable_windows_follow_their_rules():
    fasching = T.GERMAN[3].window
    assert not fasching.active(d(2026, 11, 11), h(11, 10, 59)) and fasching.active(d(2026, 11, 11), h(11, 11))
    assert fasching.active(d(2027, 2, 9), h(23, 59, 59)) and not fasching.active(d(2027, 2, 10), 0)
    assert fasching.active(d(2026, 2, 17), h(20)) and not fasching.active(d(2026, 6, 1), h(12))
    okt = T.GERMAN[4].window
    assert okt.windows(2026) == [(SC.at(dt.date(2026, 9, 19)), SC.at(dt.date(2026, 10, 5)))]     # the plan: 19 Sep to 4 Oct
    assert okt.windows(2023) == [(SC.at(dt.date(2023, 9, 16)), SC.at(dt.date(2023, 10, 4)))]     # Sunday 1 Oct -> 3 Oct


def test_listed_nights_continue_after_midnight_and_never_guess():
    loy = SC.Nights((dt.date(2026, 11, 24),))
    assert loy.active(d(2026, 11, 24), h(20), is_night=True)
    assert loy.active(d(2026, 11, 25), h(2), is_night=True)
    assert not loy.active(d(2026, 11, 24), h(20), is_night=False)
    assert not loy.active(d(2026, 11, 24), h(2), is_night=True)
    assert not loy.active(d(2026, 11, 25), h(20), is_night=True)
    assert not loy.covered(2030)


# --- the table -----------------------------------------------------------------------------------------------

def test_the_setting_off_shows_nothing_and_on_lets_the_date_decide():
    events = T.MARIGOLD
    assert SC.active(events, d(2026, 11, 1), h(12)) == {'Día de Muertos'}
    assert SC.active(events, d(2026, 11, 1), h(12), enabled=False) == set()
    assert SC.active(events, d(2026, 7, 1), h(12)) == set()


def test_a_swap_hides_the_plain_look_only_inside_the_window():
    events = T.MARIGOLD
    inside = SC.cells(events, d(2026, 9, 16), h(12))
    outside = SC.cells(events, d(2026, 9, 20), h(12))
    off = SC.cells(events, d(2026, 9, 16), h(12), enabled=False)
    assert (inside[922], inside[931]) == (1, 0)
    assert (outside[922], outside[931]) == (0, 1)
    assert (off[922], off[931]) == (0, 1)


def test_the_example_tables_have_no_problems_and_nothing_claims_to_be_verified_without_a_source():
    for table in (T.GERMAN, T.MARIGOLD, T.MARIGOLD_NOT_BUILT, T.TIDE_HARBOUR):
        assert SC.problems(table) == []
    assert SC.problems((SC.Event('X', SC.Annual((1, 1), (1, 2)), 'verified'),)) != []
    assert SC.problems((SC.Event('X', SC.Annual((1, 1), (1, 2)), 'candidate, unverified'),)) == ['X: no source']
    assert all(e.status == 'candidate, unverified' for e in T.MARIGOLD)


def test_every_boundary_is_exact_and_a_jump_needs_no_history():
    for table in (T.GERMAN, T.MARIGOLD):
        for year in (2026, 2027, 2028):
            for name, t, want in SC.boundary_instants(table, year):
                e = next(e for e in table if e.name == name)
                day, sod = SC.split(t)
                assert e.window.active(day, sod) is want, (name, SC.date_of(day), sod)
    # a pure function: the answer at an instant does not depend on what was asked before (a jump either way)
    seq = [SC.at(dt.date(2026, 11, 1), 12), SC.at(dt.date(2026, 7, 1), 12), SC.at(dt.date(2026, 11, 1), 12)]
    got = [SC.active(T.MARIGOLD, *SC.split(t)) for t in seq]
    assert got[0] == got[2] == {'Día de Muertos'} and got[1] == set()


def test_the_markdown_template_has_a_row_an_event():
    rows = SC.markdown_rows(T.MARIGOLD).splitlines()
    assert len(rows) == 2 + len(T.MARIGOLD) and rows[2].startswith('| Día de Muertos |') and rows[2].endswith('candidate, unverified |')


# --- reproduces the shipped villages ---------------------------------------------------------------------------

def test_matches_the_german_villages_christmas_season():
    tl = level_modules.load('cuckoo_village', 'timeline')
    xmas = T.GERMAN[0].window
    for day in range(d(2000, 1, 1), d(2100, 1, 1)):
        assert xmas.active(day, h(12)) == tl.christmas_season(day), SC.date_of(day)
        assert SC.doy_window_active(day, (12, 1), (1, 7)) == tl.christmas_season(day), SC.date_of(day)


def test_the_forth_day_of_year_is_right_from_2000_to_2099_only():
    for day in range(d(2000, 1, 1), d(2100, 1, 1)):
        date = SC.date_of(day)
        leap, doy = SC.leap_doy(day)
        assert (leap, doy) == (int(date.year % 4 == 0), date.timetuple().tm_yday - 1), date
    # 2100 is not a leap year, but the 1461-day cycle calls it one, so the window opens a day late in December 2100
    assert SC.leap_doy(d(2100, 1, 1))[0] == 1
    assert not SC.doy_window_active(d(2100, 12, 1), (12, 1), (1, 7))


def test_the_forth_generator_emits_the_german_villages_vm_tested_season_word():
    # The German village generates its cv-season with doy_window_forth (2026-12-18), so check the director it writes
    # holds the word, line for line, with its own table's dates (the VM test, tests/verify_cuckoo_village_forth.py,
    # checks what the word does).
    tl, forth = level_modules.load('cuckoo_village', 'timeline', 'forth')
    assert (tl.CHRISTMAS.start, tl.CHRISTMAS.end) == ((12, 1), (1, 7))
    lines = forth.season_words()
    assert lines == SC.doy_window_forth('cv', (12, 1), (1, 7))
    assert lines == [': cv-season',
                     '  INDEXOF_WALL_DAY cv@ 1461 cv-mod cv-day cv!',
                     '  cv-day cv@ 366 < if cv-day cv@ cv-doy cv!  1 else cv-day cv@ 366 - 365 cv-mod cv-doy cv!  0 then',
                     '  334 + cv-doy cv@ swap >=  cv-doy cv@ 6 <  + if 1 else 0 then ;']


def test_matches_tide_harbours_krathong_calendar():
    path = ROOT / 'wflevels/tide_harbour/krathong_calendar.py'
    spec = importlib.util.spec_from_file_location('krathong_calendar_shipped', path)
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    nights = SC.Nights(T.TIDE_HARBOUR[0].window.dates + T.TIDE_HARBOUR[1].window.dates)
    assert nights.days == K.FESTIVAL_DAYS
    for day in range(d(2026, 1, 1), d(2030, 12, 31)):
        for sod in (h(2), h(11, 59), h(12), h(20)):
            for alt in (-10.0, 10.0):
                assert nights.active(day, sod, is_night=alt < 0) == K.festival_night(day, sod, alt), (SC.date_of(day), sod)
