"""The prayer-flag index texture for Cloudgate Gompa: one 512 x 128 image of fifteen woodblock-printed cotton flags,
stored as palette indices (the Discus indexed path: TEXTURE_INDEXED, RGB555-encoded indices resolved through the
level's palette table; the tables are flags.palette_tables()).

Original procedural art. Image space: x to the right, y DOWN from the top, which is the cord (the engine samples v from
the top of the image, as the yak sheet does).

Design j (x from j/15 to (j+1)/15 of the width) is printed in colour bank j % 5, in the order of L.FLAG_COLOURS (blue,
white, red, green, yellow), with print j // 5: 0 the wind horse in its frame over rows of script, 1 rows of script
only, 2 the three flaming jewels over rows of script. Bank b owns indices 128 + b*24 .. 128 + b*24 + 23, from the
darkest ink to the brightest cloth, so one table colours all five banks at once and another table recolours every
flag. Indices 0..127 belong to the yak coat sheet, which shares the level's table.
A printed flag's u runs over its own design (flags.py: (f + string + t) / 15, so design % 5 is the flag's colour).

    array() -> (H, W) grey 0..1         indices() -> (H, W) palette indices        encoded() -> (H, W, 3) uint8
    pixels() -> flat RGBA floats for Blender (rows bottom to top): the encoded indices
    python3 flagtex.py out.png [preview.png]      the encoded image, and optionally table 0 applied, 2x

Plan: docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md.
"""
import numpy as np

from flags import BANKS, BASE, CLOTH, DESIGNS, FLOOR, LEVELS, level_grey  # noqa: F401  (the layout is shared with flags.py)

W, H = 512, 128
SS = 4                             # supersampling for the shapes
INK = .30
SLEEVE = 9                         # rows of folded sleeve at the top, where the cord runs through
FRAY = 112                         # the cloth darkens and frays from here down to the tatters


def _ellipse(x, y, cx, cy, rx, ry, angle=0.0):
    c, s = np.cos(angle), np.sin(angle)
    dx, dy = x - cx, y - cy
    return ((dx * c + dy * s) / rx) ** 2 + ((-dx * s + dy * c) / ry) ** 2 <= 1


def _polygon(x, y, pts):
    inside = np.zeros(x.shape, bool)
    for i in range(len(pts)):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        crosses = (y0 > y) != (y1 > y)
        with np.errstate(divide='ignore', invalid='ignore'):
            xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
        inside ^= crosses & (x < xi)
    return inside


def _stroke(x, y, x0, y0, x1, y1, width):
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((x - x0) * dx + (y - y0) * dy) / max(1e-9, dx * dx + dy * dy), 0, 1)
    return (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 <= (width / 2) ** 2


def _script_row(x, y, rng, x0, x1, top):
    """One row of script: a headline with letters hanging from it, syllables split by a dot (tsheg)."""
    ink = np.zeros(x.shape, bool)
    cx = x0 + rng.uniform(0, 1.5)
    while cx < x1 - 2.5:
        for _ in range(rng.randint(1, 4)):
            w = rng.uniform(2.4, 3.8)
            if cx + w > x1:
                break
            ink |= _stroke(x, y, cx, top, cx + w, top, .8)
            stem, depth = cx + w * rng.uniform(.55, .85), rng.uniform(3.4, 4.8)
            kind = rng.randint(0, 4)
            if kind < 2:                                                         # a stem with a foot
                ink |= _stroke(x, y, stem, top, stem, top + depth, .75)
                ink |= _stroke(x, y, stem, top + depth, stem - w * .45, top + depth - .8, .7)
            elif kind == 2:                                                      # a bowl
                ink |= _ellipse(x, y, cx + w / 2, top + depth * .55, w * .42, depth * .42) & \
                    ~_ellipse(x, y, cx + w / 2, top + depth * .55, w * .42 - .7, depth * .42 - .7)
            else:                                                                # two stems
                ink |= _stroke(x, y, cx + w * .25, top, cx + w * .25, top + depth * .8, .7)
                ink |= _stroke(x, y, stem, top, stem, top + depth, .7)
            cx += w + rng.uniform(.3, .8)
        ink |= _ellipse(x, y, cx + .6, top + .4, .5, .5)                         # the tsheg
        cx += rng.uniform(1.6, 2.6)
    return ink


def _wind_horse(x, y, cx, cy, s):
    """The lungta: a galloping horse carrying the flaming jewel, facing left; s scales a 120-unit sketch."""
    p = lambda a, b: (cx + a * s, cy + b * s)
    body = _ellipse(x, y, *p(4, 18), 34 * s, 15 * s, -.08)
    neck = _polygon(x, y, [p(-22, 12), p(-40, -14), p(-28, -22), p(-6, 6)])
    head = _ellipse(x, y, *p(-44, -16), 12 * s, 7 * s, .5)
    legs = np.zeros(x.shape, bool)
    for hip, knee, foot in (((-20, 26), (-38, 34), (-52, 30)), ((-12, 28), (-18, 44), (-30, 50)),
                            ((24, 26), (34, 40), (50, 44)), ((30, 22), (46, 30), (60, 26))):
        legs |= _stroke(x, y, *p(*hip), *p(*knee), 7 * s) | _stroke(x, y, *p(*knee), *p(*foot), 6 * s)
    tail = np.zeros(x.shape, bool)
    for k in range(3):
        tail |= _stroke(x, y, *p(36, 10), *p(56 + 4 * k, -4 + 8 * k), 5 * s)
    jewel = np.zeros(x.shape, bool)
    for dx, h in ((-9, 22), (0, 30), (9, 22)):
        jewel |= _ellipse(x, y, *p(2 + dx, -8 - h * .35), 6 * s, h * .5 * s)
    saddle = _ellipse(x, y, *p(2, 8), 16 * s, 7 * s) & ~_ellipse(x, y, *p(2, 8), 11 * s, 3.5 * s)
    return (body | neck | head | legs | tail | jewel) & ~saddle


def _jewels(x, y, cx, cy, s):
    """Three flaming jewels on a lotus, in a halo."""
    p = lambda a, b: (cx + a * s, cy + b * s)
    ink = np.zeros(x.shape, bool)
    for dx, dy in ((-10, 6), (10, 6), (0, -10)):
        ink |= _ellipse(x, y, *p(dx, dy), 7 * s, 9 * s) & ~_ellipse(x, y, *p(dx, dy + 2), 3 * s, 4 * s)
    for dx in (-14, 0, 14):
        ink |= _ellipse(x, y, *p(dx, 22), 7 * s, 3 * s)
    ink |= _ellipse(x, y, cx, cy, 26 * s, 28 * s) & ~_ellipse(x, y, cx, cy, 22 * s, 24 * s) & (y < cy + 16 * s)
    return ink


def _design(x, y, j, width, rng):
    """Design j's grey on its own columns; x from the design's left edge, in final pixels."""
    cloth = CLOTH + .016 * np.sign(np.sin(np.pi * x * 3.1) * np.sin(np.pi * y * 1.5))
    cloth = cloth + rng.normal(0, .018, (y.shape[0], 1))
    cloth = np.where(y < SLEEVE, cloth - .07 + .05 * np.exp(-((y - 2) / 1.3) ** 2), cloth)
    cloth = cloth - .10 * np.exp(-((y - SLEEVE) / .9) ** 2)
    cloth = np.where((np.abs(y - SLEEVE - 2) < .45) & ((x * 3 % 5) < 2.6), cloth - .2, cloth)
    ends = FRAY + rng.uniform(0, 5, (1, x.shape[1]))
    cloth = np.where(y > ends, cloth * (.72 + .18 * (np.sin(x * 9) > 0)), cloth)
    m0, m1 = 2.6, width - 2.6           # a flag samples its design from 6 % to 94 %: keep the print inside
    ink = np.zeros(x.shape, bool)
    variant = j // BANKS
    if variant == 0:
        ink |= _wind_horse(x, y, width / 2 + 1.2, 32, .24)
        for a, b, c, d in ((m0, 14, m1, 14), (m0, 54, m1, 54), (m0, 14, m0, 54), (m1, 14, m1, 54)):
            ink |= _stroke(x, y, a, b, c, d, .8)
        rows = range(62, 106, 9)
    elif variant == 1:
        rows = range(16, 106, 9)
    else:
        ink |= _jewels(x, y, width / 2, 33, .48)
        rows = range(62, 106, 9)
    for top in rows:
        ink |= _script_row(x, y, rng, m0, m1, top)
    grain = np.convolve(rng.normal(0, 1, y.shape[0]), np.ones(7) / 7, 'same')[:, None]
    density = np.clip(.86 + .10 * grain + rng.normal(0, .06, x.shape), .55, 1)
    return np.clip(np.where(ink, cloth * (1 - density) + INK * density, cloth), FLOOR, 1)


def array():
    """The print in grey, 0..1, image rows (y down)."""
    rng = np.random.RandomState(20261203)
    fine = np.zeros((H * SS, W * SS))
    gy, gx = np.mgrid[0:H * SS, 0:W * SS].astype(float)
    gx, gy = (gx + .5) / SS, (gy + .5) / SS
    for j in range(DESIGNS):
        x0, x1 = j * W / DESIGNS, (j + 1) * W / DESIGNS
        cols = slice(int(np.floor(x0 * SS)), int(np.ceil(x1 * SS)))
        fine[:, cols] = _design(gx[:, cols] - x0, gy[:, cols], j, x1 - x0, rng)
    return fine.reshape(H, SS, W, SS).mean(axis=(1, 3))


TATTER_MIN, TATTER_MAX = .02, .12      # of the height: how deep the torn bottom edge reaches (Will: alpha tatters)


def tatters():
    """(H, W) bool: the holes torn out of each design's bottom edge (encoded black, so ALPHA_CUTOUT cuts them).
    A ragged base line, a few V tears and the odd surviving thread; every design its own; the top and the sides of
    every flag stay whole."""
    holes = np.zeros((H, W), bool)
    rows = np.arange(H)[:, None]
    for j in range(DESIGNS):
        rng = np.random.RandomState(20261203 + 977 * (j + 1))
        x0, x1 = int(round(j * W / DESIGNS)), int(round((j + 1) * W / DESIGNS))
        n = x1 - x0
        lo, hi = TATTER_MIN * H, TATTER_MAX * H
        base = rng.uniform(lo + 1, lo + .45 * (hi - lo))
        depth = base + np.convolve(rng.normal(0, 1.3, n + 4), np.ones(3) / 3, 'same')[2:-2]
        for _ in range(rng.randint(2, 5)):                      # V tears
            at, half, deep = rng.uniform(3, n - 3), rng.uniform(1.5, 3.5), rng.uniform(.6, 1) * hi
            depth = np.maximum(depth, deep * np.clip(1 - np.abs(np.arange(n) - at) / half, 0, 1))
        for c in rng.choice(n, size=rng.randint(1, 4), replace=False):   # threads hanging into a tear
            depth[c] = min(depth[c], lo)
        depth = np.clip(np.round(depth), round(lo), round(hi)).astype(int)
        holes[:, x0:x1] = rows >= H - depth[None, :]
    return holes


def bank_of_column(c):
    return min(DESIGNS - 1, int((c + .5) // (W / DESIGNS))) % BANKS


def indices():
    """Palette indices: a design's pixels in bank design % 5, level 0 (ink) .. LEVELS - 1 (brightest cloth); -1 for a
    torn-away texel (tatters())."""
    level = np.clip(np.round((array() - FLOOR) / (1 - FLOOR) * (LEVELS - 1)), 0, LEVELS - 1).astype(int)
    bank = np.array([bank_of_column(c) for c in range(W)])
    return np.where(tatters(), -1, BASE + bank[None, :] * LEVELS + level)


def encoded():
    """Discus's RGB555 index encoding: five high bits in red, three low in green, blue kept nonzero; a hole is black,
    the zero texel textile gives alpha 0."""
    idx = indices()
    rgb = np.zeros((H, W, 3), np.uint8)
    real = idx >= 0
    rgb[..., 0], rgb[..., 1], rgb[..., 2] = np.where(real, (idx >> 3) << 3, 0), np.where(real, (idx & 7) << 3, 0), np.where(real, 8, 0)
    return rgb


def pixels():
    """Flat RGBA floats 0..1 for Blender, rows bottom to top: the encoded indices, exact in 8-bit and in RGB555."""
    a = encoded()[::-1].astype(float) / 255.0
    return np.concatenate([a, np.ones((H, W, 1))], axis=2).reshape(-1).tolist()


if __name__ == '__main__':
    from pathlib import Path
    import sys
    from PIL import Image
    Image.fromarray(encoded()).save(sys.argv[1] if len(sys.argv) > 1 else 'flags.png')
    if len(sys.argv) > 2:
        import flags
        table = np.frombuffer(flags.palette_tables()[0][1], np.uint8).reshape(256, 3)
        idx = indices()
        rgb = np.where((idx >= 0)[..., None], table[np.maximum(idx, 0)], 255).astype(np.uint8)
        Image.fromarray(rgb).resize((W * 2, H * 2), Image.NEAREST).save(sys.argv[2])
