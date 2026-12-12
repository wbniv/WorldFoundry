#!/usr/bin/env python3
"""Re-cut Codex's papel picado sheet (src/papel-picado.png, eight banners in a 4 x 2 grid on black) into the one-row strip
the fin deformer needs: src/papel-picado-strip.png, eight designs side by side, each the full image height.

    python3 slice_papel_picado.py [-h]

Why (the Cloudgate Gompa prayer-flag rule, docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md, "How a flag reaches
its bank"): the engine keeps one UV per vertex and the fin deformer reads it, v = 0 on the cord and 1 at the tip, so v
must span the whole image height and cannot pick a row. A flag picks its design only through u: the renderer drops each
triangle's whole part of u (Material::InitPrimitive), so flag f samples design f mod 8 if its u runs (f + t) / 8 for t in
0.06 to 0.94. A 4 x 2 grid is therefore unusable as it stands; this script moves Codex's pixels, it paints nothing.

Each banner is found as the bounding box of non-black pixels in its grid cell, cropped with its folded top band at the
top (the cord, v = 0) and its scalloped edge at the bottom (the tip, v = 1), scaled to a common 300 x 330 cell, and laid
left to right in Codex's reading order. Black stays black: textile cooks it to the zero texel, and `wf_alpha_cutout`
discards it, so the cut-outs are real holes. Near-black dither from the 256-colour encoding is snapped to pure black,
and every other pixel is kept off pure black, so only the background and the holes are cut.
"""
import datetime
import hashlib
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CELL_W, CELL_H = 300, 330
COLS, ROWS = 4, 2
NEAR_BLACK = 40          # summed RGB below this is background or a hole


def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__)
        return 0
    sheet = Image.open(HERE / 'src' / 'papel-picado.png').convert('RGB')
    W, H = sheet.size
    strip = Image.new('RGB', (CELL_W * COLS * ROWS, CELL_H))
    for k in range(COLS * ROWS):
        r, c = divmod(k, COLS)
        cell = sheet.crop((c * W // COLS, r * H // ROWS, (c + 1) * W // COLS, (r + 1) * H // ROWS))
        mask = cell.convert('L').point(lambda v: 255 if v > 18 else 0)
        box = mask.getbbox()
        banner = cell.crop(box).resize((CELL_W, CELL_H), Image.LANCZOS)
        px = banner.load()
        for y in range(CELL_H):
            for x in range(CELL_W):
                p = px[x, y]
                if sum(p) < NEAR_BLACK:
                    px[x, y] = (0, 0, 0)
                elif max(p) < 9:                 # would cook to the zero texel: lift it
                    px[x, y] = (9, 9, 9)
        strip.paste(banner, (k * CELL_W, 0))
    out = HERE / 'src' / 'papel-picado-strip.png'
    strip.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out, optimize=True)
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    with open(HERE / 'PROVENANCE.md', 'a') as f:
        f.write(f'- `src/papel-picado-strip.png` ({strip.size[0]} × {strip.size[1]}): re-cut {datetime.date.today().isoformat()} by '
                f'`slice_papel_picado.py` from `src/papel-picado.png` (no new Codex image): the eight banners in one row, each full height, '
                f'for the fin deformer\'s UV rule. SHA-256 `{sha}`.\n')
    print(out, strip.size)
    return 0


if __name__ == '__main__':
    sys.exit(main())
