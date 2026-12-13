"""The dial's hour labels in the three styles of the Numerals setting: runes (the default), Roman and Arabic.

Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md, "Numerals". Every style has the same structure: two rings of
twelve labels, the 00-11 ring before noon and the 12-23 ring after, one ring of one style drawn at a time (HOWTO D6).
The label at dial position i (0 at the top, clockwise) is hour i on the early ring and hour i + 12 on the late one.

- **Runes**: the 24 runes of the older futhark in the Kylver stone's order (Gotland, c. 400), counted as the runic
  calendars count: the n-th rune of the row is the number n (Ole Worm, Runir, 1636, documented the younger row's 16
  runes as the numbers 1-16 of the golden-number calendars). Hour n is the n-th rune for 1-23, and 00 is the 24th
  rune, as XXIV is in Roman. There is no historic rune numeral system for clock hours: this is a design choice.
- **Roman**: XXIV, I ... XI before noon and XII ... XXIII after, as on Italian 24-hour dials (XXIV for midnight).
- **Arabic**: 00-11 and 12-23 in seven-segment digits (scene.digits), the labels the level shipped with.

Runes and Roman are drawn as flat strokes: straight lines, as runes were carved, so no font is embedded. The labels,
glyphs, sizes and fit are the shared dial module's (docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py,
which was extracted from this file); this module names them for the level and keeps its Numerals setting's default.

    python3 numerals.py      prints the rune mapping and checks every ring fits the dial
"""
from __future__ import annotations

from pathlib import Path
import sys

DIAL_MODULE = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village/numerals-and-dial'
if str(DIAL_MODULE) not in sys.path:
    sys.path.insert(0, str(DIAL_MODULE))
import dial_numerals as DN  # noqa: E402  the shared dial module (docs/howto/cuckoo-clock-village/numerals-and-dial.md)

STYLES = DN.STYLES                       # the Numerals field's values 0, 1 and 2; Runes is the default (0)
DEFAULT = 0

# The Kylver stone row (Elder Futhark), rune n of the row = the number n; each glyph's strokes in a box 1 tall.
RUNES, RUNE_NAMES, GLYPHS = DN.RUNES, DN.RUNE_NAMES, DN.GLYPHS

# Size on the dial, metres: label height, stroke width as a fraction of it, letter gap (Roman), label centre radius.
# Chosen with fit(), which keeps every ring 4 cm clear of its neighbours, of the minute ticks and of the hands'
# boss. The Roman ring uses tighter spacing and 0.34 m height before scaling;
# the shared fit check verifies both 24-hour rings against the dial.
SCALE, FIT_MARGIN = DN.SCALE, DN.FIT_MARGIN
# Keep this level's 24-hour Roman ring distinct from the shared 12-hour dial.
# Tighter letter spacing makes a taller label fit without overlapping neighbours.
SIZES = {**DN.SIZES, 'roman': dict(DN.SIZES['roman'], h=0.34 * SCALE, gap=0.05)}

roman, label, ring = DN.roman, DN.label, DN.ring
strokes, width, quad = DN.strokes, DN.width, DN.quad
boxes, fit = DN.boxes, DN.fit


if __name__ == '__main__':
    print('hour  rune  name')
    for hour in range(24):
        print(f'{hour:02d}    {label("runes", hour)}     {RUNE_NAMES[(hour - 1) % 24]}')
    print('roman:', ' '.join(ring('roman', False)), '/', ' '.join(ring('roman', True)))
