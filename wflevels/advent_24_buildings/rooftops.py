"""Painted tops for the roofs that were one plain colour (Will, 2026-12-17: "sure, why not?"): the snowy stone decks of the round tower (day 5) and
the gatehouse (day 9), the lighthouse's red metal cap (day 23), and the pagoda's blue glazed tiles (day 14).

Both pictures are painted in code, the same on every build, and replace the plain faces, so they cost no triangles. UVs are (u, v) with v down, in
0 to 1: nothing repeats.
"""
from __future__ import annotations

import math

import numpy as np

PX = 256
# ---- the decks: (u, v) of the middle of each, and the metres the texture's whole width covers
DECK = {5: (.25, .25, 10.9), 23: (.75, .25, 8.4), 9: (.5, .75, 10.6)}
MERLON_9 = .35                                         # the gatehouse's merlons stand this deep on the front edge
STONE, SNOW, RED = np.array((.40, .43, .50)), np.array((.80, .84, .96)), np.array((.60, .15, .15))

# ---- the pagoda: each slope has its own rows, (from, to) in pixels from the ridge down to the eaves, because each has its own light
TILE_M, ROLL, COURSE = 8.2, .32, .34                   # metres across the texture; from roll to roll of tiles; from course to course
ROWS = {'front': (4, 100), 'back': (108, 156), 'end': (164, 188), 'high': (196, 252)}
BLUE = np.array((.19, .275, .43))


def deck_uv(n: int, pts):
    u, v, metres = DECK[n]
    return [(u + p[0] / metres, v - p[1] / metres) for p in pts]


def tile_uv(pts, roof):
    """UVs of a face of one of day 14's two roofs (fronts.Curved): u along the eaves, v down the slope, so the rolls of tiles run down it."""
    mx, my = (sum(p[k] for p in pts) / len(pts) for k in (0, 1))
    end = (abs(mx) - roof.ra) / (roof.a - roof.ra) > abs(my) / roof.b
    r0, r1 = ROWS['end' if end else 'high' if roof.high else 'front' if my < 0 else 'back']
    return [(.5 + p[1 if end else 0] / TILE_M, (r0 + (r1 - r0) * roof.down(p[0], p[1])) / PX) for p in pts]


def _noise(rng, shape, passes):
    a = rng.standard_normal(shape)
    for _ in range(passes):
        for axis in (0, 1):
            a = (np.roll(a, 1, axis) + 2 * a + np.roll(a, -1, axis)) / 4
    return (a - a.mean()) / a.std()


def _over(under, colour, k):
    return under * (1 - k[..., None]) + colour * k[..., None]


def _flags(x, y, size, rng):
    """Stone flags in rows, each its own grey, with dark joints."""
    row = np.floor(y / size)
    along = x / (size * 1.5) + .5 * (row % 2)
    col = np.floor(along)
    tone = rng.uniform(-.06, .06, (64, 64))[row.astype(int) % 64, col.astype(int) % 64]
    joint = np.minimum(np.abs(y / size - np.round(y / size)) * size, np.abs(along - np.round(along)) * size * 1.5)
    return np.clip(STONE + tone[..., None], 0, 1) * (1 - .38 * np.clip(1.6 - joint / .032, 0, 1))[..., None]


def decks(half9, radius5: float, radius23: float) -> np.ndarray:
    """The decks' picture, rows from the top. half9: half the gatehouse's width and depth, and the width of one of its towers, in metres."""
    rng = np.random.default_rng(5092317)
    v, u = (np.mgrid[0:PX, 0:PX] + .5) / PX
    fine, wide = _noise(rng, (PX, PX), 2), _noise(rng, (PX, PX), 40)
    out = np.empty((PX, PX, 3))

    def local(n):
        cu, cv, metres = DECK[n]
        return (u - cu) * metres, (cv - v) * metres

    def snowed(base, drift):
        """drift: how deep the snow lies, about -1 (swept) to 1."""
        k = np.clip((drift + .42 * wide + .10 * fine) * 2.2, 0, 1)
        return _over(base, SNOW * (1 + .022 * fine + .02 * wide)[..., None], k)

    x, y = local(5)                                    # day 5: snow blown against the battlements, the middle swept by the wind
    r = np.hypot(x, y) / radius5
    round_tower = snowed(_flags(x, y, .62, rng), 1.9 * r ** 2 - .95)

    x, y = local(9)                                    # day 9: snow behind the merlons and along the tower walls
    W, D, tower = half9
    wall = np.minimum(np.abs(np.abs(x) - (W - tower)), W - np.abs(x))                        # metres to the nearest side of the curtain or a tower
    front = y + D - MERLON_9
    gate = snowed(_flags(x, y, .56, rng), 1.15 - 1.5 * np.clip(np.minimum(wall, np.minimum(np.clip(front, 0, 9), D - y)) / 1.0, 0, 1.25))

    x, y = local(23)                                   # day 23: sixteen red plates round a ventilator, lit like a low cone
    r, turn = np.hypot(x, y) / radius23, np.arctan2(y, x)
    plate = math.tau / 16
    middle = (np.floor(turn / plate) + .5) * plate
    seam = np.abs(turn / plate - np.round(turn / plate)) * plate * r * radius23
    red = RED * (1 + .20 * np.cos(middle - math.atan2(.6, -.45)) * np.clip(r * 3, 0, 1))[..., None]          # the light comes from the front left
    red = red * (1 - .45 * np.clip(1.5 - seam / .025, 0, 1) - .03 * fine)[..., None]
    ring = np.clip(1.5 - np.abs(r - .30) * radius23 / .03, 0, 1)
    red = _over(red, np.array((.16, .17, .22)), ring)
    cap = snowed(red, 2.3 * np.clip(r - .52, 0, 1) - .55)
    cap = _over(cap, SNOW, np.clip((.21 - r + .02 * wide) * 22, 0, 1))                                # snow on the ventilator

    half = PX // 2
    out[:half, :half], out[:half, half:], out[half:] = round_tower[:half, :half], cap[:half, half:], gate[half:]
    return np.clip(out, 0, 1)


def tiles(roofs, light) -> np.ndarray:
    """The pagoda's picture, rows from the top. roofs: the low and the high fronts.Curved; light: an upward normal's brightness."""
    rng = np.random.default_rng(14122026)
    low, high = roofs
    out = np.empty((PX, PX, 3))
    names = list(ROWS)
    edges = [0] + [(ROWS[a][1] + ROWS[b][0]) // 2 for a, b in zip(names, names[1:])] + [PX]           # a band's margin carries on its own colours
    metres = ((np.arange(PX) + .5) / PX - .5) * TILE_M
    roll = np.abs(np.cos(math.pi * metres / ROLL))[None, :]                                            # 1 on a roll, 0 in the channel beside it
    for k, name in enumerate(names):
        r0, r1 = ROWS[name]
        rows = np.arange(edges[k], edges[k + 1])
        t = np.clip((rows + .5 - r0) / (r1 - r0), 0, 1)
        roof = high if name == 'high' else low
        run, way = (roof.a - roof.ra, (-.7, 0)) if name == 'end' else (roof.b, (0, .25 if name == 'back' else -1))
        length = math.hypot(run, roof.z_top - roof.z_eave)
        steep = [(roof.z_top - roof.z_eave) * roof.POWER * (1 - s) ** (roof.POWER - 1) / run for s in 1 - t]
        # the light of the ends is the mean of the left one's and the right one's; both hang high and are small
        lum = np.array([light((way[0] * g, way[1] * g, 1.0)) if name != 'end' else (light((-g, 0, 1.0)) + light((g, 0, 1.0))) / 2 for g in steep])[:, None]
        course = (t * length / COURSE)[:, None]
        lip = np.clip(1.4 - np.abs(course - np.round(course)) * COURSE / (length / (r1 - r0)), 0, 1)             # the shadow under each course
        tile = BLUE * ((.62 + .62 * roll) * (1 - .30 * lip) * lum)[..., None]
        wide = _noise(rng, (PX, PX), 12)[rows]
        drift = 1.5 * np.clip((t - .72) / .28, 0, 1) + 1.6 * np.clip((.07 - t) / .07, 0, 1)                    # along the eaves and on the ridge
        depth = np.clip((drift[:, None] - .95 + .38 * wide + .50 * (1 - roll)) * 2.4, 0, 1)                    # it stays in the channels first
        out[rows] = _over(tile, SNOW * (.90 + .10 * lum)[..., None], depth)
    return np.clip(out, 0, 1)
