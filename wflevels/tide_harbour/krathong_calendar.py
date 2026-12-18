"""Dates for Loy Krathong in Bangkok, expressed as local WALL_DAY values.

The table is in the shared season calendar's form (docs/howto/cuckoo-clock-village/seasonal-events.md, its module
season_calendar.py): one row for the confirmed date and one for the forecasts, each with its status and sources.
2026 is confirmed by the Thai government. Later dates are forecasts, not confirmed local event programs, and should
be checked as announcements appear. Sources and date coverage are recorded in the accompanying plan
(docs/plans/2026-11-24-tide-harbour-loy-krathong.md).
"""
from datetime import date
from pathlib import Path
import sys

SEASONAL = Path(__file__).resolve().parents[2] / "docs/howto/cuckoo-clock-village/seasonal-events"
if str(SEASONAL) not in sys.path:
    sys.path.insert(0, str(SEASONAL))
import season_calendar as SC  # noqa: E402  the shared season calendar

EVENTS = (
    SC.Event('Loy Krathong 2026', SC.Nights((date(2026, 11, 24),)), 'source read',
             ('Thailand government (thailand.go.th)',),
             'Candlelit krathongs launched one by one on the river',
             window_text='the night of 24 Nov 2026, into the morning'),
    SC.Event('Loy Krathong 2027-2029', SC.Nights((date(2027, 11, 13), date(2028, 11, 1), date(2029, 11, 20))),
             'forecast', ('Pai Thailand (labelled forecasts)', 'Festival Codex'), 'as above',
             window_text='13 Nov 2027, 1 Nov 2028, 20 Nov 2029 (forecasts; other sources disagree)'),
)
NIGHTS = SC.Nights(tuple(d for event in EVENTS for d in event.window.dates))   # every listed night, in date order

DAY_ZERO = SC.DAY0
FESTIVAL_DATES = NIGHTS.dates
FESTIVAL_DAYS = NIGHTS.days


def festival_night(day: int, seconds: float, sun_altitude: float, choice: int = 0) -> bool:
    """Whether this local instant belongs to a listed festival night.

    Solar altitude below zero defines night. After local midnight the evening's
    date is yesterday (the calendar's `evening_day`); the noon boundary is safely
    within daylight in Bangkok. With a Time of day `choice` the dark is the evening
    of today's date, whatever the hour, so a festival date's morning already
    previews its own night.
    """
    if sun_altitude >= 0:
        return False
    evening = SC.evening_day(day, seconds) if choice == 0 else day
    return evening in FESTIVAL_DAYS
