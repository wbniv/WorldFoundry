"""Geometry for the illuminated portion of a stylised lunar disc.

Coordinates are centred on the disc and measured in moon radii. The output
contains only the lit region, allowing the sky to show through the dark side.
"""
import math

from moon_phase import MOON_PHASE_COUNT

MOON_STRIP_ROWS = 32


def moon_strips(index, rows=MOON_STRIP_ROWS):
    """Return polygons for a sampled moon phase, with no degenerate faces.

    The right side is lit while waxing and the left while waning, as viewed
    from the northern hemisphere. The actual sky placement is handled by the
    level generator.
    """
    if not 0 <= index < MOON_PHASE_COUNT:
        raise ValueError('invalid phase index')
    if rows < 2:
        raise ValueError('rows must be at least two')
    if index == 0:
        return []
    cosine = math.cos(2 * math.pi * index / MOON_PHASE_COUNT)

    def endpoints(y):
        limb = math.sqrt(max(0, 1 - y * y))
        if index <= MOON_PHASE_COUNT // 2:
            return limb * cosine, limb
        return -limb, -limb * cosine

    polygons = []
    for i in range(rows):
        y0, y1 = -1 + 2 * i / rows, -1 + 2 * (i + 1) / rows
        l0, r0 = endpoints(y0)
        l1, r1 = endpoints(y1)
        pts = [(l0, y0), (r0, y0), (r1, y1), (l1, y1)]
        # The first and last rows collapse to triangles at the limb.
        pts = list(dict.fromkeys(pts))
        if len(pts) >= 3:
            polygons.append(pts)
    return polygons
