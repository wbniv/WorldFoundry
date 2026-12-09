#!/usr/bin/env python3
"""Paint Yule Lads' Cove's daylight skydome panorama procedurally: open Atlantic across the front half, distant low
volcanic slopes over moss across the back, broken cloud overhead. No buildings, people, animals or text.

Original procedural art (NumPy, a fixed seed), so the panorama is reproducible from the repository; it is the
source sky_dome.py tints for dusk and night. HOWTO "Building a skydome" step 1: about 3:1, plain ground along the
bottom; its horizon is HORIZON_V of the way down. Columns run with the dome's u: u = 0 faces +x (the waterfall side),
0.25 faces -y (the sea, behind the front camera), 0.5 faces -x (the headland), 0.75 faces +y (the ridge).

    python3 wflevels/iceland_cuckoo_village/paint_sky.py      # -> iceland-panorama-source.png
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 2172, 724
HORIZON_V = 0.62
SEED = 1212


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def periodic_noise(rng, rows, cols, cells_x, cells_y):
    """Value noise, periodic across the columns (the panorama's seam), smooth (cubic) between lattice points."""
    grid = rng.random((cells_y + 1, cells_x))
    y = np.linspace(0, cells_y, rows, endpoint=False)[:, None]
    x = np.linspace(0, cells_x, cols, endpoint=False)[None, :]
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    x1 = (x0 + 1) % cells_x
    y1 = np.minimum(y0 + 1, cells_y)
    a, b = grid[y0, x0], grid[y0, x1]
    c, d = grid[y1, x0], grid[y1, x1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fractal(rng, rows, cols, base_x, base_y, octaves=5):
    total, amp, norm = np.zeros((rows, cols)), 1.0, 0.0
    for o in range(octaves):
        total += amp * periodic_noise(rng, rows, cols, base_x * 2 ** o, base_y * 2 ** o)
        norm += amp
        amp *= 0.5
    return total / norm


def paint():
    rng = np.random.default_rng(SEED)
    v = (np.arange(H)[:, None] + 0.5) / H                       # 0 at the top
    u = (np.arange(W)[None, :] + 0.5) / W
    hv = HORIZON_V
    img = np.zeros((H, W, 3))
    # the sky: deep blue overhead to a pale, slightly warm horizon
    s = np.clip(v / hv, 0, 1)
    zenith, horizon = np.array([70, 118, 172]), np.array([204, 218, 226])
    sky = zenith + (horizon - zenith) * (s ** 1.6)[..., None]
    # broken cloud: denser toward the middle of the sky, thinning near the horizon and the zenith
    n = fractal(rng, H, W, 9, 5)
    band = smooth(0.08, 0.35, v) * (1 - smooth(0.50, hv - 0.03, v))
    cover = smooth(0.50, 0.70, n * (0.75 + 0.45 * band))
    shade = fractal(rng, H, W, 18, 10, 3)
    cloud = np.array([238, 240, 242]) - (np.array([70, 64, 56]) * (shade * smooth(0.3, 0.6, v))[..., None])
    sky = sky * (1 - cover[..., None] * 0.92) + cloud * cover[..., None] * 0.92
    img[:] = sky
    # where the land lies: the back half (u 0.5 to 1), fading in round the sides; the front half is open sea
    land = np.clip(smooth(0.46, 0.56, u) + (1 - smooth(0.0, 0.07, u)), 0, 1)     # wraps through u = 0 (the seam)
    # distant low volcanic slopes: broad shields and a flat-topped table mountain, hazy blue-grey, no snow
    h = np.zeros(W)
    uu = u[0]
    for centre, width, height, flat in ((0.58, 0.10, 0.07, 0.0), (0.68, 0.07, 0.10, 0.45), (0.80, 0.13, 0.06, 0.0),
                                        (0.90, 0.06, 0.085, 0.35), (0.97, 0.05, 0.04, 0.0), (0.52, 0.04, 0.03, 0.0)):
        d = np.abs((uu - centre + 0.5) % 1.0 - 0.5) / width
        prof = np.clip(1 - d, 0, 1)
        prof = np.minimum(prof / max(1 - flat, 1e-3), 1.0) if flat else prof ** 1.3
        h = np.maximum(h, height * prof)
    h += 0.014 * (fractal(rng, 1, W, 60, 1, 4)[0] - 0.5) * (h > 0.004)
    h *= land[0]
    top = hv - h                                                 # the silhouette's row (as a fraction from the top)
    hill = (v >= top[None, :]) & (v < hv)
    depth = np.clip((v - top[None, :]) / np.maximum(h[None, :], 1e-3), 0, 1)
    slope = np.array([112, 126, 138]) + (np.array([84, 96, 92]) - np.array([112, 126, 138])) * depth[..., None]
    rough = fractal(rng, H, W, 60, 20, 3)[..., None]
    slope = slope * (0.9 + 0.2 * rough)
    img = np.where(hill[..., None], slope, img)
    # below the horizon: the sea in front, moss and lava fields behind, plain toward the bottom (the dome's nadir)
    below = v >= hv
    g = np.clip((v - hv) / (1 - hv), 0, 1)
    streak = fractal(rng, H, W, 6, 90, 3)[..., None]
    sea = np.array([150, 176, 186]) + (np.array([52, 84, 102]) - np.array([150, 176, 186])) * (smooth(0, 0.25, g) ** 0.7)[..., None]
    sea = sea * (0.95 + 0.1 * streak)
    moss = np.array([96, 112, 84]) + (np.array([62, 74, 52]) - np.array([96, 112, 84])) * smooth(0, 0.3, g)[..., None]
    moss = moss * (0.88 + 0.24 * rough)
    ground = sea * (1 - land[..., None]) + moss * land[..., None]
    img = np.where(below[..., None], ground, img)
    return np.clip(img, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    out = HERE / 'iceland-panorama-source.png'
    Image.fromarray(paint(), 'RGB').save(out, optimize=True)
    print(f'{out} ({W} x {H}, horizon at {HORIZON_V:.2f} of the height)')
