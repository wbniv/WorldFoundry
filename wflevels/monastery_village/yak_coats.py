"""Cloudgate Gompa yak coats, the Discus way: one indexed yak sheet and one 128-colour bank per coat.

The painted sheet from yaktex.py (the black coat) is quantised once into palette indices 0-127, bank Y of the level's
palette table (docs/plans/2026-12-03-gompa-yak-coats.md, "Bank layout"; 128-255 are the prayer flags' bank F):

    0  - 47    coat     the fur: body, skirt, face and the back of the ear, quantised from the black coat's colours
    48 - 95    reserved for per-yak coats: a second sheet storing its fur indices +48 would show a second coat from the
                        same table (TODO "Gompa per-yak coats"); until then each table repeats the coat colours there
    96 - 127   fixed    horn, hoof, blanket, brass, rope, eyes and eyelids: the same in every coat

A coat is a recolouring of the 48 coat colours (yak_coats.json): Black is the sheet as painted; the others map each
colour's luminance along the black coat's root / mid / tip ramp onto the coat's own ramp, keeping some of the colour's
own departure from that ramp (sun-bleached tips, grey sheen). The index image never changes with the coat; the engine
looks the index up in the selected table (TEXTURE_INDEXED, nearest sampling).

Encoding (as the Discus tank, wflevels/aquarium/discus_palettes.py): index i is red (i >> 3) << 3, green (i & 7) << 3,
blue 8 in an RGBA PNG, which textile-rs cooks to RGB555 with the index intact. Blue 8 keeps every index off the zero
texel; the skirt's tip gaps stay fully transparent (alpha 0, the zero texel), so the cut fur's holes are kept and the
engine's indexed shader carries that alpha through to ALPHA_CUTOUT.
"""
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import yaktex  # noqa: E402

BANK = 128                      # bank Y: indices 0..127
COAT, SPARE, FIXED = 0, 48, 96  # first index of each range (SPARE: reserved for per-yak coats)
N_COAT, N_FIXED = 48, 32
COATS = json.loads((HERE / 'yak_coats.json').read_text())
COATS.pop('_comment', None)
NAMES = list(COATS)             # the 'Yak coat' setting's choices, in order; Black (0) is the default
INDEX_IMAGE = 'yak-index.png'
LUMA = np.array((.299, .587, .114))


def _luma(c):
    return np.asarray(c, float) @ LUMA


def regions():
    """Masks (H, W) of the coat texels and the fixed texels, in image space (v down)."""
    W, H = yaktex.W, yaktex.H
    coat = np.zeros((H, W), bool)
    for name in ('body', 'skirt', 'face'):
        x0, y0, x1, y1 = yaktex._box(name)
        coat[y0:y1, x0:x1] = True
    # the misc region's ear tile (row 1, column 0) is fur on its back; its pale front and rim are recoloured with it
    x0, y0, x1, y1 = yaktex._box('misc')
    t = (y1 - y0) // 2
    coat[y0 + t:y0 + 2 * t, x0:x0 + t] = True
    return coat, ~coat


def _quantise(colours, k, rng):
    """k representative colours of the (n, 3) colours: k-means in a gamma-ish space, seeded from luminance quantiles."""
    space = np.sqrt(np.maximum(colours, 0) / 255.0)
    order = np.argsort(space @ LUMA)
    centres = space[order[np.linspace(0, len(order) - 1, k).astype(int)]].copy()
    sample = space[rng.choice(len(space), min(len(space), 60000), replace=False)]
    for _ in range(24):
        d = ((sample[:, None, :] - centres[None, :, :]) ** 2).sum(-1)
        nearest = d.argmin(1)
        for j in range(k):
            members = sample[nearest == j]
            if len(members):
                centres[j] = members.mean(0)
    centres = centres[np.argsort(centres @ LUMA)]                # dark to light, so the table reads as a ramp
    return np.clip(np.round((centres ** 2) * 255.0), 0, 255)


def _nearest(colours, palette):
    space, pal = np.sqrt(colours / 255.0), np.sqrt(palette / 255.0)
    out = np.empty(len(colours), int)
    for s in range(0, len(colours), 65536):
        out[s:s + 65536] = ((space[s:s + 65536, None, :] - pal[None]) ** 2).sum(-1).argmin(1)
    return out


@lru_cache(maxsize=1)
def master():
    """(indices (H, W) uint8, holes (H, W) bool, coat colours (48, 3), fixed colours (32, 3)) from the painted sheet."""
    rgb = np.round(yaktex.array())
    holes = (rgb < 8).all(axis=2)                                # textile's black-transparent rule: the cut fur's holes
    coat, fixed = regions()
    coat &= ~holes
    fixed &= ~holes
    rng = np.random.default_rng(2612)
    coat_pal = _quantise(rgb[coat], N_COAT, rng)
    fixed_pal = _quantise(rgb[fixed], N_FIXED, rng)
    index = np.zeros(holes.shape, np.uint8)
    index[coat] = COAT + _nearest(rgb[coat], coat_pal)
    index[fixed] = FIXED + _nearest(rgb[fixed], fixed_pal)
    return index, holes, coat_pal, fixed_pal


def _ramp(lum, stops):
    """The colour a coat gives a black-coat luminance: piecewise linear through its root, mid and tip, scaled toward
    black below the root and brightened past the tip."""
    knots = [_luma(yaktex.ROOT), _luma(yaktex.MID), _luma(yaktex.TIP)]
    root, mid, tip = (np.asarray(stops[k], float) for k in ('root', 'mid', 'tip'))
    lum = np.asarray(lum, float)[:, None]
    out = np.where(lum <= knots[0], root * lum / knots[0],
          np.where(lum <= knots[1], root + (mid - root) * (lum - knots[0]) / (knots[1] - knots[0]),
          np.where(lum <= knots[2], mid + (tip - mid) * (lum - knots[1]) / (knots[2] - knots[1]),
                   tip * lum / knots[2])))
    return out


BLACK = {'root': yaktex.ROOT, 'mid': yaktex.MID, 'tip': yaktex.TIP}


def recolour(colours, spec):
    """The coat's colours for the black coat's (n, 3) colours."""
    if spec.get('identity'):
        return np.asarray(colours, float)
    lum = _luma(colours)
    target = _ramp(lum, spec) + spec['keep'] * (colours - _ramp(lum, BLACK))
    return np.clip(np.round(target), 0, 255)


def bank(name):
    """The 128 RGB entries (bank Y, 384 bytes) for one coat."""
    _, _, coat_pal, fixed_pal = master()
    coat = recolour(coat_pal, COATS[name])
    entries = np.concatenate([coat, coat, fixed_pal]).astype(np.uint8)          # the spare range repeats the coat
    assert entries.shape == (BANK, 3)
    return entries.tobytes()


def banks():
    """[(coat name, 384 bytes)] in the setting's order."""
    return [(name, bank(name)) for name in NAMES]


def encoded_index_rgb(index):
    """Index i through the RGB555 cook: the Discus encoding (red the high five bits, green the low three, blue 8)."""
    if not 0 <= index <= 255:
        raise ValueError('pixel index out of range')
    return ((index >> 3) << 3, (index & 7) << 3, 8)


def encoded_image():
    """The index image as (H, W, 4) uint8 RGBA, image space (v down): holes are (0, 0, 0, 0)."""
    index, holes, _, _ = master()
    lut = np.array([encoded_index_rgb(i) + (255,) for i in range(256)], np.uint8)
    out = lut[index]
    out[holes] = 0
    return out


def write_index_image(path):
    from PIL import Image
    path = Path(path)
    if path.suffix.lower() != '.png':
        raise ValueError('encoded index images must use PNG (textile-rs RGB decoder path, as the Discus tank)')
    Image.fromarray(encoded_image(), 'RGBA').save(path)
    return path


def coat_rgb(name):
    """The sheet as a coat shows it, (H, W, 3) uint8, with the holes black: what the engine draws, for previews."""
    index, holes, _, _ = master()
    table = np.frombuffer(bank(name), np.uint8).reshape(BANK, 3)
    out = table[index]
    out[holes] = 0
    return out


def coat_pixels(name):
    """Flat RGBA floats 0..1 for Blender (rows bottom to top), as yaktex.pixels()."""
    a = coat_rgb(name)[::-1] / 255.0
    return np.concatenate([a, np.ones(a.shape[:2] + (1,))], axis=2).reshape(-1).tolist()


if __name__ == '__main__':
    import argparse
    from PIL import Image
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('out', type=Path, help='directory for yak-index.png and one coat-<name>.png per coat')
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    write_index_image(a.out / INDEX_IMAGE)
    for name in NAMES:
        Image.fromarray(coat_rgb(name)).save(a.out / f'coat-{name.lower()}.png')
    original = np.round(yaktex.array())
    keep = ~master()[1]
    err = np.abs(coat_rgb('Black').astype(float) - original)[keep]
    print(f'black coat against the painted sheet: mean {err.mean():.2f}, p99 {np.percentile(err, 99):.1f}, '
          f'max {err.max():.0f} of 255 per channel')
