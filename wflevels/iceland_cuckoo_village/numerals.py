"""The dial's hour labels in the three styles of the Numerals setting: runes (the default), Roman and Arabic.

Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md, "Numerals". Runes and Arabic have two rings of twelve,
00-11 before noon and 12-23 after. Roman has one I-XII ring at every hour; only one style is drawn at a time.

- **Runes**: the 24 runes of the older futhark in the Kylver stone's order (Gotland, c. 400), counted as the runic
  calendars count: the n-th rune of the row is the number n (Ole Worm, Runir, 1636, documented the younger row's 16
  runes as the numbers 1-16 of the golden-number calendars). Hour n is the n-th rune for 1-23, and 00 is the 24th
  rune, as XXIV is in Roman. There is no historic rune numeral system for clock hours: this is a design choice.
- **Roman**: one I–XII ring, the same at every hour.
- **Arabic**: 00-11 and 12-23 in seven-segment digits (scene.digits), the labels the level shipped with.

Runes and Roman are drawn as flat strokes: straight lines, as runes were carved, so no font is embedded. The labels,
glyphs, sizes and fit are the shared dial module's (docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py,
which was extracted from this file); this module names them for the level and keeps its Numerals setting's default.

    python3 numerals.py      prints the rune mapping and Roman ring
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

# Shared dimensions and public geometry helpers; Roman uses the 12-hour ring.
SCALE, FIT_MARGIN = DN.SCALE, DN.FIT_MARGIN
SIZES = DN.LABEL_SIZES
labels, strokes, width, quad = DN.labels, DN.strokes, DN.width, DN.quad
label_boxes, label_fit, ring_cells = DN.label_boxes, DN.label_fit, DN.ring_cells


if __name__ == '__main__':
    print('hour  rune  name')
    for hour in range(24):
        print(f'{hour:02d}    {DN.hour_label("runes", hour)}     {RUNE_NAMES[(hour - 1) % 24]}')
    print('roman:', ' '.join(labels('roman')))
