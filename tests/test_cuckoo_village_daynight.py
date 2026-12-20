"""Local-time envelope is continuous, bounded, and independent of history."""
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wflevels/cuckoo_village'))
import daynight as cycle


def test_key_times_and_both_transitions():
    assert cycle.appearance(0) == (0.0, 0.0)
    assert cycle.appearance(12 * 3600) == (1.0, 0.0)
    assert cycle.appearance(6 * 3600) == (0.5, 1.0)
    assert cycle.appearance(18 * 3600) == (0.5, 1.0)
    for boundary in (cycle.DAWN_START, cycle.DAWN_END, cycle.DUSK_START, cycle.DUSK_END):
        before, after = cycle.appearance(boundary - 0.001), cycle.appearance(boundary + 0.001)
        assert all(abs(a - b) < 1e-6 for a, b in zip(before, after))


def test_time_jumps_midnight_and_day_wrap():
    for t in range(0, cycle.DAY_SECONDS, 137):
        daylight, warmth = cycle.appearance(t)
        assert 0 <= daylight <= 1 and 0 <= warmth <= 1
        assert cycle.appearance(t + cycle.DAY_SECONDS) == (daylight, warmth)
        assert cycle.appearance(t - cycle.DAY_SECONDS) == (daylight, warmth)
    assert math.isclose(cycle.appearance(-1)[0], cycle.appearance(cycle.DAY_SECONDS - 1)[0])


def test_director_tracks_time_jumps_in_the_real_vm():
    import verify_cuckoo_village_forth as vm
    with tempfile.TemporaryDirectory() as temp:
        ids, indices = vm.build(Path(temp))
        host = vm.Host(Path(temp), ids, indices)
        try:
            for t in (43200, 19800, 21600, 23400, 63000, 64800, 66600, 0, 21600):
                writes = host.frame_at(vm.day_of(2026, 12, 25), t)
                daylight, warmth = cycle.appearance(t)
                assert abs(writes[(indices['AlpineSkyDay'], 3051)] - daylight) < 1e-5
                assert abs(writes[(indices['AlpineSkyWarm'], 3051)] - .45 * warmth) < 1e-5
                for name, base, day, warm in (
                    ('SunLight', (.20, .22, .30), (.80, .78, .72), (.12, .035, 0)),
                    ('AmbientLight', (.23, .25, .32), (.42, .42, .42), (.035, .008, 0)),
                ):
                    for i in range(3):
                        want = base[i] + (day[i] - base[i]) * daylight + warm[i] * warmth
                        assert abs(writes[(indices[name], 3048 + i)] - want) < 1e-5
        finally:
            host.close()


def test_the_sky_setting_draws_one_sky_and_original_is_the_default_in_the_real_vm():
    """Sky (plan docs/plans/2026-12-18-day-night-module-adoption.md): Original, the default, draws the three Alpine domes (284 to
    286) always and none of the Shared mattes (287 to 289); Shared hides the Alpine domes and draws the mattes the module's sky()
    draws at that moment. Both skies' Day and Warm layers take the envelope's opacities whichever is drawn."""
    import verify_cuckoo_village_forth as vm
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import level_modules
    tl = level_modules.load('cuckoo_village', 'timeline')
    cells = (*tl.ALPINE_SKY_CELLS, *tl.SHARED_SKY_CELLS)
    with tempfile.TemporaryDirectory() as temp:
        ids, indices = vm.build(Path(temp))
        host = vm.Host(Path(temp), ids, indices)
        try:
            for sky in (None, 0, 1, 0):
                for t in (0, 19800, 21000, 21600, 23400, 23500, 43200, 63000, 64800, 66600, 66700, 82800):
                    writes = host.frame_at(vm.day_of(2026, 6, 15), t, sky=sky)
                    want = tl.sky_cells(t, {**tl.SETTINGS_DEFAULTS, 'Sky': sky or 0})
                    got = {c: int(host.read(c)) for c in cells}
                    assert got == want, (sky, t, got, want)
                    daylight, warmth = cycle.appearance(t)
                    for prefix in ('AlpineSky', 'AlpineDome'):
                        assert abs(writes[(indices[prefix + 'Day'], 3051)] - daylight) < 1e-5
                        assert abs(writes[(indices[prefix + 'Warm'], 3051)] - .45 * warmth) < 1e-5
            # the reference itself: Original draws only the Alpine domes, at every moment
            for t in range(0, 86400, 300):
                c = tl.sky_cells(t)
                assert [c[k] for k in tl.ALPINE_SKY_CELLS] == [1, 1, 1] and [c[k] for k in tl.SHARED_SKY_CELLS] == [0, 0, 0]
                s = tl.sky_cells(t, {**tl.SETTINGS_DEFAULTS, 'Sky': 1})
                assert [s[k] for k in tl.ALPINE_SKY_CELLS] == [0, 0, 0] and any(s[k] for k in tl.SHARED_SKY_CELLS)
        finally:
            host.close()
