"""The tourbillon's unlit colour and relief maps (wflevels/triple_axis_tourbillon/metal.py).

Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phase 1: no light left in the flat set, so turning a tile
changes nothing, and the relief matches the cut-outs.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "wflevels/clock_common"), str(ROOT / "wflevels/triple_axis_tourbillon")]
import joints  # noqa: E402
import metal  # noqa: E402
import textures  # noqa: E402

SIZE = dict(radii=(joints.R_OUTER, joints.R_MIDDLE, joints.R_INNER), top=joints.TOP, arm_length=joints.ARM_LENGTH)
LIT = textures.build(**SIZE)
FLAT, RELIEF = metal.build(**SIZE)
# Every colour a flat texel may have, before grain.
COLOURS = np.array([p["mid"] for p in (textures.BRASS, textures.GILT, textures.STEEL, textures.SLATE, textures.BLUED)]
                   + [textures.RUBY, textures.CREAM, textures.INK, metal.LEATHER], float)
# A half turn maps these onto themselves; the arm is only the same mirrored left to right.
HALF_TURN = ("bandout", "bandmid", "bandin", "geara", "gearc", "geard", "dialface", "plate", "leather", "bearcap", "brass")


def turned(name, pixels):
    return pixels[::-1, ::-1] if name in HALF_TURN else pixels[:, ::-1]


def light_left(name, pixels):
    """How much brighter one side is than the side it turns onto, once grain is averaged out (0 to 255)."""
    p = pixels.astype(float)
    both = (p[..., 3] == 255) & (turned(name, p)[..., 3] == 255)
    diff = np.where(both, p[..., :3].mean(-1) - turned(name, p)[..., :3].mean(-1), 0)
    k = 3
    total = textures.box(textures.box(diff, k, 0), k, 1)
    weight = textures.box(textures.box(both.astype(float), k, 0), k, 1)
    return np.percentile(np.abs(total / np.maximum(weight, .25))[both], 99)


def test_same_names_sizes_and_holes_as_the_painted_set():
    assert list(FLAT) == list(RELIEF) == list(LIT)
    for name, lit in LIT.items():
        assert (FLAT[name][..., 3] == lit[..., 3]).all(), name
        assert RELIEF[name].shape[:2] == lit.shape[:2], name
        solid = lit[..., 3] == 255
        assert FLAT[name][solid][:, :3].min() >= 9 and (FLAT[name][~solid] == 0).all(), name


def test_repeatable():
    flat, relief = metal.build(**SIZE)
    assert all((flat[n] == FLAT[n]).all() and (relief[n] == RELIEF[n]).all() for n in FLAT)


def test_turning_a_flat_tile_changes_nothing():
    for name in (*HALF_TURN, "armface"):
        assert light_left(name, FLAT[name]) < 9, (name, light_left(name, FLAT[name]))
    # The same measure finds the light in the painted set, so it is a real check.
    assert min(light_left(name, LIT[name]) for name in ("bandout", "bandmid", "bearcap", "dialface")) > 18


def test_every_flat_texel_is_a_material_colour_or_a_mix_of_two():
    for name, pixels in FLAT.items():
        solid = pixels[..., :3][pixels[..., 3] == 255].astype(float)
        near = np.sqrt(((solid[:, None] - COLOURS) ** 2).sum(-1)).min(1)
        assert (near > 26).mean() < .10, (name, (near > 26).mean())       # only the soft joins between two materials


def test_relief_is_neutral_where_the_metal_is_level_even_at_five_bits():
    five = lambda a: a.astype(int) >> 3 << 3
    assert (five(RELIEF["brass"][..., :2]) == 128).all()
    for name in RELIEF:
        assert (five(RELIEF[name][LIT[name][..., 3] == 0][:, :2]) == 128).all(), name


def test_relief_falls_away_from_a_jewel_and_at_the_rims():
    relief = RELIEF["bandout"].astype(int)
    h, w = relief.shape[:2]
    # The jewel sits on the tile's ends: just right of column 0 it leans to the right (+u), left of it to the left.
    assert relief[h // 2, 3:6, 0].mean() > 160 and relief[h // 2, -6:-3, 0].mean() < 104
    assert relief[1:5, w // 2, 1].mean() < 104 and relief[-5:-1, w // 2, 1].mean() > 160     # the two bevels lean outward


def test_relief_along_the_grain():
    """A dome on a turned disc slopes outward only: nothing along the brushing, the same amount across it all the way round."""
    n = 64
    x, y = np.meshgrid(np.arange(n) - (n - 1) / 2, np.arange(n) - (n - 1) / 2)
    r = np.hypot(x, y)
    dome = np.full((n, n, 3), 248, np.uint8)
    dome[..., 0], dome[..., 1] = np.rint(metal.NEUTRAL + metal.SCALE * .5 * x / r), np.rint(metal.NEUTRAL + metal.SCALE * .5 * y / r)
    turned = metal.along_grain(dome, 'centre').astype(int)
    assert abs(turned[..., 0] - metal.NEUTRAL).max() <= 1
    assert abs(turned[..., 1] - (metal.NEUTRAL - metal.SCALE * .5)).max() <= 1
    assert (turned[..., 2] == 248).all()
    # Straight brushing only swaps the axes about: the steepness stays.
    for way in ('along', 'up'):
        a, b = (metal.along_grain(dome, way)[..., :2].astype(int) - metal.NEUTRAL), (dome[..., :2].astype(int) - metal.NEUTRAL)
        assert abs(np.hypot(a[..., 0], a[..., 1]) - np.hypot(b[..., 0], b[..., 1])).max() < 1e-9
