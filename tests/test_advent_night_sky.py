"""The night sky's moon, halo and stars against the level's camera (wflevels/advent_24_buildings/night_sky.py).

The first star field was a flat panel whose stars nearly all stood above the top of the wide shot's picture, so the flecks one saw were
snow; and the haze greyed the moon. These checks fail for that version."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import level_modules

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wflevels/clock_common'))
L, candles, sky = level_modules.load('advent_24_buildings', 'layout', 'candles', 'night_sky')

F = 540 / math.tan(math.radians(30))          # pixels: 60 degrees over the 1080 rows of a 1920 x 1080 picture
SKYLINE = 235                                  # the forest's tops in the wide shot, rows from the top at 1080


def view(azimuth_deg=0.0):
    """The wide shot with the camera turned round the look point: (eye, right, up, forward)."""
    a = math.radians(azimuth_deg)
    eye = (L.ORBIT_R * math.sin(a) + L.WIDE_LOOK[0], L.WIDE_LOOK[1] - L.ORBIT_R * math.cos(a), L.WIDE_EYE[2])
    f = [q - p for p, q in zip(eye, L.WIDE_LOOK)]
    n = math.sqrt(sum(v * v for v in f))
    f = [v / n for v in f]
    right = (math.cos(a), math.sin(a), 0.0)
    up = (right[1] * f[2] - right[2] * f[1], right[2] * f[0] - right[0] * f[2], right[0] * f[1] - right[1] * f[0])
    return eye, right, up, f


def project(point, azimuth_deg=0.0):
    """(column, row, depth) at 1920 x 1080."""
    eye, right, up, f = view(azimuth_deg)
    d = [p - e for p, e in zip(point, eye)]
    x, y, z = (sum(a * b for a, b in zip(axis, d)) for axis in (right, up, f))
    return 960 + F * x / z, 540 - F * y / z, z


def on_screen(point, azimuth_deg=0.0):
    """project() of a point of the moon's or the halo's mesh, placed and turned as the director turns it."""
    a = math.radians(azimuth_deg)
    x, y, z = point
    return project((sky.MOON_POS[0] + x * math.cos(a) - y * math.sin(a), sky.MOON_POS[1] + x * math.sin(a) + y * math.cos(a), sky.MOON_POS[2] + z), azimuth_deg)


def stars_in_view(azimuth_deg):
    out = []
    for star in sky.stars()[:L.SKY_STARS_DEFAULT]:
        column, row, depth = project(sky.star_point(star['azimuth'], star['z']), azimuth_deg)
        if depth > 0 and 0 < column < 1920 and 0 < row < SKYLINE:
            out.append((star, column, row, depth))
    return out


@pytest.mark.parametrize('azimuth', [-30, -15, 0, 15, 30, -70, 70])       # the orbit's range, and steered as far as it goes
def test_enough_stars_in_the_wide_shot_and_on_both_sides(azimuth):
    seen = stars_in_view(azimuth)
    assert 20 <= len(seen) <= 60                                           # restrained, but a field
    assert sum(s['bright'] for s, *_ in seen) >= 6
    for third in range(3):
        assert sum(640 * third <= column < 640 * (third + 1) for _, column, *_ in seen) >= 4


def test_bright_stars_are_large_enough_to_show_their_points_and_faint_ones_are_not_lost():
    for star, _, _, depth in stars_in_view(0):
        pixels = F * star['r'] / depth
        assert (4 <= pixels <= 16) if star['bright'] else (1.4 <= pixels <= 4), (star, pixels)


@pytest.mark.parametrize('azimuth', [-30, 0, 30])
def test_moon_and_stars_are_clear_of_the_haze_and_of_the_top_of_the_picture(azimuth):
    near, far = L.HAZE_ON
    points = [p for polygon in sky.moon(16) for p in polygon]
    projected = [on_screen(p, azimuth) for p in points]
    assert all(0 < column < 1920 and 20 < row < SKYLINE for column, row, _ in projected)
    for depth in [d for *_, d in projected] + [d for *_, d in stars_in_view(azimuth)]:
        assert (depth - near) / (far - near) < .1                          # the first version: 0.28 for the moon, 0.31 for the stars


@pytest.mark.parametrize('azimuth', [-30, -12, 0, 30])
def test_moon_is_round_all_along_the_orbit(azimuth):
    projected = [on_screen(p, azimuth) for polygon in sky.moon(16) for p in polygon]
    width, height = (max(v) - min(v) for v in zip(*[(c, r) for c, r, _ in projected]))
    assert abs(width / height - 1) < .01 and 44 < width < 64                # it was 12% too tall, and a slanting oval off the middle
    centre = on_screen((0, 0, 0), azimuth)
    edge = [math.hypot(c - centre[0], r - centre[1]) for c, r, _ in projected]
    assert max(edge) - min(edge) < .5


def test_halo_fades_outwards_and_lies_behind_the_moon():
    assert list(sky.GLOW_RADII) == sorted(sky.GLOW_RADII) and len(sky.GLOW_RADII) >= 6
    behind = [on_screen(polygon[0])[2] for polygon in sky.glow()]
    assert min(behind) > max(on_screen(p)[2] for polygon in sky.moon(16) for p in polygon)
    for star in sky.stars():
        x, y, z = sky.star_point(star['azimuth'], star['z'])
        assert math.dist((x, z), (sky.MOON_POS[0], sky.MOON_POS[2])) > 2.5 * sky.MOON_R or y < 40      # clear of the brighter halo


def test_behind_the_forest_and_inside_the_sky_dome():
    forest = max(tree['base'][1] + max(r for _, r, _ in tree['tiers']) for tree in candles.forest())
    place = lambda p: tuple(a + b for a, b in zip(p, sky.MOON_POS))
    everything = [place(p) for i in range(32) for polygon in sky.moon(i) for p in polygon] + [place(p) for polygon in sky.glow() for p in polygon] \
        + [sky.star_point(s['azimuth'], s['z'], a * r, b * r) for s in sky.stars() for r in (s['r'] * L.SKY_STAR_SIZES[-1],) for a, b in ((-1, 0), (1, 0), (0, 1), (0, -1))]
    assert sky.MOON_POS[1] - sky.MOON_R > forest
    for x, y, z in everything:
        assert (x * x + y * y) / 140 ** 2 + ((z - 8) / 100) ** 2 < 1        # the dome's inner layer, less its facets


def test_triangles():
    count = sum(len(p) - 2 for i in range(32) for p in sky.moon(i)) + sum(len(p) - 2 for p in sky.glow()) \
        + sum(len(p) - 2 for s in sky.stars() for p in sky.star_mesh(s['bright']))
    assert count <= 1700                                                   # 2 498 in the first version; 1 294 with 80 stars, and the 160 more of Star count add 384


def test_the_first_eighty_stars_are_the_old_ones_and_any_count_is_spread_out():
    stars = sky.stars()
    assert len(stars) == L.SKY_STARS_MAX and sum(s['bright'] for s in stars[:80]) == 32
    first = stars[0]
    assert (round(first['azimuth'], 6), round(first['z'], 6)) == (-2.124088, 35.929718)
    for count in (10, 20, 40, 80, 160, 240):
        sides = [sum(low <= math.degrees(s['azimuth']) < low + 62.5 for s in stars[:count]) for low in (-125, -62.5, 0, 62.5)]
        assert min(sides) >= int(count / 4 * .6), (count, sides)


def test_the_stars_mesh_and_its_place_agree():
    """A unit star at the origin, turned by minus its azimuth, scaled and moved, is the star that star_point() describes."""
    for s in sky.stars()[::37]:
        c, d = math.cos(-s['azimuth']), math.sin(-s['azimuth'])
        for x, y, z in (p for polygon in sky.star_mesh(s['bright']) for p in polygon):
            place = [a + s['r'] * b for a, b in zip(sky.star_point(s['azimuth'], s['z']), (x * c - y * d, x * d + y * c, z))]
            assert math.dist(place, sky.star_point(s['azimuth'], s['z'], x * s['r'], z * s['r'])) < 1e-9


def test_neighbouring_stars_drift_apart_quickly():
    """At the default count and speed, stars within 12 m of each other (about 9 degrees of the sky) are in step for a moment only: a whole twinkle apart in minutes."""
    stars = sky.stars()[:L.SKY_STARS_DEFAULT]
    for i, a in enumerate(stars):
        for j, b in enumerate(stars[:i]):
            if math.hypot((a['azimuth'] - b['azimuth']) * sky.SKY_R, a['z'] - b['z']) < 12:
                assert 86400 / abs(L.star_twinkles(i) - L.star_twinkles(j)) < 300, (i, j)
