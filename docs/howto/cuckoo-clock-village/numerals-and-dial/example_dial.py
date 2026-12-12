#!/usr/bin/env python3
"""The worked example: the three 24-hour styles' early and late rings, and a 12-hour Roman dial with its day-night
aperture by day and at night, drawn from dial_numerals.py's strokes (stand-in colours, not art).

    python3 example_dial.py [-h]      writes example-dial.png beside this file
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dial_numerals as DN  # noqa: E402

PX = 120 / DN.SCALE  # keep the enlarged dial inside the same drawing cell
DIAL_R = 1.95 * DN.SCALE
CELL = 520


def face(d, cx, cy, lit):
    d.ellipse((cx - DIAL_R * PX, cy - DIAL_R * PX, cx + DIAL_R * PX, cy + DIAL_R * PX),
              fill=(250, 236, 190) if lit else (236, 228, 210), outline=(60, 50, 40), width=4)
    for i in range(60):
        a = math.tau * i / 60
        r0 = DIAL_R * (0.88 if i % 5 == 0 else 0.92)
        d.line((cx + r0 * PX * math.sin(a), cy - r0 * PX * math.cos(a),
                cx + 0.97 * DIAL_R * PX * math.sin(a), cy - 0.97 * DIAL_R * PX * math.cos(a)), fill=(60, 50, 40), width=2)


def hands(d, cx, cy, hour, minute):
    hr, mn = DN.hand_revs(hour, minute, 0)
    for rev, length, w in ((hr, 1.0 * DN.SCALE, 9), (mn, 1.55 * DN.SCALE, 5)):
        a = math.tau * rev
        d.line((cx, cy, cx + length * PX * math.sin(a), cy - length * PX * math.cos(a)), fill=(20, 30, 60), width=w)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(20, 30, 60))


def stroked_ring(d, cx, cy, style, late):
    s = DN.SIZES[style]
    for i, text in enumerate(DN.ring(style, late)):
        a = math.tau * i / 12
        lx, lz = s['r'] * math.sin(a), s['r'] * math.cos(a)
        for p, q in DN.strokes(text, s['h'], s['t'], s['gap']):
            quad = DN.quad((lx + p[0], lz + p[1]), (lx + q[0], lz + q[1]), s['t'] * s['h'])
            d.polygon([(cx + x * PX, cy - z * PX) for x, z in quad], fill=DN.INK)


def segment_ring(d, cx, cy, late, h=0.40 * DN.SCALE, r=1.42 * DN.SCALE):
    for i, text in enumerate(DN.ring('arabic', late)):
        a = math.tau * i / 12
        lx, lz = r * math.sin(a), r * math.cos(a)
        for x0, z0, x1, z1 in DN.seven_segment_boxes(text, h):
            d.rectangle((cx + (lx + x0) * PX, cy - (lz + z1) * PX, cx + (lx + x1) * PX, cy - (lz + z0) * PX), fill=DN.INK)


def roman12(d, cx, cy, hour):
    s = dict(DN.SIZES['roman'], h=0.36)
    for i, text in enumerate(DN.ROMAN_12):
        a = math.tau * i / 12
        lx, lz = s['r'] * math.sin(a), s['r'] * math.cos(a)
        for p, q in DN.strokes(text, s['h'], s['t'], s['gap']):
            quad = DN.quad((lx + p[0], lz + p[1]), (lx + q[0], lz + q[1]), s['t'] * s['h'])
            d.polygon([(cx + x * PX, cy - z * PX) for x, z in quad], fill=DN.INK)
    # the aperture above VI: a window showing the sun or the moon
    ax, ay, ar = cx, cy + 0.62 * PX, 0.30 * PX
    d.ellipse((ax - ar, ay - ar, ax + ar, ay + ar), fill=(30, 40, 90) if DN.aperture(hour) == 'moon' else (130, 190, 240),
              outline=(60, 50, 40), width=3)
    if DN.aperture(hour) == 'sun':
        d.ellipse((ax - ar * 0.55, ay - ar * 0.55, ax + ar * 0.55, ay + ar * 0.55), fill=(250, 200, 40))
    else:
        d.ellipse((ax - ar * 0.5, ay - ar * 0.5, ax + ar * 0.5, ay + ar * 0.5), fill=(235, 235, 220))
        d.ellipse((ax - ar * 0.2, ay - ar * 0.6, ax + ar * 0.7, ay + ar * 0.4), fill=(30, 40, 90))


def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__)
        return 0
    panels = [('runes', False, 10, 8), ('runes', True, 14, 40), ('roman', False, 10, 8), ('roman', True, 14, 40),
              ('arabic', False, 10, 8), ('arabic', True, 14, 40), ('roman12', False, 10, 8), ('roman12', True, 22, 8)]
    im = Image.new('RGB', (CELL * 4, CELL * 2 + 40), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for k, (style, late, hour, minute) in enumerate(panels):
        cx, cy = CELL * (k % 4) + CELL // 2, CELL * (k // 4) + CELL // 2 + 20
        lit = style == 'roman12' and DN.face_lit(hour, minute)
        face(d, cx, cy, lit)
        if style == 'arabic':
            segment_ring(d, cx, cy, late)
        elif style == 'roman12':
            roman12(d, cx, cy, hour)
        else:
            stroked_ring(d, cx, cy, style, late)
        hands(d, cx, cy, hour, minute)
        name = ('Roman I-XII + aperture' if style == 'roman12' else f'{style} {"12-23" if late else "00-11"}')
        d.text((cx - 100, cy - CELL // 2 + 2), f'{name}, {hour:02d}:{minute:02d}', fill=(0, 0, 0))
    out = HERE / 'example-dial.png'
    im.quantize(colors=64).save(out, optimize=True)
    print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
