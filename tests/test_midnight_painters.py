"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import json
import sys
from unittest.mock import patch
from pathlib import Path

import numpy as np
import pytest
import level_modules

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "wflevels/midnight_painters"


def test_midnight_painters_director(tmp_path):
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
        "midnight_painters", "layout", "timeline", "forth", "director"
    )
    ix = json.loads((HERE / "actor-map.json").read_text())["indices"]
    owner = json.loads(
        (ROOT / "wflevels/midnight_painters/settings-capabilities.json").read_text()
    )["objects"][0]
    fields = {s["key"]: int(s["id"]) for s in owner["settings"]}
    vm = village_vm.mm

    class Painters:
        @staticmethod
        def default_indices():
            return ix

        @staticmethod
        def definitions(indices):
            return director.script(indices, fields).rsplit("mc-tick", 1)[0]

    monkeypatch.setattr(vm, "forth", Painters)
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
                for axis in ("X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B")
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
            p = sample(10, minute, 4 if minute else 10)
            for i in range(4):
                assert (p[f"Panel{i}", "Z_POS"] > 1) == (minute in (0, (i + 1) * 15))
                assert p[f"Panel{i}", "X_POS"] == p[f"Painter{i}", "X_POS"]
        # Hand, shoulder, hip and two shoe pivots stay together through an
        # interrupted show. The star crosses the four canvases only at the hold.
        for second in (0, 1.8, 6.5, 9, 17, 20, 24, 9):
            p = sample(10, 0, second)
            assert cell(541) == int(8 <= second < 18)
            for i in range(4):
                for part in ("Arms", "Leg"):
                    name = part + str(i) + ("0" if part == "Leg" else "")
                    for axis in ("X_POS", "Y_POS"):
                        assert p[name, axis] == p[f"Painter{i}", axis]
                stride = p[f"Leg{i}0", "ROTATION_A"]
                assert stride == pytest.approx(-p[f"Leg{i}1", "ROTATION_A"])
                if second in (0, 9, 17, 24):
                    assert stride == pytest.approx(0, abs=1e-5)
                if second == 1.8:
                    assert abs(stride) > 0.001
            if second == 9:
                earlier = p["Star", "X_POS"]
                assert p["Hatch1", "X_POS"] - p["Hatch0", "X_POS"] > 1.5
            if second == 17:
                assert p["Star", "X_POS"] > earlier + 3
                assert p["Hatch1", "X_POS"] - p["Hatch0", "X_POS"] < 0.6
        for key, start, maximum in [
            ("Houses", layout.HOUSES, 24),
            ("Cypresses", layout.TREES, 96),
            ("Haystacks", layout.WHEAT, 2),
        ]:
            for value in (maximum, 0, maximum // 2):
                set_field(key, value)
                sample(10, 8, 0)
                assert [cell(start + k) for k in range(maximum)] == [
                    int(k < value) for k in range(maximum)
                ]
        set_field("Camera motion", 1)
        set_field("Time of day", 4)
        p = sample(10, 8, 0)
        assert p["Camera", "Y_POS"] == layout.FRONT[1]
        assert cell(layout.SKY[0]) == 1
        assert p["HandMinute", "ROTATION_B"] == pytest.approx(8 / 60)
    finally:
        host.close()


def test_painted_sites():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        sys.modules.pop("layout_data", None)
        layout, scene, relief = level_modules.load(
            "midnight_painters", "layout", "scene", "relief"
        )
        layout.D.validate()
        models = scene.build().models
        assert len([k for k in models if k.startswith("Cypress")]) == 96
        assert len([k for k in models if k.startswith("House")]) == 24
        selected = {
            name
            for name, (mesh, _, _) in models.items()
            if any(relief.surface(name, key) != "oil" for key in set(mesh.colors))
        }
        assert selected == relief.FEATURE_TREES | {"Harvest0", "Harvest1", "Square1"}
        assert relief.surface("Square1", "shingle") == "oil"
        assert relief.surface("Harvest0", "straw") == "oil"
        assert relief.surface("Cypress0", "frond") == "oil"
        for name, (mesh, origin, cell) in models.items():
            assert len(mesh.faces) == len(mesh.colors)
            assert len(mesh.vertices) == len(mesh.uvs)
            assert all(0 <= t <= 1 for pair in mesh.uvs for t in pair)
            for point in mesh.vertices:
                assert all(
                    layout.ROOM[i] < origin[i] + point[i] < layout.ROOM[i + 3]
                    for i in range(3)
                ), name
            if name.startswith("Cypress"):
                assert set(mesh.colors) == {"needles", "frond"}
            if name.startswith("Harvest"):
                assert set(mesh.colors) == {"hay", "straw"}
                west, south, east, north = layout.D.village
                for x, y, z in mesh.vertices:
                    assert not (
                        west <= x + origin[0] <= east
                        and south <= y + origin[1] <= north
                    )


def test_relief_matches_pigment_uvs():

    materials, relief = level_modules.load("midnight_painters", "materials", "relief")
    size = 192
    rgb = np.random.default_rng(42).random((size, size, 3), dtype=np.float32)
    data = relief.bake(rgb, materials.SWATCHES)
    assert np.isfinite(data).all() and 0 <= data.min() <= data.max() <= 1
    for key in materials.SWATCHES:
        u, v = materials.paint_uv(key, 0.5, 0.5)
        x, y = int(size * u), int(size * v)
        patch = data[y - 8 : y + 8, x - 8 : x + 8]
        if key in relief.ACCENTS:
            assert patch[:, :, 2].mean() > 0.1
            assert patch[:, :, :2].std() > 0.01
        else:
            assert np.allclose(patch, (128 / 255, 128 / 255, 0))
