#!/usr/bin/env python3
"""Paint the ducks' plumage: one side view each, edges bled outward, then packed into one atlas.

Runs on the host with Chrome, like the poster. Writes textures/<kind>.png (1024 x 512),
walden-ducks-atlas.png (1024 x 1024, five of eight cells used) and atlas.json.
"""

import io
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
from scipy import ndimage

import ducks
from ducks import art

HERE = Path(__file__).resolve().parent
OUT = HERE / "textures"
ERODE = 2  # px of antialiased silhouette edge dropped before the colours are bled outward


def side_view(tab, kind):
    w, h = ducks.MASTER
    left, top, fw, _ = ducks.frame(kind)
    k = w / fw
    if kind == "duckling":
        bird = art.duckling(seed=5, water=False, outline=False)
    else:
        bird = art.duck(kind, water=False, seed=5, outline=False)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" stroke-linejoin="round" stroke-linecap="round">'
        f'{art.defs()}<g transform="scale({k}) translate({-left} {-top})">{bird}</g></svg>'
    )
    tab.set_viewport_size({"width": w, "height": h})
    tab.set_content(f'<body style="margin:0;background:transparent">{svg}</body>')
    return Image.open(io.BytesIO(tab.screenshot(omit_background=True))).convert("RGBA")


def bleed(image):
    """Fill everything outside the bird with the nearest plumage colour."""
    alpha = image.getchannel("A").filter(ImageFilter.MinFilter(2 * ERODE + 1))
    known = np.asarray(alpha) > 200
    rgb = np.asarray(image.convert("RGB"))
    rows, columns = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
    return Image.fromarray(rgb[rows, columns], "RGB"), int(known.sum())


def main():
    ducks.check_outlines()
    OUT.mkdir(exist_ok=True)
    atlas = Image.new("RGB", ducks.ATLAS)
    cells = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
        tab = browser.new_page()
        for kind in ducks.ORDER:
            painted, covered = bleed(side_view(tab, kind))
            leg = Image.new("RGB", (ducks.SWATCH, ducks.SWATCH), art.PAL[kind][8])
            painted.paste(leg, (0, ducks.MASTER[1] - ducks.SWATCH))
            painted.save(OUT / f"{kind}.png")
            x, y = ducks.cell(kind)
            atlas.paste(painted.resize(ducks.CELL, Image.LANCZOS), (x, y))
            cells[kind] = dict(
                name=ducks.DUCKS[kind][0], x=x, y=y, w=ducks.CELL[0], h=ducks.CELL[1], frame=ducks.frame(kind), bird_px=covered
            )
        browser.close()
    atlas.save(HERE / "walden-ducks-atlas.png")
    manifest = dict(atlas="walden-ducks-atlas.png", size=ducks.ATLAS, v="from the top edge", cells=cells)
    (HERE / "atlas.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: v["bird_px"] for k, v in cells.items()}))


if __name__ == "__main__":
    main()
