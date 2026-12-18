# The German village and Tide Harbour on the shared season calendar

**Status:** built 2026‑12‑18. TODO item: "Move the German village and Tide Harbour onto the shared season calendar, and write Marigold Plaza's events in its form." Will, the same day: "finish german village".

The standard is [Seasonal events](../howto/cuckoo-clock-village/seasonal-events.md); its module is [`season_calendar.py`](../howto/cuckoo-clock-village/seasonal-events/season_calendar.py), with the example tables in [`event_tables.py`](../howto/cuckoo-clock-village/seasonal-events/event_tables.py) ([README](../howto/cuckoo-clock-village/seasonal-events/README.md)). Its tests already prove that it reproduces the German Christmas season (Python and the `cv-season` Forth, every day from 2000 to 2099) and Tide Harbour's krathong calendar. This plan makes the two levels call it, so the date logic lives in one place, and proves that neither level changed.

## What calls the module

| Village | File | Calls | Stays local, and why |
|---|---|---|---|
| German village (Cuckoo Village) | `timeline.py` | `SEASONAL_EVENTS`, the village's own table in the module's form (one row, the Christmas candles, a `design choice` on cell 214); `christmas_season(day)` is that row's `Annual` window | the "Candles all year" switch (a setting, not an event) |
| | `forth.py` | `season_words()`, `cv-season`, is `doy_window_forth('cv', start, end)` of that row's window, so the Python and the Forth read one pair of dates | the candles' and flames' words |
| Tide Harbour | `krathong_calendar.py` | `EVENTS`, its own table (2026 `source read`, 2027 to 2029 `forecast`); `NIGHTS`, one `Nights` window of every listed date; `FESTIVAL_DATES` and `FESTIVAL_DAYS` come from it; `festival_night` takes the evening's date from `evening_day` | the solar altitude that says it is night (the module takes `is_night` from the caller), and the Time of day preview, where a chosen moment's dark belongs to today's evening, not yesterday's |

The example tables in `event_tables.py` stay as they are: they are the template's examples, and the module's tests still compare them with what the levels ship, so the two cannot drift apart silently.

**Rejected:** making `event_tables.py` import the levels' tables. The README says a level copies the form, not the rows; an example table that imports a level would make the template depend on a level's directory.

## Marigold Plaza's events, in the module's form

Written in its plan, [Seasonal events](2026-12-12-mexican-cuckoo-village.md#settings), as the module's table (Event, Window as a half-open local date, What the village shows, Source, Status, Cells) and as the `Event` rows its `timeline.py` will take. Every row stays **candidate, unverified**: no source has been read for this work.

## Proof that nothing changed

Each level is rebuilt in the Blender container (`bash wflevels/<level>/build.sh`) before and after the change, and the `.lev`, the `.iff` and the `-standalone.iff` compared by SHA-256, as in the [day-night adoption](2026-12-18-day-night-module-adoption.md#proof-that-nothing-changed). The Dutch village is rebuilt too, because its director uses words from the German `forth.py`.

`bash wflevels/<level>/build.sh` on the unchanged tree (before) and on the finished tree (after); the German and Dutch hashes are also those the day-night adoption recorded, so the builds are still deterministic:

| Output | Before (SHA-256, first 16) | After | |
|---|---|---|---|
| `wflevels/cuckoo_village/cuckoo_village.lev` | `12fa0985b1b2fb71` | `12fa0985b1b2fb71` | identical |
| `wflevels/cuckoo_village.iff` | `53d9ba00da61b18d` | `53d9ba00da61b18d` | identical |
| `wflevels/cuckoo_village-standalone.iff` | `6eec8bad214d8ef8` | `6eec8bad214d8ef8` | identical |
| `wflevels/tide_harbour/tide_harbour.lev` | `d5f52461c35268cb` | `d5f52461c35268cb` | identical |
| `wflevels/tide_harbour.iff` | `99f892b6ce8b0f2f` | `99f892b6ce8b0f2f` | identical |
| `wflevels/tide_harbour-standalone.iff` | `84dd04f29422b509` | `84dd04f29422b509` | identical |
| `wflevels/dutch_cuckoo_village/dutch_cuckoo_village.lev` | `5500065d8e971dcf` | `5500065d8e971dcf` | identical |
| `wflevels/dutch_cuckoo_village.iff` | `7889758537f6c11c` | `7889758537f6c11c` | identical |
| `wflevels/dutch_cuckoo_village-standalone.iff` | `635a5a0c2983b171` | `635a5a0c2983b171` | identical |

## Verification

1. `scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/seasonal-events/test_season_calendar.py tests/test_tide_harbour_krathong_calendar.py tests/test_cuckoo_village_forth.py tests/test_cuckoo_village_candles.py tests/test_cuckoo_village_daynight.py`

    ```
    .................................                                        [100%]
    33 passed in 168.60s (0:02:48)
    ```
    PASS. Before the test was changed, `test_the_forth_generator_emits_the_german_villages_vm_tested_season_word` failed (1 failed, 32 passed), as it should: it looked for the Forth lines as literals in `forth.py`, which now generates them. It now pins `forth.season_words()` to the module's output and to the four literal lines, so a module change that would change the level fails here; the real-VM test (`tests/verify_cuckoo_village_forth.py`, run by `test_cuckoo_village_forth.py`) checks what the word does.

2. Rebuild the German village, Tide Harbour and the Dutch village before and after; the nine SHA-256 identical.

    ```
    diff <(awk '{print $1}' hashes-before.txt) <(awk '{print $1}' hashes-after1.txt) && echo ALL-NINE-IDENTICAL
    ALL-NINE-IDENTICAL
    ```
    PASS (the table above).

### Checklist

- [x] Tests: step 1.
- [x] Baseline failures: none before the change.
- [x] Generated files: the rebuilt `.lev` and `.iff` files are not committed (identical to the build before the change; they differ from the committed ones, the open TODO item on committed Clocks levels).
- [x] Real target: both levels rebuilt byte-identical; no engine or device run needed, as nothing the engine loads changed.
- [x] Evidence: hashes above; `~/tmp/german-village-finish/hashes-{before,after1}.txt`.
- [x] Shared state restored: the shared checkout untouched; the worktree's level outputs restored to the committed versions.
- [x] Docs: the seasonal sub-HOWTO and its README, the main HOWTO's resource row, the German README, Marigold Plaza's plan.
- [x] TODO: moved to Done.
- [x] Commits: on `2026-new-level`.
- [x] Cleanup: the worktree is removed when the German sky item lands too.

**Not verified:** any source of a candidate event (none read; every candidate stays `candidate, unverified`).
