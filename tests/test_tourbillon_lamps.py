"""The Triple-axis Tourbillon's first lamp in a place: the director's own words in the shipped zForth VM.

Plan docs/plans/2026-12-25-engine-lighting.md, steps 1 to 3. What the engine draws from this is tests/lamps_gl.cc.
"""
import math
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "wflevels/clock_common"), str(ROOT / "wflevels/triple_axis_tourbillon")]
LEVEL = "triple_axis_tourbillon"

import lighting  # noqa: E402


@pytest.fixture(scope="module")
def lamp(tmp_path_factory):
    if shutil.which("cc") is None or shutil.which("c++") is None:
        pytest.skip("needs the zForth VM's C and C++ compilers")
    import test_clocks_settings_forth as clocks
    import verify_minute_machine_forth as vm
    script = clocks.director(LEVEL)
    tmp = tmp_path_factory.mktemp("lamps-vm")
    ids, actors = vm.build_with(tmp, clocks.host_source("tb-tick"), sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", script))), clocks.Generator(LEVEL))
    owner, fields = clocks.fields(LEVEL)
    host = clocks.Clock(tmp, ids)

    def run(**rows):
        """What the director tells each lamp, by mailbox name."""
        host.clear()
        for key, value in rows.items():
            host.setting(owner, fields[key.replace("_", " ")], value)
        host.time(ids)
        status, dsp, rsp, writes = host.frame(15)
        assert (status, dsp, rsp) == (0, 0, 0), rows
        names = {number: name for name, number in ids.items()}
        told = {name: {names.get(box, box): value for (actor, box), value in writes.items() if actor == actors[name]} for name in lighting.LAMPS}
        told["rows"] = [value for (_, box), value in writes.items() if names.get(box) == "DISPLAY_HEIGHT"]
        return told
    yield run
    host.close()


def test_at_its_defaults_it_is_a_sun(lamp):
    told = lamp()
    assert told["Sun"]["POINT_RANGE"] == told["Sun"]["LAMP_CONE"] == told["Sun"]["LAMP_LENGTH"] == 0
    assert "X_POS" not in told["Sun"]
    assert all(told[name]["POINT_SHADOW"] == 0 for name in lighting.LAMPS)


@pytest.mark.parametrize("turn, up", [(0, 0), (90, 0), (-150, 60), (0, 90), (35, -90)])
def test_it_stands_at_its_distance_and_never_leaves_the_room(lamp, turn, up):
    """An actor outside every room is removed, and the next write to it crashed the engine at Distance 90."""
    last = 0
    for near in (0, 25, 50, 75, 99):
        sun = lamp(Lighting=1, Turn=turn, Raise=up, Lamp_distance=near)["Sun"]
        place = [sun[axis] for axis in ("X_POS", "Y_POS", "Z_POS")]
        away = math.dist(place, lighting.CENTRE)
        q = near / 100
        assert abs(away - 1 / ((1 - q) / lighting.CLOSEST + q / lighting.FARTHEST)) < .01 * away
        assert away > last and all(abs(v) < 39 for v in place[:2]) and -19.9 < place[2] < 29.9
        last = away
        # The light at the rings' centre stays the sun's: power / (d^2 + power / limit) = 1.
        assert abs(sun["POINT_POWER"] / (away * away + sun["POINT_POWER"] / 1.5) - 1) < .01
        assert sun["POINT_RANGE"] > 3 * away


def test_spread_narrows_a_near_lamp_only(lamp):
    beams = [lamp(Lamp_distance=0, Spread=spread)["Sun"]["LAMP_CONE"] for spread in (10, 40, 70, 99)]
    assert 5 < beams[0] < beams[1] < beams[2] < beams[3] < 180
    # Its pool of light at the centre is as wide as Spread says.
    assert abs(math.tan(math.radians(beams[1] / 2)) * lighting.CLOSEST - lighting.POOL * .4) < .02
    assert lamp(Lamp_distance=0, Spread=100)["Sun"]["LAMP_CONE"] == 0 == lamp(Lamp_distance=100, Spread=10)["Sun"]["LAMP_CONE"]


def test_it_asks_for_fewer_rows_only_while_ring_shadows_is_on(lamp):
    """Every frame, so that switching the row off while the clock runs brings the full size back."""
    for on in (0, 1, 0, 1, 0):
        assert lamp(Ring_shadows=on)["rows"] == [lighting.SHADE_ROWS if on else 0]
    assert lamp(Lamp_shape=1)["rows"] == [0]


def test_strip_and_ring_shadows(lamp):
    assert abs(lamp(Lamp_distance=0, Lamp_shape=1)["Sun"]["LAMP_LENGTH"] - lighting.STRIP) < .01
    assert abs(lamp(Lamp_shape=1)["Sun"]["LAMP_LENGTH"] - 10 * lighting.STRIP_VIEW) < .01           # a sun, measured ten away
    told = lamp(Ring_shadows=1)
    assert [told[name]["POINT_SHADOW"] for name in lighting.LAMPS] == [1 if name in lighting.SHADOWED else 0 for name in lighting.LAMPS]


def test_night_lamps_dims_every_lamp_at_night_only(lamp):
    def red(told):
        return [told[name].get(3050, told[name].get("LIGHT_RED")) for name in lighting.LAMPS[:2]]
    for scene in (1, 2):
        day = red(lamp(Lighting=scene, Time_of_day=2))
        assert day[0] > .3 and red(lamp(Lighting=scene, Time_of_day=4, Night_lamps=100)) == day
        for tod in (1, 3):                                          # Dawn and Dusk keep the lamps whole
            assert red(lamp(Lighting=scene, Time_of_day=tod)) == pytest.approx(day, abs=.001)
        assert red(lamp(Lighting=scene, Time_of_day=4)) == pytest.approx([.45 * v for v in day], abs=.001)
        assert red(lamp(Lighting=scene, Time_of_day=4, Night_lamps=0)) == pytest.approx([0, 0], abs=.001)
        assert red(lamp(Lighting=scene, Time_of_day=4, Movement=lighting.FOLLOW_DAY))[0] == pytest.approx(.45 * day[0], abs=.001)
    # As painted has its own night, which the row leaves alone.
    painted = red(lamp(Lighting=0, Time_of_day=4))[0]
    assert painted > 0 and red(lamp(Lighting=0, Time_of_day=4, Night_lamps=0))[0] == painted
