"""The clock dial of a cuckoo clock village: hour labels, which half of the day, hands, legibility, compositing.

The standard is docs/howto/cuckoo-clock-village/numerals-and-dial.md. Plain Python; Pillow only for the compositing
helpers. Nothing here needs bpy: a generator turns the strokes and boxes into faces with its own mesh helper.

Labels (`labels`, `hour_label`, `label_boxes`, `label_fit`, `tallest`, `LABEL_SIZES`). Three styles, `STYLES`:
- `roman`: I-XII (`ROMAN_12`), one ring, the same all day. Roman is I-XII only (Will, 2026-12-13): there is no
  24-hour Roman style.
- `runes` and `arabic`: 24-hour, two rings of twelve. The label at dial position i (0 at the top, clockwise) is hour i
  on the early ring (00-11) and hour i + 12 on the late ring (12-23); one ring is drawn at a time, switched at 00:00
  and 12:00 (`ring_cells`).

Which half of the day (D6). Every dial, whatever its labels, carries a day/night cue that switches at 06:00 and
18:00 (`aperture`), plus a lit face after dusk (`face_lit`, readability only). A 24-hour ring is not the cue (whether
a readable Arabic one is, is open with Will: `ARABIC_24H_IS_A_CUE`) and a lit face alone is not one:
`require_cue(style, cue)` fails loud for both, so a plan cannot forget the cue.

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/numerals-and-dial')
    import dial_numerals as DN
    DN.labels('runes', late=False)        # the twelve labels of the 00-11 ring
    DN.labels('roman')                    # XII, I ... XI
    DN.label_fit('roman', DN.LABEL_SIZES['roman'], tick_r=2.43, boss_r=0.1)   # None when every label fits
    DN.require_cue('runes', DN.aperture)  # raises unless the cue tells 10:08 from 22:08 and switches at 06 and 18

Legacy (the block at the end of this file). Yule Lads' Cove's current level ships a 24-hour Roman ring (XXIV for
00, XIII ... XXIII) as Numerals value 1, named 'roman'. Its numerals.py re-exports this module's `STYLES`, `SIZES`,
`roman`, `label`, `ring`, `boxes` and `fit` by those names, and its scene, timeline, director, capture and tests key
the 24-hour Roman ring on the string 'roman' (actor names, cells 289 and 290, the radio text "Runes|Roman|Arabic").
Renaming that style would change the level, which another session is revising, so the shim is the old functions
under their old names, keeping 'roman' as `LEGACY_ROMAN_24` there and only there; the public functions above use
new names. The shim is removed when Yule Lads' Cove moves to I-XII with the cue (TODO.md, "Dial standard: Roman is
I-XII only, and every dial carries an AM/PM cue").

    python3 dial_numerals.py              prints every style's rings and the rune table
"""
from __future__ import annotations

import math

# --- labels -------------------------------------------------------------------------------------------------------

# The style names, in the order of a Numerals radio field (Yule Lads' Cove's values 0, 1, 2, Runes the default; a test
# there pins the order). In the public functions 'roman' is I-XII; in the legacy shim at the end it is Yule Lads'
# Cove's 24-hour ring.
STYLES = ('runes', 'roman', 'arabic')
ONE_RING = ('roman',)                    # styles with one ring, the same all day; the rest have an early and a late

# The Kylver stone row (Elder Futhark): rune n of the row stands for the number n, as on runic calendars.
RUNES = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ'
RUNE_NAMES = ('fehu', 'uruz', 'thurisaz', 'ansuz', 'raido', 'kaunan', 'gebo', 'wunjo', 'hagalaz', 'naudiz', 'isaz',
              'jera', 'eihwaz', 'perth', 'algiz', 'sowilo', 'tiwaz', 'berkanan', 'ehwaz', 'mannaz', 'laguz', 'ingwaz',
              'dagaz', 'othala')
assert len(RUNES) == len(RUNE_NAMES) == 24

# A 12-hour Roman dial, position 0 (top) first. Clock faces conventionally write IIII for four; the villages so far
# use IV, so this does too.
ROMAN_12 = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')


def hour_label(style, hour):
    """The label for hour 0-23: Roman I-XII (hour mod 12, XII for 00 and 12), runes (hour n is the n-th rune, 00 the
    24th) or Arabic (two digits, 00-23)."""
    assert 0 <= hour < 24, hour
    if style == 'roman':
        return ROMAN_12[hour % 12]
    if style == 'runes':
        return RUNES[(hour - 1) % 24]
    if style == 'arabic':
        return f'{hour:02d}'
    raise ValueError(f'{style!r}: no such style (Roman is I-XII only; there is no 24-hour Roman)')


def labels(style, late=False):
    """The twelve labels of a ring, dial position 0 (top) first. Roman: I-XII, the same ring all day (`late` changes
    nothing). Runes and Arabic: the 00-11 ring (early) or the 12-23 ring (late)."""
    if style in ONE_RING:
        late = False
    return [hour_label(style, i + (12 if late else 0)) for i in range(12)]


def rings(style):
    """The distinct rings a style draws: one for Roman, the early and the late ring for a 24-hour style."""
    return [labels(style, False)] if style in ONE_RING else [labels(style, False), labels(style, True)]


def position_angle(i, reverse=False):
    """Dial position i's angle from twelve, in revolutions, clockwise (negative on a reversed dial, the German
    village's Bavaria mode)."""
    return (-1.0 if reverse else 1.0) * i / 12.0


# --- strokes: runes and Roman letters as flat straight strokes, no font ------------------------------------------

def _staff(x):
    return ((x, -0.5), (x, 0.5))


# Strokes of each glyph: ((x0, z0), (x1, z1)) in a box one unit tall, centred on its origin, x right and z up.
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
    # Roman letters: plain strokes with no serifs (a serif closes the gap between neighbouring I's at dial size);
    # V and X a little condensed, as on clock faces
    'I': [_staff(0.0)],
    'V': [((-0.21, 0.5), (0.0, -0.5)), ((0.0, -0.5), (0.21, 0.5))],
    'X': [((-0.21, 0.5), (0.21, -0.5)), ((0.21, 0.5), (-0.21, -0.5))],
}
assert set(RUNES) <= set(GLYPHS)

# Sizes on Yule Lads' Cove's dial: its original 1.95 m dial, enlarged with its labels by SCALE (radius 2.83 m, minute
# ticks at 0.86 of it, a 0.1 m boss). Label height h and radius r are metres; stroke width t and letter gap are
# fractions of h. A new dial re-derives them with label_fit() and tallest(). Arabic is seven-segment digits
# (seven_segment_boxes), sized by its level, so it has no entry here.
SCALE = 1.45
RUNES_SIZE = dict(h=0.54 * SCALE, t=0.13, gap=0.0, r=1.25 * SCALE)
# Roman I-XII: near the tallest that fits (0.615 m at this radius; VII against VIII binds), at a radius in the middle
# of the range where 0.58 m fits (1.70 to 1.90 m). The overall tallest is 0.635 m at r 1.85.
ROMAN_12_SIZE = dict(h=0.58, t=0.16, gap=0.10, r=1.80)
LABEL_SIZES = {'runes': RUNES_SIZE, 'roman': ROMAN_12_SIZE}
FIT_MARGIN = 0.04


def _extent(ch):
    xs = [x for stroke in GLYPHS[ch] for x, _ in stroke]
    return min(xs), max(xs)


def width(text, t, gap):
    """A stroked label's width in units of its height."""
    return sum(_extent(ch)[1] - _extent(ch)[0] + t for ch in text) + gap * (len(text) - 1)


def strokes(text, h, t, gap):
    """The strokes of a label h tall centred on (0, 0): ((x0, z0), (x1, z1)) in metres. Letters sit side by side by
    their drawn width (stroke included) with `gap` (a fraction of h) between them."""
    widths = [(_extent(ch)[1] - _extent(ch)[0] + t) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    out, x = [], -total / 2
    for ch, w in zip(text, widths):
        lo = _extent(ch)[0]
        dx = x + t / 2 - lo
        out += [((h * (x0 + dx), h * z0), (h * (x1 + dx), h * z1)) for (x0, z0), (x1, z1) in GLYPHS[ch]]
        x += w + gap
    return out


def quad(p, q, w):
    """The four corners (x, z) of a stroke from p to q, w wide, counter-clockwise seen from -y."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dz)
    nx, nz = -dz / n * w / 2, dx / n * w / 2
    return [(p[0] - nx, p[1] - nz), (q[0] - nx, q[1] - nz), (q[0] + nx, q[1] + nz), (p[0] + nx, p[1] + nz)]


# --- seven-segment digits (the Arabic rings of the German village and Yule Lads' Cove) ---------------------------

SEVEN = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgecd', '7': 'abc',
         '8': 'abcdefg', '9': 'abfgcd'}


def seven_segment_boxes(text, h):
    """Upright seven-segment digits h tall, centred on (0, 0): one (x0, z0, x1, z1) box per lit segment, in metres.
    Each digit is h / 2 wide, segments 0.14 h thick, digits w + 1.8 t apart (Yule Lads' Cove's scene.digits)."""
    w, t = h * 0.5, h * 0.14
    seg = {'a': ((-w / 2, h / 2), (w / 2, h / 2)), 'b': ((w / 2, h / 2), (w / 2, 0)), 'c': ((w / 2, 0), (w / 2, -h / 2)),
           'd': ((-w / 2, -h / 2), (w / 2, -h / 2)), 'e': ((-w / 2, 0), (-w / 2, -h / 2)),
           'f': ((-w / 2, h / 2), (-w / 2, 0)), 'g': ((-w / 2, 0), (w / 2, 0))}
    gap = w + t * 1.8
    out = []
    for j, ch in enumerate(text):
        x = (j - (len(text) - 1) / 2) * gap
        for s in SEVEN[ch]:
            (x1, z1), (x2, z2) = seg[s]
            out.append((x + min(x1, x2) - t / 2, min(z1, z2) - t / 2, x + max(x1, x2) + t / 2, max(z1, z2) + t / 2))
    return out


def seven_segment_width(text, h):
    """The drawn width of a seven-segment label h tall, in metres."""
    b = seven_segment_boxes(text, h)
    return max(x1 for _, _, x1, _ in b) - min(x0 for x0, _, _, _ in b)


# --- fitting a ring on the dial ---------------------------------------------------------------------------------

def _ring_boxes(texts, size, reverse=False):
    out = []
    for i, text in enumerate(texts):
        a = (-1 if reverse else 1) * math.tau * i / 12        # Yule Lads' Cove's exact arithmetic
        cx, cz = size['r'] * math.sin(a), size['r'] * math.cos(a)
        w = width(text, size['t'], size['gap']) * size['h']
        out.append((cx - w / 2, cz - size['h'] / 2, cx + w / 2, cz + size['h'] / 2))
    return out


def _rings_fit(style, named_rings, size, tick_r, boss_r, margin):
    for name, texts in named_rings:
        b = _ring_boxes(texts, size)
        for i, (x0, z0, x1, z1) in enumerate(b):
            far = max(math.hypot(x, z) for x in (x0, x1) for z in (z0, z1))
            if far > tick_r - margin:
                return f'{style} {name} {texts[i]}: reaches r {far:.3f}'
            near = math.hypot(max(x0, min(0.0, x1)), max(z0, min(0.0, z1)))
            if near < boss_r + margin:
                return f'{style} {texts[i]}: inside the boss'
            for j in range(i + 1, 12):
                u0, w0, u1, w1 = b[j]
                if x0 < u1 + margin and u0 < x1 + margin and z0 < w1 + margin and w0 < z1 + margin:
                    return f'{style} {texts[i]} touches {texts[j]}'
    return None


def label_boxes(style, late, size, reverse=False):
    """Each stroked label's bounding box on the dial face (x0, z0, x1, z1), relative to the dial's centre."""
    return _ring_boxes(labels(style, late), size, reverse)


def label_fit(style, size, tick_r, boss_r, margin=FIT_MARGIN):
    """None when every label of every ring the style draws (`rings`) stays `margin` clear of its neighbours, inside
    the minute ticks (tick_r) and outside the hands' boss (boss_r); else a sentence saying what fails."""
    named = list(zip(('early', 'late'), rings(style))) if style not in ONE_RING else [('ring', labels(style))]
    return _rings_fit(style, named, size, tick_r, boss_r, margin)


def tallest(style, size, tick_r, boss_r, margin=FIT_MARGIN, step=0.005):
    """The tallest label height that still fits (`label_fit`) at the size's radius, stroke and gap (None if none
    does)."""
    h, best = step, None
    while h < tick_r:
        if label_fit(style, dict(size, h=h), tick_r, boss_r, margin) is None:
            best = h
        h += step
    return best


# --- which half of the day, and the hands ------------------------------------------------------------------------

def ring_cells(hour, numerals, cells):
    """The visibility cells of the label rings: {cell: 0 or 1}. `cells` maps each style to its (early, late) cells,
    or to one cell for a one-ring style (Roman I-XII); `numerals` is the Numerals setting's index into STYLES. Only the
    chosen style shows, and of a two-ring style only this half's ring. (Yule Lads' Cove's legacy 24-hour Roman passes
    two cells for 'roman' and switches like any 24-hour style.)"""
    out = {}
    for k, style in enumerate(STYLES):
        if style not in cells:
            continue
        if isinstance(cells[style], int):
            out[cells[style]] = 1 if numerals == k else 0
            continue
        early, late = cells[style]
        out[early] = 1 if numerals == k and hour < 12 else 0
        out[late] = 1 if numerals == k and hour >= 12 else 0
    return out


def aperture(hour, minute=0):
    """The day-night aperture every dial carries: 'sun' from 06:00 to 17:59, 'moon' from 18:00 to 05:59. `minute` is
    accepted, and ignored, so it can be passed to `require_cue` and `unambiguous` as cue(hour, minute)."""
    return 'sun' if 6 <= hour < 18 else 'moon'


def face_lit(hour, minute=0, dusk=(17, 30), dawn=(6, 30)):
    """Whether a dial's face is lit: from the start of dusk to the end of dawn (the HOWTO's 17:30 and 06:30). Helps
    reading at night; it is not the day/night cue."""
    m = hour * 60 + minute
    return m >= dusk[0] * 60 + dusk[1] or m < dawn[0] * 60 + dawn[1]


def unambiguous(cue):
    """True when cue(hour, minute) differs between every reading and the same reading twelve hours later, so the
    dial says which half of the day it is (HOWTO D6)."""
    return all(cue(h, m) != cue(h + 12, m) for h in range(12) for m in range(60))


CUE_SWITCH = (6, 18)    # the hours the day/night cue switches at (D6)

# Whether a readable 24-hour Arabic ring (00-23) counts as the day/night cue on its own. D6 (2026-12-13) says no: a
# 24-hour ring is never the cue. Will's words ("no one can read runes, so it does need day/night indicator") may allow
# readable digits; the question is open with him. Flipping this is the whole change (its test covers both values).
ARABIC_24H_IS_A_CUE = False


def require_cue(style, cue):
    """Fail loud (ValueError) unless a dial in `style` carries a day/night cue (HOWTO D6): a function cue(hour,
    minute), hour 0-23, that is `unambiguous` and switches at 06:00 and 18:00, such as `aperture`. The labels are
    not the cue: `cue=None` fails for runes and Roman I-XII, and for Arabic unless ARABIC_24H_IS_A_CUE; passing the
    24-hour ring's own switch (00:00 and 12:00) as the cue fails too. A lit face alone fails `unambiguous`."""
    if style == LEGACY_ROMAN_24:
        raise ValueError(f'{style}: there is no 24-hour Roman style; Roman is I-XII only')
    if style not in STYLES:
        raise ValueError(f'{style!r}: no such style')
    if cue is None:
        if style == 'arabic' and ARABIC_24H_IS_A_CUE:
            return
        raise ValueError(f'{style}: the labels are not the day/night cue; add one (the aperture), D6')
    if not unambiguous(cue):
        raise ValueError(f'{style}: the cue reads the same at some time and twelve hours later (a lit face alone does)')
    for h in CUE_SWITCH:
        if cue(h - 1, 59) == cue(h, 0):
            raise ValueError(f'{style}: the cue does not switch at {h:02d}:00 (a 24-hour ring switches at 00:00 and '
                             f'12:00 and is never the cue)')


def hand_revs(hour, minute, second, sign=1):
    """(hour hand, minute hand) in revolutions clockwise from twelve, continuous: the minute hand moves every
    second and the hour hand every second too. `sign` -1 turns them anti-clockwise (a reversed dial)."""
    return (sign * ((hour % 12) + minute / 60 + second / 3600) / 12, sign * (minute + second / 60) / 60)


# --- legibility ------------------------------------------------------------------------------------------------

VERT_FOV_DEG = 60.0     # the engine draws every view at 60 degrees vertical (village_layout_checks.py)


def label_pixels(h, eye, at, picture_h=1080, vfov_deg=VERT_FOV_DEG):
    """An estimate of a label h metres tall at `at`, seen from `eye`, in pixels of a picture `picture_h` tall: a
    pinhole camera facing the label square on. Check the result in a capture; it ignores tilt and perspective."""
    d = math.dist(eye, at)
    return h / (2 * d * math.tan(math.radians(vfov_deg / 2))) * picture_h


# --- compositing numerals onto a generated dial texture -------------------------------------------------------

INK = (29, 26, 34)      # deep blue-black: never pure (0, 0, 0), which the cook turns into the transparent key


def dial_circle(im, threshold=24):
    """Centre (x, y) and radius in pixels of a dial painted on a near-black ground: the bounding box of every
    pixel brighter than `threshold`."""
    g = im.convert('L').point(lambda v: 255 if v > threshold else 0)
    x0, y0, x1, y1 = g.getbbox()
    return (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) / 2


def compose_numerals(im, labels, font_path, radius=0.58, size=0.15, ink=INK, reverse=False):
    """Draw twelve labels upright on a ring of `radius` × the dial's radius, each `size` × the radius tall, in a
    TrueType font, and return (image, (cx, cy, r)). Image generators misdraw numerals; this draws them by script.
    `labels` is position 0 (top) first; `reverse` lays them anti-clockwise."""
    from PIL import ImageDraw, ImageFont
    im = im.convert('RGB')
    cx, cy, r = dial_circle(im)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(font_path, int(r * size))
    for k, text in enumerate(labels):
        a = (-1 if reverse else 1) * math.radians(k * 30)     # Marigold Plaza's compose_dial.py arithmetic
        d.text((cx + math.sin(a) * r * radius, cy - math.cos(a) * r * radius), text, font=font, fill=ink, anchor='mm')
    return im, (cx, cy, r)


# --- legacy: Yule Lads' Cove's 24-hour Roman ring --------------------------------------------------------------
# Kept ONLY so Yule Lads' Cove's current build (which re-exports these names in its numerals.py) and its pinned
# STYLES order keep rebuilding byte-identical. Not part of the standard: no new dial uses any name below. Removed when
# Yule Lads' Cove moves to Roman I-XII with the day/night cue (TODO.md, "Dial standard: Roman is I-XII only, and every
# dial carries an AM/PM cue"). In these functions the style 'roman' means LEGACY_ROMAN_24.

LEGACY_ROMAN_24 = 'roman24'      # the public functions refuse it; the legacy ones below call it 'roman'
SIZES = {'runes': RUNES_SIZE,    # Yule Lads' Cove's sizes; 'roman' is its 24-hour ring (tallest 0.32 m on 1.95 m)
         'roman': dict(h=0.31 * SCALE, t=0.16, gap=0.10, r=1.30 * SCALE)}


def roman(n):
    """Legacy: 1 <= n <= 24 in additive-subtractive Roman numerals (IV, IX, XIV, XIX, XXIV)."""
    assert 1 <= n <= 24, n
    out = 'X' * (n // 10)
    n %= 10
    return out + ('IX' if n == 9 else 'V' + 'I' * (n - 5) if n >= 5 else 'IV' if n == 4 else 'I' * n)


def label(style, hour):
    """Legacy: the 24-hour label for hour 0-23, where 'roman' is Yule Lads' Cove's 24-hour ring (XXIV for 00, as on
    Italian 24-hour dials); runes and Arabic as `hour_label`."""
    assert 0 <= hour < 24, hour
    if style == 'roman':
        return roman(hour or 24)
    return hour_label(style, hour)


def ring(style, late):
    """Legacy: the twelve labels of a 24-hour ring, dial position 0 (top) first: 00-11 (early) or 12-23 (late)."""
    return [label(style, i + (12 if late else 0)) for i in range(12)]


def boxes(style, late, size, reverse=False):
    """Legacy: `label_boxes` over `ring` ('roman' the 24-hour ring)."""
    return _ring_boxes(ring(style, late), size, reverse)


def fit(style, size, tick_r, boss_r, margin=FIT_MARGIN):
    """Legacy: `label_fit` over both of `ring`'s rings ('roman' the 24-hour ring)."""
    return _rings_fit(style, [('early', ring(style, False)), ('late', ring(style, True))], size, tick_r, boss_r, margin)


if __name__ == '__main__':
    for style in STYLES:
        print(f'{style:7s}', ' / '.join(' '.join(r) for r in rings(style)))
    print('legacy 24-hour Roman (Yule Lads\' Cove only):', ' '.join(ring('roman', False)), '/', ' '.join(ring('roman', True)))
    print('hour  rune  name')
    for hour in range(24):
        print(f'{hour:02d}    {hour_label("runes", hour)}     {RUNE_NAMES[(hour - 1) % 24]}')
