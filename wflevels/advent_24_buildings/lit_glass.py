"""The lit windows of a painted front: the unlit painting with the glass, and only the glass, taken from the lit one.

The two paintings do not match stone for stone, so a front that changed as a whole would shift when its lights come on. A pixel counts as glass
when the lit painting makes it warm and brighter, and the unlit one is either dark there or cold (bluer than it is red: the evening sky in the
panes). Until 2026-12-17 only dark pixels counted. Panes painted in a brighter blue stayed unlit in patches, most of them on days 2, 4, 6, 9, 12,
15 and 17. Red paint and wood are never colder than they are red, so doors and walls keep the unlit painting.
"""
from __future__ import annotations

import numpy as np

DARK, COLD, BLUER = .32, .48, .02          # the brightest channel of dark glass; the most red in cold glass, and how much more blue it has
WARMER, BRIGHTER = 1.15, .035              # the lit painting's red against its blue, and against the unlit painting's red


def glass(unlit: np.ndarray, lit: np.ndarray) -> np.ndarray:
    """Which pixels are lit glass. Both are arrays of pixels (the last axis is red, green, blue and maybe alpha), 0 to 1."""
    dark = unlit[..., :3].max(axis=-1) < DARK
    cold = (unlit[..., 0] < COLD) & (unlit[..., 2] > unlit[..., 0] + BLUER)
    return (dark | cold) & (lit[..., 0] > lit[..., 2] * WARMER) & (lit[..., 0] > unlit[..., 0] + BRIGHTER)


def light(unlit: np.ndarray, lit: np.ndarray) -> None:
    """Turn the windows on in unlit, in place."""
    on = glass(unlit, lit)
    unlit[on, :3] = lit[on, :3]
