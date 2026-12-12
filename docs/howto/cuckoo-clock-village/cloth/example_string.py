"""The worked example for docs/howto/cuckoo-clock-village/cloth-and-flags.md: one string of eight printed cloths.

A 4.8 m cord sagging 0.4 m, eight cloths of 0.52 x 0.56 m (Gompa's prayer-flag size) with gaps baked at the 30 % cap,
each showing its own column of an eight-design strip. Writes, beside this file:

    example-string.png    front elevation at rest and posed, the top view of the flutter, and the UV layout on the strip
    example-string.json   the numbers: pieces, designs, vertices, triangles, gap range, wave step a piece

    python3 example_string.py [OUT_DIR]

The strip here is a stand-in (eight flat colours with torn bottom edges), not art: a village's strip comes from Codex
(HOWTO, "Texture maps are part of the plan").
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cloth_strings as S  # noqa: E402
import cloth_texture as T  # noqa: E402

A, B, SAG = (0.0, 0.0, 4.0), (4.8, 0.0, 4.0), .4
DESIGNS, STRIP_W, STRIP_H = 8, 512, 64
COLOURS = [(40, 80, 170), (235, 235, 225), (190, 40, 40), (40, 140, 70), (230, 190, 40), (220, 90, 150),
           (240, 130, 40), (120, 70, 160)]


def example():
    return S.build_string('Example', A, B, SAG, shape='cloth', width=.52, height=.56, seed='20261212:cloth:0',
                          designs=DESIGNS)


def stand_in_strip():
    holes = T.tatters(STRIP_W, STRIP_H, DESIGNS)
    rgb = np.zeros((STRIP_H, STRIP_W, 3), np.uint8)
    for j, (x0, x1) in enumerate(T.columns(STRIP_W, DESIGNS)):
        rgb[:, x0:x1] = COLOURS[j]
        rgb[:max(2, STRIP_H // 12), x0:x1] = (90, 80, 70)                    # the folded band the cord runs through
    rgb[holes] = 0
    return rgb


def draw(s, out):
    W, H = 800, 600
    img = Image.new('RGB', (W, H), (24, 24, 30))
    d = ImageDraw.Draw(img)
    scale, ox, oz = 140, 60, 40

    def front(p):            # X right, Z up
        return ox + p[0] * scale, oz + (A[2] + .2 - p[2]) * scale

    d.text((ox, 8), 'Front elevation: at rest (grey) and posed by the fin deformer at phase 0.25, amplitude 0.25 (gold)',
           fill=(220, 220, 220))
    for verts, colour in ((s.vertices, (120, 120, 130)),
                          (S.fin_pose(s.vertices, s.uvs, .25, .25), (240, 200, 60))):
        for face in s.faces:
            d.polygon([front(verts[i]) for i in face], outline=colour)
    d.line([front(S.cord_point(A, B, SAG, k / 40)) for k in range(41)], fill=(200, 200, 200))
    top_y = 240
    d.text((ox, top_y - 14), 'Top view (X right, Y away): each cloth\'s tip edge at phases 0, .25, .5, .75; '
           'the cord (white) stays put', fill=(220, 220, 220))
    for k, phase in enumerate((0, .25, .5, .75)):
        posed = S.fin_pose(s.vertices, s.uvs, phase, .25)
        colour = (90 + 50 * k, 160, 240 - 50 * k)
        for f in range(len(s.pieces)):
            p, q = posed[6 * f + 4], posed[6 * f + 5]                         # the v = 1 row
            d.line([(ox + p[0] * scale, top_y + 50 - p[1] * scale), (ox + q[0] * scale, top_y + 50 - q[1] * scale)],
                   fill=colour, width=2)
    d.line([(ox + A[0] * scale, top_y + 50), (ox + B[0] * scale, top_y + 50)], fill=(230, 230, 230))
    strip = Image.fromarray(stand_in_strip())
    path = Path(out).with_name('_uv.png')
    T.uv_layout_png(path, s, STRIP_W, STRIP_H, DESIGNS)
    uv = Image.open(path).convert('RGB')
    path.unlink()
    y = 350
    d.text((ox, y - 14), 'The strip (stand-in colours, torn bottom edges; cord band at the top)', fill=(220, 220, 220))
    img.paste(strip, (ox, y))
    y += STRIP_H + 30
    d.text((ox, y - 14), 'Each cloth\'s u range on its design column (cloth index below)', fill=(220, 220, 220))
    img.paste(uv, (ox, y))
    img.save(out)


def numbers(s):
    actors, pieces, verts, tris = S.counts([s])
    gaps = [(q.left - p.right) / min(p.right - p.left, q.right - q.left) for p, q in zip(s.pieces, s.pieces[1:])]
    return {'actors': actors, 'pieces': pieces, 'vertices': verts, 'triangles_single_sided': tris,
            'designs': [p.design for p in s.pieces], 'gap_share_min': round(min(gaps), 3),
            'gap_share_max': round(max(gaps), 3), 'wave_radians_per_piece': round(S.wave_per_piece(DESIGNS), 4),
            'cord_m': round(S.cord_length(A, B), 3), 'sag_m': SAG}


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    s = example()
    assert not S.gap_problems(s), S.gap_problems(s)
    draw(s, out / 'example-string.png')
    (out / 'example-string.json').write_text(json.dumps(numbers(s), indent=2) + '\n')
    print(json.dumps(numbers(s)))
