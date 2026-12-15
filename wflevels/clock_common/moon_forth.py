"""Level-side lunar phase director for the Advent sky actors."""

from moon_phase import MOON_PHASE_COUNT

# Proposed level mailboxes: 940..971 are the 32 phase visibility flags.
MOON_STARTED, MOON_DAY, MOON_HOUR, MOON_MINUTE, MOON_OFFSET, MOON_INDEX, MOON_NEXT, MOON_PHASE = range(920, 928)
MOON_VISIBILITY_BASE = 940
MOON_ILLUMINATION = 977


def definitions(nearest=False):
    """Forth words for an initially empty level mailbox state.

    nearest: show the shape nearest to the phase (moon_phase.nearest_index), at most half a step away; by default a
    shape is shown from its own phase on, up to a whole step late.
    """
    bindings = {
        'MOON_STARTED': MOON_STARTED, 'MOON_DAY': MOON_DAY,
        'MOON_HOUR': MOON_HOUR, 'MOON_MINUTE': MOON_MINUTE,
        'MOON_OFFSET': MOON_OFFSET, 'MOON_INDEX': MOON_INDEX,
        'MOON_NEXT': MOON_NEXT, 'MOON_PHASE': MOON_PHASE,
        'MOON_VISIBILITY_BASE': MOON_VISIBILITY_BASE, 'MOON_PHASE_COUNT': MOON_PHASE_COUNT,
        'MOON_ILLUMINATION': MOON_ILLUMINATION,
    }
    consts = '\n'.join(f': {name} {number} ;' for name, number in bindings.items())
    words = r'''
: moon@ read-mailbox ;
: moon! write-mailbox ;
: moon-day
  INDEXOF_WALL_DAY moon@
  INDEXOF_WALL_HOUR moon@ 24 / +
  INDEXOF_WALL_MINUTE moon@ 1440 / +
  INDEXOF_WALL_UTC_OFFSET moon@ 1440 / - .5 - ;
: moon-frac dup floor - dup 1 >= if 1 - then ;
: moon-longitude
  218.316 moon-day 13.176396 * +
  moon-day 13.064993 * 134.963 + 360 / sin-rev 6.289 * + ;
: sun-longitude
  280.460 moon-day .9856474 * +
  moon-day .9856003 * 357.528 + 360 / sin-rev 1.915 * + ;
: moon-calculate
  moon-longitude sun-longitude - 360 / moon-frac dup MOON_PHASE moon!
  dup cos-rev 1 swap - .5 * MOON_ILLUMINATION moon!
  MOON_PHASE_COUNT * {INDEX} MOON_NEXT moon! ;
: moon-initialize
  MOON_PHASE_COUNT 0 do
    i MOON_NEXT moon@ = if 1 else 0 then
    MOON_VISIBILITY_BASE i + moon!
  loop
  MOON_NEXT moon@ MOON_INDEX moon!
  1 MOON_STARTED moon! ;
: moon-select
  MOON_NEXT moon@ MOON_INDEX moon@ = not if
    0 MOON_VISIBILITY_BASE MOON_INDEX moon@ + moon!
    1 MOON_VISIBILITY_BASE MOON_NEXT moon@ + moon!
    MOON_NEXT moon@ MOON_INDEX moon!
  then ;
: moon-clock-changed
  INDEXOF_WALL_DAY moon@ MOON_DAY moon@ = not
  INDEXOF_WALL_HOUR moon@ MOON_HOUR moon@ = not |
  INDEXOF_WALL_MINUTE moon@ MOON_MINUTE moon@ = not |
  INDEXOF_WALL_UTC_OFFSET moon@ MOON_OFFSET moon@ = not | ;
: moon-remember-clock
  INDEXOF_WALL_DAY moon@ MOON_DAY moon!
  INDEXOF_WALL_HOUR moon@ MOON_HOUR moon!
  INDEXOF_WALL_MINUTE moon@ MOON_MINUTE moon!
  INDEXOF_WALL_UTC_OFFSET moon@ MOON_OFFSET moon! ;
: moon-tick
  MOON_STARTED moon@ 0 = moon-clock-changed | if
    moon-remember-clock moon-calculate
    MOON_STARTED moon@ 0 = if moon-initialize else moon-select then
  then ;
'''
    return consts + words.replace('{INDEX}', '.5 + floor dup MOON_PHASE_COUNT = if drop 0 then' if nearest else 'floor')
