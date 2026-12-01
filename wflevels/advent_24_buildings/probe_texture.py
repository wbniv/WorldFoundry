#!/usr/bin/env python3
"""Write the texture-budget probe's test card: an N x N TGA with a colour grid, the size in large digits, and
1-pixel line patterns, so an engine capture shows whether the full resolution reached the screen.

docs/plans/2026-12-01-advent-24-buildings.md, Phase 0 result item 4 (the texture budget: "as big as can handle").

    python3 wflevels/advent_24_buildings/probe_texture.py --size 2048 --out wflevels/advent_24_buildings/probe_2048.tga
"""
import argparse
import colorsys

from PIL import Image, ImageDraw


def card(n: int) -> Image.Image:
    im = Image.new('RGB', (n, n))
    d = ImageDraw.Draw(im)
    cells = 16
    c = n // cells
    for j in range(cells):
        for i in range(cells):
            r, g, b = colorsys.hsv_to_rgb(((i + j * 3) % cells) / cells, 0.55 + 0.4 * (j % 2), 0.75 + 0.25 * (i % 2))
            d.rectangle([i * c, j * c, (i + 1) * c - 1, (j + 1) * c - 1], fill=(int(r * 255), int(g * 255), int(b * 255)))
    # 1-pixel black and white line patterns in the middle quarter: a blur turns them grey
    q0, q1 = n * 3 // 8, n * 5 // 8
    d.rectangle([q0, q0, q1, q1], fill=(255, 255, 255))
    for x in range(q0, q1, 2):
        d.line([(x, q0), (x, (q0 + q1) // 2)], fill=(0, 0, 0))
    for y in range((q0 + q1) // 2, q1, 2):
        d.line([(q0, y), (q1, y)], fill=(0, 0, 0))
    # the size in seven-segment-free block digits, readable at any scale
    glyph = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '4': '101101111001001',
             '6': '111100111101111', '8': '111101111101111', '9': '111101111001111'}
    text = str(n)
    s = n // 40
    x0 = n // 16
    for k, ch in enumerate(text):
        bits = glyph[ch]
        for row in range(5):
            for col in range(3):
                if bits[row * 3 + col] == '1':
                    x, y = x0 + (k * 4 + col) * s, n // 16 + row * s
                    d.rectangle([x, y, x + s - 1, y + s - 1], fill=(10, 10, 10))
    d.rectangle([0, 0, n - 1, n - 1], outline=(255, 0, 0), width=max(2, n // 512))
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--size', type=int, required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    card(a.size).save(a.out)
    print(a.out)


if __name__ == '__main__':
    main()
