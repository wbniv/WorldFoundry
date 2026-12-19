"""Broken strokes in the wheat, plaster and indigo palette of the Auvers study."""

import math
import numpy as np

SIZE = 512
PAINT = dict(
    ink="151e39",
    blue="32509a",
    lake="407acf",
    sky="87bfd8",
    slate="314576",
    cream="f7dea2",
    ivory="fff3c4",
    lime="bac258",
    olive="889445",
    green="526c46",
    cypress="183939",
    teal="235857",
    straw="ebca4b",
    sun="ffe571",
    amber="e99829",
    ochre="be792a",
    earth="9d5133",
    red="cc4936",
    road="dec486",
    wood="663931",
    violet="484376",
    shadow="6b7061",
    tile="ba5d37",
    white="fff1d5",
)


def material_for(name):
    return (
        "glow"
        if name.startswith(("Dial", "Hand", "Lamp", "Owl", "Panel", "Star"))
        else "plain"
    )


def uv_material(key, x, y, z):
    i = list(PAINT).index(key)
    if key in ("sun", "ink"):
        return ((i % 8 + 0.5) / 8, (i // 8 + 0.5) / 8)
    return (
        (i % 8 + 0.5 + 0.44 * math.sin(0.8 * x + 0.4 * y)) / 8,
        (i // 8 + 0.5 + 0.44 * math.sin(0.7 * z - 0.45 * y)) / 8,
    )


def pixels():
    rng = np.random.default_rng(789)
    image = np.ones((SIZE, SIZE, 4), np.float32)
    y, x = np.mgrid[:64, :64]
    for i, color in enumerate(PAINT.values()):
        u, v = i % 8 * 64, i // 8 * 64
        rgb = np.array(list(bytes.fromhex(color))) / 255
        t = y + 4 * np.sin(x * 0.09 + y * 0.07)
        strokes = rng.uniform(0.91, 1.09, (32, 8))[(t // 3).astype(int), x // 8]
        image[v : v + 64, u : u + 64, :3] = rgb * strokes[..., None]
    return image.clip(0, 1).ravel()


# Row order in the source painting. Keep a gutter on all sides after downsampling.
SWATCHES = (
    "hay",
    "needles",
    "grass",
    "stucco",
    "shingle",
    "terracotta",
    "paving",
    "shutter",
    "yellow",
)


def paint_uv(key, u, v):
    tile = SWATCHES.index(key)
    return ((tile % 3 + 0.035 + 0.93 * u) / 3, (2 - tile // 3 + 0.035 + 0.93 * v) / 3)
