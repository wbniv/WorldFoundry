"""The tank on the unlock page of the TM.30 assistant: its swim, its twelve set-ups, its plants.

The stops, the pavilion's places and the plants come from a mockup whose own check looks at every
part of the fish (tm30-assistant, docs/plans/2027-01-01-betta-swim/source/places.js). Here the
exported Forth runs in the real VM and has to swim what that check looked at.
"""
import json
from math import hypot
from pathlib import Path
import re
import sys

import pytest

from test_species_movement import vm  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
TANKS = ROOT / 'wflevels/aquarium_tanks'
SETUPS = json.loads((ROOT / 'wflevels/tm30_betta/setups.json').read_text())
sys.path[:0] = [str(TANKS), str(ROOT / 'wflevels/tm30_betta')]
import clumps  # noqa: E402
from mesh import Mesh  # noqa: E402
from self_running import zone  # noqa: E402

LEG = 1020


def swim(vm, setup, seconds=75, rate=30):
    x, y, z = SETUPS['start']
    return vm('tm30_betta', f'reset {x} {y} {z}\nset 763 {setup}\nstep {seconds * rate} 0 {1 / rate:.6f}\n')


@pytest.mark.parametrize('setup', range(1, 13))
def test_the_fish_swims_every_stop_and_turns_both_ways(vm, setup):
    rows = swim(vm, setup)
    route = SETUPS['routes'][zone(SETUPS['places'][setup - 1][0])]['to']
    legs = [int(r[LEG]) for r in rows]
    ends = [i for i in range(1, len(legs)) if legs[i] != legs[i - 1]]
    assert [legs[i] for i in ends[:22]] == [(k + 1) % 11 for k in range(22)], 'the stops come in order'
    for i in ends[:22]:
        x, y, _ = route[legs[i - 1]]
        assert hypot(rows[i - 1]['x'] - x, rows[i - 1]['y'] - y) < .5, 'it was there'
    again = [i for i in ends if legs[i] == 0]
    seconds = (again[1] - again[0]) / 30
    assert 25 < seconds < 38, seconds
    turned = [(b[602] - a[602] + .5) % 1 - .5 for a, b in zip(rows[again[0]:again[1]], rows[again[0] + 1:])]
    left, right = sum(v for v in turned if v > 0), -sum(v for v in turned if v < 0)
    assert min(left, right) > 1 and abs(left - right) < .3, (left, right)
    assert all(-1.15 <= r['y'] <= .951 and 1.559 <= r['z'] <= 3.9 for r in rows)


def test_a_setup_from_the_clock_when_nobody_asks(vm):
    """Mailbox 1924 is the second of the minute. The look at the pavilion tells the three paths apart."""
    x, y, z = SETUPS['start']
    for second in range(12):
        row = vm('tm30_betta', f'reset {x} {y} {z}\nset 1924 {second + .4}\nstep 2 0 .033\n')[-1]
        route = SETUPS['routes'][zone(SETUPS['places'][second][0])]
        assert row[1027] == pytest.approx(route['look']), second
        shown = {k for k in range(6) if row[clumps.FIRST + k] == 1}
        assert shown == {k for k, *_ in SETUPS['plants'][second]}, second


def test_the_plants_of_the_other_betta_tanks():
    shapes = clumps.meshes(Mesh, .635)
    tables = clumps.plantings(shapes, (-3.60, 1.13))
    assert len(tables) == 12 and len({json.dumps(t) for t in tables}) == 12
    for rows in tables:
        assert sorted(k for k, *_ in rows) == list(range(6))
        for k, x, y, turn in rows:
            for u, v in clumps.corners(shapes[k], x, y, turn):
                assert abs(u) < 5.97 and v < 1.524, 'inside the glass'
                assert not (abs(u + 3.60) < .94 and abs(v - 1.13) < .32), 'not in the pavilion'
                # Along its lane the fish is at most .27 from the middle, and .2 to its side.
                assert v > .47, 'behind the lane'


def test_one_plants_setting_and_it_is_on():
    oas = (ROOT / 'wfsource/source/oas/bettasettings.oas').read_text()
    assert re.search(r'TYPEENTRYINT32\(Plants,,0,1,0,"Varied\|Fixed"', oas)


def test_the_unlock_page_gets_no_text_to_draw():
    """The page's own counter reads FRAMERATE, and the package has no font."""
    lev = (ROOT / 'wflevels/tm30_betta/tm30_betta.lev').read_text()
    assert lev.count("{ 'NAME' \"Show framerate\" } { 'DATA' 0l }") == 1
