#!/usr/bin/env python3
"""Render the slider-steps plan's PNGs from tv-form.html with headless Chromium.

Each state goes through the page's own window.__set(), which resolves after the frame is drawn; nothing waits on a
guessed delay.

    python3 capture.py        # writes tv-form.png and states.png beside this file
    python3 capture.py -h

Plan: docs/plans/2026-12-03-slider-up-down-steps.md
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE = (HERE / 'tv-form.html').as_uri()
MAIN = 'x=5&y=5&v=108&keys=RRR'
STATES = [
    ('x=1&y=1&v=108&keys=R', 'Today (no steps given): Right moves 108 to 109'),
    ('x=5&y=5&v=500&keys=LL', 'Anchored to the default: down from 500 to 498, 493'),
    ('x=5&y=5&v=0&keys=RR', 'Anchored to the default: up from 0 to 3, 8 (the lattice holds 108)'),
    ('x=5&y=5&v=108&keys=RR&rule=min', 'Anchored to the minimum: up from 108 to 110, 115'),
    ('x=5&y=5&v=500&keys=LL&rule=min', 'Anchored to the minimum: down 495, 490; never 108 again'),
    ('x=5&y=5&v=111&keys=RL&rule=plain', 'Plain ±5 after a touch set 111: 116, then back to 111'),
    ('x=5&y=1&v=111&keys=RL', 'Up 5, down 1, after a touch set 111: 113, then 112'),
    ('x=5&y=5&v=500&keys=R', 'End stop: at 500, Right changes nothing'),
    ('x=5&y=5&v=108&error=1', 'A step the compiler refuses: the build stops'),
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
    print(f"tv-form.png: {save_png(main_shot, HERE / 'tv-form.png') / 1024:.0f} KB")
    cols, cw, ch, pad, cap_h, head = 3, 466, 291, 8, 28, 40
    W = cols * cw + (cols + 1) * pad
    H = head + 3 * (ch + cap_h + pad) + pad
    sheet = Image.new('RGB', (W, H), (14, 20, 32))
    d = ImageDraw.Draw(sheet)
    d.text((pad + 4, 9), 'Slider steps: the states', font=font(19, True), fill=(240, 244, 250))
    for k, (im, cap) in enumerate(shots):
        r, c = divmod(k, cols)
        x, y = pad + c * (cw + pad), head + r * (ch + cap_h + pad)
        sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x + 2, y + ch + 5), cap, font=font(13), fill=(200, 210, 226))
    print(f"states.png: {save_png(sheet, HERE / 'states.png') / 1024:.0f} KB")
    return 0


if __name__ == '__main__':
    sys.exit(main())
