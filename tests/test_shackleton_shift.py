"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import json
import sys
from unittest.mock import patch
from pathlib import Path

import pytest
import level_modules

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "wflevels/shackleton_shift_cuckoo_village"


def test_shackleton_shift_cuckoo_village_director(tmp_path):
    # The existing clock VM harness imports several levels by unqualified name.
    with (
        patch.dict(sys.modules),
        patch.object(sys, "path", list(sys.path)),
        pytest.MonkeyPatch.context() as monkeypatch,
    ):
        check_director(tmp_path, monkeypatch)


def check_director(tmp_path, monkeypatch):
    import verify_cuckoo_village_forth as village_vm

    monkeypatch.delitem(sys.modules, "layout_data", raising=False)
    layout, tl, _, director = level_modules.load(
        "shackleton_shift_cuckoo_village", "layout", "timeline", "forth", "director"
    )
    ix = json.loads((HERE / "actor-map.json").read_text())["indices"]
    owner = json.loads(
        (
            ROOT
            / "android/screensaver/src/clocks/assets/shackleton-shift-cuckoo-village-settings.json"
        ).read_text()
    )["objects"][0]
    fields = {s["key"]: int(s["id"]) for s in owner["settings"]}
    vm = village_vm.mm

    class Base:
        @staticmethod
        def default_indices():
            return ix

        @staticmethod
        def definitions(indices):
            return director.script(indices, fields).rsplit("mc-tick", 1)[0]

    monkeypatch.setattr(vm, "forth", Base)
    monkeypatch.setattr(
        vm, "HOST", village_vm.HOST.replace('eval("cv-tick")', 'eval("mc-tick")')
    )
    monkeypatch.setattr(vm, "CONSTANTS", village_vm.CONSTANTS)
    ids, _ = vm.build(tmp_path)
    with (tmp_path / "bootstrap.fth").open("a") as f:
        f.write("\n: property@ 178 sys ;\n")
    host = vm.Host(tmp_path, ids)
    try:

        def sample(hour, minute, second):
            err, before, after, writes = host.frame(hour * 3600 + minute * 60 + second)
            assert (err, before, after) == (0, 0, 0)
            return {
                (name, axis): writes[index, ids[axis]]
                for name, index in ix.items()
                for axis in (
                    "X_POS",
                    "Y_POS",
                    "Z_POS",
                    "ROTATION_A",
                    "ROTATION_B",
                    "ROTATION_C",
                )
                if (index, ids[axis]) in writes
            }

        def cell(index):
            host.proc.stdin.write(f"R {index}\n")
            host.proc.stdin.flush()
            return float(host.proc.stdout.readline().split()[-1])

        def set_field(key, value):
            host.proc.stdin.write(f"P {owner['owner']} {fields[key]} {value}\n")

        for hour, minute, second in [
            (9, 59, 59),
            (10, 0, 10),
            (10, 30, 4),
            (23, 59, 59),
            (0, 0, 17),
            (1, 0, 3),
            (10, 8, 0),
        ]:
            p = sample(hour, minute, second)
            expected = tl.camera(minute, second, False)
            assert [p["Camera", a + "_POS"] for a in "XYZ"] == pytest.approx(
                expected[:3], abs=0.01
            )
            assert p["HandMinute", "ROTATION_B"] == pytest.approx(
                (minute + second / 60) / 60
            )
            assert p["HandHour", "ROTATION_B"] == pytest.approx(
                (hour % 12 + minute / 60 + second / 3600) / 12
            )
            assert cell(540) == int(
                minute == 0 and 1 <= second < 1 + 1.4 * (hour % 12 or 12)
            )
        for minute in (15, 30, 45, 0):
            for second in (0, 4, 8, 12, 24, 4):
                p = sample(10, minute, second)
                for i, (x, y) in enumerate(layout.D["bays"]):
                    row = p[f"Cart{i}", "Y_POS"]
                    assert -8.001 <= row <= -2.999
                    assert p[f"Tool{i}", "Y_POS"] == pytest.approx(row)
                    assert p[f"Axle{i}0", "Y_POS"] == pytest.approx(row - 0.55)
                    if second in (0, 24) or (
                        minute and (second >= 8 or i != minute // 15 - 1)
                    ):
                        assert row == pytest.approx(y)
                    elif second == (12 if not minute else 4):
                        assert row == pytest.approx(-8)
        for hour in (0, 1, 12):
            for i in range(hour % 12 or 12):
                sample(9, 59, 59)
                p = sample(hour, 0, 1.51 + i * 1.4)
                assert p["Bird", "Z_POS"] < 4.29
                assert cell(layout.BIRD) == 1
            sample(hour, 0, 1.1 + 1.4 * (hour % 12 or 12))
            assert cell(layout.BIRD) == 0
        for label, target in [
            ("EVA crew", ("Suit0", "X_POS")),
            ("Relay tracking", ("Relay", "ROTATION_C")),
            ("Cargo handling", ("Boom", "ROTATION_C")),
            ("Rover traffic", ("Cruiser", "X_POS")),
            ("Excavation", ("Digger", "X_POS")),
            ("Airlock cycle", ("Door0", "X_POS")),
            ("Bay gestures", ("Tool0", "Z_POS")),
        ]:
            set_field(label, 0)
            a = sample(10, 2, 4)[target]
            set_field(label, 1)
            b = sample(10, 2, 4)[target]
            assert abs(a - b) > 0.0001, label
        set_field("Camera motion", 1)
        p = sample(10, 8, 0)
        assert [p["Camera", a + "_POS"] for a in "XYZ"] == pytest.approx(
            layout.FRONT[:3]
        )
        set_field("Parade", 0)
        assert sample(12, 0, 10)["Cart0", "Y_POS"] == pytest.approx(-3)
        assert cell(layout.BIRD) == 1
        for style in (0, 1, 2, 0):
            set_field("Numerals", style)
            for hour in (0, 11, 12, 23):
                sample(hour, 8, 0)
                assert [cell(k) for k in (layout.ROMAN, layout.EARLY, layout.LATE)] == [
                    style == 1,
                    style == 2 and hour < 12,
                    style == 2 and hour >= 12,
                ]
        for count in (6, 12, 0, 1, 11):
            set_field("Houses", count)
            for time_mode in (2, 4):
                set_field("Time of day", time_mode)
                sample(8, 0, 0)
                for i in range(12):
                    assert cell(layout.HOUSES + i) == (i < count)
                    assert cell(layout.WINDOWS + i) == (time_mode == 4 and i < count)
        set_field("Time of day", 4)
        for key, index in [
            ("Window lights", layout.WINDOWS),
            ("Work lamps", layout.LAMPS),
        ]:
            for enabled in (0, 1):
                set_field(key, enabled)
                sample(22, 8, 0)
                assert cell(index) == enabled
    finally:
        host.close()


def test_route_and_held_dial():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        layout, tl = level_modules.load(
            "shackleton_shift_cuckoo_village", "layout", "timeline"
        )
        tl.selftest()
        sys.path.insert(0, str(layout.HOWTO))
        from village_layout_checks import dial_fraction

        assert (
            dial_fraction(layout.FRONT[:3], layout.D["dial"], layout.D["radius"])
            >= 0.10
        )
        assert len(layout.D["houses"]) == 12
        assert tl.journey(0) == pytest.approx(tl.journey(1))
