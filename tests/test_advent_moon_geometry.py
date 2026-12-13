import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wflevels/advent_24_buildings'))
import moon_geometry as geom
import moon_phase as moon


def polygon_area(polygon):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1)
                   in zip(polygon, polygon[1:] + polygon[:1]))) / 2


def test_lit_disc_areas_and_orientation():
    areas = []
    for index in range(moon.MOON_PHASE_COUNT):
        strips = geom.moon_strips(index)
        assert all(len(p) >= 3 for p in strips)
        for polygon in strips:
            assert all(x * x + y * y <= 1.00000001 for x, y in polygon)
        areas.append(sum(map(polygon_area, strips)))
    assert areas[0] == 0
    for i, area in enumerate(areas):
        assert abs(area / math.pi - moon.illuminated_fraction(i / moon.MOON_PHASE_COUNT)) < .01
    assert areas[1] < areas[8] < areas[16]
    assert areas[16] > areas[24] > areas[31]
    assert max(x for poly in geom.moon_strips(8) for x, _ in poly) > .9
    assert min(x for poly in geom.moon_strips(8) for x, _ in poly) > -1e-6
    assert min(x for poly in geom.moon_strips(24) for x, _ in poly) < -.9
    assert max(x for poly in geom.moon_strips(24) for x, _ in poly) < 1e-6
