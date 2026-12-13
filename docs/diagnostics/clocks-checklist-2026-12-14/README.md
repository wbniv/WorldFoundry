# Minute Machine rollover follow-up

`minute-machine-rollover/` contains twelve real desktop-engine frames captured
with `scripts/check-minute-machine.py`. Each launch freezes the local wall clock
at the named time, steps eight engine frames, and saves a screenshot. These are
independent poses, so they verify the rendered card states at chosen times but
do not alone prove uninterrupted playback. The timestamps cover both
11:59:59.9 → 12:00:02 and 23:59:59.9 → 00:00:02.

The noon display changes from 11:59 to 12:00. The midnight display changes from
23:59 to 00:00. Intermediate cards are visible during the authored cascade;
both displays are settled at +1.6 seconds. The earlier 2026-12-13 boundary
capture at exactly midnight had a nearly black scene. This fresh capture shows
the full scene at 00:00:00 and thereafter, so that one older frame is not
reproduced by the current paused-and-stepped capture method.

`minute-machine-live/` records a single unpaused engine run with a real-time
wall-clock override beginning before midnight. The debug bridge watched the
wall-second mailbox. `capture.json` records the mailbox value when each
screenshot was requested and when it completed. Screenshot handling took
roughly 2–3 seconds in this debug session, so **filenames are requested
thresholds, not precise rendered-frame timestamps**. The first request at
00:00:00.12 shows a card in motion; subsequent frames show 00:00 as the same
process continues. The frozen-time frames above supply the precise states.
