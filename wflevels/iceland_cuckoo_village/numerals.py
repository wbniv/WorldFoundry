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

Runes and Roman are drawn here as flat strokes: straight lines, as runes were carved, so no font is embedded.
Each glyph is given in a box one unit tall, centred on its origin, x right and z up.

    python3 numerals.py      prints the rune mapping and checks every ring fits the dial
"""
from __future__ import annotations

import math

STYLES = ('runes', 'roman', 'arabic')    # the Numerals field's values 0, 1 and 2; Runes is the default (0)
DEFAULT = 0

# The Kylver stone row (Elder Futhark), rune n of the row = the number n.
RUNES = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ'
RUNE_NAMES = ('fehu', 'uruz', 'thurisaz', 'ansuz', 'raido', 'kaunan', 'gebo', 'wunjo', 'hagalaz', 'naudiz', 'isaz',
              'jera', 'eihwaz', 'perth', 'algiz', 'sowilo', 'tiwaz', 'berkanan', 'ehwaz', 'mannaz', 'laguz', 'ingwaz',
              'dagaz', 'othala')
assert len(RUNES) == len(RUNE_NAMES) == 24


def _staff(x):
    return ((x, -0.5), (x, 0.5))


# Strokes of each glyph: ((x0, z0), (x1, z1)) in a box 1 tall. Standard Elder Futhark forms, drawn full height
# (kaunan and ingwaz too, which some inscriptions cut smaller) so every rune fills the same label box.
GLYPHS = {
    'ᚠ': [_staff(-0.2), ((-0.2, -0.05), (0.2, 0.2)), ((-0.2, 0.25), (0.2, 0.5))],
    'ᚢ': [_staff(-0.2), ((-0.2, 0.5), (0.2, 0.15)), ((0.2, 0.15), (0.2, -0.5))],
    'ᚦ': [_staff(-0.2), ((-0.2, 0.28), (0.2, 0.0)), ((0.2, 0.0), (-0.2, -0.28))],
    'ᚨ': [_staff(-0.2), ((-0.2, 0.5), (0.2, 0.2)), ((-0.2, 0.2), (0.2, -0.1))],
    'ᚱ': [_staff(-0.2), ((-0.2, 0.5), (0.2, 0.25)), ((0.2, 0.25), (-0.2, 0.0)), ((-0.2, 0.0), (0.2, -0.5))],
    'ᚲ': [((0.2, 0.5), (-0.2, 0.0)), ((-0.2, 0.0), (0.2, -0.5))],
    'ᚷ': [((-0.25, 0.5), (0.25, -0.5)), ((0.25, 0.5), (-0.25, -0.5))],
    'ᚹ': [_staff(-0.2), ((-0.2, 0.5), (0.2, 0.25)), ((0.2, 0.25), (-0.2, 0.0))],
    'ᚺ': [_staff(-0.22), _staff(0.22), ((-0.22, 0.2), (0.22, -0.2))],
    'ᚾ': [_staff(0.0), ((-0.2, 0.2), (0.2, -0.2))],
    'ᛁ': [_staff(0.0)],
    'ᛃ': [((0.02, 0.45), (-0.22, 0.2)), ((-0.22, 0.2), (0.02, -0.05)), ((-0.02, 0.05), (0.22, -0.2)),
          ((0.22, -0.2), (-0.02, -0.45))],
    'ᛇ': [_staff(0.0), ((0.0, 0.5), (0.22, 0.28)), ((0.0, -0.5), (-0.22, -0.28))],
    'ᛈ': [_staff(-0.2), ((-0.2, 0.5), (0.05, 0.25)), ((0.05, 0.25), (0.2, 0.5)), ((-0.2, -0.5), (0.05, -0.25)),
          ((0.05, -0.25), (0.2, -0.5))],
    'ᛉ': [_staff(0.0), ((0.0, 0.05), (-0.25, 0.45)), ((0.0, 0.05), (0.25, 0.45))],
    'ᛊ': [((0.18, 0.5), (-0.18, 0.2)), ((-0.18, 0.2), (0.18, -0.2)), ((0.18, -0.2), (-0.18, -0.5))],
    'ᛏ': [_staff(0.0), ((-0.25, 0.25), (0.0, 0.5)), ((0.0, 0.5), (0.25, 0.25))],
    'ᛒ': [_staff(-0.2), ((-0.2, 0.5), (0.2, 0.25)), ((0.2, 0.25), (-0.2, 0.0)), ((-0.2, 0.0), (0.2, -0.25)),
          ((0.2, -0.25), (-0.2, -0.5))],
    'ᛖ': [_staff(-0.22), _staff(0.22), ((-0.22, 0.5), (0.0, 0.2)), ((0.0, 0.2), (0.22, 0.5))],
    'ᛗ': [_staff(-0.22), _staff(0.22), ((-0.22, 0.5), (0.22, 0.1)), ((0.22, 0.5), (-0.22, 0.1))],
    'ᛚ': [_staff(-0.15), ((-0.15, 0.5), (0.2, 0.2))],
    'ᛜ': [((0.0, 0.32), (0.24, 0.0)), ((0.24, 0.0), (0.0, -0.32)), ((0.0, -0.32), (-0.24, 0.0)),
          ((-0.24, 0.0), (0.0, 0.32))],
    'ᛞ': [_staff(-0.25), _staff(0.25), ((-0.25, 0.5), (0.25, -0.5)), ((0.25, 0.5), (-0.25, -0.5))],
    'ᛟ': [((0.0, 0.5), (0.24, 0.18)), ((0.0, 0.5), (-0.24, 0.18)), ((0.24, 0.18), (-0.22, -0.5)),
          ((-0.24, 0.18), (0.22, -0.5))],
    # Roman letters: plain strokes, no serifs (a serif closes the gap between neighbouring I's at this size), V and X
    # a little condensed as on clock faces, so XVIII still fits beside XVII at the foot of the dial
    'I': [_staff(0.0)],
    'V': [((-0.21, 0.5), (0.0, -0.5)), ((0.0, -0.5), (0.21, 0.5))],
    'X': [((-0.21, 0.5), (0.21, -0.5)), ((0.21, 0.5), (-0.21, -0.5))],
}
assert set(RUNES) <= set(GLYPHS)

# Size on the dial, metres: label height, stroke width as a fraction of it, letter gap (Roman), label centre radius.
# Chosen with fit() below, which keeps every ring 4 cm clear of its neighbours, of the minute ticks and of the hands'
# boss: near the tallest that fit (runes 0.58 m, Roman 0.32 m with these strokes), at a radius in the middle of the
# range that fits. Scale the reviewed layout with the larger dial for 720p viewing.
SCALE = 1.45
SIZES = {'runes': dict(h=0.54 * SCALE, t=0.13, gap=0.0, r=1.25 * SCALE),
         'roman': dict(h=0.31 * SCALE, t=0.16, gap=0.10, r=1.30 * SCALE)}
FIT_MARGIN = 0.04


def roman(n):
    """1 <= n <= 24 in additive-subtractive Roman numerals (IV, IX, XIV, XIX, XXIV)."""
    assert 1 <= n <= 24, n
    out = 'X' * (n // 10)
    n %= 10
    return out + ('IX' if n == 9 else 'V' + 'I' * (n - 5) if n >= 5 else 'IV' if n == 4 else 'I' * n)


def label(style, hour):
    """The label for hour 0-23 in a style."""
    assert 0 <= hour < 24, hour
    if style == 'runes':
        return RUNES[(hour - 1) % 24]          # hour n = the n-th rune; 00 = the 24th, as XXIV
    if style == 'roman':
        return roman(hour or 24)
    if style == 'arabic':
        return f'{hour:02d}'
    raise ValueError(style)


def ring(style, late):
    """The twelve labels of a ring, dial position 0 (top) first."""
    return [label(style, i + (12 if late else 0)) for i in range(12)]


def _extent(ch):
    xs = [x for stroke in GLYPHS[ch] for x, _ in stroke]
    return min(xs), max(xs)


def strokes(text, h, t, gap):
    """The strokes of a label h tall, centred on (0, 0): ((x0, z0), (x1, z1)) in metres. Letters are set side by
    side by their drawn width (stroke width included) with `gap` between them, as a fraction of h."""
    widths = [(_extent(ch)[1] - _extent(ch)[0] + t) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    out, x = [], -total / 2
    for ch, w in zip(text, widths):
        lo = _extent(ch)[0]
        dx = x + t / 2 - lo                   # the letter's left edge (stroke included) sits at x
        out += [((h * (x0 + dx), h * z0), (h * (x1 + dx), h * z1)) for (x0, z0), (x1, z1) in GLYPHS[ch]]
        x += w + gap
    return out


def width(text, t, gap):
    """The label's width in units of its height."""
    return sum(_extent(ch)[1] - _extent(ch)[0] + t for ch in text) + gap * (len(text) - 1)


def quad(p, q, w):
    """The four corners of a stroke from p to q, w wide, counter-clockwise seen from -y (Mesh.beam's order)."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dz)
    nx, nz = -dz / n * w / 2, dx / n * w / 2
    return [(p[0] - nx, p[1] - nz), (q[0] - nx, q[1] - nz), (q[0] + nx, q[1] + nz), (p[0] + nx, p[1] + nz)]


def boxes(style, late, size):
    """Each label's bounding box on the dial face (x0, z0, x1, z1), relative to the dial's centre."""
    out = []
    for i, text in enumerate(ring(style, late)):
        a = math.tau * i / 12
        cx, cz = size['r'] * math.sin(a), size['r'] * math.cos(a)
        w = width(text, size['t'], size['gap']) * size['h']
        out.append((cx - w / 2, cz - size['h'] / 2, cx + w / 2, cz + size['h'] / 2))
    return out


def fit(style, size, tick_r, boss_r, margin):
    """None when every label of both rings stays `margin` clear of its neighbours, inside the minute ticks (tick_r)
    and outside the hands' boss (boss_r); else what fails."""
    for late in (False, True):
        b = boxes(style, late, size)
        for i, (x0, z0, x1, z1) in enumerate(b):
            far = max(math.hypot(x, z) for x in (x0, x1) for z in (z0, z1))
            if far > tick_r - margin:
                return f'{style} {"late" if late else "early"} {ring(style, late)[i]}: reaches r {far:.3f}'
            near = math.hypot(max(x0, min(0.0, x1)), max(z0, min(0.0, z1)))
            if near < boss_r + margin:
                return f'{style} {ring(style, late)[i]}: inside the boss'
            for j in range(i + 1, 12):
                u0, w0, u1, w1 = b[j]
                if x0 < u1 + margin and u0 < x1 + margin and z0 < w1 + margin and w0 < z1 + margin:
                    return f'{style} {ring(style, late)[i]} touches {ring(style, late)[j]}'
    return None


if __name__ == '__main__':
    print('hour  rune  name')
    for hour in range(24):
        print(f'{hour:02d}    {label("runes", hour)}     {RUNE_NAMES[(hour - 1) % 24]}')
    print('roman:', ' '.join(ring('roman', False)), '/', ' '.join(ring('roman', True)))
