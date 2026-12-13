"""Phase reference checks; the engine director still needs separate VM tests."""
import datetime as dt
import importlib.util
import math
from pathlib import Path


path = Path(__file__).resolve().parents[1] / 'wflevels/advent_24_buildings/moon_phase.py'
spec = importlib.util.spec_from_file_location('advent_moon_phase', path)
moon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(moon)


def test_usno_primary_phases_2026():
    # UTC times from https://aa.usno.navy.mil/calculated/moon/phases?year=2026.
    # This tests angular phase error, not a guarantee of phase-event time error.
    cases = [('2026-01-18T19:52', 0), ('2026-01-26T04:47', .25),
             ('2026-02-01T22:09', .5), ('2026-02-09T12:43', .75),
             ('2026-12-09T00:52', 0), ('2026-12-17T05:42', .25),
             ('2026-12-24T01:28', .5), ('2026-12-30T18:59', .75)]
    epoch = dt.datetime(2000, 1, 1)
    for stamp, expected in cases:
        instant = dt.datetime.fromisoformat(stamp)
        got = moon.phase((instant - epoch).days, instant.hour, instant.minute, 0, 0)
        assert abs((got - expected + .5) % 1 - .5) < .005, stamp


def test_offsets_boundaries_and_phase_shape():
    assert math.isclose(moon.phase(6, 1, 14, 0, 420), moon.phase(5, 18, 14, 0, 0), abs_tol=1e-12)
    for i in range(moon.MOON_PHASE_COUNT):
        assert moon.phase_index(i / moon.MOON_PHASE_COUNT) == i
        assert moon.phase_index((i + .5) / moon.MOON_PHASE_COUNT) == i
    assert moon.phase_index(math.nextafter(1.0, 0.0)) == moon.MOON_PHASE_COUNT - 1
    assert moon.illuminated_fraction(0) == 0
    assert moon.illuminated_fraction(.5) == 1
    assert math.isclose(moon.illuminated_fraction(.25), .5)
    assert math.isclose(moon.illuminated_fraction(.75), .5)


def test_scheduler_initializes_once_and_handles_clock_jumps_and_reset():
    scheduler = moon.PhaseScheduler()
    cells = [0] * moon.MOON_PHASE_COUNT

    def apply(day, hour, minute, offset):
        writes = scheduler.update(day, hour, minute, offset)
        for index, visible in writes:
            cells[index] = visible
        assert sum(cells) == 1
        assert cells[moon.phase_index(moon.phase(day, hour, minute, 0, offset))] == 1
        return writes

    assert len(apply(9839, 0, 0, 0)) == moon.MOON_PHASE_COUNT
    assert apply(9839, 0, 0, 0) == []
    # A multi-day forward jump and a backward jump must use the new clock,
    # rather than incrementing the old phase.
    assert len(apply(9846, 0, 0, 0)) == 2
    assert len(apply(9839, 0, 0, 0)) == 2
    apply(9839, 0, 0, 420)
    scheduler.reset()
    assert len(apply(9839, 0, 0, 420)) == moon.MOON_PHASE_COUNT
