#!/usr/bin/env python3
"""A village's loading art: make it, check it, and mock the loading panel over it.

The standard helper for docs/howto/cuckoo-clock-village/loading-and-load-time.md. The geometry
replays GompaLoadingView.onDraw (android/screensaver/src/main/java/org/worldfoundry/screensaver/):
the art decoded as RGB_565 and fitted to the screen; unit = max(1, fitted width / 800); a 150-unit
gradient panel along the lower edge (transparent, 0xbb101719, 0xe6101719, evenly spaced); the cream
title at 21 units and the label at 15 units; and the plain BAR indicator, 5 units high, colour
(226, 205, 164). That BAR was what every level not named in LoadingIndicator.STYLES got until 2026-12-19; those levels now get the Night halo, which this mock does not draw. DejaVu Sans
stands in for Android's Roboto, so text widths are close, not exact.

    loading_art.py make SOURCE.png TARGET.png [--size 1280x720]   # Lanczos resize, optimised PNG
    loading_art.py check ART.png [--title TITLE]                  # size, bytes, memory, title contrast
    loading_art.py mock ART.png --title TITLE OUTDIR              # 1920x1080 and 1280x720 frames, unknown phase and 50 %
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

SIZE = (1280, 720)            # the size both shipped loading images use (1200x675 for Gompa's older art)
MAX_BYTES = 2_200_000         # Yule Lads' Cove's 1280x720 art is 2 042 412 bytes; keep near it
CREAM = (250, 239, 216)       # title and label colour
BAR = (226, 205, 164)         # the plain bar
BACKDROP = (14, 23, 31)       # drawn where the fitted art does not cover the screen
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REGULAR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SCREENS = [(1920, 1080), (1280, 720)]


def png_size(data: bytes):
    """(width, height) from a PNG's IHDR, after checking the signature."""
    if data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        raise ValueError('not a PNG')
    return struct.unpack('>II', data[16:24])


def png_decodes(data: bytes) -> bool:
    """True when every chunk's CRC holds and the IDAT stream inflates (a truncated copy fails)."""
    pos, idat = 8, b''
    while pos < len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if len(body) != n or zlib.crc32(kind + body) != struct.unpack('>I', data[pos + 8 + n:pos + 12 + n])[0]:
            return False
        if kind == b'IDAT':
            idat += body
        if kind == b'IEND':
            try:
                zlib.decompress(idat)
            except zlib.error:
                return False
            return True
        pos += 12 + n
    return False


def rgb565_bytes(width, height):
    """Memory the view's bitmap takes: BitmapFactory decodes to RGB_565, 2 bytes a pixel."""
    return width * height * 2


def art_problems(path, size=SIZE, max_bytes=MAX_BYTES):
    """[] when the art is a complete PNG of `size`, 16:9, and not much over max_bytes."""
    data = Path(path).read_bytes()
    problems = []
    try:
        w, h = png_size(data)
    except ValueError as error:
        return [str(error)]
    if not png_decodes(data):
        problems.append('PNG does not decode completely (chunk CRC or inflate)')
    if (w, h) != tuple(size):
        problems.append(f'{w}x{h}, expected {size[0]}x{size[1]}')
    if abs(w / h - 16 / 9) > .01:
        problems.append(f'aspect {w / h:.3f}, expected 16:9 (the panel would sit off the art)')
    if len(data) > max_bytes:
        problems.append(f'{len(data)} bytes, over {max_bytes}')
    return problems


def make_art(source, target, size=SIZE):
    """Resize the concept art with Lanczos and save an optimised PNG; the source is left unchanged."""
    from PIL import Image
    with Image.open(source) as image:
        image.convert('RGB').resize(tuple(size), Image.Resampling.LANCZOS).save(target, optimize=True)
    return Path(target).stat().st_size


def to_565(image):
    """What the art looks like after BitmapFactory's RGB_565 decode."""
    from PIL import Image
    r, g, b = image.convert('RGB').split()
    r = r.point(lambda v: round((v >> 3) * 255 / 31))
    g = g.point(lambda v: round((v >> 2) * 255 / 63))
    b = b.point(lambda v: round((v >> 3) * 255 / 31))
    return Image.merge('RGB', (r, g, b))


def layout(width, height, art_size):
    """GompaLoadingView.onDraw's geometry. Returns a dict of the panel's places in screen pixels."""
    aw, ah = art_size
    scale = min(width / aw, height / ah)
    iw, ih = aw * scale, ah * scale
    left, top = (width - iw) / 2, (height - ih) / 2
    unit = max(1.0, iw / 800)
    bottom = top + ih
    cord_y = bottom - 25 * unit - 31 * unit
    return dict(left=left, top=top, width=iw, height=ih, scale=scale, unit=unit, bottom=bottom,
                panel_top=bottom - 150 * unit, cord_y=cord_y, start_x=left + 38 * unit, end_x=left + iw - 38 * unit,
                title_y=cord_y - 35 * unit, title_px=21 * unit, label_y=cord_y - 13 * unit, label_px=15 * unit,
                bar=(left + 38 * unit, cord_y, left + iw - 38 * unit, cord_y + 5 * unit))


def background(art, width, height):
    """The fitted RGB_565 art with the translucent panel, before text and indicator."""
    from PIL import Image, ImageDraw
    art = to_565(art)
    g = layout(width, height, art.size)
    canvas = Image.new('RGBA', (width, height), BACKDROP + (255,))
    canvas.paste(art.resize((round(g['width']), round(g['height'])), Image.Resampling.BILINEAR),
                 (round(g['left']), round(g['top'])))
    panel = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    y0 = g['panel_top']
    for y in range(max(0, int(y0)), min(height, int(g['bottom']) + 1)):
        s = (y - y0) / (150 * g['unit'])
        a = 0xbb * (s / .5) if s < .5 else 0xbb + (0xe6 - 0xbb) * ((s - .5) / .5)
        d.line([(g['left'], y), (g['left'] + g['width'], y)], fill=(0x10, 0x17, 0x19, round(max(0, min(255, a)))))
    return Image.alpha_composite(canvas, panel), g


def render_bar(art, title, width=1920, height=1080, progress=-1.0, text=True):
    """One frame of the plain-BAR loading screen. progress < 0 is the unknown phase ("Loading…")."""
    from PIL import ImageDraw, ImageFont
    canvas, g = background(art, width, height)
    d = ImageDraw.Draw(canvas)
    filled = max(0.0, min(1.0, progress))
    if filled > 0:
        x0, y0, x1, y1 = g['bar']
        d.rectangle([x0, y0, x0 + (x1 - x0) * filled, y1], fill=BAR)
    if text:
        d.text((g['start_x'], g['title_y']), title, font=ImageFont.truetype(BOLD, round(g['title_px'])), fill=CREAM, anchor='ls')
        label = 'Loading…' if progress < 0 else f'Loading assets {round(progress * 100)}%'
        d.text((g['start_x'], g['label_y']), label, font=ImageFont.truetype(REGULAR, round(g['label_px'])), fill=CREAM, anchor='ls')
    return canvas.convert('RGB')


def luminance(rgb):
    import numpy as np
    c = rgb / 255.0
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722])


def title_contrast(art, title, width=1920, height=1080):
    """Contrast of the cream title against what lies under its ink box: (median, 5th percentile, minimum).

    WCAG 2 contrast; large bold text wants 3:1, body text 4.5:1."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    bare, g = background(art, width, height)
    bare = np.asarray(bare.convert('RGB')).astype(float)
    font = ImageFont.truetype(BOLD, round(g['title_px']))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((g['start_x'], g['title_y']), title, font=font, anchor='ls')
    lum = luminance(bare[int(y0):int(y1), int(x0):int(x1)].reshape(-1, 3))
    cream = luminance(np.array(CREAM, float))
    ratio = (cream + .05) / (lum + .05)
    return float(np.median(ratio)), float(np.percentile(ratio, 5)), float(ratio.min())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    mk = sub.add_parser('make', help='resize concept art into loading art')
    mk.add_argument('source')
    mk.add_argument('target')
    mk.add_argument('--size', default='1280x720')
    ck = sub.add_parser('check', help='check a loading image')
    ck.add_argument('art')
    ck.add_argument('--title')
    mo = sub.add_parser('mock', help='write mock frames of the plain-bar panel')
    mo.add_argument('art')
    mo.add_argument('outdir')
    mo.add_argument('--title', required=True)
    a = ap.parse_args(argv)
    if a.cmd == 'make':
        size = tuple(int(v) for v in a.size.split('x'))
        print(f'{a.target} {make_art(a.source, a.target, size)} bytes')
        return 0
    if a.cmd == 'check':
        problems = art_problems(a.art)
        w, h = png_size(Path(a.art).read_bytes())
        print(f'{a.art}: {w}x{h}, {Path(a.art).stat().st_size} bytes, {rgb565_bytes(w, h) / 1e6:.2f} MB as RGB_565')
        if a.title:
            from PIL import Image
            art = Image.open(a.art)
            for sw, sh in SCREENS:
                med, p5, lo = title_contrast(art, a.title, sw, sh)
                print(f'title contrast at {sw}x{sh}: median {med:.1f}:1, 5th percentile {p5:.1f}:1, minimum {lo:.1f}:1')
        for p in problems:
            print('PROBLEM:', p)
        return 1 if problems else 0
    from PIL import Image
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    art = Image.open(a.art)
    for sw, sh in SCREENS:
        for name, progress in (('unknown', -1.0), ('p050', .5)):
            path = out / f'loading-mock-{sw}x{sh}-{name}.png'
            render_bar(art, a.title, sw, sh, progress).save(path, optimize=True)
            print(path, path.stat().st_size, 'bytes')
    return 0


if __name__ == '__main__':
    sys.exit(main())
