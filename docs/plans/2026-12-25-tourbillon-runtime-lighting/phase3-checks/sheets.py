"""Lays the pictures taken by pictures.py, s9.py and steer.py out, with their names, as the plan's phase3-*.png."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).resolve().parents[4]; out = Path(__file__).resolve().parents[1]
sky, ui = root / 'build-docker/tourbillon-captures/sky', root / 'build-docker/ui'
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)


def sheet(name, columns, width, cells):
    height, bar = width * 9 // 16, 30
    rows = -(-len(cells) // columns)
    page = Image.new('RGB', (columns * width + 6 * (columns - 1), rows * (height + bar)), (14, 15, 20))
    pen = ImageDraw.Draw(page)
    for n, (label, path) in enumerate(cells):
        x, y = n % columns * (width + 6), n // columns * (height + bar)
        pen.text((x + 8, y + 4), label, (235, 235, 225), font)
        page.paste(Image.open(path).convert('RGB').resize((width, height), Image.LANCZOS), (x, y + bar))
    page.save(out / f'phase3-{name}.png', optimize=True)


scenes = ('As now', 'One lamp', 'Two lamps', 'Showcase', 'From behind', 'Candlelight')
sheet('scenes', 3, 640, [(s, sky / f'p3-painted-{n}.png') for n, s in enumerate(scenes)])
sheet('scenes-runtime', 3, 480, [(s, sky / f'p3-runtime-{n}.png') for n, s in enumerate(scenes)])
sheet('scenes-night', 3, 480, [(s, sky / f'p3-night-{n}.png') for n, s in enumerate(scenes)])
sheet('form', 1, 1280, [('One lamp, Form depth 50, Form opacity 70', ui / 'sheet-lighting.png')])
sheet('form-choices', 2, 800, [('Depth 0, opacity 100: like every other level', ui / 'four-a.png'), ('Depth 0, opacity 70', ui / 'four-b.png'),
                               ('Depth 50, opacity 100', ui / 'four-c.png'), ('Depth 50, opacity 70: this clock', ui / 'sheet-lighting.png')])
sheet('settings', 2, 800, [('Lighting', ui / 'sheet-lighting.png'), ('Lighting, further down', ui / 'depth-50-70-row5.png'),
                           ('Movement on Minute hand: the time aims the lamp', ui / 'sheet-locked.png'), ('Form', ui / 'sheet-form.png')])
sheet('steering', 2, 800, [('Before', ui / 'steer-0.png'), ('Right arrow held: the lamp turns, and the dial shows where it is', ui / 'steer-1.png')])
tv = Path.home() / 'tmp/wf-clocks-codex/probe'        # the coordinator's evidence of step 10; the screen as the TV got it
if tv.exists():
    sheet('tv', 2, 800, [('Showcase', tv / 'J-4b7a124a2530/screenshot.png'), ('Showcase, the form at depth 50, opacity 70', tv / 'J-b661a338f904/screenshot.png'),
                         ('As now, the same form', tv / 'J-a14451722c91/screenshot.png'), ('Showcase, depth 50, opacity 100', tv / 'J-c969b7060f0a/screenshot.png')])
