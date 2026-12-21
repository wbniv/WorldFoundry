"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import json
import sys
from unittest.mock import patch
from pathlib import Path

import pytest
import level_modules

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "wflevels/faery_garden"


def test_faery_garden_director(tmp_path):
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
        "faery_garden", "layout", "timeline", "forth", "director"
    )
    ix = json.loads((HERE / "actor-map.json").read_text())["indices"]
    owner = json.loads(
        (
            ROOT / "android/screensaver/src/clocks/assets/faery-garden-settings.json"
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

        for hour in range(24):
            sample(hour, 0, 18)
            assert [cell(layout.FLOWER + i) for i in range(12)] == [
                int(i < (hour % 12 or 12)) for i in range(12)
            ]
        for minute in (15, 30, 45):
            sample(11, minute, 3)
            assert [cell(layout.FLOWER + i) for i in range(12)] == [
                int(i == minute // 5 - 1) for i in range(12)
            ]
        for count in range(7):
            set_field("Residents", count)
            sample(9, 6, 33)
            for i in range(6):
                assert cell(layout.RESIDENT + i) == (i < count)
                assert cell(layout.TOOL + i) == (i < count)
        for divisor in (3, 2, 1, 0):
            set_field("Scene resolution", divisor)
            sample(17, 58, 26)
            assert cell(599) == divisor
        for key, idx in [
            ("Bloom", 580),
            ("Lantern shadow", 590),
            ("Baked light", 591),
            ("Reflection", 592),
            ("Cottage spill", 536),
            ("Compact composite", 537),
            ("Cull distant lights", 538),
        ]:
            for value in (0, 1):
                set_field(key, value)
                sample(17, 58, 26)
                assert cell(idx) == value
        for sec, lit in [(47, 1), (45, 0), (26, 0), (46, 1)]:
            p = sample(17, 58, sec)
            assert cell(layout.PORCH) == lit
            assert cell(589) > 0
            if sec == 26:
                assert p["Faery5", "Y_POS"] == pytest.approx(9)
                assert cell(597) < 1.5
        set_field("Residents", 5)
        sample(17, 58, 47)
        assert cell(layout.PORCH) == 1 and cell(589) == 0
        set_field("Residents", 6)
        for sec in [45, 46, 47, 78]:
            p = sample(9, 6 + sec // 60, sec % 60)
            assert p["Faery0", "X_POS"] + 0.58 == pytest.approx(
                p["Tool0", "X_POS"], abs=0.001
            )
            assert p["Faery1", "X_POS"] - 0.58 == pytest.approx(
                p["Tool0", "X_POS"], abs=0.001
            )
            assert p["Tool0", "Z_POS"] == pytest.approx(2.57, abs=0.01)
        assert sample(9, 7, 0)["Tool0", "ROTATION_B"] != 0
        set_field("Residents", 1)
        assert sample(9, 7, 0)["Tool0", "ROTATION_B"] == 0
        set_field("Residents", 6)
        start = sample(9, 6, 35)
        assert start["Faery0", "pose"] != sample(9, 6, 35.1)["Faery0", "pose"]
        set_field("Daily activities", 0)
        quiet = sample(9, 6, 35)
        assert all(cell(layout.TOOL + i) == 0 for i in range(6))
        assert quiet["Faery0", "pose"] == start["Faery0", "pose"]
        set_field("Flight", 0)
        parked = sample(9, 6, 35)
        later = sample(9, 7, 25)
        assert all(
            parked[k] == later[k] for k in parked if k[0].startswith(("Faery", "Tool"))
        )
        for key, idx in [
            ("Fireflies", layout.FIREFLIES),
            ("Water", layout.WATER),
            ("Foliage", layout.FOLIAGE),
        ]:
            for value in [0, 1]:
                set_field(key, value)
                sample(23, 2, 0)
                assert cell(idx) == value
        for count in [0, 7, 8]:
            set_field("Houses", count)
            sample(23, 0, 4)
            assert sum(cell(layout.HOUSES + i) for i in range(8)) == count
    finally:
        host.close()


def test_faery_scene():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        layout, tl, scene = level_modules.load(
            "faery_garden", "layout", "timeline", "scene"
        )

        tl.selftest()
        assert tl.journey(0) == pytest.approx(tl.journey(1))
        models = scene.build()
        for name, poses in models.poses.items():
            base = models.models[name][0]
            assert len(poses) == 6
            assert all(m.faces == base.faces for m in poses)
            assert len({tuple(m.vertices) for m in poses}) >= 3


def test_garden_uv2_atlas():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        scene, lightmaps, materials = level_modules.load(
            "faery_garden", "scene", "lightmaps", "materials"
        )
        sys.modules["materials"] = materials
        garden = scene.build()
        atlas = lightmaps.verified(garden)
        record = json.loads(lightmaps.FILE.with_suffix(".json").read_text())
        assert list(lightmaps.SIZE) == record["size"]
        assert lightmaps.SAMPLES == record["samples"]
        cells = set()
        for name, faces in atlas.items():
            mesh = garden.models[name][0]
            expected = {
                i for i, key in enumerate(mesh.colors)
                if key in materials.TILES and key != "pond"
            }
            assert set(faces) == expected
            for triangle in faces.values():
                # Each triangle fits a separate tile, with room to dilate two texels.
                pixels = [(u * lightmaps.SIZE[0], v * lightmaps.SIZE[1]) for u, v in triangle]
                assert len(set(pixels)) == 3
                tile = tuple(int(c // lightmaps.CELL) for c in pixels[0])
                assert tile not in cells
                cells.add(tile)
                for pixel in pixels:
                    for c, i, size in zip(pixel, tile, lightmaps.SIZE, strict=True):
                        assert 0 <= c < size
                        assert 2 <= c - i * lightmaps.CELL <= lightmaps.CELL - 2
        assert len(cells) == record["charts"]
        garden.models["Bridge"][0].vertices[0] = (999, 999, 999)
        with pytest.raises(ValueError, match="Stale garden bake"):
            lightmaps.verified(garden)
