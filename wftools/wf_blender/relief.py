"""Relief pictures for the METL material (docs/howto/shaders.md, "Use the runtime lights in your level"). numpy only.

    bumps = along_grain(slopes(height, step, shine), 'centre')      # (rows, columns, 3) uint8, top row first

slopes() turns heights into an ordinary relief picture: red and green carry minus the slope along u and v, NEUTRAL (the
middle of a five-bit step) for level and SCALE a unit, and blue is how much the surface shines. The metal shader wants the
slopes in the frame of the brushing instead, which every corner of the mesh carries (wf_grain): along_grain() turns them.
"""
import numpy as np

NEUTRAL, SCALE = 132, 120


def slopes(height, step=(1., 1.), shine=1., wrap=False):
    """`step` is a texel's width and height in the unit of the heights, `shine` 0 to 1, `wrap` for a picture that repeats along u."""
    z = np.pad(np.pad(np.asarray(height, float), ((1, 1), (0, 0)), 'edge'), ((0, 0), (1, 1)), 'wrap' if wrap else 'edge')
    lean = np.stack([z[1:-1, :-2] - z[1:-1, 2:], z[:-2, 1:-1] - z[2:, 1:-1]], -1) / (2 * np.array(step))
    relief = np.empty((*lean.shape[:2], 3), np.uint8)
    relief[..., :2] = np.clip(np.rint(NEUTRAL + SCALE * np.clip(lean, -1, .96)), 0, 255)     # no dither: it only roughens highlights
    relief[..., 2] = np.clip(np.rint(248 * np.asarray(shine, float)), 0, 248)
    return relief


def along_grain(relief, way):
    """The same relief with red along the brushing and green across it.

    `way` is how the picture is brushed: 'along' its rows, 'up' them, or round its 'centre'. A corner's grain is normal x w,
    where w is the direction across the brushing that the picture itself fixes: down its rows, along them, or outward from
    its middle. So `across` is minus w on either face of a part, and only the sense along the grain turns over with a
    mirrored picture."""
    h, w = relief.shape[:2]
    tilt = (relief[..., :2].astype(float) - NEUTRAL) / SCALE
    if way == 'centre':
        x, y = np.meshgrid(np.arange(w) - (w - 1) / 2, np.arange(h) - (h - 1) / 2)
        r = np.maximum(np.hypot(x, y), 1e-6)
        wx, wy = x / r, y / r
    else:
        wx, wy = {'up': (1., 0.), 'along': (0., 1.)}[way]
    turned = np.stack([tilt[..., 0] * wy - tilt[..., 1] * wx, -(tilt[..., 0] * wx + tilt[..., 1] * wy)], -1)
    out = relief.copy()
    out[..., :2] = np.clip(np.rint(NEUTRAL + SCALE * turned), 0, 255)
    return out
