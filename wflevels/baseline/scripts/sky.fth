\ The sky (docs/plans/2026-12-16-mesh-mattes.md, step 8): the villages' recipe on three Mesh mattes.
\ base-tod (generated before this file) is the Time of day setting: 0 Local, 1 Dawn, 2 Day, 3 Dusk, 4 Night.
\ Daylight d rises over 05:30-06:30 and falls over 17:30-18:30; warmth w = 4 d (1 - d) peaks half way through.
\ Day takes opacity d, Warm 0.45 w; each layer is drawn only while it shows (night while d < .999).
: base-sm 0 max 1 min dup dup * swap 2 * 3 swap - * ;
: base-clock-sod INDEXOF_WALL_HOUR read-mailbox 3600 * INDEXOF_WALL_MINUTE read-mailbox 60 * + INDEXOF_WALL_SECOND read-mailbox + ;
: base-look-sod base-tod dup 0 = if drop base-clock-sod else dup 1 = if drop 22500 else dup 2 = if drop 43200
  else 3 = if 65160 else 82800 then then then then ;
: base-sky
  base-look-sod dup 19800 - 3600 / base-sm swap 63000 - 3600 / base-sm 1 swap - *
  dup 3051 base-skyday write-actor-mailbox
  dup .999 < if 1 else 0 then base-sky-night write-mailbox
  dup .001 > if 1 else 0 then base-sky-day write-mailbox
  dup 1 swap - * 4 *
  dup .45 * 3051 base-skywarm write-actor-mailbox
  .005 > if 1 else 0 then base-sky-warm write-mailbox ;
