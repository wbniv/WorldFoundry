#!/usr/bin/env python3
"""Build the picture under 'Engine' in docs/investigations/2026-12-18-world-foundry-2026-new-features.md.

Two rows of captures that already exist in the repository (paths below), scaled to a common height per row:

  row 1  mipmapping off and on (Cloudgate Gompa) | see-through Blue Jelly shrimp | Jolt: the marble on the Astra course
         | the editor showing the live Snowgoons level | the on-device object picker
  row 2  real key lighting, Snowgoons before and after | distance level of detail, Advent 24 Buildings with Detail LOD on and off
         (captured by scripts/capture-engine-feature-shots.py --lod-far)

    python3 scripts/build-engine-strip.py            # writes the report's engine.png
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUT = DOCS / 'investigations/2026-12-18-world-foundry-2026-new-features/engine.png'
WIDTH, GAP = 2400, 4
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def load(path: str, box=None) -> Image.Image:
    im = Image.open(DOCS / path).convert('RGB')
    return im.crop(box) if box else im


def pair(a: Image.Image, b: Image.Image, la: str, lb: str) -> Image.Image:
    h = min(a.height, b.height)
    a, b = (i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in (a, b))
    out = Image.new('RGB', (a.width + GAP + b.width, h), 'black')
    out.paste(a, (0, 0))
    out.paste(b, (a.width + GAP, 0))
    return out


def label(im: Image.Image, text: str, x: int) -> None:
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, max(14, im.height // 22))
    w = d.textlength(text, font=f)
    d.rectangle((x, 0, x + w + 16, f.size + 12), fill=(0, 0, 0))
    d.text((x + 8, 5), text, font=f, fill='white')


def row(parts: list[Image.Image]) -> Image.Image:
    total = sum(p.width * 1000 // p.height for p in parts)          # widths at a common height of 1000
    h = round((WIDTH - GAP * (len(parts) - 1)) * 1000 / total)
    parts = [p.resize((round(p.width * h / p.height), h), Image.LANCZOS) for p in parts]
    out = Image.new('RGB', (sum(p.width for p in parts) + GAP * (len(parts) - 1), h), 'black')
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width + GAP
    return out.resize((WIDTH, round(out.height * WIDTH / out.width)), Image.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', type=Path, default=OUT)
    args = ap.parse_args()
    shrimp = load('diagnostics/engine-feature-shots-2026-12-19/shrimp-source-strip.png', (525, 0, 1012, 274))
    row1 = row([
        load('investigations/2026-12-12-gompa-30-fps-and-snow-summary/mipmap-off-on.png'),
        shrimp,
        load('plans/2026-09-21-add-marble-astra-to-cd-iff/astra-finish.png'),
        load('diagnostics/engine-feature-shots-2026-12-19/editor-live-snowgoons.png'),    # a crop of the report's wf-edit.png
        load('plans/2026-10-16-runtime-object-editing/evidence/picker/c-after-right.png'),
    ])
    key = pair(load('plans/2026-09-20-relight-swept-levels/snowgoons-before.png'),
               load('plans/2026-09-20-relight-swept-levels/snowgoons-after.png'), 'before', 'after')
    label(key, 'Key lighting: before', 0)
    label(key, 'after', key.width // 2 + GAP)
    box = (700, 230, 1250, 560)
    shots = DOCS / 'diagnostics/engine-feature-shots-2026-12-19'
    lod = pair(Image.open(shots / 'lod-far-lod1-view.png').convert('RGB').crop(box),
               Image.open(shots / 'lod-far-lod0-view.png').convert('RGB').crop(box), 'on', 'off')
    label(lod, 'Detail LOD on: far houses drop their side walls', 0)
    label(lod, 'off', lod.width // 2 + GAP)
    row2 = row([key, lod])
    out = Image.new('RGB', (WIDTH, row1.height + GAP + row2.height), 'black')
    out.paste(row1, (0, 0))
    out.paste(row2, (0, row1.height + GAP))
    out.save(args.out, optimize=True)
    print(f'{args.out}: {out.size}')


if __name__ == '__main__':
    main()
