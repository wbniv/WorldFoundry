#!/usr/bin/env python3
"""Build this plan's pictures: the indexed sheet in every coat, engine frames per coat, contact sheets, the mockup.

    python3 docs/plans/2026-12-03-gompa-yak-coats/build_assets.py FRAMES_DIR [BLENDER_DIR]

FRAMES_DIR holds wflevels/monastery_village/capture.py output: after/HH-MM-SS-<coat>.png (--coats), before/HH-MM-SS.png
(the level before the coats) and cmp-noalpha.png (tips without and with the cutout fix). BLENDER_DIR holds
yak_preview.sh's coat-<Coat>-line.png stills. Sheets are written as palette PNGs: they have at most 129 colours.
"""
import base64
import io
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'wflevels/monastery_village'))
import yak_coats  # noqa: E402

FRAMES = Path(sys.argv[1])
BLENDER = Path(sys.argv[2]) if len(sys.argv) > 2 else None
NAMES = yak_coats.NAMES
CLOSE = (220, 230, 760, 620)          # the stable yak in the 12:00:09 close shot (1280 x 720)
FAR = (450, 320, 810, 480)            # the caravan on the bridge at 10:18:30, shown at 2x
TIPS = (250, 470, 520, 600)           # the skirt's ragged tips, at 2x


def font(size):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf'):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def label(img, text, size=22):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 14 + len(text) * size * .62, size + 12), fill=(0, 0, 0))
    d.text((7, 4), text, fill=(255, 255, 255), font=font(size))
    return img


def save_p(img, path):
    img.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def frame(name):
    return Image.open(FRAMES / name).convert('RGB')


def main():
    sheets = {}
    index = Image.fromarray(yak_coats.encoded_image(), 'RGBA')
    index.save(HERE / 'index-image.png', optimize=True)
    for name in NAMES:
        sheets[name] = Image.fromarray(yak_coats.coat_rgb(name))
        save_p(sheets[name], HERE / f'sheet-{name.lower()}.png')
    # contact: the raw index image, then each coat, 512 x 256 each, two columns
    w, h = 512, 256
    tiles = [('index image (what the engine stores)', index.convert('RGB'))] + [(n, sheets[n]) for n in NAMES]
    sheet = Image.new('RGB', (2 * w + 8, 3 * (h + 8)), 'white')
    for i, (text, img) in enumerate(tiles):
        tile = label(img.resize((w, h), Image.Resampling.NEAREST), text)
        sheet.paste(tile, ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    save_p(sheet, HERE / 'coat-sheets.png')

    # engine frames per coat: the close shot of the stable yak and the caravan far off
    rows = []
    for name in NAMES:
        close = frame(f'after/12-00-09-{name.lower()}.png').crop(CLOSE)
        far = frame(f'after/10-18-30-{name.lower()}.png').crop(FAR)
        far = far.resize((far.width * 2, far.height * 2), Image.Resampling.NEAREST)
        close.save(HERE / f'engine-close-{name.lower()}.png', optimize=True)
        far.save(HERE / f'engine-far-{name.lower()}.png', optimize=True)
        rows.append((name, close, far))
    cw, ch = rows[0][1].size
    fw, fh = rows[0][2].size
    scale = ch / fh
    fw2 = int(fw * scale)
    sw = int(1024 * ch / 512)
    contact = Image.new('RGB', (sw + cw + fw2 + 16, len(rows) * (ch + 8)), 'white')
    for r, (name, close, far) in enumerate(rows):
        y = r * (ch + 8)
        contact.paste(label(sheets[name].resize((sw, ch), Image.Resampling.LANCZOS), name, 26), (0, y))
        contact.paste(close, (sw + 8, y))
        contact.paste(far.resize((fw2, ch), Image.Resampling.NEAREST), (sw + cw + 16, y))
    contact = contact.resize((contact.width // 2, contact.height // 2), Image.Resampling.LANCZOS)
    contact.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(
        HERE / 'yaks-per-coat.png', optimize=True)

    # the default against the level before the coats, and the cutout fix
    before = frame('before/12-00-09.png').crop(CLOSE)
    black = frame('after/12-00-09-black.png').crop(CLOSE)
    pair = Image.new('RGB', (2 * cw + 8, ch), 'white')
    pair.paste(label(before, 'before: yak.tga, head 1.0'), (0, 0))
    pair.paste(label(black.copy(), 'after: Black coat, head 1.1'), (cw + 8, 0))
    pair.save(HERE / 'black-before-after.png', optimize=True)
    # cmp-noalpha.png: the same 2x crop of the skirt's tips from an engine built without the cutout fix (left) and
    # with it (right), one level build, side by side with a 10 px gap (made before the walk-out rebase moved the shot)
    tips = Image.open(FRAMES / 'cmp-noalpha.png').convert('RGB')
    half = (tips.width - 10) // 2
    label(tips, 'indexed, table alpha (Discus shader)', 18)
    tips.paste(label(tips.crop((half + 10, 0, tips.width, tips.height)), 'indexed, index texel alpha (fix)', 18), (half + 10, 0))
    tips.save(HERE / 'cutout-tips.png', optimize=True)

    if BLENDER and all((BLENDER / f'coat-{n}-line.png').exists() for n in NAMES):
        stills = [Image.open(BLENDER / f'coat-{n}-line.png').convert('RGB').crop((0, 200, 1280, 640)) for n in NAMES]
        bw, bh = 640, 220
        grid = Image.new('RGB', (bw, len(NAMES) * (bh + 6)), 'white')
        for i, (n, s) in enumerate(zip(NAMES, stills)):
            grid.paste(label(s.resize((bw, bh), Image.Resampling.LANCZOS), n, 18), (0, i * (bh + 6)))
        grid.save(HERE / 'blender-yaks-per-coat.png', optimize=True)

    write_mockup(rows)


def b64(img, size):
    buf = io.BytesIO()
    img.resize(size, Image.Resampling.LANCZOS).quantize(colors=128, method=Image.Quantize.MEDIANCUT,
                                                        dither=Image.Dither.FLOYDSTEINBERG).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def write_mockup(rows):
    frames = {name: b64(close, (405, 292)) for name, close, _ in rows}
    choices = '|'.join(NAMES)
    tpl = (HERE / 'settings-yak-coat.template.html').read_text()
    html = tpl.replace('__FRAMES__', repr(frames).replace("'", '"')).replace('__CHOICES__', choices)
    (HERE / 'settings-yak-coat.html').write_text(html)


if __name__ == '__main__':
    main()
