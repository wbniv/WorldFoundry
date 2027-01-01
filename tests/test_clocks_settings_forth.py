"""Exercise the built Clocks directors' live settings in the shipped zForth VM.

This checks the output actors and mailboxes, not just the schema or generated
source text. The separate desktop palette check covers Corolla's indexed art.
"""
import ast
import json
import math
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import verify_minute_machine_forth as vm  # noqa: E402

LEVELS = {
    "bamboo_tipper_pond": ("BambooPondSettings", "bp-tick"),
    "triple_axis_tourbillon": ("TourbillonSettings", "tb-tick"),
    "moon_lantern": ("MoonLanternSettings", "ml-tick"),
    "metronome_forest": ("MetronomeForestSettings", "mf-tick"),
    "lighthouse": ("LighthouseSettings", "lh-tick"),
    "hour_tree": ("HourTreeSettings", "ht-tick"),
    "corolla_gauge": ("CorollaGaugeSettings", "cg-tick"),
    "mirror_haze": ("MirrorHazeSettings", "mh-tick"),
}
SCRIPT = re.compile(r'''\{ 'STR' \{ 'NAME' "Script" \} \{ 'STR' ("(?:\\.|[^"\\])*") \} \}''')


def director(level):
    source = (ROOT / "wflevels" / level / f"{level}.lev").read_text()
    scripts = SCRIPT.findall(source)
    assert len(scripts) == 1, (level, len(scripts))
    return ast.literal_eval(scripts[0])


class Generator:
    def __init__(self, level):
        self.level = level

    def default_indices(self):
        return json.loads((ROOT / "wflevels" / self.level / "actor-map.json").read_text())["indices"]

    def definitions(self, _indices):
        words = ": fish-deform 171 sys ;\n"
        if self.level == "bamboo_tipper_pond":
            # The maple reads its unsigned 16-bit seed as four little-endian
            # bytes plus status. Pose application belongs to the desktop check.
            words += (": property-int-bytes@ property@ >r dup 255 & swap 256 / floor 255 & 0 0 r> ;\n"
                      ": random 42 ; : deform-block drop drop drop drop 0 ;\n")
        return words + director(self.level)


def host_source(tick):
    host = vm.HOST.replace(
        "static std::vector<W> writes;",
        "static std::vector<W> writes;\nstatic std::map<std::pair<int,int>, float> props;",
    )
    host = host.replace(
        "mbx[i] = v; }",
        "mbx[i] = v; writes.push_back({-1, i, v}); }",
        1,
    )
    host = host.replace(
        "else if ((int)id == 178) { zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f); }",
        """else if ((int)id == 178) { int f = (int)zf_pop(c); int a = (int)zf_pop(c);
    auto p = props.find({a, f}); zf_push(c, p == props.end() ? 0.0f : p->second);
    zf_push(c, p == props.end() ? 0.0f : 1.0f); }""",
    )
    host = host.replace(
        "else if ((int)id == 172)",
        "else if ((int)id == 171) { zf_pop(c); zf_pop(c); zf_pop(c); }\n  else if ((int)id == 172)",
    )
    host = host.replace(
        "else if (line[0] == 'T') {",
        """else if (line[0] == 'P') { int a, f; float v; sscanf(line + 2, "%d %d %f", &a, &f, &v); props[{a, f}] = v; }
    else if (line[0] == 'Q') { props.clear(); }
    else if (line[0] == 'T') {""",
    )
    host = host.replace('eval("mm-tick")', f'eval("{tick}")')
    if tick == "bp-tick":
        # The VM evaluates the initial tick at load, before the first P command.
        # Keep the authored, strictly increasing stage boundaries on reset too.
        obj, = json.loads((ROOT / "wflevels/bamboo_tipper_pond/settings-capabilities.json").read_text())["objects"]
        times = [f"{{{{{obj['owner']}, {f['id']}}}, {f['value']}}}" for f in obj["settings"]
                 if f["key"] in {"Sapling end", "Branching end", "Canopy end"}]
        assert len(times) == 3
        defaults = "{" + ", ".join(times) + "}"
        host = host.replace("float> props;", f"float> props = {defaults};")
        host = host.replace("props.clear();", f"props = {defaults};")
    return host


class Clock(vm.Host):
    def setting(self, owner, field, value):
        self.proc.stdin.write(f"P {owner} {field} {value}\n")

    def clear(self):
        self.proc.stdin.write("Q\n")

    def time(self, ids):
        for name, value in (("TIME", 15), ("DELTA_TIME", 1 / 60), ("WALL_DAY", 1), ("WALL_UTC_OFFSET", 0)):
            if name in ids:
                self.proc.stdin.write(f"M {ids[name]} {value}\n")


def fields(level):
    obj = json.loads((ROOT / "wflevels" / level / "settings-capabilities.json").read_text())["objects"][0]
    return obj["owner"], {field["key"]: int(field["id"]) for field in obj["settings"]}


def frame(clock, ids, owner, field, value):
    clock.clear()
    clock.setting(owner, field, value)
    clock.time(ids)
    status, dsp, rsp, writes = clock.frame(15)
    assert (status, dsp, rsp) == (0, 0, 0)
    return writes


@pytest.mark.skipif(shutil.which("cc") is None or shutil.which("c++") is None,
                    reason="needs the zForth VM's C and C++ compilers")
@pytest.mark.parametrize("level", LEVELS)
def test_live_clock_settings_change_the_director_output(level, tmp_path):
    type_name, tick = LEVELS[level]
    script = director(level)
    constants = sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", script)))
    ids, actors = vm.build_with(tmp_path, host_source(tick), constants, Generator(level))
    owner, field_ids = fields(level)
    assert actors[type_name] == owner
    clock = Clock(tmp_path, ids)
    try:
        moving = frame(clock, ids, owner, field_ids["Camera drift"], 0)
        still = frame(clock, ids, owner, field_ids["Camera drift"], 1)
        camera = [(actors["cs_wide"], ids[axis]) for axis in ("X_POS", "Y_POS", "Z_POS")]
        camera = [key for key in camera if key in moving and key in still]
        assert camera, level
        assert any(abs(moving[key] - still[key]) > 0.001 for key in camera), level

        if level == "bamboo_tipper_pond":
            water_on = frame(clock, ids, owner, field_ids["Water motion"], 1)
            water_off = frame(clock, ids, owner, field_ids["Water motion"], 0)
            key = actors["PondWater"], ids["ROTATION_C"]
            assert abs(water_on[key]) > 0.01 and abs(water_off[key]) < 0.001
            ripples_on = frame(clock, ids, owner, field_ids["Ripples"], 1)
            ripples_off = frame(clock, ids, owner, field_ids["Ripples"], 0)
            assert ripples_on[(-1, 870)] != 0 and ripples_off[(-1, 870)] == 0
            small = frame(clock, ids, owner, field_ids["Koi size"], 0)
            large = frame(clock, ids, owner, field_ids["Koi size"], 2)
            key = actors["Koi"], ids["X_SCALE"]
            assert small[key] == pytest.approx(0.75) and large[key] == pytest.approx(1.35)
            # Stalk masks update on changes only. Repeated frames keep the same roots.
            for groups, stalks, row in [(0, 3, 0), (1, 1, 0), (5, 3, 0), (3, 5, 0),
                                        (8, 6, 0), (8, 6, 1), (5, 3, 0)]:
                for field, value in [('Bamboo clusters', groups), ('Stalks per cluster', stalks),
                                     ('Bamboo row', row)]:
                    clock.setting(owner, field_ids[field], value)
                status, dsp, rsp, writes = clock.frame(15)
                assert (status, dsp, rsp) == (0, 0, 0)
                assert writes[-1, 708] == row
                for g in range(8):
                    for k in range(6):
                        assert writes[-1, 710+g*6+k] == int(g < groups and k < stalks and not row)
                assert (-1, 710) not in clock.frame(16)[3]
            for sky in (0, 1):
                for rim in (0, 1):
                    for look in range(5):
                        for field, value in [('Sky dome', sky), ('Rim lantern', rim), ('Time of day', look)]:
                            clock.setting(owner, field_ids[field], value)
                        status, dsp, rsp, writes = clock.frame(12*3600)
                        assert (status, dsp, rsp) == (0, 0, 0)
                        assert writes[-1, 709] == sky
                        assert [bool(writes[-1, m]) for m in range(700, 708)] == [
                            1-sky, sky*(look < 3), sky*(look == 3), sky*(look == 4), sky,
                            1-rim, rim, rim*(look >= 3)]
            lamp = actors["LanternLamp"]
            clock.clear()
            for hour, look, enabled, power in [
                    (17, 0, 1, 0), (18, 0, 1, 1), (5, 0, 1, 1), (6, 0, 1, 0),
                    (12, 3, 1, .45), (12, 4, 1, 1), (12, 4, 0, 0),
                    (23, 1, 1, 0), (23, 2, 1, 0)]:
                clock.setting(owner, field_ids["Time of day"], look)
                clock.setting(owner, field_ids["Lantern light"], enabled)
                status, dsp, rsp, writes = clock.frame(hour*3600+15)
                assert (status, dsp, rsp) == (0, 0, 0)
                assert writes[lamp, ids["POINT_POWER_SCALE"]] == pytest.approx(power)
                assert writes[lamp, ids["POINT_RANGE"]] == pytest.approx(3.2 if power else 0)
                assert writes[lamp, 3048] == writes[-1, 780] == int(power > 0)
                assert writes[-1, 119] == pytest.approx(.48 if look == 4 or
                    (look == 0 and hour in (18, 5)) else .72 if look == 3 else 1)
        elif level == "lighthouse":
            water_on = frame(clock, ids, owner, field_ids["Water motion"], 1)
            water_off = frame(clock, ids, owner, field_ids["Water motion"], 0)
            assert water_on[(-1, 870)] != 0 and water_off[(-1, 870)] == 0
        elif level == "mirror_haze":
            haze_on = frame(clock, ids, owner, field_ids["Haze"], 1)
            haze_off = frame(clock, ids, owner, field_ids["Haze"], 0)
            assert haze_on[(-1, 840)] != 0 and haze_off[(-1, 840)] == 0
    finally:
        clock.close()


@pytest.mark.skipif(shutil.which("cc") is None or shutil.which("c++") is None,
                    reason="needs the zForth VM's C and C++ compilers")
@pytest.mark.parametrize("level", LEVELS)
def test_clock_director_runs_through_noon_and_midnight(level, tmp_path):
    """Exercise the built director at both sides of the two hour boundaries."""
    _, tick = LEVELS[level]
    constants = sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", director(level))))
    ids, _ = vm.build_with(tmp_path, host_source(tick), constants, Generator(level))
    clock = Clock(tmp_path, ids)
    try:
        snapshots = []
        for sod in (11 * 3600 + 59 * 60 + 59, 12 * 3600, 23 * 3600 + 59 * 60 + 59, 0):
            clock.time(ids)
            status, dsp, rsp, writes = clock.frame(sod)
            assert (status, dsp, rsp) == (0, 0, 0), (level, sod)
            assert writes and all(math.isfinite(v) for v in writes.values()), (level, sod)
            snapshots.append(writes)
        for before, after in ((0, 1), (2, 3)):
            common = snapshots[before].keys() & snapshots[after].keys()
            assert any(abs(snapshots[before][key] - snapshots[after][key]) > 0.0001
                       for key in common), (level, before, after)
    finally:
        clock.close()
