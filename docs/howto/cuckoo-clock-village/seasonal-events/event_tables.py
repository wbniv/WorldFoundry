"""Example seasonal tables, written in season_calendar's form: a template for a new village's own table.

These are the tables in the German village's, Marigold Plaza's and Tide Harbour's plans, with each window and source
as the plan gives it. **They are not verified facts about those customs.** Every row keeps the status its plan
supports: 'candidate, unverified' until someone has read the source; Loy Krathong 2026 is 'source read' (its plan
quotes the Thai government page) and 2027 to 2029 are 'forecast'. Cell numbers are placeholders except where a
shipped level uses them (the German candles' 214).

Of these, only the German Christmas candles and Tide Harbour's Loy Krathong nights are built. The Bavarian events
and Marigold Plaza's are plans.
"""
from __future__ import annotations

import datetime as dt

import season_calendar as SC
from season_calendar import Annual, Event, Movable, Nights


# --- the German village (Bavaria mode) -------------------------------------------------------------------------

def fasching(year):
    """11 Nov 11:11 of `year` through Shrove Tuesday (Easter minus 47 days) of the next year, 23:59:59."""
    shrove = SC.easter(year + 1) - dt.timedelta(days=47)
    return [(SC.at(dt.date(year, 11, 11), 11, 11), SC.at(shrove + dt.timedelta(days=1)))]


def oktoberfest(year):
    """The first Saturday after 15 September through the first Sunday in October, extended to 3 October when that
    Sunday is 1 or 2 October (the German plan's rule, from the Munich city pages)."""
    start = SC.weekday_after(dt.date(year, 9, 15), 5)
    end = SC.nth_weekday(year, 10, 6)
    if end.day in (1, 2):
        end = dt.date(year, 10, 3)
    return [(SC.at(start), SC.at(end + dt.timedelta(days=1)))]


GERMAN = (
    Event('Christmas candles', Annual((12, 1), (1, 7)), 'design choice', (),
          'Candles on the village trees (both modes; Candles all year lights them the rest of the year)', (214,),
          window_text='1 Dec 00:00 to 6 Jan 23:59:59'),
    Event('Nikolaus', Annual((12, 5), (12, 7)), 'candidate, unverified', ('German plan: "St Nicholas brings presents on 5 December"',),
          'A small St Nicholas figure in the square: mitre, crozier and book', (901,),
          window_text='5 Dec 00:00 to 6 Dec 23:59:59'),
    Event('Krampus', Annual((12, 1), (12, 15)), 'candidate, unverified',
          ('German plan: Krampus runs cluster round 5 and 6 December, first two weeks of December',),
          'One or two friendly Krampus figures beside the square, with a bundle of twigs', (902,),
          window_text='1 Dec 00:00 to 14 Dec 23:59:59'),
    Event('Fasching', Movable(fasching), 'candidate, unverified', ("Munich's season pages, as the German plan cites them",),
          'Paper garlands, jester caps on the four figures, a masked pair', (903,),
          window_text='11 Nov 11:11 to Shrove Tuesday 23:59:59 (movable)'),
    Event('Oktoberfest', Movable(oktoberfest), 'candidate, unverified', ('Munich city pages, as the German plan cites them',),
          'Blue-and-white bunting, a small tent with warm lights, a pretzel stall', (904,),
          window_text='first Saturday after 15 Sep to the first Sunday in October (3 Oct if that is the 1st or 2nd)'),
    Event('Maypole dressing', Annual((5, 1), (6, 1)), 'design choice', (),
          'The year-round maypole gets a fresh wreath and ribbons', (905,),
          window_text='1 May 00:00 to 31 May 23:59:59'),
)


# --- Marigold Plaza ------------------------------------------------------------------------------------------

def guelaguetza(year):
    """The two Mondays after 16 July, a week later when the first falls on 18 July (the plan's reading of the
    Mexican embassy's page). Not built: the event belongs to Oaxaca, which Marigold Plaza did not choose."""
    first = SC.weekday_after(dt.date(year, 7, 16), 0)
    if first.day == 18:
        first += dt.timedelta(days=7)
    return [(SC.at(d), SC.at(d + dt.timedelta(days=1))) for d in (first, first + dt.timedelta(days=7))]


MARIGOLD = (
    Event('Día de Muertos', Annual((10, 31), (11, 3)), 'candidate, unverified',
          ('UNESCO', 'México Desconocido (Pátzcuaro, 1 and 2 Nov)'),
          'Ofrenda tables (patterned frames, no faces, no religious images), a marigold-petal path, more candles',
          (921,), region='both', window_text='31 Oct 00:00 to 2 Nov 23:59'),
    Event('Independence (the Grito)', Annual((9, 15, 18, 0), (9, 17)), 'candidate, unverified', ('Expansión',),
          'Green, white and red pennants swap in for the outer papel picado strings; no flag or coat of arms',
          (922,), hides=(931,), region='both', window_text='15 Sep 18:00 to 16 Sep 23:59'),
    Event('The posadas season', Annual((12, 16), (12, 25)), 'candidate, unverified', ('Mexico News Daily', 'Expansión'),
          'Paper lanterns and one piñata over the square; no procession, no nativity figures', (923,), region='both',
          window_text='16 to 24 Dec'),
)
MARIGOLD_NOT_BUILT = (
    Event('Guelaguetza', Movable(guelaguetza), 'candidate, unverified', ('Mexican embassy to the Holy See',),
          'Banners and garlands', (924,), region='Oaxaca only', window_text='the two Mondays after 16 July'),
)


# --- Tide Harbour ----------------------------------------------------------------------------------------------

TIDE_HARBOUR = (
    Event('Loy Krathong 2026', Nights((dt.date(2026, 11, 24),)), 'source read', ('Thailand government (thailand.go.th)',),
          'Candlelit krathongs launched one by one on the river', window_text='the night of 24 Nov 2026, into the morning'),
    Event('Loy Krathong 2027-2029', Nights((dt.date(2027, 11, 13), dt.date(2028, 11, 1), dt.date(2029, 11, 20))),
          'forecast', ('Pai Thailand (labelled forecasts)', 'Festival Codex'), 'as above',
          window_text='13 Nov 2027, 1 Nov 2028, 20 Nov 2029 (forecasts; other sources disagree)'),
)
