#!/usr/bin/env python3
"""Render the plan's PNGs from the live mockup (layout-3d.html) with headless Chromium.

Each state is applied through the page's own window.__setState(), whose promise resolves only after the frame for that
state has been drawn (body[data-frame] advances), so no capture waits on a guessed delay. Run build_mockup.py first.

    python3 capture.py            # writes the PNGs beside this file
    python3 capture.py -h

Plan: docs/plans/2026-12-03-gompa-layout-and-paths.md
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CONCEPT = HERE.parent / '2026-12-02-himalayan-monastery-cuckoo-village'
PAGE = (HERE / 'layout-3d.html').as_uri()

# Full-page shots (1440x900, the panel visible): name -> state
PAGES = {
    'layout-3d': {'view': 'concept', 't': 150},
    'view-top': {'view': 'top', 't': 128, 'mode': 'solid'},
    'view-xray': {'view': 'xray', 't': 128, 'mode': 'xray'},
    'view-stable': {'view': 'stable', 't': 200},
    'view-village': {'view': 'village', 't': 150},
    'view-kora': {'view': 'kora', 't': 236},
    'houses-form': {'view': 'concept', 't': 150, 'settings': 1, 'houses': 6},
    'wheels-form': {'view': 'kora', 't': 236, 'settings': 1, 'wheels': 250, 'focus': 4},
    'before-top': {'layout': 'old', 'view': 'top', 't': 100},
}
# Picture-only shots (1440x810, as the TV sees it), composed into comparison sheets below
PICTURES = {
    'p-new-still': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0},
    'p-new-still-labels': {'view': 'concept', 't': 150},
    'p-old-still': {'layout': 'old', 'view': 'shipped', 't': 100, 'labels': 0},
    'p-new-bridge': {'view': 'bridge', 't': 88, 'labels': 0, 'hidden': 0},
    'p-h0': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'houses': 0},
    'p-h6': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'houses': 6},
    'p-h14': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'houses': 14},
    'p-h24': {'view': 'village', 't': 150, 'labels': 0, 'hidden': 0, 'houses': 24},
    'p-w0': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'wheels': 0},
    'p-w108': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'wheels': 108},
    'p-w250': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'wheels': 250},
    'p-w500': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'wheels': 500},
    'p-cloud-t': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'paths': 0, 'cloud': 0},
    'p-cloud-o': {'view': 'concept', 't': 150, 'labels': 0, 'hidden': 0, 'paths': 0, 'cloud': 1},
    'p-cloud-bt': {'view': 'bridge', 't': 88, 'labels': 0, 'hidden': 0, 'paths': 0, 'cloud': 0},
    'p-cloud-bo': {'view': 'bridge', 't': 88, 'labels': 0, 'hidden': 0, 'paths': 0, 'cloud': 1},
}
RESET = {'layout': 'new', 'mode': 'solid', 'labels': 1, 'paths': 1, 'hidden': 1, 'route': 0, 'flags': 1, 'night': 0,
         'speed': 0, 'settings': 0, 'capture': 0, 'houses': 14, 'wheels': 108, 'cloud': 0, 'focus': 3}


def font(size, bold=False):
    for name in (('NotoSans-Bold.ttf' if bold else 'NotoSans-Regular.ttf'), 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'):
        for root in ('/usr/share/fonts/truetype/noto', '/usr/share/fonts/truetype/dejavu'):
            p = Path(root) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def save_png(im, path):
    """Palette PNG (256 colours): flat-shaded blocks lose nothing visible and stay well under 512 KB."""
    im.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
    return path.stat().st_size


def sheet(cells, cols, cell_w, cell_h, title, out):
    """A grid of (image, caption) cells under a title bar."""
    rows = (len(cells) + cols - 1) // cols
    cap_h, head_h, pad = 30, 44, 8
    W = cols * cell_w + (cols + 1) * pad
    H = head_h + rows * (cell_h + cap_h + pad) + pad
    im = Image.new('RGB', (W, H), (14, 20, 32))
    d = ImageDraw.Draw(im)
    d.text((pad + 4, 10), title, font=font(20, True), fill=(240, 244, 250))
    for k, (img, cap) in enumerate(cells):
        r, c = divmod(k, cols)
        x = pad + c * (cell_w + pad)
        y = head_h + r * (cell_h + cap_h + pad)
        im.paste(img.resize((cell_w, cell_h), Image.LANCZOS), (x, y))
        d.text((x + 2, y + cell_h + 6), cap, font=font(15), fill=(200, 210, 226))
    return save_png(im, out)


def main():
    if any(a in ('-h', '--help') for a in sys.argv[1:]):
        print(__doc__)
        return 0
    shots = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        page = browser.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(PAGE)
        page.wait_for_function("document.body.dataset.ready === '1'", timeout=30000)
        for name, st in PAGES.items():
            page.evaluate('s => window.__setState(s)', {**RESET, **{k: str(v) for k, v in st.items()}})
            shots[name] = Image.open(io.BytesIO(page.screenshot()))
        for name, st in PICTURES.items():
            page.evaluate('s => window.__setState(s)', {**RESET, 'capture': '1', **{k: str(v) for k, v in st.items()}})
            shots[name] = Image.open(io.BytesIO(page.screenshot(clip={'x': 0, 'y': 0, 'width': 1440, 'height': 810})))
        browser.close()
    if errors:
        print('page errors:', *errors, sep='\n  ')
        return 1
    total = 0
    for name in PAGES:
        total += save_png(shots[name], HERE / f'{name}.png')
    concept = Image.open(CONCEPT / 'village-day.png')
    bridge = Image.open(CONCEPT / 'bridge-view.png')
    total += sheet([(concept, 'Concept art: village by day (2026-12-02 plan)'),
                    (shots['p-new-still'], 'Layout 2: the Still view and Journey stop 1, as the TV shows it'),
                    (shots['p-old-still'], 'Shipped layout: its front view (red: where walkers grow and shrink)'),
                    (shots['p-new-still-labels'], 'Layout 2: the same view with paths, portals and labels')],
                   2, 712, 400, 'Cloudgate Gompa: the concept, layout 2 and the shipped layout', HERE / 'compare-concept.png')
    total += sheet([(bridge, 'Concept art: the caravan on the gorge bridge'),
                    (shots['p-new-bridge'], 'Layout 2: Journey stop 6 from the far ledge, the caravan on the bridge')],
                   2, 712, 400, 'The bridge view: concept and layout 2', HERE / 'compare-bridge.png')
    total += sheet([(shots['p-h0'], 'Houses 0: the monastery, the stair, the byre and the empty terraces'),
                    (shots['p-h6'], 'Houses 6: sites 1–6, the heart of the village'),
                    (shots['p-h14'], 'Houses 14 (default): the Still view frames all fourteen'),
                    (shots['p-h24'], 'Houses 24 (maximum), from the village view: the far terraces fill')],
                   2, 712, 400, 'The Houses setting: the next site appears or goes, the rest never move', HERE / 'houses-range.png')
    total += sheet([(shots['p-w0'], 'Prayer wheels 0: no galleries'),
                    (shots['p-w108'], 'Prayer wheels 108 (default): the courtyard front, the chorten ring, the west kora'),
                    (shots['p-w250'], 'Prayer wheels 250: the whole kora and both courtyard rows, then lane C'),
                    (shots['p-w500'], 'Prayer wheels 500 (maximum): both sides of the village lanes')],
                   2, 712, 400, 'The Prayer wheels setting: slots fill in a fixed order, the rest never move', HERE / 'wheels-range.png')
    total += sheet([(shots['p-cloud-t'], 'Cloud sea: Translucent (default): mist layers over a deeper floor'),
                    (shots['p-cloud-o'], 'Cloud sea: Opaque: one solid sea, as the level ships'),
                    (shots['p-cloud-bt'], 'Translucent, from the bridge view: the cliff fades into the mist'),
                    (shots['p-cloud-bo'], 'Opaque, from the bridge view: the cliff stands in a white floor')],
                   2, 712, 400, 'The Cloud sea setting, for evaluation on the TV', HERE / 'cloud-setting.png')
    for p in sorted(HERE.glob('*.png')):
        print(f'{p.name}: {p.stat().st_size / 1024:.0f} KB')
    print(f'PNG total {total / 1024 / 1024:.2f} MB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
