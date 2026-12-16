"""The live sky settings, the 06:00 and 18:00 edges and the moon selection in the real level director (zForth VM)."""
import math
import statistics
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_advent_24_buildings_forth as verify

OPACITY = 3051
DUSK, CLOCK, DAY, NIGHT = range(4)
TODAY = 9840                                   # 2026-12-10
L, MF = verify.L, verify.AF.moon_forth
MOONS = range(MF.MOON_VISIBILITY_BASE, MF.MOON_VISIBILITY_BASE + MF.MOON_PHASE_COUNT)


class Sky:
    """One frame of the director, reduced to what the sky shows."""

    def __init__(self, host, ids, ix):
        self.host, self.ids, self.ix, self.level = host, ids, ix, {}

    def frame(self, sod=23 * 3600, day=TODAY, tod=CLOCK, **settings):
        result, dsp, rsp, writes, cells = self.host.frame(day, sod, tod=tod, **settings)
        assert (result, dsp, rsp) == (0, 0, 0)
        self.writes, self.cells = writes, cells
        self.level.update({i: writes[key] for i in range(L.SKY_STARS_MAX) if (key := (self.ix[f'Star{i:03}'], OPACITY)) in writes})      # each star's last opacity
        shown = [i for i, cell in enumerate(MOONS) if cells.get(cell)]
        assert len(shown) <= 1
        opacity = lambda name: writes.get((self.ix[name], OPACITY))
        return {'stars': [opacity(f'Star{i:03}') for i in range(settings.get('count', L.SKY_STARS_DEFAULT))] if cells[L.VIS_SKY_STARS] else None,
                'moon': shown[0] if shown else None, 'moon opacity': opacity(f'NightMoon{shown[0]:02}') if shown else None,
                'glow': opacity('NightMoonGlow') if cells[L.VIS_SKY_MOON_GLOW] else None}


@pytest.fixture(params=['dream', 'app'])
def sky(request, tmp_path, monkeypatch):
    marker = '(kv.first >= 300 && kv.first < 600)'
    assert marker in verify.HOST
    monkeypatch.setattr(verify, 'HOST', verify.HOST.replace(marker, '(' + marker + ' || (kv.first >= 920 && kv.first < 980) || (kv.first >= 1044 && kv.first < 1068))'))
    ids, ix = verify.build(tmp_path, request.param)
    host = verify.Host(tmp_path, ids)
    yield Sky(host, ids, ix)
    host.close()


def test_veils_follow_the_camera_actor(sky):
    # A moving camera can lag far behind the requested shot: both veils follow the camera actor, not the requested eye.
    position = dict(X_POS=12.0, Y_POS=-7.0, Z_POS=5.0)
    for axis, value in position.items():
        sky.host.proc.stdin.write(f"A {sky.ix['Camera']} {sky.ids[axis]} {value}\n")
    sky.frame()
    for veil in ('TodVeilDay', 'TodVeilNight'):
        for axis, value in position.items():
            assert sky.writes[(sky.ix[veil], sky.ids[axis])] == value


def test_each_setting_works_alone(sky):
    both = sky.frame()
    assert both['stars'] and both['moon'] is not None and both['glow']
    for name, gone in (('stars', {'stars'}), ('moon', {'moon', 'moon opacity', 'glow'}), ('glow', {'glow'})):
        got = sky.frame(**{name: 0})
        assert {key for key, value in got.items() if value is None} == gone, name
        assert {key: value for key, value in got.items() if key not in gone} == {key: value for key, value in both.items() if key not in gone}, name
        assert sky.frame() == both, name                       # and it comes back
    for twinkle in (0, 1):                                     # the stars' twinkle leaves the moon and its glow alone
        assert {k: v for k, v in sky.frame(twinkle=twinkle).items() if k != 'stars'} == {k: v for k, v in both.items() if k != 'stars'}


def test_the_moon_and_its_halo_turn_with_the_camera(sky):
    for sod in range(23 * 3600, 23 * 3600 + 72, 6):             # one sweep of the orbit
        moon = sky.frame(sod)['moon']
        eye, look = ([sky.writes[(sky.ix[actor], sky.ids[axis])] for axis in ('X_POS', 'Y_POS')] for actor in ('cs_wide', 'LookAt'))
        heading = math.atan2(eye[0] - look[0], look[1] - eye[1]) / math.tau
        for actor in (f'NightMoon{moon:02}', 'NightMoonGlow'):
            assert math.isclose(sky.writes[(sky.ix[actor], sky.ids['ROTATION_C'])], heading, abs_tol=1e-4), sod


def test_every_star_twinkles_on_its_own_and_off_is_steady(sky):
    """Will, 2026-12-16: "the stars don't twinkle". They did, by a third, twenty at a time."""
    series = list(zip(*(sky.frame(22 * 3600 + t * .9)['stars'] for t in range(2000))))           # half an hour: the slowest pair takes 10 minutes to drift through a whole twinkle
    least = 1 - L.SKY_TWINKLE_STRENGTH / 100
    assert least <= .4
    for star in series:
        assert least - .001 < min(star) < least + .05 and .95 < max(star) <= 1
    for i, a in enumerate(series):
        for b in series[:i]:
            assert abs(statistics.correlation(a, b)) < .5                # no two stay in step, or opposite
    assert all(sky.frame(23 * 3600 + t / 4, twinkle=0)['stars'] == [1] * L.SKY_STARS_DEFAULT for t in range(20))


def test_twinkle_strength_speed_and_style(sky):
    def wave(star, seconds, **settings):
        return [sky.frame(22 * 3600 + t / 20, **settings)['stars'][star] for t in range(seconds * 20)]

    for strength in (0, 50, 100):
        got = wave(3, 8, strength=strength)
        assert math.isclose(min(got), 1 - strength / 100, abs_tol=.01) and max(got) > .99
    for speed in (1, 3, 10):
        got = wave(7, 60, speed=speed)
        rises = sum(a < .6 <= b for a, b in zip(got, got[1:]))
        assert abs(rises - 60 * L.star_twinkles(7, speed) / 86400) <= 1, (speed, rises)
    breathe, sparkle = (wave(11, 30, style=style, strength=100) for style in (0, 1))
    bright = [sum(v > .5 for v in got) / len(got) for got in (breathe, sparkle)]
    assert .4 < bright[0] < .6 and .08 < bright[1] < .2 and max(sparkle) > .95               # a flash, then mostly dark


def test_the_twinkle_runs_on_through_midnight(sky):
    before, after = (sky.frame(sod)['stars'] for sod in (86400 - 1 / 64, 0))
    assert max(abs(a - b) for a, b in zip(before, after)) < .04


def test_star_count_shows_exactly_that_many(sky):
    for count in (80, 240, 0, 10, 35, 240, 80):
        sky.frame(count=count)
        drawn = [i for i in range(L.SKY_STARS_MAX) if sky.cells.get(L.VIS_STAR_TENS0 + i // L.SKY_STARS_PER_CELL) and sky.level.get(i, 1) > 0]
        assert drawn == list(range(count)), count
    sky.frame(count=80, stars=0)
    assert not any(sky.cells.get(L.VIS_STAR_TENS0 + k) for k in range(24))


def test_star_size_scales_every_star_once(sky):
    scale = lambda i, axis: sky.writes.get((sky.ix[f'Star{i:03}'], sky.ids[f'{axis}_SCALE']))
    for size, factor in ((1, 1.0), (0, L.SKY_STAR_SIZES[0]), (2, L.SKY_STAR_SIZES[2])):
        sky.frame(size=size)
        for i in (0, 1, 2, 79, 80, 81, 82, 239):
            assert all(math.isclose(scale(i, axis), L.star_radius(i) * factor, rel_tol=1e-3) for axis in 'XYZ'), (size, i)
        sky.frame(size=size)
        assert scale(0, 'X') is None                              # not written again while it stays


def test_default_dusk_and_day_have_no_night_sky_and_night_always_has(sky):
    for hour in (0, 5.9, 6, 12, 17.99, 18, 18.1, 23):
        for tod in (DUSK, DAY):
            assert sky.frame(hour * 3600, tod=tod) == {'stars': None, 'moon': None, 'moon opacity': None, 'glow': None}, (hour, tod)
        got = sky.frame(hour * 3600, tod=NIGHT, twinkle=0)
        assert got['stars'] == [1] * L.SKY_STARS_DEFAULT and got['moon opacity'] == 1, hour


def test_follow_the_clock_edges(sky):
    """Nothing from 06:00:00 to 17:59:59; eased in over ten seconds from 18:00:00 and out before 06:00:00; never under the floors between."""
    def at(hour, minute, second=0):
        return sky.frame(hour * 3600 + minute * 60 + second, twinkle=0)

    for clock in ((6, 0), (6, 1), (6, 30), (12, 0), (17, 29), (17, 59), (17, 59, 59.9)):
        assert at(*clock)['stars'] is None and at(*clock)['moon'] is None, clock
    for clock in ((18, 0, 10), (18, 1), (18, 15), (18, 30), (0, 0), (5, 29), (5, 45), (5, 59), (5, 59, 49)):
        got = at(*clock)
        assert min(got['stars']) >= L.SKY_STARS_FLOOR - 1e-5 and got['moon opacity'] >= L.SKY_MOON_FLOOR - 1e-5, clock
    for seconds in ([(18, 0, s) for s in range(10)], [(5, 59, 59 - s) for s in range(10)]):
        rise = [at(*clock)['moon opacity'] for clock in seconds]
        assert rise[0] > 0 and all(0 < b - a < .12 for a, b in zip(rise, rise[1:])), rise


def test_glow_grows_with_the_lit_part_and_leaves_the_new_moon_dark(sky):
    new_moon = 9838                                             # 2026-12-08; new on the 9th at 00:52 UTC
    got = {day: sky.frame(day=day) for day in range(new_moon, new_moon + 30)}
    assert got[new_moon]['moon'] == 0 and got[new_moon]['glow'] is None and got[new_moon]['stars']
    waxing = [got[new_moon + k]['glow'] for k in range(1, 15)]
    assert all(a < b for a, b in zip(waxing, waxing[1:])) and math.isclose(waxing[-1], L.SKY_GLOW_ALPHA, rel_tol=.01)
    assert [got[new_moon + k]['moon'] for k in (4, 8, 15, 22, 26)] == sorted(got[new_moon + k]['moon'] for k in (4, 8, 15, 22, 26))
