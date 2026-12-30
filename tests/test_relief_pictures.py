"""The relief pictures a METL material takes (wftools/wf_blender/relief.py; docs/howto/shaders.md, "Metal")."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wftools/wf_blender"))
import relief  # noqa: E402


def test_level_metal_is_neutral_even_at_five_bits():
    flat = relief.slopes(np.zeros((8, 8)), shine=.5)
    assert (flat[..., :2].astype(int) >> 3 << 3 == 128).all() and (flat[..., 2] == 124).all()


def test_a_slope_leans_downhill():
    ramp = relief.slopes(np.tile(np.arange(16) * .5, (16, 1)))          # rises to the right, so it leans to the left
    assert (ramp[4:12, 4:12, 0] == relief.NEUTRAL - relief.SCALE * .5).all() and (ramp[4:12, 4:12, 1] == relief.NEUTRAL).all()
    down = relief.slopes(-np.tile(np.arange(16) * .5, (16, 1)).T, step=(1, 2))      # falls down the rows, half as steep on tall texels
    assert (down[4:12, 4:12, 1] == relief.NEUTRAL + relief.SCALE * .25).all()


def test_a_repeating_picture_has_no_seam():
    wave = np.tile(np.sin(np.arange(32) * 2 * np.pi / 32), (8, 1))
    assert abs(int(relief.slopes(wave, wrap=True)[4, 0, 0]) - (relief.NEUTRAL - relief.SCALE * 2 * np.pi / 32)) <= 1
    assert abs(int(relief.slopes(wave)[4, 0, 0]) - (relief.NEUTRAL - relief.SCALE * np.pi / 32)) <= 1


def test_relief_along_the_grain():
    """A dome on a turned disc slopes outward only: nothing along the brushing, the same amount across it all the way round."""
    n = 64
    x, y = np.meshgrid(np.arange(n) - (n - 1) / 2, np.arange(n) - (n - 1) / 2)
    r = np.hypot(x, y)
    dome = np.full((n, n, 3), 248, np.uint8)
    dome[..., 0], dome[..., 1] = np.rint(relief.NEUTRAL + relief.SCALE * .5 * x / r), np.rint(relief.NEUTRAL + relief.SCALE * .5 * y / r)
    turned = relief.along_grain(dome, 'centre').astype(int)
    assert abs(turned[..., 0] - relief.NEUTRAL).max() <= 1
    assert abs(turned[..., 1] - (relief.NEUTRAL - relief.SCALE * .5)).max() <= 1
    assert (turned[..., 2] == 248).all()
    # Straight brushing only swaps the axes about: the steepness stays.
    for way in ('along', 'up'):
        a, b = (relief.along_grain(dome, way)[..., :2].astype(int) - relief.NEUTRAL), (dome[..., :2].astype(int) - relief.NEUTRAL)
        assert abs(np.hypot(a[..., 0], a[..., 1]) - np.hypot(b[..., 0], b[..., 1])).max() < 1e-9
