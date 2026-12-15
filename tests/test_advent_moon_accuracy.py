"""The director's moon against US Naval Observatory data, 2026 to 2050, in the real zForth VM (float32 cells, as shipped).

tests/data/usno_moon.json holds every primary phase of those years (and of 2060, 2080 and 2099) and the illuminated percentage at 00:00 UT of
every day. The accuracy target of docs/plans/2026-12-13-advent-night-sky.md, "Accuracy":
  - the phase angle is within 2.5 degrees of the truth (the moon moves 12.2 degrees a day, so about 5 hours);
  - the computed illuminated part is within 3 points of 100, and the shape on the screen within 7 (a step between shapes is up to 9.8)."""
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moon_vm import MF, REF, MoonVM

DATA = json.loads((Path(__file__).resolve().parent / 'data/usno_moon.json').read_text())
EPOCH = dt.datetime(2000, 1, 1)
ANGLE, COMPUTED, SHOWN = 2.5, .03, .07


@pytest.fixture(scope='module')
def vm(tmp_path_factory):
    vm = MoonVM(tmp_path_factory.mktemp('moon'), nearest=True)
    yield vm
    vm.close()


def at(vm, utc, offset=0):
    """Run the director at a UTC instant on a wall clock `offset` minutes ahead of UTC."""
    local = utc + dt.timedelta(minutes=offset)
    vm.frame((local - EPOCH).days, local.hour, local.minute, offset)
    return vm


def apart(a, b):
    """Degrees between two phases."""
    return abs((a - b + .5) % 1 - .5) * 360


def test_every_primary_phase(vm):
    worst = {}
    for year, text in DATA['phases'].items():
        for item in text.split():
            quarter, stamp = item.split('@')
            utc = dt.datetime.strptime(year + stamp, '%Y%m%dT%H%M')
            error = apart(at(vm, utc).phase, int(quarter) / 4)
            worst[year] = max(worst.get(year, (0,)), (error, utc.isoformat()))
            assert vm.shown in {(8 * int(quarter) + k) % 32 for k in (-1, 0, 1)}
    count = sum(len(t.split()) for t in DATA['phases'].values())
    print(f'{count} primary phases, worst phase error {max(worst.values())}')
    assert count > 1380 and max(worst.values())[0] <= ANGLE


def test_illumination_on_every_day(vm):
    computed = shown = (0.0, '')
    total = days = 0
    for year, text in DATA['illuminated'].items():
        for n, percent in enumerate(map(int, text.split())):
            utc = dt.datetime(int(year), 1, 1) + dt.timedelta(days=n)
            at(vm, utc)
            error = abs(vm.illumination - percent / 100)
            computed = max(computed, (error, utc.date().isoformat()))
            shown = max(shown, (abs(REF.illuminated_fraction(vm.shown / 32) - percent / 100), utc.date().isoformat()))
            total += error
            days += 1
        assert utc.date() == dt.date(int(year), 12, 31)              # leap years have 366 values
    print(f'{days} days: computed within {computed}, mean {total / days:.4f}; shape shown within {shown}')
    assert computed[0] <= COMPUTED and shown[0] <= SHOWN


def test_waxing_and_waning_sides_on_every_day(vm):
    """The lit side. Away from new and full moon the USNO percentage rises day by day while waxing (shapes 1 to 15) and falls while waning."""
    checked = 0
    for year, text in DATA['illuminated'].items():
        values = list(map(int, text.split()))
        for n in range(1, len(values) - 1):
            if 5 <= values[n] <= 95:
                at(vm, dt.datetime(int(year), 1, 1) + dt.timedelta(days=n))
                assert (0 < vm.shown < 16) == (values[n + 1] > values[n - 1]), (year, n)
                checked += 1
    assert checked > 6000


def test_the_same_instant_in_every_time_zone(vm):
    for utc in (dt.datetime(2026, 12, 23, 22, 10), dt.datetime(2028, 2, 29, 0, 5), dt.datetime(2028, 2, 28, 23, 55), dt.datetime(2049, 12, 31, 23, 59)):
        phases = [at(vm, utc, offset).phase for offset in (-720, -570, -300, 0, 60, 330, 345, 420, 840)]
        assert max(apart(p, phases[0]) for p in phases) < .05, utc          # float32 rounding only


def test_daylight_saving_changes_do_not_move_the_moon(vm):
    # Amsterdam: 28 March 2027, 02:00 becomes 03:00; 31 October 2027, 03:00 becomes 02:00 (both at 01:00 UTC)
    for change, before, after in ((dt.datetime(2027, 3, 28, 1), 60, 120), (dt.datetime(2027, 10, 31, 1), 120, 60)):
        a = at(vm, change - dt.timedelta(minutes=1), before).phase
        writes = vm.frame(*(lambda t: ((t - EPOCH).days, t.hour, t.minute))(change + dt.timedelta(minutes=after)), after)
        assert writes and apart(vm.phase, a) < .05                          # recomputed, and one minute later is the same moon
    # and the offset alone changing, at the same wall clock, is a different instant: 60 minutes are half a degree
    a = at(vm, dt.datetime(2027, 3, 28, 12), 60).phase
    vm.frame((dt.datetime(2027, 3, 28) - EPOCH).days, 13, 0, 120)
    assert .4 < apart(vm.phase, a) < .7


def test_jumps_and_a_resume_after_days(vm):
    start = dt.datetime(2026, 12, 12, 23)
    for jump in (dt.timedelta(days=12), dt.timedelta(days=-400), dt.timedelta(days=8000), dt.timedelta(hours=-7), dt.timedelta(days=29, hours=13)):
        at(vm, start)
        at(vm, start + jump)
        local = start + jump
        assert vm.shown == REF.nearest_index(REF.phase((local - EPOCH).days, local.hour, local.minute, 0, 0)), jump


def test_the_year_runs_through_every_shape_in_order(vm):
    seen = []
    for hour in range(0, 31 * 24, 3):
        at(vm, dt.datetime(2026, 12, 9, 1) + dt.timedelta(hours=hour))
        if not seen or seen[-1] != vm.shown:
            seen.append(vm.shown)
    assert seen[:33] == [*range(32), 0]
