"""Build the winter reference strips with the village HOWTO's OKLab measurement.

Run via task linux-container -- python3 docs/plans/2026-12-20-bruegel-winter-village/compare_palettes.py
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'howto/cuckoo-clock-village/palette-study'))
from palette_study import K, palette_of  # noqa: E402

# Only Bruegel landscapes. Keep contemporary illustrations out of the sample.
PAINTINGS = ('hunters', 'bruegel-1565-rmfab-8724', 'census', 'adoration', 'massacre', 'gloomy')


def measure(stem):
    source = HERE / (stem + '.jpg')
    with Image.open(source) as image:
        pixels = np.asarray(image.convert('RGB'))
    palette = palette_of(pixels, np.ones(pixels.shape[:2], dtype=bool), K)
    result = dict(source=source.name, sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  palette=palette)
    source.with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')
    strip = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {100*K} 78" width="{100*K}" height="78">',
             '<title>Measured palette from ' + source.name + ' by coverage</title>']
    for i, entry in enumerate(palette):
        colour = entry['hex']
        ink = '#181818' if entry['lch'][0] > 0.62 else '#ffffff'
        strip += [f'<rect x="{100*i}" width="100" height="78" fill="{colour}"/>',
                  f'<g fill="{ink}" text-anchor="middle" font-family="monospace" font-size="18">',
                  f'<text x="{100*i+50}" y="33">{colour}</text>',
                  f'<text x="{100*i+50}" y="58">{entry["cover"]:.1%}</text></g>']
    source.with_suffix('.svg').write_text('\n'.join(strip + ['</svg>']) + '\n')
    print(source.name, flush=True)


if __name__ == '__main__':
    for painting in PAINTINGS:
        measure(painting)
