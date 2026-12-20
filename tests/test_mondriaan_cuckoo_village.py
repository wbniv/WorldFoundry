"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import json
import struct
import sys
from unittest.mock import patch
from pathlib import Path

import pytest
import level_modules

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "wflevels/mondriaan_cuckoo_village"


def test_mondriaan_cuckoo_village_director(tmp_path):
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
        "mondriaan_cuckoo_village", "layout", "timeline", "forth", "director"
    )
    ix = json.loads((HERE / "actor-map.json").read_text())["indices"]
    owner = json.loads(
        (
            ROOT / "android/screensaver/src/clocks/assets/mondriaan-cuckoo-village-settings.json"
        ).read_text()
    )["objects"][0]
    fields = {s["key"]: int(s["id"]) for s in owner["settings"]}
    vm = village_vm.mm

    class Pier:
        @staticmethod
        def default_indices():
            return ix

        @staticmethod
        def definitions(indices):
            return director.script(indices, fields).rsplit("mc-tick", 1)[0]

    monkeypatch.setattr(vm, "forth", Pier)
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
            for second in (0, 1.7, 4, 6.8, 9, 12, 17, 20, 24, 4):
                p = sample(10, minute, second)
                for i in range(4):
                    x, y, lift = tl.keeper(i, minute, second)
                    for part in ("Keeper{}", "Arm{}0", "Arm{}1", "Leg{}0", "Leg{}1"):
                        assert p[part.format(i), "X_POS"] == pytest.approx(x, abs=0.001)
                        assert p[part.format(i), "Y_POS"] == pytest.approx(y, abs=0.001)
                    assert p[f"Arm{i}0", "ROTATION_A"] == pytest.approx(
                        -0.045 + lift * [-0.16, -0.12, -0.15, -0.41][i], abs=0.001
                    )
        # First-frame poses must not depend on which side of the jump we came from.
        for hour in (1, 12, 0):
            count = hour % 12 or 12
            for beat in range(count):
                t = 1.5 + 1.4 * beat
                sample(9, 59, 59)
                p = sample(hour, 0, t)
                assert p["Bird", "Y_POS"] == pytest.approx(-0.85)
                assert p["Bill", "Y_POS"] == p["Bird", "Y_POS"]
                assert p["Bird", "Z_POS"] > 7.89
                assert p["Bill", "ROTATION_B"] > 0.05
                assert cell(layout.BIRD) == 1
            sample(hour, 0, 1.1 + count * 1.4)
            assert cell(layout.BIRD) == 0
        assert cell(layout.HEMISPHERE_FILL) == 0.5
        for percent in (0, 100, 50, 0):
            set_field("Hemisphere fill", percent)
            sample(10, 8, 0)
            assert cell(layout.HEMISPHERE_FILL) == pytest.approx(percent / 100)
        set_field("Camera motion", 1)
        p = sample(10, 8, 0)
        assert [p["Camera", a + "_POS"] for a in "XYZ"] == pytest.approx(
            layout.FRONT[:3]
        )
        set_field("Parade", 0)
        assert sample(12, 0, 10)["Keeper0", "Y_POS"] == pytest.approx(-0.88)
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
        for count in (30, 50, 0, 1, 17):
            set_field("Houses", count)
            for time_mode in (2, 4):
                set_field("Time of day", time_mode)
                sample(8, 0, 0)
                for i in range(50):
                    assert cell(layout.HOUSES + i) == (i < count)
                    assert cell(layout.WINDOWS + i) == (time_mode == 4 and i < count)
        set_field("Houses", 50)
        import season_calendar as season

        for year in range(2024, 2028):
            for day in (6, 7, 8):
                date = season.day_number(year, 3, day)
                host.proc.stdin.write(f"M {ids['WALL_DAY']} {date}\n")
                sample(10, 8, 0)
                assert bool(cell(layout.BIRTHDAY)) == bool(
                    season.active(tl.EVENTS, date, 0)
                )
        for key, index in [
            ("Water glints", layout.GLINTS),
            ("Pier lights", layout.PULSE),
            ("Window lights", layout.WINDOWS),
        ]:
            for enabled in (0, 1):
                set_field(key, enabled)
                sample(22, 8, 0)
                assert cell(index) == enabled
    finally:
        host.close()


def test_build_rejects_flush_pier_crossbars():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        _, scene = level_modules.load("mondriaan_cuckoo_village", "layout", "scene")
        block = scene.block

        def old_joint(mesh, x, y, z, w, d, h, color):
            if (w, h, color) == (1.2, 0.08, "ink"):
                d = 0.1
            block(mesh, x, y, z, w, d, h, color)

        with patch.object(scene, "block", old_joint):
            with pytest.raises(ValueError, match=r"coplanar face overlaps\nCoast"):
                scene.build()


def test_pier_boogie_geometry():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        layout, tl, scene = level_modules.load(
            "mondriaan_cuckoo_village", "layout", "timeline", "scene"
        )
        tl.selftest()
        models = scene.build().models
        assert len(layout.D["houses"]) == 50
        assert layout.D["default_houses"] == 30
        for i in range(50):
            assert models[f"House{i}"][2] == layout.HOUSES + i
            assert models[f"Window{i}"][2] == layout.WINDOWS + i
        for name, (mesh, origin, _) in models.items():
            assert len(mesh.faces) == len(mesh.colors) > 0
            for vertex in mesh.vertices:
                assert all(
                    layout.ROOM[i] < p + origin[i] < layout.ROOM[i + 3]
                    for i, p in enumerate(vertex)
                ), name
        assert set(models["Dial"][0].colors) == {"+black", "+face"}


def test_pier_boogie_about():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        about = level_modules.load("mondriaan_cuckoo_village", "about")
        data = (HERE.parent / "mondriaan_cuckoo_village-standalone.iff").read_bytes()
        assert about.about_art.extract(data)[:4] == ("Pier Boogie", "1.0.0", 256, 144)
        assert data.endswith(about.chunk())


def test_packed_scene_has_only_solid_materials(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    from audit_face_hand import chunks, find_models

    data = (HERE.parent / (HERE.name + "-standalone.iff")).read_bytes()
    start = data.index(b"LVAS")
    end = start + 8 + struct.unpack_from("<I", data, start + 4)[0]
    models = list(find_models(data, start, end))
    assert len(models) == 77
    packed = {}
    for header, model in models:
        table, = [model[a:b] for tag, _, a, b in chunks(model, 8, len(model)) if tag == b"MATL"]
        assert table
        slots = []
        for flags, color, name in struct.iter_unpack("<II256s", table):
            assert flags in (0, 4) and not name.strip(b"\0")
            slots.append((flags, color))
        packed[struct.unpack_from("<I", data, header - 4)[0]] = slots

    # The three prelit domes precede the scene in the Blender export. Each
    # mesh assigns slots in order of first use, including lit/prelit twins.
    expected = [[(4, rgb)] for rgb in (0x10276B, 0x94BDEF, 0xFFCA91)]
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        _, scene = level_modules.load("mondriaan_cuckoo_village", "layout", "scene")
        for mesh, _, _ in scene.build().models.values():
            slots = []
            for key in dict.fromkeys(mesh.colors):
                color = bytes(scene.PALETTE[key.lstrip("+")])
                slots.append((4 if key.startswith("+") else 0, int.from_bytes(color, "big")))
            expected.append(slots)
    # Resolve the compiled actor bindings and apply the one-time jacket colors.
    level, = [data[a:b] for tag, _, a, b in chunks(data, start + 8, end) if tag == b"LVL\0"]
    count, table = struct.unpack_from("<II", level, 4)
    actors = {}
    for index, offset in enumerate(struct.unpack_from(f"<{count}I", level, table)):
        if struct.unpack_from("<H", level, offset + 66)[0] >= 16:
            asset = struct.unpack_from("<I", level, offset + 80)[0]
            if asset in packed:
                actors[index] = packed[asset].copy()
    assert len(actors) == 144
    init = level.split(b"1812 read-mailbox 0 = if\n")[1].split(b"1 1812 write-mailbox then")[0]
    assert len(init.splitlines()) == 5
    for line in init.splitlines():
        rgb, mailbox, index, op = line.split()
        assert mailbox == b"3037" and op == b"write-actor-mailbox"
        slots = actors[int(index)]
        slots[0] = (slots[0][0], int(rgb))
    assert list(actors.values()) == expected

    # The packer may emit blank page headers and a minimal empty permanent page.
    tables = 0
    for tag, _, a, b in chunks(data, start + 8, end):
        if tag not in (b"PERM", b"RM0\0"):
            continue
        for kind, _, i, j in chunks(data, a, b):
            if kind != b"ASS\0":
                continue
            asset_type = data[i + 3]
            if asset_type == 5:
                assert data[i + 4:j] == struct.pack("<4sII", b"rmuv", 4, 0)
                tables += 1
            elif asset_type == 1:
                assert not any(data[i + 4 + 18:j])  # no painted pixels
    assert tables == 2
