"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import json
import sys
from unittest.mock import patch
from pathlib import Path

import pytest
import level_modules

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "wflevels/bruegel_winter"


def test_bruegel_winter_director(tmp_path):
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
        "bruegel_winter", "layout", "timeline", "forth", "director"
    )
    ix = json.loads((HERE / "actor-map.json").read_text())["indices"]
    owner = json.loads(
        (
            ROOT / "android/screensaver/src/clocks/assets/bruegel-winter-settings.json"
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
        vm,
        "HOST",
        village_vm.HOST.replace('eval("cv-tick")', 'eval("mc-tick")').replace(
            "  else if ((int)id == 178)",
            """
        else if ((int)id == 182) {
            int actor = zf_pop(c), kind = zf_pop(c), n = zf_pop(c), block = zf_pop(c);
            if (kind != 7 || n != 10) std::abort();
            float sum = 0;
            for (int i = 0; i < 6; ++i) {
                float weight = mbx[block+i];
                if (weight < 0 || weight > 1) std::abort();
                sum += weight;
                writes.push_back({actor, -10-i, weight});
            }
            if (sum > 1.001f) std::abort();
            zf_push(c, 0);
        }
        else if ((int)id == 178)""",
        ),
    )
    monkeypatch.setattr(vm, "CONSTANTS", village_vm.CONSTANTS)
    ids, _ = vm.build(tmp_path)
    with (tmp_path / "bootstrap.fth").open("a") as f:
        f.write("\n: property@ 178 sys ; : deform-block 182 sys ;\n")
    host = vm.Host(tmp_path, ids)
    try:

        def sample(hour, minute, second):
            err, before, after, writes = host.frame(hour * 3600 + minute * 60 + second)
            assert (err, before, after) == (0, 0, 0)
            pose = {
                (name, "pose"): tuple(writes[index, -10 - j] for j in range(6))
                for name, index in ix.items()
                if (index, -10) in writes
            }
            return pose | {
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
            assert cell(layout.BIRD) == int(
                minute == 0 and 1 <= second < 1 + 1.4 * (hour % 12 or 12)
            )

        for minute in (0, 15, 30, 45):
            for second in (1, 7, 8, 23, 24):
                sample(12, minute, second)
                assert cell(layout.PARADE) == (second < (24 if minute == 0 else 8))
        # The two near skaters pass the ball every three seconds. Check at
        # contact and halfway along the ice, also covering the bird's landing.
        for t, x, height in [
            (0, -10.36, 0.46),
            (1.5, -8, 2.05),
            (3, -5.64, 2.05),
            (4.5, -8, 0.46),
        ]:
            p = sample(10, 8, t)
            assert p["Ball", "X_POS"] == pytest.approx(x, abs=0.005)
            assert p["Perch2", "Z_POS"] == pytest.approx(height, abs=0.005)
        # Verify that the bank is followed by a glide and a fresh downstroke.
        glide = sample(10, 8, 5)
        assert glide["Dragon", "pose"] == sample(10, 8, 7)["Dragon", "pose"]
        assert glide["Dragon", "pose"] != sample(10, 8, 8.5)["Dragon", "pose"]
        # Follow one flight from edge to edge. No jump is allowed while
        # the dragon is on screen, and the nearby flock must keep moving.
        last = None
        for tick in range(321):
            minute, second = divmod(440 + tick / 4, 60)
            p = sample(10, int(minute), second)
            if last is not None:
                if tick < 320:
                    assert p["Dragon", "X_POS"] < last["Dragon", "X_POS"]
                else:
                    assert last["Dragon", "X_POS"] < -150
                    assert p["Dragon", "X_POS"] > 150
                for actor in ("Fly0", "Skate0", "Walker0"):
                    assert p[actor, "pose"] != last[actor, "pose"]
            last = p
        base = sample(11, 8, 1.125)
        later = sample(11, 8, 1.25)
        for actor in ("Dragon", "Skate0", "Fly0", "Walker0"):
            assert base[actor, "pose"] != later[actor, "pose"]
        for key, actor, index in [
            ("Dragon", "Dragon", layout.DRAGON),
            ("Birds", "Fly0", layout.BIRDS),
            ("Skaters", "Skate0", layout.SKATERS),
            ("Background", "Walker0", layout.BACKGROUND),
        ]:
            set_field(key, 0)
            hidden = sample(11, 8, 1.125)
            assert cell(index) == 0 and (actor, "pose") not in hidden
            assert all(base[k] == v for k, v in hidden.items())
            set_field(key, 1)
            assert sample(11, 8, 1.125) == base
        set_field("Parade", 0)
        sample(12, 0, 3)
        assert cell(layout.PARADE) == cell(layout.BIRD) == 0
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

    finally:
        host.close()


def test_winter_scene():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        layout, tl, scene = level_modules.load(
            "bruegel_winter", "layout", "timeline", "scene"
        )

        tl.selftest()
        assert tl.journey(0) == pytest.approx(tl.journey(1))
        models = scene.build()
        for name, poses in models.poses.items():
            base = models.models[name][0]
            assert len(poses) == 6
            assert all(m.faces == base.faces for m in poses)
            assert len({tuple(m.vertices) for m in poses}) >= 3
