#!/usr/bin/env python3
"""Trace the painted skyline of a front and write outlines.json (committed; tests/test_advent_fronts.py reads it).

docs/plans/2026-12-03-advent-building-detail.md, Phase 1. The result is one art v (0 top, 1 bottom) per column at COLS
columns, the top of the building in that column. Two ways to find it, per art:

  pale   (day 13) the art paints slate roof behind its parapet: the stone is pale and the slate dark, so the top of the
         pale stone in each column is the skyline; snow flakes are removed by an opening first
  sky    (days 3, 8, 12, 14, 17, 19) the art paints a backdrop (sky, or day 3's brick) above the building: pixels within
         SKY_TOL of the colour at the two top corners that connect to the top edge are backdrop, everything below them is
         the building; an art whose top row is all building (17, 19) traces as v 0 everywhere

fronts.py holds the shapes the generator builds, and tests/test_advent_fronts.py compares their painted envelope with
this trace. Run from anywhere:  python3 wflevels/advent_24_buildings/trace_outline.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
SRC = HERE / 'textures/src'
COLS = 256
# (art, mode[, the narrowest feature kept, in px: day 12's iron cresting is left out])
ARTS = {3: ('dutch-unlit-concept.png', 'sky'), 8: ('temple-unlit-concept.png', 'sky'),
        12: ('station-clockless-concept.png', 'sky', 27), 13: ('gothic-unlit-concept.png', 'pale'),
        14: ('pagoda-unlit-concept.png', 'sky'), 17: ('greenhouse-unlit-concept.png', 'sky'),
        19: ('library-unlit-concept.png', 'sky')}
STONE = 130                                  # pale: mean RGB above this is stone or snow; the slate behind is about 80
SKY_TOL = 45                                 # sky: RGB distance from the corner colour that still counts as backdrop


def _columns(top):
    edges = np.linspace(0, len(top), COLS + 1).round().astype(int)     # equal bins: column k covers u in [k, k+1) / COLS
    return [round(float(np.median(top[a:b])), 4) for a, b in zip(edges, edges[1:])]


def skyline(name: str, mode: str = 'pale', thin: int = 5):
    rgb = np.asarray(Image.open(SRC / name).convert('RGB'), dtype=float)
    rows = rgb.shape[0]
    if mode == 'pale':
        building = ndi.binary_opening(rgb.mean(axis=2) > STONE, structure=np.ones((5, 3)))
    else:
        soft = ndi.uniform_filter(rgb, size=(9, 9, 1))           # average out brick mortar and snow flakes first
        corner = np.median(np.concatenate([soft[:12, :32].reshape(-1, 3), soft[:12, -32:].reshape(-1, 3)]), axis=0)
        near = ndi.binary_opening(np.sqrt(((soft - corner) ** 2).sum(axis=2)) < SKY_TOL, iterations=2)
        labels, _ = ndi.label(near)
        sky = np.isin(labels, [k for k in np.unique(labels[0]) if k])
        building = ndi.binary_opening(~sky, structure=np.ones((9, thin)))
    top = np.array([np.argmax(building[:, c]) if building[:, c].any() else rows for c in range(building.shape[1])]) / rows
    return _columns(top)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        sys.exit(0)
    out = {str(n): {'columns': COLS, 'mode': a[1], 'top_v': skyline(*a)} for n, a in sorted(ARTS.items())}
    (HERE / 'outlines.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print({n: len(o['top_v']) for n, o in out.items()})
