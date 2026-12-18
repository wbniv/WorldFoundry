# Seasonal events: attached resources

The files a village plan or build copies or imports for its seasonal events. The standard they implement is [seasonal-events.md](../seasonal-events.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [season_calendar.py](season_calendar.py) | Date windows as pure functions of the engine's local day (`WALL_DAY`) and second of the day: `day_number` (the engine's own day count), `Annual` (the same window every year, wrapping the year end, optionally from a time of day), `Movable` (a rule per year), `Nights` (an explicit date table for a lunar festival, continuing after midnight, never guessing outside the table), `easter`, `weekday_after`, `nth_weekday`. The table: `Event` (name, window, status, sources, cells shown, cells swapped out), `active`, `cells` (the visibility mailboxes for a moment, Seasonal events On or Off), `problems` (no source, an unknown status, a cell claimed twice), `boundary_instants` (every edge and the second before it, for tests), `markdown_rows` (the plan's table). The Forth side: `leap_doy`, `doy_window_active` and `doy_window_forth` (the German village's VM-tested day-of-year test, valid 2000 to 2099). Plain Python. |
| [event_tables.py](event_tables.py) | Example tables in that form: the German village's (Christmas candles built; Nikolaus, Krampus, Fasching, Oktoberfest and maypole dressing planned), Marigold Plaza's (Día de Muertos, Independence, the posadas; Guelaguetza not built) and Tide Harbour's Loy Krathong nights. Every row keeps its plan's status; **none is a verified fact about the custom**. |
| [test_season_calendar.py](test_season_calendar.py) | The tests: the engine's day number, half-open and wrapping windows, timed starts, Easter 2026 to 2040 and the German plan's Shrove Tuesdays, Fasching and Oktoberfest, listed nights after midnight, Seasonal events Off, a swap, every boundary in three years, a jump needing no history; and that the module reproduces the German village's Christmas season for every day from 2000 to 2099 (Python and Forth text), Tide Harbour's krathong calendar for five years, and that the engine source still defines `WALL_DAY` as stated. |

**Who uses them** (since 2026‑12‑18, [plan](../../../plans/2026-12-18-season-calendar-adoption.md)): the German village's `timeline.py` (its table `SEASONAL_EVENTS`, an `Annual` window for the candles) and `forth.py` (`cv-season` is `doy_window_forth` of that window); Tide Harbour's `krathong_calendar.py` (its table `EVENTS`, one `Nights` window of every listed date, `evening_day`). Each was proved unchanged by rebuilding it byte for byte. The example tables in `event_tables.py` stay separate; the tests compare them with what the levels ship.

**Using them.** From a village's `timeline.py` or director generator:

```python
import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/seasonal-events')
import season_calendar as SC
```

Copy the file into the level only if the level must build without this tree; otherwise import it, so a fix reaches every village. Copy `event_tables.py`'s form for the village's own table, not its rows.

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/seasonal-events/test_season_calendar.py
scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/seasonal-events && python3 season_calendar.py'
```

**Not extracted** (gaps):

- **Forth for anything but a year-end window.** `doy_window_forth` emits the German village's `cv-season` text, which its real-VM test covers; it refuses other shapes. Windows with a time of day, movable windows and date tables need Forth of the village's own (Tide Harbour compares `WALL_DAY` with each listed day, in its `forth.py` `krathong_words`), tested in the real VM against the Python model.
- **Night.** `Nights` takes `is_night` from the caller; Tide Harbour computes it from its own solar altitude, which stays in that level.
- **Tide Harbour's gradual launch** (`krathong_launch.py`) keeps state on purpose (the river fills over time once the night begins); it is described in the sub-HOWTO, not shared.
- **The facts.** Every window except the German candles and maypole dressing (design choices) and Loy Krathong 2026 is a candidate from the plans' sources; nobody has verified them here.
