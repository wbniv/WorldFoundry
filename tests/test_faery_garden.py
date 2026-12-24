"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import json
import math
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
    settings = {s["key"]: s for s in owner["settings"]}
    fields = {key: int(setting["id"]) for key, setting in settings.items()}
    for key in ("Frustum culling", "Static batching", "Skip unreachable lights", "Specialize vertex lighting"):
        setting = settings[key]
        assert setting["group"] == "Rendering" and setting["type"] == "boolean"
        assert setting["value"] == "true" and not setting["readonly"]
    for key in ("Filter lights per draw", "Split riverbanks", "Split old oak"):
        setting = settings[key]
        assert setting["group"] == "Rendering" and setting["type"] == "boolean"
        assert setting["value"] == "false" and not setting["readonly"]
    assert settings["Residents"]["maximum"] == settings["Residents"]["value"] == "5"
    for prefix in ("Faery", "Tool"):
        assert {
            n for n in ix if n.startswith(prefix) and n[len(prefix) :].isdigit()
        } == {f"{prefix}{i}" for i in range(5)}
    assert {
        title: default for _, title, _, default, *_ in director.planting.FAMILIES
    } == {
        "Hour blooms": 24,
        "Bellflowers": 24,
        "Bank trios": 72,
        "Water lilies": 9,
        "Oak clusters": 0,
        "River bellflowers": 12,
    }
    assert (
        """{ 'NAME' "Light parent" } { 'STR' "Tool4" }"""
        in (HERE / "faery_garden.lev").read_text()
    )
    assert "Bridge roses" not in fields and "Rose palette" not in fields
    assert not any(name.startswith("Rose") for name in ix)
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
    monkeypatch.setattr(
        vm,
        "CONSTANTS",
        village_vm.CONSTANTS + ["POINT_POWER_SCALE", "POINT_SHADOW", "SCENE_EMISSION"],
    )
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
                    "POINT_POWER_SCALE",
                    "POINT_SHADOW",
                )
                if (index, ids[axis]) in writes
            }

        def cell(index):
            host.proc.stdin.write(f"R {index}\n")
            host.proc.stdin.flush()
            return float(host.proc.stdout.readline().split()[-1])

        def set_field(key, value):
            host.proc.stdin.write(f"P {owner['owner']} {fields[key]} {value}\n")

        def move_porch(i, pos):
            for axis, value in zip("XYZ", pos):
                host.proc.stdin.write(
                    f"A {ix[f'PorchLight{i}']} {ids[axis + '_POS']} {value}\n"
                )

        fixtures = [layout.porch_position(i) for i in range(16)]
        for i, pos in enumerate(fixtures):
            move_porch(i, pos)

        for banks, oak in ((0, 0), (0, 1), (1, 1), (1, 0), (0, 0)):
            set_field("Split riverbanks", banks)
            set_field("Split old oak", oak)
            sample(22, 8, 6)
            assert cell(layout.SPLIT_BANKS) == banks
            assert cell(layout.WHOLE_BANKS) == 1 - banks
            assert cell(layout.SPLIT_OAK) == oak
            assert cell(layout.WHOLE_OAK) == 1 - oak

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
            expected = tl.camera(minute, second, False, layout.WALK)
            assert [p["Camera", a + "_POS"] for a in "XYZ"] == pytest.approx(
                expected[:3], abs=0.01
            )
            assert p["HandMinute", "ROTATION_B"] == pytest.approx(
                (minute + second / 60) / 60
            )
            assert p["HandHour", "ROTATION_B"] == pytest.approx(
                (hour % 12 + minute / 60 + second / 3600) / 12
            )

        # Simulate the ActBox output independently of the clock. The identical
        # timestamp with an empty bench must leave the tour alone.
        def check_bench(second, active, expected, route=layout.WALK, still=False):
            host.proc.stdin.write(f"M {layout.BENCH_MAILBOX} {int(active)}\n")
            p = sample(9, 6, second)
            pose = tl.camera(6, second, still, route, bench_active=expected)
            for actor, target in (
                ("Camera", pose[:3]),
                ("cs_main", pose[:3]),
                ("LookAt", pose[3:]),
            ):
                assert [p[actor, a + "_POS"] for a in "XYZ"] == pytest.approx(
                    target, abs=0.01
                )

        check_bench(51, False, False)
        for second in (45, 46, 51, 57, 58):
            check_bench(second, True, 46 <= second < 58)
        set_field("Camera motion", 0)
        check_bench(51, True, True, layout.JOURNEY)
        set_field("Camera motion", 1)
        check_bench(51, True, False, still=True)
        set_field("Camera motion", 2)
        for key, value in (("Flight", 0), ("Daily activities", 0), ("Residents", 1)):
            set_field(key, value)
            check_bench(51, True, False)
            host.proc.stdin.write("Q\n")
        host.proc.stdin.write(f"M {layout.BENCH_MAILBOX} 0\n")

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
        for count in range(6):
            set_field("Residents", count)
            sample(9, 6, 33)
            for i in range(5):
                assert cell(layout.RESIDENT + i) == (i < count)
                assert cell(layout.TOOL + i) == (i < count)
        for value in (0, 1):
            set_field("Lantern shadow", value)
            set_field("Cottage spill", value)
            state = sample(17, 58, 26)
            assert state["WickLight", "POINT_SHADOW"] == value
            assert cell(536) == value
        for sec, lit in [(47, 1), (45, 0), (26, 0), (46, 1)]:
            p = sample(17, 58, sec)
            assert cell(layout.PORCH) == lit
            assert p["WickLight", "POINT_POWER_SCALE"] > 0
            if sec == 26:
                assert p["Faery4", "Y_POS"] == pytest.approx(9)
                assert ("WickLight", "Z_POS") not in p
                tilt = p["Tool4", "ROTATION_B"] * math.tau
                assert p["Tool4", "Z_POS"] - 0.52 * math.cos(tilt) < 1.5
        set_field("Residents", 4)
        state = sample(17, 58, 47)
        assert cell(layout.PORCH) == 1 and state["WickLight", "POINT_POWER_SCALE"] == 0
        set_field("Residents", 5)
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
        set_field("Residents", 5)
        start = sample(9, 6, 35)
        assert start["Faery0", "pose"] != sample(9, 6, 35.1)["Faery0", "pose"]
        set_field("Daily activities", 0)
        quiet = sample(9, 6, 35)
        assert all(cell(layout.TOOL + i) == 0 for i in range(5))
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
        for mode, route in [(0, layout.JOURNEY), (1, None), (2, layout.WALK)]:
            set_field("Camera motion", mode)
            for minute, second in [
                (0, 23),
                (2, 32),
                (14, 59.9),
                (15, 0),
                (15, 7),
                (15, 8),
                (16, 37),
            ]:
                p = sample(23, minute, second)
                expected = tl.camera(minute, second, mode == 1, route)
                assert [p["Camera", a + "_POS"] for a in "XYZ"] == pytest.approx(
                    expected[:3], abs=0.01
                )
        for key, gate in (("Dial markers", 540), ("Clock surround", 542)):
            for v in (1, 0, 1):
                set_field(key, v)
                state = sample(23, 0, 4)
                assert (cell(gate), cell(gate + 1)) == (v, 1 - v)
        for name, title, cap, default, palette, base in director.planting.FAMILIES:
            assert int(settings[title]["value"]) == default
            assert [cell(base + i) for i in range(cap)] == [
                int(i < default) for i in range(cap)
            ]
            set_field(title, 0)
            state = sample(23, 0, 4)
            assert cell(base) == 0
            set_field(title, cap)
            set_field(name + " palette", 11)
            err, ds, rs, writes = host.frame(82804)
            assert (err, ds, rs) == (0, 0, 0)
            assert cell(base + cap - 1) == 1
            assert writes[ix[name + "0"], 3037] == 0xFFE65A
            assert (ix[name + "0"], ids["X_POS"]) not in writes

        def sow(seed):
            set_field("Garden seed", seed)
            f = sample(23, 0, 4)
            return tuple(f["Flowers0", k] for k in ("X_POS", "Y_POS", "ROTATION_C"))

        first = sow(1)
        assert sow(2) != first
        assert sow(1) == first
        # The dark path clears yesterday's porch powers without ranking
        # positions. Jump across sunrise and back, then disable spill at night.
        def porches(state):
            return [state[f"PorchLight{i}", "POINT_POWER_SCALE"] for i in range(16)]

        def rankings():
            return [cell(270 + i) for i in range(9)]

        set_field("Cottage spill", 1)
        lit = porches(sample(23, 6, 42))
        chosen = rankings()
        assert sum(v > 0 for v in lit) == 8
        assert not any(porches(sample(10, 7, 11)))
        assert rankings() == chosen
        assert porches(sample(23, 6, 42)) == lit
        set_field("Cottage spill", 0)
        assert not any(porches(sample(23, 8, 11)))
        assert rankings() == chosen
        set_field("Cottage spill", 1)
        for count in [0, 7, 8, 12, 16]:
            set_field("Houses", count)
            state = sample(23, 0, 4)
            assert sum(cell(layout.HOUSES + i) for i in range(16)) == count
            assert sum(cell(layout.WINDOWS + i) for i in range(16)) == count
            assert sum(
                state[f"PorchLight{i}", "POINT_POWER_SCALE"] > 0 for i in range(16)
            ) == min(count, 8)
        for seconds in [80, 152, 185, 230]:
            minute, second = divmod(seconds, 60)
            state = sample(23, minute, second)
            pose = tl.camera(minute, second, False, layout.WALK)
            eye = pose[:3]
            forward = [b - a for a, b in zip(eye, pose[3:])]
            visible = [
                p
                for p in fixtures
                if sum((x - a) * v for x, a, v in zip(p, eye, forward)) > 0
            ]
            nearest = sorted(visible, key=lambda p: math.dist(p, eye))[:8]
            for i, pos in enumerate(fixtures):
                assert (state[f"PorchLight{i}", "POINT_POWER_SCALE"] > 0) == (pos in nearest)
        # Move an inactive porch to the closest spot, without changing the site table.
        moved = next(i for i, pos in enumerate(fixtures) if pos not in nearest)
        move_porch(moved, [a + v / math.hypot(*forward) for a, v in zip(eye, forward)])
        state = sample(23, minute, second)
        assert state[f"PorchLight{moved}", "POINT_POWER_SCALE"] > 0
        assert sum(state[f"PorchLight{i}", "POINT_POWER_SCALE"] > 0 for i in range(16)) <= 8
        move_porch(moved, fixtures[moved])

        # Clear overrides from the earlier motion and planting tests.
        host.proc.stdin.write("Q\n")
        set_field("Houses", 16)
        set_field("Residents", 5)
        for clock in [(17, 58, 26), (23, 0, 4)]:
            readings = []
            for emission in (100, 50, 0, 100):
                set_field("Emission", emission)
                state = sample(*clock)
                readings.append(
                    (
                        cell(ids["SCENE_EMISSION"]),
                        state["WickLight", "POINT_POWER_SCALE"],
                        [state[f"PorchLight{i}", "POINT_POWER_SCALE"] for i in range(16)],
                    )
                )
            assert all(r == readings[0] for r in readings)
            assert readings[0][1] > 0 and max(readings[0][2]) > 0
        assert readings[0][1] == pytest.approx(1)
        assert max(readings[0][2]) == pytest.approx(1)
        set_field("Lantern light", 0)
        state = sample(23, 0, 4)
        assert state["WickLight", "POINT_POWER_SCALE"] == 0
        assert any(state[f"PorchLight{i}", "POINT_POWER_SCALE"] for i in range(16))
        set_field("Lantern light", 1)
        set_field("Window lights", 0)
        state = sample(23, 0, 4)
        assert not any(state[f"PorchLight{i}", "POINT_POWER_SCALE"] for i in range(16))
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
        assert [
            models.models[key][2]
            for key in ("DialFlowers", "DialTicks", "FourKnots", "Wreath")
        ] == [540, 541, 542, 543]
        assert len(layout.SITES) == 16
        for name, _, count, _, _, base in scene.planting.FAMILIES:
            pool = [models.models[name + str(i)] for i in range(count)]
            assert [gate for _, _, gate in pool] == list(range(base, base + count))
            assert len({id(mesh) for mesh, _, _ in pool}) <= 5
            assert all(mesh.colors[0] == "pink" for mesh, _, _ in pool)
        used = []
        for name, radius in [
            ("Bell", 0.84),
            ("Flowers", 0.80),
            ("Meadow", 0.54),
            ("Lily", 0.48),
            ("River", 0.42),
        ]:
            area = scene.planting.PATCHES[int(name == "Lily")]
            for x, y in models.sites[name]:
                assert all(
                    scene.planting.clearance(x * 100, y * 100, q)
                    >= 100 * (radius + 0.29)
                    for q in area[4]
                )
                assert all(
                    math.hypot(x - a, y - b) >= radius + r + 0.598 for a, b, r in used
                )
                used.append((x, y, radius))
        # Every river stalk must be on dry land near the water on either bank.
        banks = set()
        for x, y in models.sites["River"]:
            for (low, a, b), (high, c, d) in zip(layout.STREAM, layout.STREAM[1:]):
                if low <= y < high:
                    t = (y - low) / (high - low)
                    west, east = a + t * (c - a), b + t * (d - b)
                    assert 1.37 <= max(west - x, x - east) < 6
                    banks.add(x < west)
                    break
            else:
                pytest.fail("river stalk outside stream extent")
        assert banks == {True, False}
        for name, poses in models.poses.items():
            base = models.models[name][0]
            assert len(poses) == 6
            assert all(m.faces == base.faces for m in poses)
            assert base.colors.count("membrane") == 4 * 12
            assert all(m.colors == base.colors for m in poses)
            assert all(m.uvs == base.uvs for m in poses)
            assert len(base.uvs) == len(base.vertices)
            assert all(0 < coord < 1 for pair in base.uvs for coord in pair)
            assert len({tuple(m.vertices) for m in poses}) >= 3


def test_faery_costumes():
    layout, costumes, materials = level_modules.load(
        "faery_garden", "layout", "costumes", "materials"
    )
    atlas = costumes.make(layout.RESIDENTS, materials.PALETTE)
    assert atlas.mode == "RGB" and atlas.size == (512, 1024)

    # Check the actual sampled panels, including the top-down runtime convention.
    def colors(name, i):
        at = costumes.uv(name, i)
        return {
            atlas.getpixel((int(u * atlas.width), int(v * atlas.height)))
            for x in range(16)
            for y in range(16)
            for u, v in [at(x / 16, y / 16)]
        }

    for name in ("wing", "skirt", "silk"):
        panels = [colors(name, i) for i in range(len(layout.RESIDENTS))]
        assert all(len(panel) > 30 for panel in panels)
        assert len({frozenset(panel) for panel in panels}) == len(panels)
    assert costumes.uv("wing", 0)(0, 0)[1] < costumes.uv("face", 0)(0, 0)[1]
    flags = dict(
        line.split("=", 1)
        for line in (HERE / "textile.flags").read_text().splitlines()
        if "=" in line
    )
    assert "silk.tga" in flags["MIPMAP_TEXTURES"].split(",")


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
                i
                for i, key in enumerate(mesh.colors)
                if key in materials.TILES and key != "pond"
            }
            assert set(faces) == expected
            for triangle in faces.values():
                # Each triangle fits a separate tile, with room to dilate two texels.
                pixels = [
                    (u * lightmaps.SIZE[0], v * lightmaps.SIZE[1]) for u, v in triangle
                ]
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


def test_split_models_preserve_baked_triangles():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        scene, lightmaps, materials = level_modules.load(
            "faery_garden", "scene", "lightmaps", "materials"
        )
        sys.modules["materials"] = materials
        garden = scene.build()
        atlas = lightmaps.verified(garden)
        scene.add_alternate_layouts(garden, atlas)
        expected = {
            f"Bank{side}{reach}": rows * 22  # slope and ten ground strips
            for side in ("West", "East")
            for reach, rows in (("South", 3), ("Middle", 3), ("North", 2))
        }
        expected["RiverSurface"] = 16
        assert {k: len(v) for k, v in garden.bank_faces.items()} == expected
        # Keep the measured section order for the diagnostic replay.
        first = list(garden.models).index("OldOak") + 1
        assert list(garden.models)[first:first + 3] == [
            "OakBranches", "OakRoots", "OakTrunk"
        ]
        assert {k: len(v) for k, v in garden.oak_faces.items()} == {
            "OakBranches": 468, "OakRoots": 320, "OakTrunk": 163
        }
        for source, sections, whole, split in (
            ("Garden", garden.bank_faces, scene.L.WHOLE_BANKS, scene.L.SPLIT_BANKS),
            ("OldOak", garden.oak_faces, scene.L.WHOLE_OAK, scene.L.SPLIT_OAK),
        ):
            original, origin, cell = garden.models[source]
            assert cell == whole
            seen = []
            for name, faces in sections.items():
                mesh, position, cell = garden.models[name]
                assert position == origin and cell == split
                assert len(mesh.faces) == len(faces) > 0
                for i, j in enumerate(faces):
                    seen.append(j)
                    if source == "Garden":
                        assert mesh.colors[i] == ("pond" if name == "RiverSurface" else "moss")
                    assert mesh.colors[i] == original.colors[j]
                    assert atlas[name].get(i) == atlas[source].get(j)
                    for a, b in zip(mesh.faces[i], original.faces[j], strict=True):
                        assert mesh.vertices[a] == original.vertices[b]
                        assert mesh.uvs[a] == original.uvs[b]
            assert sorted(seen) == list(range(len(original.faces)))
