#!/usr/bin/env python3
"""Trace the painted skyline of a front and write outlines.json (committed; tests/test_advent_fronts.py reads it).

docs/plans/2026-12-03-advent-building-detail.md, Phase 1. Where an art paints slate roof behind its parapet (day 13), the
stone is pale and the slate dark, so the top of the pale stone in each column is the skyline the model has to follow. The
result is one art v (0 top, 1 bottom) per column at COLS columns; snow flakes are removed by an opening first. fronts.py
holds the simplified convex pieces the generator extrudes, and the test compares their envelope with this trace.
Run from anywhere:  python3 wflevels/advent_24_buildings/trace_outline.py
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
ARTS = {13: 'gothic-unlit-concept.png'}
STONE = 130                                  # mean RGB above this is stone or snow; the slate behind is about 80


def skyline(name: str):
    grey = np.asarray(Image.open(SRC / name).convert('RGB'), dtype=float).mean(axis=2)
    pale = ndi.binary_opening(grey > STONE, structure=np.ones((5, 3)))
    rows = pale.shape[0]
    top = np.array([np.argmax(pale[:, c]) for c in range(pale.shape[1])]) / rows
    edges = np.linspace(0, len(top), COLS + 1).round().astype(int)     # equal bins: column k covers u in [k, k+1) / COLS
    return [round(float(np.median(top[a:b])), 4) for a, b in zip(edges, edges[1:])]


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        sys.exit(0)
    out = {str(n): {'columns': COLS, 'top_v': skyline(f)} for n, f in sorted(ARTS.items())}
    (HERE / 'outlines.json').write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print({n: len(o['top_v']) for n, o in out.items()})
