"""Geometry for the illuminated portion of a stylised lunar disc.

Coordinates are centred on the disc and measured in moon radii. The output
contains only the lit region, allowing the sky to show through the dark side.
"""
import math

from moon_phase import MOON_PHASE_COUNT

MOON_STRIP_ROWS = 32


def moon_strips(index, rows=MOON_STRIP_ROWS, equal_angles=False):
    """Return polygons for a sampled moon phase, with no degenerate faces.

    The right side is lit while waxing and the left while waning, as viewed
    from the northern hemisphere. The actual sky placement is handled by the
    level generator. equal_angles spaces the rows by angle round the limb, not by
    height: the caps stay round with half the rows.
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

    def height(i):
        return -math.cos(math.pi * i / rows) if equal_angles else -1 + 2 * i / rows

    polygons = []
    for i in range(rows):
        y0, y1 = height(i), height(i + 1)
        l0, r0 = endpoints(y0)
        l1, r1 = endpoints(y1)
        pts = [(l0, y0), (r0, y0), (r1, y1), (l1, y1)]
        # The first and last rows collapse to triangles at the limb.
        pts = list(dict.fromkeys(pts))
        if len(pts) >= 3:
            polygons.append(pts)
    return polygons

MOON_GLOW_RINGS = 8
MOON_GLOW_SEGMENTS = 24


def glow_ring(index, rings=MOON_GLOW_RINGS, segments=MOON_GLOW_SEGMENTS):
    """Ring polygons in moon radii, ordered to face a camera on the -y side."""
    if not 0 <= index < rings or segments < 3:
        raise ValueError('invalid glow ring or segment count')
    r0, r1 = 1 + index * .2, 1 + (index + 1) * .2
    result = []
    for j in range(segments):
        a, b = math.tau * j / segments, math.tau * (j + 1) / segments
        result.append([(r0 * math.cos(a), r0 * math.sin(a)),
                       (r1 * math.cos(a), r1 * math.sin(a)),
                       (r1 * math.cos(b), r1 * math.sin(b)),
                       (r0 * math.cos(b), r0 * math.sin(b))])
    return result


def glow_alpha(index, rings=MOON_GLOW_RINGS):
    """Maximum opacity before multiplication by lunar illumination and sky fade."""
    if not 0 <= index < rings:
        raise ValueError('invalid glow ring')
    return .32 * (1 - index / rings) ** 2
