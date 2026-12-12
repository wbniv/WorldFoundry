"""The clock dial of a cuckoo clock village: hour labels, which half of the day, hands, legibility, compositing.

The standard is docs/howto/cuckoo-clock-village/numerals-and-dial.md. Plain Python; Pillow only for the compositing
helpers. Nothing here needs bpy: a generator turns the strokes and boxes into faces with its own mesh helper.

Labels. Every 24-hour style has two rings of twelve: the label at dial position i (0 at the top, clockwise) is hour i
on the early ring (00-11) and hour i + 12 on the late ring (12-23). One ring is drawn at a time; the director
switches them at 00:00 and 12:00 (`ring_cells`). A 12-hour Roman dial (`ROMAN_12`) instead needs a day-night cue
(`aperture`, `face_lit`).

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/numerals-and-dial')
    import dial_numerals as DN
    DN.ring('runes', late=False)          # the twelve labels of the 00-11 ring
    DN.fit('roman', DN.SIZES['roman'], tick_r=1.75, boss_r=0.25)   # None when every label fits

    python3 dial_numerals.py              prints every style's two rings and the rune table
"""
from __future__ import annotations

import math

# --- labels -------------------------------------------------------------------------------------------------------

STYLES = ('runes', 'roman', 'arabic')    # a Numerals radio field's values 0, 1, 2 in Yule Lads' Cove (Runes default)

# The Kylver stone row (Elder Futhark): rune n of the row stands for the number n, as on runic calendars.
RUNES = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ'
RUNE_NAMES = ('fehu', 'uruz', 'thurisaz', 'ansuz', 'raido', 'kaunan', 'gebo', 'wunjo', 'hagalaz', 'naudiz', 'isaz',
              'jera', 'eihwaz', 'perth', 'algiz', 'sowilo', 'tiwaz', 'berkanan', 'ehwaz', 'mannaz', 'laguz', 'ingwaz',
              'dagaz', 'othala')
assert len(RUNES) == len(RUNE_NAMES) == 24

# A 12-hour Roman dial, position 0 (top) first. Clock faces conventionally write IIII for four; the villages so far
# use IV, so this does too.
ROMAN_12 = ('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')


def roman(n):
    """1 <= n <= 24 in additive-subtractive Roman numerals (IV, IX, XIV, XIX, XXIV)."""
    assert 1 <= n <= 24, n
    out = 'X' * (n // 10)
    n %= 10
    return out + ('IX' if n == 9 else 'V' + 'I' * (n - 5) if n >= 5 else 'IV' if n == 4 else 'I' * n)


def label(style, hour):
    """The 24-hour label for hour 0-23: runes (hour n is the n-th rune, 00 the 24th), Roman (XXIV for 00, as on
    Italian 24-hour dials) or Arabic (two digits)."""
    assert 0 <= hour < 24, hour
    if style == 'runes':
        return RUNES[(hour - 1) % 24]
    if style == 'roman':
        return roman(hour or 24)
    if style == 'arabic':
        return f'{hour:02d}'
    raise ValueError(style)


def ring(style, late):
    """The twelve labels of a 24-hour ring, dial position 0 (top) first: 00-11 (early) or 12-23 (late)."""
    return [label(style, i + (12 if late else 0)) for i in range(12)]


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

# Yule Lads' Cove's original 1.95 m dial sizes, enlarged together for its current dial. Label height h and radius r
# are metres; stroke width t and letter gap are fractions of h. A new dial re-derives them with fit().
SCALE = 1.45
SIZES = {'runes': dict(h=0.54 * SCALE, t=0.13, gap=0.0, r=1.25 * SCALE),
         'roman': dict(h=0.31 * SCALE, t=0.16, gap=0.10, r=1.30 * SCALE)}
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

def boxes(style, late, size, reverse=False):
    """Each stroked label's bounding box on the dial face (x0, z0, x1, z1), relative to the dial's centre."""
    out = []
    for i, text in enumerate(ring(style, late)):
        a = (-1 if reverse else 1) * math.tau * i / 12        # Yule Lads' Cove's exact arithmetic
        cx, cz = size['r'] * math.sin(a), size['r'] * math.cos(a)
        w = width(text, size['t'], size['gap']) * size['h']
        out.append((cx - w / 2, cz - size['h'] / 2, cx + w / 2, cz + size['h'] / 2))
    return out


def fit(style, size, tick_r, boss_r, margin=FIT_MARGIN):
    """None when every label of both rings stays `margin` clear of its neighbours, inside the minute ticks (tick_r)
    and outside the hands' boss (boss_r); else a sentence saying what fails."""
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


def tallest(style, size, tick_r, boss_r, margin=FIT_MARGIN, step=0.005):
    """The tallest label height that still fits at the size's radius, stroke and gap (None if none does)."""
    h, best = step, None
    while h < tick_r:
        if fit(style, dict(size, h=h), tick_r, boss_r, margin) is None:
            best = h
        h += step
    return best


# --- which half of the day, and the hands ------------------------------------------------------------------------

def ring_cells(hour, numerals, cells):
    """The visibility cells of a 24-hour dial: {cell: 0 or 1}. `cells` maps each style to its (early, late) cells,
    `numerals` is the Numerals setting's index into STYLES. Only the chosen style's ring for this half shows."""
    out = {}
    for k, style in enumerate(STYLES):
        if style not in cells:
            continue
        early, late = cells[style]
        out[early] = 1 if numerals == k and hour < 12 else 0
        out[late] = 1 if numerals == k and hour >= 12 else 0
    return out


def aperture(hour):
    """A 12-hour dial's day-night aperture: 'sun' from 06:00 to 17:59, 'moon' from 18:00 to 05:59."""
    return 'sun' if 6 <= hour < 18 else 'moon'


def face_lit(hour, minute=0, dusk=(17, 30), dawn=(6, 30)):
    """Whether a 12-hour dial's face is lit: from the start of dusk to the end of dawn (the HOWTO's 17:30 and 06:30)."""
    m = hour * 60 + minute
    return m >= dusk[0] * 60 + dusk[1] or m < dawn[0] * 60 + dawn[1]


def unambiguous(cue):
    """True when cue(hour, minute) differs between every reading and the same reading twelve hours later, so the
    dial says which half of the day it is (HOWTO D6)."""
    return all(cue(h, m) != cue(h + 12, m) for h in range(12) for m in range(60))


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


if __name__ == '__main__':
    for style in STYLES:
        print(f'{style:7s}', ' '.join(ring(style, False)), '/', ' '.join(ring(style, True)))
    print('roman12', ' '.join(ROMAN_12))
    print('hour  rune  name')
    for hour in range(24):
        print(f'{hour:02d}    {label("runes", hour)}     {RUNE_NAMES[(hour - 1) % 24]}')
