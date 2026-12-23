"""Compare one simulated hour of screen occupancy for a fixed Walden shot."""

import argparse
from math import cos, sin, hypot, tau
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from screensaver_drift import framing  # noqa: E402


def rim():
    # Project the centreline at the same 60 degree vertical lens as the
    # scene. A 16-pixel band encloses the bark, including its irregularities.
    points = []
    for i in range(361):
        a = tau * i / 360
        x, z = -0.86 + 1.2 * cos(a), 1.2 * sin(a) - 0.65
        depth = (3.35**2 - 0.63 * z) / hypot(3.35, 0.63)
        factor = 270 * 3**0.5 / depth
        points.append(
            (480 + x * factor, 270 - 3.35 * (z + 0.63) / hypot(3.35, 0.63) * factor)
        )
    mask = Image.new("L", (960, 540))
    ImageDraw.Draw(mask).line(points, 1, width=16, joint="curve")
    return mask


def heat(count, samples, path):
    # A common square-root scale keeps brief visits visible on both plates.
    stops = np.array(
        [[13, 30, 46], [22, 105, 122], [82, 203, 182], [255, 192, 92], [255, 250, 220]]
    )
    x = np.sqrt(count / samples)
    rgb = np.stack(
        [np.interp(x, np.linspace(0, 1, len(c)), c) for c in stops.T], axis=2
    )
    Image.fromarray(rgb.astype("uint8")).save(path)


def study(still, counter, out):
    width, height = still.size
    assert still.size == counter.size == (960, 540)
    samples = 3600
    bright = np.asarray(still.convert("L")) >= 165
    # A matched counter-on capture isolates the actual glyphs. Hold the
    # number still to measure position alone, even when the FPS varies.
    digits = (np.asarray(counter.convert("L")) >= 165) & ~bright
    y, x = np.nonzero(digits)
    assert len(y) and x.min() > 800 and y.min() > 480
    heat(bright | digits, 1, out / "still.png")
    wood = rim()
    # Encode the two binary masks together for one nearest-neighbour lookup.
    masks = Image.fromarray(np.asarray(wood) * 2 + bright.astype("uint8"))
    occupancy = np.zeros((3, height, width), dtype=np.uint16)
    first_clear = [None] * 3
    for t in range(samples):
        dx, dy, k = framing(t)
        shift_x, shift_y = width * dx, height * dy
        inverse = (
            1 / k,
            0,
            (width * 0.5 * (k - 1) - shift_x) / k,
            0,
            1 / k,
            (height * 0.5 * (k - 1) - shift_y) / k,
        )
        moved = np.asarray(masks.transform(still.size, Image.Transform.AFFINE, inverse))
        occupancy[0] += moved & 1
        occupancy[1] += moved >> 1
        occupancy[
            2,
            y - int(height * 0.5 * (k - 1) - shift_y),
            x - int(width * 0.5 * (k - 1) - shift_x),
        ] += 1
        for i in range(3):
            if first_clear[i] is None and occupancy[i].max() < t + 1:
                first_clear[i] = t
    for i, name in enumerate(("bright scene", "wood band", "FPS glyphs")):
        print(
            name, "peak seconds", occupancy[i].max(), "first clearance", first_clear[i]
        )
        assert first_clear[i] is not None
    combined = occupancy[0] + occupancy[2]
    heat(combined, samples, out / "moving.png")
    heat(occupancy[1], samples, out / "rim.png")
    print(
        "fixed bright pixels",
        np.count_nonzero(bright | digits),
        "moving footprint",
        np.count_nonzero(combined),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    study(
        Image.open(args.out / "winter.png"),
        Image.open(args.out / "nightfps.png"),
        args.out,
    )
