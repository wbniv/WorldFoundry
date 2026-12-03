#!/usr/bin/env python3
"""Find every window of every painted front and write windows.json (committed; the generator reads it).

docs/plans/2026-12-03-advent-building-detail.md, Phase 2. The lit art of a pair differs from its unlit art exactly at the
windows (the glow), so connected regions of that difference are the window rectangles, in art coordinates (u right, v down,
0..1). Merged or huge regions (a whole shopfront, a glazed gable) are dropped here; the generator also drops anything that
does not sit on the wall. Run from anywhere:  python3 wflevels/advent_24_buildings/trace_windows.py
"""
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
SRC = HERE / 'textures/src'
S = 314                                     # working resolution; a window is at least about 5 x 6 pixels


def pairs():
    text = (HERE / 'blender_create_advent_24_buildings.py').read_text()
    return {int(n): (u, l) for n, u, l in re.findall(r"^\s+(\d+): \('([^']+)', '([^']+)'\)", text, re.M)}


def windows(unlit, lit):
    load = lambda f: np.asarray(Image.open(SRC / f).convert('RGB').resize((S, S)), dtype=float) / 255
    mask = (load(lit) - load(unlit)).mean(axis=2) > 0.10
    mask = ndi.binary_opening(ndi.binary_closing(mask, iterations=2), iterations=1)
    labels, _ = ndi.label(mask)
    found = []
    for i, sl in enumerate(ndi.find_objects(labels), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if (labels[sl] == i).sum() < 60 or h < 6 or w < 5 or h > 0.30 * S or w > 0.30 * S:
            continue
        found.append([round(sl[1].start / S, 4), round(sl[0].start / S, 4), round(sl[1].stop / S, 4), round(sl[0].stop / S, 4)])
    return sorted(found, key=lambda b: (b[1], b[0]))


if __name__ == '__main__':
    out = {str(n): windows(u, l) for n, (u, l) in sorted(pairs().items())}
    (HERE / 'windows.json').write_text(json.dumps(out, indent=0, separators=(',', ':')) + '\n')
    print({n: len(w) for n, w in out.items()})
