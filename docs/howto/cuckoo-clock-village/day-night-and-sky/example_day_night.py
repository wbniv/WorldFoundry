#!/usr/bin/env python3
"""The worked example: the recipe over 24 hours (daylight, warmth, the Sun's colour, which domes are drawn) and the
three dome textures tinted from one panorama (the Dutch village's), as the sky builder makes them.

    python3 example_day_night.py [-h]     writes example-day-night.png beside this file

The panorama is resized with Pillow, not Blender, so the strips illustrate the tints; they are not the cooked pages.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
import day_night as DNS  # noqa: E402

W, PLOT_H, STRIP_H = 1440, 300, 120
PANORAMA = ROOT / 'wflevels/dutch_cuckoo_village/dutch-panorama-source.png'


def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__)
        return 0
    im = Image.new('RGB', (W, PLOT_H + 3 * STRIP_H + 140), (255, 255, 255))
    d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 60, W - 20, 52, PLOT_H - 30
    X = lambda s: x0 + (x1 - x0) * s / 86400
    Y = lambda v: y1 - (y1 - y0) * v
    for h in range(0, 25, 3):
        d.line((X(h * 3600), y0, X(h * 3600), y1), fill=(225, 225, 225))
        d.text((X(h * 3600) - 14, y1 + 6), f'{h:02d}:00', fill=(0, 0, 0))
    prev = None
    for s in range(0, 86401, 60):
        day = DNS.daylight(s)
        warm = DNS.warmth(day)
        sun = DNS.light_writes(DNS.LIGHTS_DUTCH, day, warm)
        col = tuple(int(255 * min(1, sun['Sun', c])) for c in DNS.RGB)
        d.line((X(s), y1 + 24, X(s), y1 + 30), fill=col)                        # the Sun's colour along the day
        _, vis = DNS.sky(day, warm, 'Dutch', (284, 285, 286))
        for k, cell in enumerate((284, 285, 286)):
            if vis[cell]:
                d.point((X(s), y0 - 22 + 6 * k), fill=((40, 50, 110), (120, 170, 230), (230, 140, 60))[k])
        if prev:
            d.line((X(prev[0]), Y(prev[1]), X(s), Y(day)), fill=(30, 90, 200), width=3)
            d.line((X(prev[0]), Y(prev[2]), X(s), Y(warm)), fill=(220, 110, 30), width=3)
        prev = (s, day, warm)
    d.text((x0, 2), 'domes drawn: night (top row), day, twilight', fill=(0, 0, 0))
    d.text((x1 - 330, y0 + 4), 'blue: daylight   orange: warmth   bar: Sun colour', fill=(0, 0, 0))

    src = np.asarray(Image.open(PANORAMA).convert('RGBA').resize((1024, 256)), dtype=np.float32)[::-1] / 255
    day_px = DNS.flat_nadir(DNS.seamless(src))
    for k, (name, px) in enumerate((('day', day_px), ('twilight (warm tint)', DNS.warm_tint(day_px)),
                                    ('night (x 0.14, 0.20, 0.36)', DNS.night_tint(day_px)))):
        strip = Image.fromarray((np.clip(px[::-1], 0, 1) * 255).astype(np.uint8), 'RGBA').convert('RGB')
        top = PLOT_H + 40 + k * (STRIP_H + 30)
        im.paste(strip.resize((W - 80, STRIP_H)), (60, top))
        d.text((60, top - 16), name, fill=(0, 0, 0))
    out = HERE / 'example-day-night.png'
    im.quantize(colors=128).save(out, optimize=True)
    print(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
