#!/usr/bin/env python3
"""Marigold Plaza's colour and palette study: the shared tool with this village's own named colours and contrast pairs.

  python3 build_palette_study.py     (then: bash docs/howto/cuckoo-clock-village/render_pngs.sh <this dir>, and quantize the PNG)

The tool is docs/howto/cuckoo-clock-village/palette-study/palette_study.py (the village HOWTO, "Palette study").
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'docs/howto/cuckoo-clock-village/palette-study'))
import palette_study  # noqa: E402

NAMED = {'terracotta': '#a44834', 'oxblood': '#6f3228', 'cream': '#f1c397', 'coral': '#e18058', 'sand': '#d99b76',
         'violet': '#635a94', 'mauve': '#895d7e', 'plum': '#453943', 'marigold': '#f29a1d', 'magenta': '#c2337a',
         'turquoise': '#3aa0c8'}
PAIRS = [('dial ink (plum) on dial cream', '#453943', '#f1c397', 'the Roman and Arabic numerals'),
         ('hands (oxblood) on dial cream', '#6f3228', '#f1c397', 'the hour and minute hands'),
         ('candle gold on the deepest dusk tone', '#f29a1d', '#1a0805', 'lit windows and candles at night'),
         ('cream on the deepest dusk tone', '#f1c397', '#1a0805', 'the lit dial face at night'),
         ('violet on cream', '#635a94', '#f1c397', 'papel picado cut-outs on cream plaster'),
         ('marigold on violet', '#f29a1d', '#635a94', 'marigold mounds against the dusk sky'),
         ('turquoise on terracotta', '#3aa0c8', '#a44834', 'door and shutter accents on plaster')]

if __name__ == '__main__':
    args = ['--art', str(HERE.parent / 'concept-painting.png'), '--out', str(HERE),
            '--title', 'Marigold Plaza: colour and palette study']
    for n, h in NAMED.items():
        args += ['--named', '%s=%s' % (n, h)]
    for p in PAIRS:
        args += ['--pair', '|'.join(p)]
    raise SystemExit(palette_study.main(args))
