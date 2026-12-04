"""The tops of the windmill (day 20) and the lighthouse (day 23): what dress() adds, checked with a recording stand-in for the geometry."""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, buildings = level_modules.load('advent_24_buildings', 'layout', 'buildings')


class Recorder:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        def record(*args, **kw):
            self.calls.append((name, args, kw))
        return record


def dressed(n):
    g = Recorder()
    x, y, z = L.building_origin(n)
    w, d, h, _ = L.BODY[n]
    buildings.dress(g, n, x, y, z, w, d, h, (.5, .5, .5), lambda hexa: (.5, .5, .5))
    return g.calls, (x, y, z, w, d, h)


def test_the_windmill_has_a_conical_cap_wider_than_its_tower_and_the_sails_hub_stands_on_its_front():
    calls, (x, y, z, w, d, h) = dressed(20)
    cones = [a for name, a, _ in calls if name == 'cone']
    assert len(cones) == 1
    cx, cy, z0, radius, height = cones[0][:5]
    assert (cx, cy) == (x, y) and radius > w / 2, 'the cap overhangs the tower'
    assert z0 < z + h < z0 + height, 'it starts below the tower top (hiding the shingle band) and rises above it'
    # the axle runs from inside the cap's front surface to just in front of the tower, at the hub's height
    axle = [a for name, a, _ in calls if name == 'box'][0]
    assert abs(axle[2] + .11 - (z + h + buildings.WINDMILL_HUB_DZ)) < 1e-9
    surface = radius * (1 - (z + h + buildings.WINDMILL_HUB_DZ - z0) / height)
    assert 0 < surface < radius, 'the hub is on the cone, below its apex'
    assert axle[1] + axle[4] / 2 > y - surface, 'the axle reaches the cone'
    assert axle[1] - axle[4] / 2 < y - d / 2, 'and comes out in front of the tower, where the sails turn'


def test_the_windmill_gets_no_cottage_gable_and_the_sails_follow_the_hub():
    source = (ROOT / 'wflevels/advent_24_buildings/blender_create_advent_24_buildings.py').read_text()
    assert 'n not in (2, 3, 5, 6, 8, 9, 12, 13, 14, 15, 19, 20, 21, 22, 23)' in source
    assert "pos=(x, fy-.15, z+h+buildings.WINDMILL_HUB_DZ)" in source


def test_the_lighthouse_has_its_two_red_bands_and_no_new_top():
    """Will, 2026-12-04: "you could just get rid of the new top, too -- it's already a very tall building". The art shows only the white tower and
    its two red bands, and the tower ends flat: dress() adds the two bands and nothing above the tower."""
    calls, (x, y, z, w, d, h) = dressed(23)
    cylinders = [(a, kw) for name, a, kw in calls if name == 'cylinder']
    assert len(cylinders) == 2, 'the two red bands only'
    assert all(a[2] < z + h for a, _ in cylinders), 'both bands are on the tower'
    assert not [1 for name, _, _ in calls if name in ('cone', 'box')], 'no gallery roof, cone or ball above the tower'
