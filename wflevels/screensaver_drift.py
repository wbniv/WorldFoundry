"""Authoring equivalent of gfx/screensaver_drift.hp, in viewport fractions."""

from math import cos, sin, tau


def framing(seconds, mode=3, amount=80, speed=100):
    phase = tau * seconds * speed / 100
    pan = amount / 100 if mode & 1 else 0
    zoom = amount / 100 if mode & 2 else 0

    def shift(a, b):
        return 0.052 * pan * (0.84 * sin(phase / a) + 0.16 * sin(phase / b))

    return (
        shift(149, 61),
        shift(113, 79),
        1 + 0.106 * pan + 0.0225 * zoom * (1 - cos(phase / 197)),
    )


def key_lens(lens, focal_length, aspect, frame, seconds, **options):
    """Blender camera with vertical sensor fit and square pixels."""
    x, y, scale = framing(seconds, **options)
    lens.lens = focal_length * scale
    lens.shift_x = -x * aspect
    lens.shift_y = y
    for key in ("lens", "shift_x", "shift_y"):
        lens.keyframe_insert(data_path=key, frame=frame)
