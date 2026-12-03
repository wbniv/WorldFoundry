#!/usr/bin/env python3
"""Render the hold-to-repeat plan's PNGs from hold-repeat.html with headless Chromium.

Each state goes through the page's own window.__set(), which resolves after the frame is drawn; nothing waits on a
guessed delay.

    python3 capture.py        # writes hold-repeat.png and states.png beside this file
    python3 capture.py -h

Plan: docs/plans/2026-12-03-form-hold-to-repeat.md
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = (HERE / 'hold-repeat.html').as_uri()
MAIN = 'key=R&hold=1500&fps=60'
STATES = [
    ('key=R&hold=150', 'A tap: one step, 108 to 113'),
    ('key=R&hold=1000', 'Held 1 s: the press and 6 repeats'),
    ('key=R&hold=3000', 'Held 3 s at 60 fps: 20 a second after 2 s'),
    ('key=R&hold=3000&fps=15', 'Held 3 s at 15 fps: at most one step a frame'),
    ('key=R&hold=1500&v=490', 'At the end: 500, then repeats change nothing'),
    ('key=L&hold=1500&v=0', 'Left held at 0: the focus stays on the row'),
    ('key=D&hold=1500&row=0', 'Down held: stops at the last row'),
    ('key=R&hold=3000&step=1', 'No steps declared: 1 a step, held 3 s'),
    ('key=R&hold=5200', 'Steps of 5: 108 to 500 in about 5 s'),
]


def font(size, bold=False):
    for root in ('/usr/share/fonts/truetype/noto', '/usr/share/fonts/truetype/dejavu'):
        for name in (('NotoSans-Bold.ttf', 'DejaVuSans-Bold.ttf') if bold else ('NotoSans-Regular.ttf', 'DejaVuSans.ttf')):
            p = Path(root) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def save_png(im, path):
    im.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
    return path.stat().st_size


def main():
    if any(a in ('-h', '--help') for a in sys.argv[1:]):
        print(__doc__)
        return 0
    shots = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(PAGE)
        page.evaluate('() => window.__ready')
        page.evaluate('h => window.__set(h)', MAIN)
        main_shot = Image.open(io.BytesIO(page.screenshot()))
        for h, cap in STATES:
            page.evaluate('h => window.__set(h)', h)
            shots.append((Image.open(io.BytesIO(page.screenshot())), cap))
        browser.close()
    if errors:
        print('page errors:', *errors, sep='\n  ')
        return 1
    print(f"hold-repeat.png: {save_png(main_shot, HERE / 'hold-repeat.png') / 1024:.0f} KB")
    cols, cw, ch, pad, cap_h, head = 3, 466, 291, 8, 28, 40
    W = cols * cw + (cols + 1) * pad
    H = head + 3 * (ch + cap_h + pad) + pad
    sheet = Image.new('RGB', (W, H), (14, 20, 32))
    d = ImageDraw.Draw(sheet)
    d.text((pad + 4, 9), 'Hold to repeat: the states', font=font(19, True), fill=(240, 244, 250))
    for k, (im, cap) in enumerate(shots):
        r, c = divmod(k, cols)
        x, y = pad + c * (cw + pad), head + r * (ch + cap_h + pad)
        sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x + 2, y + ch + 5), cap, font=font(13), fill=(200, 210, 226))
    print(f"states.png: {save_png(sheet, HERE / 'states.png') / 1024:.0f} KB")
    return 0


if __name__ == '__main__':
    sys.exit(main())
