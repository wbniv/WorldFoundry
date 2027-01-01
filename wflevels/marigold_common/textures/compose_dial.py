#!/usr/bin/env python3
"""Composite the Roman numerals onto Codex's blank dial face (image generators misdraw numerals and lettering).

    python3 compose_dial.py [-h]       # src/dial-face.png -> src/dial-face-numerals.png, and a line in PROVENANCE.md

The numerals I to XII sit upright on a ring at 0.58 of the dial radius, inside the painted border, in Liberation Serif Bold, deep blue-black
(#1d1a22, not pure black: pure black is the engine's transparent key). The dial circle is found from the image (the
corners are black), so the ring follows Codex's dial wherever it drew it. The drawing is the shared dial module's
compose_numerals (docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py).
"""
import datetime
import hashlib
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
DIAL_MODULE = HERE.parents[2] / 'docs/howto/cuckoo-clock-village/numerals-and-dial'
if str(DIAL_MODULE) not in sys.path:
    sys.path.insert(0, str(DIAL_MODULE))
import dial_numerals as DN  # noqa: E402  the shared dial module: dial_circle and compose_numerals

FONT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'   # fonts-liberation


def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__)
        return 0
    src = HERE / 'src' / 'dial-face.png'
    out = HERE / 'src' / 'dial-face-numerals.png'
    im, (cx, cy, r) = DN.compose_numerals(Image.open(src), DN.ROMAN_12, FONT, radius=0.58, size=0.15, ink=DN.INK)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(out, optimize=True)
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    with open(HERE / 'PROVENANCE.md', 'a') as f:
        f.write(f'- `src/dial-face-numerals.png`: composited {datetime.date.today().isoformat()} by `compose_dial.py` from `src/dial-face.png`: '
                f'Roman numerals I to XII in Liberation Serif Bold at 0.58 of the dial radius (centre {cx:.0f}, {cy:.0f}, radius {r:.0f} px). SHA-256 `{sha}`.\n')
    print(out, f'centre ({cx:.0f}, {cy:.0f}) radius {r:.0f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
