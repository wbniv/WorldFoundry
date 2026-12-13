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

# The painting's own colours, measured by the study (palette.json); the plan's earlier guesses (marigold #f29a1d,
# magenta #c2337a, turquoise #3aa0c8, plum #453943) were replaced by these on 2026-12-13 (Will: "use measured colors").
NAMED = {'terracotta': '#9a4532', 'coral': '#bf6958', 'oxblood': '#643633', 'deep brown': '#411f16',
         'marigold': '#eb8739', 'cream': '#facaa1', 'sand': '#df9d8d', 'mauve': '#76656c', 'magenta': '#b96eba',
         'violet': '#7058c4', 'ink brown': '#1a0805', 'dusk blue': '#82a0a4'}
PAIRS = [('dial ink (deep brown) on dial cream', '#411f16', '#facaa1', 'the Roman and Arabic numerals'),
         ('hands (oxblood) on dial cream', '#643633', '#facaa1', 'the hour and minute hands'),
         ('candle gold (marigold) on ink brown', '#eb8739', '#1a0805', 'lit windows and candles at night'),
         ('cream on ink brown', '#facaa1', '#1a0805', 'the lit dial face at night'),
         ('violet on cream', '#7058c4', '#facaa1', 'papel picado cut-outs on cream plaster'),
         ('marigold on violet', '#eb8739', '#7058c4', 'marigold mounds against the dusk sky'),
         ('dusk blue on terracotta', '#82a0a4', '#9a4532', 'door and shutter accents on plaster')]

if __name__ == '__main__':
    args = ['--art', str(HERE.parent / 'concept-painting.png'), '--out', str(HERE),
            '--title', 'Marigold Plaza: colour and palette study']
    for n, h in NAMED.items():
        args += ['--named', '%s=%s' % (n, h)]
    for p in PAIRS:
        args += ['--pair', '|'.join(p)]
    raise SystemExit(palette_study.main(args))
