"""The weathered copper of day 17's roof, painted in code (Will, 2026-12-17: "let's say it's copper patina", "add the seams and weathering").

The roof keeps the green it had. On it: standing seams every half metre, thin and a little darker, running down each slope from corner to corner; faint
streaks below the ridge where the rain runs; and a few brown patches by the eaves and the hips, where copper stays dark. fronts.COPPER_ROWS gives each face its
own rows, so each keeps the light the plain face had.
"""
from __future__ import annotations

import numpy as np

import fronts

BROWN = (.42, .34, .26)


def _smooth(noise: np.ndarray, passes: int, axis: int) -> np.ndarray:
    for _ in range(passes):
        noise = (np.roll(noise, 1, axis) + 2 * noise + np.roll(noise, -1, axis)) / 4
    return (noise - noise.mean()) / noise.std()


def painting(colours, faces) -> np.ndarray:
    """The texture, rows from the top, RGB 0 to 1. colours: the shaded plain green of each face; faces: their corners, in fronts._frustum's order."""
    n = fronts.COPPER_PX
    rng = np.random.default_rng(17122026)
    out = np.empty((n, n, 3))
    metres = (np.arange(n) + .5 - n / 2) / n * fronts.COPPER_M
    edges = [0] + [(a[1] + b[0]) // 2 for a, b in zip(fronts.COPPER_ROWS, fronts.COPPER_ROWS[1:])] + [n]      # a band's margin carries on its own colours
    for face, (r0, r1) in enumerate(fronts.COPPER_ROWS):
        rows = np.arange(edges[face], edges[face + 1])
        t = np.clip((rows - r0) / (r1 - r0), 0, 1)[:, None]                                            # 0 at the ridge, 1 at the eaves
        lo, hi, pitch = fronts.copper_seams(face, faces[face if face < 4 else 0])                      # the top goes on from the front slope
        seam = np.abs((metres - lo) / pitch - np.round((metres - lo) / pitch)) * pitch
        line = np.clip(1.5 - seam / (fronts.COPPER_M / n), 0, 1)[None, :]                               # about two pixels wide, with soft edges
        streak = _smooth(rng.standard_normal(n), 2, 0)[None, :] * (.35 + .65 * t)
        blotch = _smooth(_smooth(rng.standard_normal((len(rows), n)), 30, 1), 12, 0)
        near = np.clip(1 - np.minimum(metres - lo, hi - metres) / 1.4, 0, 1)[None, :]                           # 1 at the corners
        worn = np.clip(blotch - 1.15, 0, 1) * (.25 + .75 * np.maximum(near, t ** 3)) * (0.3 if face == 4 else 1)
        shade = 1 - .17 * line + .018 * streak
        green = np.array(colours[face])[None, None, :] * shade[..., None]
        k = np.clip(worn * .75, 0, .5)[..., None]
        out[rows] = green * (1 - k) + np.array(BROWN) * (np.mean(colours[face]) / .72) * k
    return np.clip(out, 0, 1)
