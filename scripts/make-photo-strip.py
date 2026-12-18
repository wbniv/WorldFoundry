#!/usr/bin/env python3
"""make-photo-strip.py: join pictures into one wide, short strip for a document's section header.

Each picture is centre-cropped to the same height and to at most MAX_ASPECT wide, the pictures are
laid side by side with a thin gap on the World Foundry surface colour, and the strip is scaled to
WIDTH pixels. Pictures are read from a git revision, so a sparse checkout works.

usage: make-photo-strip.py [--rev REV] [--width W] [--height H] OUT.png PATH [PATH ...]
       make-photo-strip.py -h | --help

PATH may end in @x,y,w,h (fractions 0..1) to crop that region first, for pictures whose subject
is off centre.
"""
import argparse, io, subprocess, sys
from PIL import Image

SURFACE = (0x1a, 0x17, 0x14)   # worldfoundry.org --color-surface
GAP = 6
MAX_ASPECT = 1.9


def load(rev, spec):
    path, _, box = spec.partition('@')
    data = subprocess.run(['git', 'show', f'{rev}:{path}'], check=True, capture_output=True).stdout
    im = Image.open(io.BytesIO(data)).convert('RGB')
    if box:
        x, y, w, h = (float(v) for v in box.split(','))
        W, H = im.size
        im = im.crop((int(x * W), int(y * H), int((x + w) * W), int((y + h) * H)))
    return im


def fit(im, h):
    w = round(im.width * h / im.height)
    im = im.resize((w, h), Image.LANCZOS)
    maxw = round(h * MAX_ASPECT)
    if w > maxw:
        left = (w - maxw) // 2
        im = im.crop((left, 0, left + maxw, h))
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rev', default='HEAD')
    ap.add_argument('--width', type=int, default=2400)
    ap.add_argument('--height', type=int, default=300, help='height of each picture before the final scale')
    ap.add_argument('out')
    ap.add_argument('paths', nargs='+')
    a = ap.parse_args()
    ims = [fit(load(a.rev, p), a.height) for p in a.paths]
    total = sum(i.width for i in ims) + GAP * (len(ims) - 1)
    strip = Image.new('RGB', (total, a.height), SURFACE)
    x = 0
    for i in ims:
        strip.paste(i, (x, 0))
        x += i.width + GAP
    strip = strip.resize((a.width, round(a.height * a.width / total)), Image.LANCZOS)
    strip.save(a.out, optimize=True)
    print(f'{a.out}: {strip.width}x{strip.height} from {len(ims)} pictures')


if __name__ == '__main__':
    sys.exit(main())
