"""The strip texture for cloth on strings (docs/howto/cuckoo-clock-village/cloth-and-flags.md, "Texture and UV rules").

One image, one row of N designs side by side, each the full height: the cord at the top (v = 0), the tip at the
bottom (v = 1). A piece shows column (f + offset) % N (cloth_strings.printed_u). Holes are black texels on a
`wf_alpha_cutout` material. Two ways to colour it:

- a painted strip (papel picado, pennants): an ordinary texture; holes are pure black;
- an indexed strip (prayer flags): the image stores palette indices (TEXTURE_INDEXED, the Discus path), N designs in
  B colour banks, and a DPLT table per colour set, switched live by a settings actor (level-building.md, "Indexed
  palettes").

Needs numpy (and Pillow for the PNG helpers). Extracted from Cloudgate Gompa's wflevels/monastery_village/flagtex.py
(encoded, tatters, bank_of_column) and flags.py (flag_bank, write_palettes), with the level's numbers made
parameters. Gompa's printed art (_design, the wind horse and script) is that level's and is not here.

    python3 cloth_texture.py tatters OUT.png [W H N]      a black-key tear mask for N designs, to check by eye
"""
from __future__ import annotations

import struct

import numpy as np

TATTER_MIN, TATTER_MAX = .02, .12      # of the height: how deep a torn bottom edge reaches (Gompa)


def columns(width, designs):
    """[(x0, x1)] texel columns of each design, as Gompa rounds them."""
    return [(int(round(j * width / designs)), int(round((j + 1) * width / designs))) for j in range(designs)]


def design_of_column(c, width, designs):
    return min(designs - 1, int((c + .5) // (width / designs)))


def encode(indices):
    """Palette indices (H, W) int, -1 for a hole, to RGB uint8: red (i >> 3) << 3, green (i & 7) << 3, blue 8; a hole is
    black (0, 0, 0). Blue 8 keeps every real index off black, so only holes cook to the zero texel. Save as PNG or
    uncompressed TGA: the encoding survives 8-bit images and textile's RGB555 exactly."""
    idx = np.asarray(indices)
    real = idx >= 0
    rgb = np.zeros(idx.shape + (3,), np.uint8)
    rgb[..., 0] = np.where(real, (idx >> 3) << 3, 0)
    rgb[..., 1] = np.where(real, (idx & 7) << 3, 0)
    rgb[..., 2] = np.where(real, 8, 0)
    return rgb


def decode(rgb):
    """The inverse of encode(), as the engine's shader reads it after the cook: -1 where the texel is black."""
    rgb = np.asarray(rgb).astype(int)
    idx = ((rgb[..., 0] >> 3) << 3) | (rgb[..., 1] >> 3)
    return np.where(rgb.sum(axis=-1) == 0, -1, idx)


def bank_index(base, bank, level, levels):
    """The palette index of `level` (0 the darkest ink .. levels - 1 the brightest cloth) in colour bank `bank`."""
    return base + bank * levels + level


def tatters(width, height, designs, seed=20261203, lo=TATTER_MIN, hi=TATTER_MAX):
    """(H, W) bool: holes torn from each design's bottom edge, every design its own (seeded per design): a ragged base
    line, two to four V tears and the odd thread left hanging into a tear, from `lo` to `hi` of the height. The top and
    the sides stay whole. Gompa's flagtex.tatters() with its sizes as parameters: tatters(512, 128, 15) is Gompa's."""
    holes = np.zeros((height, width), bool)
    rows = np.arange(height)[:, None]
    for j, (x0, x1) in enumerate(columns(width, designs)):
        rng = np.random.RandomState(seed + 977 * (j + 1))
        n = x1 - x0
        lo_px, hi_px = lo * height, hi * height
        base = rng.uniform(lo_px + 1, lo_px + .45 * (hi_px - lo_px))
        depth = base + np.convolve(rng.normal(0, 1.3, n + 4), np.ones(3) / 3, 'same')[2:-2]
        for _ in range(rng.randint(2, 5)):
            at, half, deep = rng.uniform(3, n - 3), rng.uniform(1.5, 3.5), rng.uniform(.6, 1) * hi_px
            depth = np.maximum(depth, deep * np.clip(1 - np.abs(np.arange(n) - at) / half, 0, 1))
        for c in rng.choice(n, size=rng.randint(1, 4), replace=False):
            depth[c] = min(depth[c], lo_px)
        depth = np.clip(np.round(depth), round(lo_px), round(hi_px)).astype(int)
        holes[:, x0:x1] = rows >= height - depth[None, :]
    return holes


def strip_problems(rgb, designs, top_rows=None, hole_max=None):
    """Checks for a strip before it goes in a level. `rgb` (H, W, 3) uint8. Returns problems, [] when clean:
    - the width divides into `designs` columns of at least 8 texels;
    - no hole in the top `top_rows` rows (default 10 % of the height): the cord's band must be whole, or the piece
      hangs from nothing;
    - with `hole_max`, no design more than that share hole (Gompa's tatters: .12 of the height at most; a papel picado
      sheet was measured at .29, which needs its own cost measurement);
    - no design entirely hole."""
    rgb = np.asarray(rgb)
    h, w = rgb.shape[:2]
    bad = []
    if w // designs < 8:
        bad.append(f'{designs} designs in {w} texels: {w // designs} a design, want at least 8')
    holes = rgb.sum(axis=-1) == 0
    top = top_rows if top_rows is not None else max(1, h // 10)
    if holes[:top].any():
        bad.append(f'holes in the top {top} rows (the cord band)')
    for j, (x0, x1) in enumerate(columns(w, designs)):
        share = holes[:, x0:x1].mean()
        if share >= 1:
            bad.append(f'design {j} is all hole')
        elif hole_max is not None and share > hole_max:
            bad.append(f'design {j} is {share:.0%} hole, over {hole_max:.0%}')
    return bad


def ramp_bank(rgb, levels, floor=.18, cloth=.93):
    """One colour bank: `levels` entries from ink to cloth in one dye. Entry k = dye x (grey_k / cloth), grey_k from
    `floor` to 1, so ink prints dark in the dye's own hue and a cloth texel (grey = cloth) shows the dye (Gompa)."""
    out = []
    for k in range(levels):
        g = (floor + k / (levels - 1) * (1 - floor)) / cloth
        out.append(tuple(max(0, min(255, round(c * g))) for c in rgb))
    return out


def table(banks, base=0):
    """A 256-colour table (768 bytes) with `banks` (lists of RGB) laid out from index `base`; the rest black."""
    t = bytearray(768)
    i = base
    for bank in banks:
        for rgb in bank:
            t[i * 3:i * 3 + 3] = bytes(rgb)
            i += 1
    if i > 256:
        raise ValueError(f'banks need {i} indices, a table holds 256')
    return bytes(t)


def dplt(tables):
    """The DPLT v1 payload scripts/attach_indexed_palette.py attaches to a standalone level: 'DPLT', version 1,
    table count, then 768 bytes a table."""
    if not all(len(t) == 768 for t in tables):
        raise ValueError('each table is 256 RGB colours, 768 bytes')
    return b'DPLT' + struct.pack('<HH', 1, len(tables)) + b''.join(tables)


def uv_layout_png(path, string, width, height, designs, scale=1):
    """Draw a string's pieces over its strip: each piece's u range as a box on its design's column, numbered by piece
    index, so a plan can show which design each piece takes. Flat strings (no designs) draw u along the whole cord."""
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (width * scale, height * scale + 14 * scale), (32, 32, 40))
    d = ImageDraw.Draw(img)
    for j, (x0, x1) in enumerate(columns(width, designs)):
        d.rectangle([x0 * scale, 0, x1 * scale - 1, height * scale - 1], outline=(110, 110, 130))
        d.text((x0 * scale + 3, 3), str(j), fill=(170, 170, 190))
    for p in string.pieces:
        if p.design is None:
            continue
        x0, x1 = columns(width, designs)[p.design]
        inset = 2 + 2 * (p.index // designs)
        d.rectangle([x0 * scale + inset, inset + 14, x1 * scale - 1 - inset, height * scale - 1 - inset],
                    outline=(240, 200, 60) if p.index // designs % 2 == 0 else (90, 200, 240))
        d.text((x0 * scale + inset + 3, height * scale + 1), f'{p.index}', fill=(240, 240, 240))
    img.save(path)
    return img


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3 or sys.argv[1] != 'tatters' or sys.argv[2] in ('-h', '--help'):
        sys.exit('usage: python3 cloth_texture.py tatters OUT.png [W H N]')
    from PIL import Image
    w, h, n = (int(a) for a in (sys.argv[3:6] if len(sys.argv) >= 6 else (512, 128, 15)))
    mask = tatters(w, h, n)
    Image.fromarray(np.where(mask, 0, 230).astype(np.uint8)).save(sys.argv[2])
    print(f'{sys.argv[2]}: {w} x {h}, {n} designs, {mask.mean():.1%} hole')
