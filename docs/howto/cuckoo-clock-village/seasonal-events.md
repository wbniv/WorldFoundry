# Seasonal events

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for dated decorations: the Seasonal events setting, the event table with its windows and sources, how an event swaps what is visible, the date logic and its tests, and cultural care. Its attached resources are in [`seasonal-events/`](seasonal-events/) ([README](seasonal-events/README.md)); a plan copies or imports them rather than linking to older plans.

**Use it when** the village represents an actual physical place (the HOWTO expects seasonal events there), or carries any decoration that depends on the date. A village of an invented or abstract place (the Moon colony) has no obligation and says so.

## The standard

1. **One Seasonal events setting, live, On by default.** On lets the date decide; Off shows the plain village. It never forces an event on out of season.
2. **One season calendar.** A single function maps the local instant to the set of active events; every visible change reads it ([`season_calendar.active`](seasonal-events/season_calendar.py)). The German village and Tide Harbour call it since 2026‑12‑18 ([plan](../../plans/2026-12-18-season-calendar-adoption.md)): each keeps its own table in its level (`timeline.SEASONAL_EVENTS`, `krathong_calendar.EVENTS`), and a byte-identical rebuild proved neither level changed.
3. **A pure function of the local date and clock** (HOWTO T1, T2): no stored state, so a start inside a window, a resume, a clock correction, a time-zone or DST change and a midnight crossing show the right scene at once.
4. **Every event is a row in the plan's table** with its window, what appears, its source and its **status**, which stays **"candidate, unverified"** until someone has read the source and recorded what it says. Never state a custom's date as certain on the strength of a search result.
5. **Events swap visibility, nothing else.** Each event's meshes exist all year and are hidden outside its window; hidden meshes draw nothing. A swap (pennants for papel picado) hides the plain piece only inside the window.
6. **Cultural care:** research and cite the custom; no caricature; no sacred objects used as toys or props; no religious images unless a reviewer of that tradition advises; no flags, coats of arms, brands or logos as decoration. A village of a real culture has an informed review before release, and each event is checked in the running engine.
7. **Measure the worst day,** when the most events overlap, on cast1, not an average day.
8. **The performance view stays clear:** event props stand beside the held view, never covering the dial, the bays or the animal's door, and never in the camera route.

## How it works

```mermaid
flowchart LR
    W["engine, once a frame:<br/>WALL_DAY + local hour, minute, second"] --> C["season calendar<br/>active(events, day, sod, enabled)"]
    S["Seasonal events<br/>setting"] --> C
    N["night?<br/>(only for Nights windows)"] --> C
    C --> V["visibility cells:<br/>event props 1 inside the window,<br/>swapped-out pieces 0"]
    T["timeline.py reference"] -.->|"VM test compares<br/>every boundary"| F["zForth director"]
    C --> T
    W --> F
```

**The engine side, from the source.** The engine samples the wall clock once a frame and latches day, hour, minute, second and UTC offset together from the same instant, so a script never sees a new day beside an old hour ([wallclock.hp](../../../wfsource/source/game/wallclock.hp)). `WALL_DAY` (read-only mailbox 1925) is whole **local** calendar days since 2000‑01‑01, day 0; `WALL_HOUR`, `WALL_MINUTE`, `WALL_SECOND` and `WALL_UTC_OFFSET` are 1922 to 1924 and 1926 ([level-building.md](../../level-building.md), the mailbox table). The desktop engine can start the clock at any date with `WF_WALL_CLOCK=YYYY-MM-DDTHH:MM:SS[@rate]`; Android has no override, so a device shows its own date. A device set to another time zone follows that device's local date: Tide Harbour's plan documents that its Bangkok festival follows the device, wherever it is.

## The event table

Write it in the plan, and in code in the same form ([event_tables.py](seasonal-events/event_tables.py) is the template; copy its form, not its rows):

| Field | What it holds |
|---|---|
| Event | The name the plan and the reviewer use |
| Window, local date | Half-open: from the start up to, not including, the end. A plan's "to 6 Jan 23:59:59" is end 7 Jan 00:00 |
| What the village shows | The props, and what they replace |
| Source | Where the date and the custom come from, cited where used |
| Status | `candidate, unverified` (found, not read), `source read` (read, what it says recorded), `design choice` (a look, not a custom: the German maypole's May dressing), `forecast` (a future date from a forecast calendar) |
| Cells | The visibility mailboxes it shows, and those it hides |

**Windows come in three shapes** ([season_calendar.py](seasonal-events/season_calendar.py)):

| Shape | Example | How it is computed |
|---|---|---|
| `Annual`: the same dates each year, maybe wrapping the year end, maybe from a time of day | Christmas candles 1 Dec to 6 Jan; Marigold Plaza's Grito from 15 Sep 18:00 | calendar dates |
| `Movable`: a rule per year | Fasching (11 Nov 11:11 to Shrove Tuesday, Easter minus 47 days); Oktoberfest (first Saturday after 15 Sep to the first Sunday in October, or 3 Oct) | the Gregorian computus and weekday rules, tested against published tables |
| `Nights`: an explicit date table, night only | Loy Krathong, the full moon of the twelfth Thai lunar month | a listed date per year, never an approximation; outside the table, never active. After midnight the night belongs to the previous evening |

**Lunar calendars are listed, not computed.** Tide Harbour's plan found that a "November full moon" approximation is not reliable for the Thai calendar (intercalation), so it lists each year's date with its source and says what happens outside the list (nothing; its **Every night** option covers the other nights without calling them festival dates). Its 2026 date is from the Thai government; its 2027 to 2029 dates are forecasts, and other sources disagree. Plan to recheck forecasts as announcements appear.

### Examples, as their plans give them

None of these is verified here. They show the form and the kind of care each needs.

| Village | Event | Window (plan's proposal) | Status in its plan | Built? |
|---|---|---|---|---|
| German (Bavaria mode) | Christmas candles | 1 Dec 00:00 to 6 Jan 23:59:59 | design choice (both modes; **Candles all year** lights them the rest of the year) | **yes** |
| German | Nikolaus | 5 Dec to 6 Dec | candidate | no |
| German | Krampus | 1 Dec to 14 Dec | candidate | no |
| German | Fasching | 11 Nov 11:11 to Shrove Tuesday | candidate (Munich's season pages) | no |
| German | Oktoberfest | first Saturday after 15 Sep to first Sunday in October (3 Oct if that is the 1st or 2nd) | candidate (Munich city pages) | no |
| German | Maypole dressing | 1 May to 31 May (the pole stands all year) | design choice | no |
| Marigold Plaza | Día de Muertos | 31 Oct to 2 Nov | candidate, unverified (UNESCO; México Desconocido) | no |
| Marigold Plaza | Independence (the Grito) | 15 Sep 18:00 to 16 Sep 23:59 | candidate, unverified (Expansión) | no |
| Marigold Plaza | The posadas season | 16 to 24 Dec | candidate, unverified (Mexico News Daily; Expansión) | no |
| Tide Harbour | Loy Krathong | listed nights: 24 Nov 2026 (government), 2027 to 2029 (forecasts) | source read / forecast | **yes** |
| Yule Lads' Cove | Window shoe | 11–24 Dec, local date | [Visit Iceland](https://www.visiticeland.com/article/christmas-in-iceland/) | built; device visual acceptance pending |

**The Seasonal events field exists but drives nothing yet** in the German village (its catalogue says so). In Yule Lads' Cove it controls the seasonal window shoe; the Yule Lads and puffin continue their year-round story.

## Year-round or windowed

Decide, for each element of the place's look, whether it is **the village all year** or **an event**, and say why in the plan:

- **Things that commemorate real people at a particular time are windowed.** Marigold Plaza's ofrendas appear only in the Día de Muertos window, and never with Seasonal events Off (decided), while the troupe, marigold planters, papel picado and candles are its look all year.
- **Things that define the place's look stay all year,** and an event adds to them (more candles, a petal path) or swaps a piece (pennants for papel picado), never takes the village's identity away.
- **A setting that adds an effect outside its season is separate** from Seasonal events: the German **Candles all year** lights the candles the rest of the year; it never hides them in season.

## Settings

| Setting | Type | Default | What it does | Status |
|---|---|---|---|---|
| **Seasonal events** | live checkbox | On | Off hides every event's props and restores swapped pieces | Standard for a village of a real place |
| **<Effect> all year** (German: *Candles all year*) | live checkbox | Off | Shows one windowed effect outside its window too | Optional |
| **<Event> nights** (Tide Harbour: *River krathongs*, Festival nights / Every night) | live radio | the festival only | Every night shows the effect on every night without calling them festival dates | Optional, for an effect people may want more often |
| **<Event> count** (Tide Harbour: *Krathong count*, 0 to 70, default 30) | live slider | modest | 0 hides it; caps what is afloat; never overrides the date rule | Optional; measured on cast1 (Tide Harbour capped it at 70 after 100 gave 24.58 fps at night) |

Fields are appended to the settings holder after the existing ones, so saved values keep their meaning ([recipe](../../level-building.md#adding-a-settings-object-to-a-level)). No date override is ever a customer setting; tests use the desktop engine's `WF_WALL_CLOCK`.

## The date logic in Forth

The director reads `WALL_DAY` each frame. Two working patterns:

- **A day-of-year window** (the German village's `cv-season`): `WALL_DAY mod 1461` gives a leap year then three common years, from which the day of the year and a leap flag; the window compares against the start's day of the year plus the flag. **It is right only from 2000 to 2099** (2100 is not a leap year; a test shows the window opening a day late in December 2100). [`doy_window_forth`](seasonal-events/season_calendar.py) emits that exact, VM-tested text for a year-end window, and the German `forth.py` generates its `cv-season` with it from its table's dates; zForth's true is −1, so the word turns the flag into 1 or 0 before storing it.
- **A date table** (Tide Harbour's `th-krathongs`): compare `WALL_DAY` with each listed day number, generated from the Python table (`krathong_calendar.FESTIVAL_DAYS`, the days of its `Nights` window) so the two cannot drift.

A window with a time of day, or a movable window, needs the same care: generate the director from the Python model, and test the director in the real zForth VM against that model at every boundary instant (`boundary_instants`) and the second before it.

## Stateful exceptions

**Tide Harbour's krathongs launch one by one** (about every 1.2 s) once the night becomes eligible and drift for about 180 s, so the river fills gradually rather than all at once; this keeps state in director cells, a deliberate departure from T2 requested for the look. Whether the night is eligible is still a pure function of the date and clock; only the fill is stateful, and it resets to an empty river whenever the effect is off. A village that wants a gradual build-up takes this pattern (reference in `krathong_launch.py`, compared in the VM) and says in its plan that it departs from T2. Everything else in a seasonal event is a pure function.

## Verification

1. **Plain-Python tests** (the Linux container): every window's boundaries and the second before each, for at least three years; movable dates against a published table (Easter 2026 to 2040); a wrapping window across the year end; leap years; listed nights after midnight and outside the table; Seasonal events Off; each swap. [`test_season_calendar.py`](seasonal-events/test_season_calendar.py) is the pattern.
2. **The VM test:** the director against `timeline.py` at every boundary instant, as the German village's `verify_cuckoo_village_forth.py` does for its candles.
3. **Captures** (desktop engine with `WF_WALL_CLOCK`): each event from a start inside its window; a date jump into and out of it, both ways; Seasonal events Off inside the window; the worst overlapping day by night.
4. **The worst day on cast1:** all overlapping events at maximum settings, a sustained run, windows not one number.
5. **The cultural review** sees each event in the running engine before release.

## Pitfalls

- **A lunar festival approximated** by a fixed month or a "full moon in November" rule; list the dates.
- **A forecast presented as a confirmed date.** Mark it `forecast` and recheck.
- **Closed windows** ("to 23:59") leave the last second or minute out, or double-count a midnight; use half-open windows.
- **Day-of-year from `WALL_DAY mod 1461`** breaks in 2100; fine for now, but say so where it is used.
- **A night event keyed to the calendar date** switches off at midnight; key it to the evening's date.
- **An event that hides the plain village** (all marigolds gone in November) instead of adding to it.
- **Sacred or commemorative objects all year** (ofrendas) or as gag props.
- **Phase from seconds since midnight** for any animation in an event loses float precision; use seconds since the hour.

## Open items

- No Bavarian event and no Marigold Plaza event is built yet; the German candles, Tide Harbour's krathongs and the Yule Lads' Cove window shoe are built.
- Every candidate in the plans still needs its source read and the status updated.
- Tide Harbour's krathong dates after 2026 are forecasts; the list ends in 2029.
- Forth generators for timed, movable and table windows are not shared (each level writes its own); only the year-end day-of-year window is (`doy_window_forth`, used by the German village).
- The German village exposes a Seasonal events field that does nothing yet.

---

Provenance: the HOWTO's "Seasonal events" and its settings table; the German village plan (`docs/plans/2026-11-21-cuckoo-village.md`, "Christmas candles", "Seasonal events (Bavaria mode)", "Level settings") and its `timeline.py`, `forth.py` and `catalogue_entries.py`; the Tide Harbour Loy Krathong plan (`docs/plans/2026-11-24-tide-harbour-loy-krathong.md`) and its `krathong_calendar.py`, `krathong_launch.py`, `forth.py` and settings `.oas`; the Marigold Plaza plan's seasonal table and decisions (`docs/plans/2026-12-12-mexican-cuckoo-village.md`); the Yule Lads' Cove plan's settings section; the engine's `wallclock.hp`.
