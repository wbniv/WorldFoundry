"""Day 20 rotates about Z, so the wreath needs a closed surface."""
from collections import Counter
import math

import level_modules


def test_day_20_wreath_is_closed_and_visible_throughout_rotation():
    surprises = level_modules.load('advent_24_buildings', 'surprises')
    edges = Counter()
    points = set()

    class Geometry:
        def face(self, vertices, colour, snowy):
            points.update(vertices)
            edges.update(zip(vertices, vertices[1:] + vertices[:1]))

    surprises.make(Geometry(), 20, lambda colour: colour)
    assert edges
    assert all(count == edges[b, a] == 1 for (a, b), count in edges.items())
    assert all(.14 < math.hypot(x, z) < .36 for x, y, z in points)
    for degrees in range(0, 360, 5):
        a = math.radians(degrees)
        projected = [x * math.cos(a) - y * math.sin(a) for x, y, z in points]
        assert max(projected) - min(projected) > .12
