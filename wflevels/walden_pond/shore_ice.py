"""One pond-space freeze order for the shader, fallback meshes and clock."""

from functools import lru_cache

import numpy as np

FAR = 0.65 / 63.35
BANDS = 16


def shelter(u, v):
    # In bank UVs, v is height above water divided by horizontal distance.
    # Compose the pools in the visible part of the pond.
    v = (v - FAR) / 0.83

    def pool(x, y, w, h):
        return np.exp(-(((u - x) / w) ** 2 + ((v - y) / h) ** 2))

    bank = (
        0.49 * pool(0.03, 0.75, 0.25, 0.43)
        + 0.32 * pool(0.78, 0.06, 0.29, 0.24)
        + 0.61 * pool(0.92, 0.66, 0.12, 0.64)
        + 0.20 * pool(0.23, 0.14, 0.25, 0.09)
    )
    deep = (
        0.95 * pool(0.36, 0.50, 0.31, 0.16)
        + 0.73 * pool(0.71, 0.27, 0.17, 0.08)
        + 0.64 * pool(0.59, 0.79, 0.31, 0.12)
        + 0.28 * pool(0.51, 0.24, 0.37, 0.31)
    )
    ripple = (
        0.04 * np.sin(51 * v + 13 * u)
        + 0.05 * np.cos(31 * u + 18 * v)
        + 0.021 * np.cos(89 * v - 27 * u)
        + 0.009 * np.sin(445 * v + 131 * u)
    )
    return deep - bank + ripple


@lru_cache(maxsize=1)
def visible():
    # Invert the fixed lens at screen sample centres. Do not give offscreen
    # parts of the texture or the sky a vote in the coverage percentiles.
    pitch = np.arctan(0.63 / 3.35)
    x = (np.arange(480) + 0.5 - 240) / 240
    y = (np.arange(270) + 0.5 - 135) / 240
    v = np.tan(pitch + np.arctan(y))
    v = v[v >= FAR, None]
    u = 0.5 + x * (np.cos(pitch) + v * np.sin(pitch)) / 2.4
    return np.sort(shelter(u, v).ravel())


def order(u, v):
    samples = visible()
    return np.searchsorted(samples, shelter(u, v)) / len(samples)


def dial_range():
    # Crossfade as the middle third of the reflected sapling freezes.
    a = np.linspace(0, np.pi, 257)
    u = 0.5 + (-0.86 + 1.2 * np.cos(a)) / (2.4 * 3.35)
    v = (0.65 + 1.2 * np.sin(a)) / 3.35
    return np.quantile(order(u, v), [1 / 3, 2 / 3])


def clip(poly, boundary, above):
    result = []
    a = poly[-1]
    for b in poly:
        if (a[2] < boundary) != (b[2] < boundary):
            lo, hi = sorted((a, b), key=lambda p: p[2])
            t = (boundary - lo[2]) / (hi[2] - lo[2])
            result.append(
                (lo[0] + (hi[0] - lo[0]) * t, lo[1] + (hi[1] - lo[1]) * t, boundary)
            )
        if (b[2] >= boundary) == above:
            result.append(b)
        a = b
    return result


def contours():
    """Split a shared triangular grid on isocontours, in front-face order."""
    u, v = np.meshgrid(np.linspace(0, 1, 41), np.linspace(FAR, 1, 29))
    # Snap cuts close to a grid vertex onto it on every incident triangle.
    ranks = order(u, v) * BANDS
    ranks = np.where(abs(ranks - ranks.round()) < 0.01, ranks.round(), ranks)
    grid = np.stack((u, v, ranks), axis=2).tolist()
    for far, near in zip(grid, grid[1:]):
        for a, b, c, d in zip(near, near[1:], far[1:], far):
            for tri in ((a, b, c), (a, c, d)):
                low, high = sorted(p[2] for p in tri)[::2]
                for band in range(min(int(low), BANDS - 1), min(int(high) + 1, BANDS)):
                    polygon = clip(tri, band, True)
                    if band < BANDS - 1:
                        polygon = clip(polygon, band + 1, False)
                    for p, q in zip(polygon[1:], polygon[2:]):
                        r = polygon[0]
                        area = (p[0] - r[0]) * (q[1] - r[1]) - (p[1] - r[1]) * (
                            q[0] - r[0]
                        )
                        if area < -1e-10:
                            yield band, [(x, y) for x, y, _ in (r, p, q)]
