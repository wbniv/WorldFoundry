"""Load panel 8724 colours and export the painted material and sky maps for textile."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = (
    HERE.parents[1]
    / "docs/plans/2026-12-20-bruegel-winter-village/bruegel-1565-rmfab-8724.json"
)
TILES = ("snow", "ice", "wall", "timber")
COLORS = [tuple(e["rgb"]) for e in json.loads(SOURCE.read_text())["palette"]]
# Garment accents at (502,1079), (606,1150), (847,878) in the archived 1920px panel.
PALETTE = dict(
    zip(
        "straw ochre mist strawshade buff stone wood russet umber bark ink ivory".split(),
        COLORS,
    )
)
PALETTE.update(
    rim=COLORS[5], red=(149, 81, 44), green=(74, 81, 40), slate=(105, 86, 44)
)


def make():
    from PIL import Image

    for name, size in [
        ("textures/winter.png", (1024, 1024)),
        ("textures/haze.png", (1024, 256)),
    ]:
        with Image.open(HERE / name) as source:
            if source.mode != "RGB" or source.size != size:
                raise ValueError(f"{name} must be an RGB texture at {size}")
            source.save(HERE / Path(name).with_suffix(".tga").name)


if __name__ == "__main__":
    make()
