#!/usr/bin/env python3
"""Composite the Roman numerals onto Codex's blank dial face (image generators misdraw numerals and lettering).

    python3 compose_dial.py [-h]       # src/dial-face.png -> src/dial-face-numerals.png, and a line in PROVENANCE.md

The numerals I to XII sit upright on a ring at 0.58 of the dial radius, inside the painted border, in Liberation Serif Bold, deep blue-black
(#1d1a22, not pure black: pure black is the engine's transparent key). The dial circle is found from the image (the
corners are black), so the ring follows Codex's dial wherever it drew it.
"""
import datetime
import hashlib
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
ROMAN = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
INK = (29, 26, 34)


def dial_circle(im):
    """Centre and radius of the dial: the bounding box of pixels that are not near-black."""
    g = im.convert('L').point(lambda v: 255 if v > 24 else 0)
    x0, y0, x1, y1 = g.getbbox()
    return (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) / 2


def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__)
        return 0
    src = HERE / 'src' / 'dial-face.png'
    out = HERE / 'src' / 'dial-face-numerals.png'
    im = Image.open(src).convert('RGB')
    cx, cy, r = dial_circle(im)
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT, int(r * 0.15))
    for k, n in enumerate(ROMAN):
        a = math.radians(k * 30)
        x, y = cx + math.sin(a) * r * 0.58, cy - math.cos(a) * r * 0.58
        d.text((x, y), n, font=font, fill=INK, anchor='mm')
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(out, optimize=True)
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    with open(HERE / 'PROVENANCE.md', 'a') as f:
        f.write(f'- `src/dial-face-numerals.png`: composited {datetime.date.today().isoformat()} by `compose_dial.py` from `src/dial-face.png`: '
                f'Roman numerals I to XII in Liberation Serif Bold at 0.58 of the dial radius (centre {cx:.0f}, {cy:.0f}, radius {r:.0f} px). SHA-256 `{sha}`.\n')
    print(out, f'centre ({cx:.0f}, {cy:.0f}) radius {r:.0f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
