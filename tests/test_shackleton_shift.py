"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""

import csv
from datetime import date, datetime
import math
import struct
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


def verify_gait(host, ix, ids, bones):
    """Recover each sole from the submitted joint turns over a complete repeat."""
    last = {}
    drift = penetration = 0
    clearance = 10
    for frame in range(360 * 30 + 1):
        t = frame / 30
        err, d, r, writes = host.frame(t)
        assert (err, d, r) == (0, 0, 0)
        for i, period in enumerate((72, 90)):
            actor = ix[f"Suit{i}"]
            x = writes[actor, ids["X_POS"]]
            z = writes[actor, ids["Z_POS"]]
            heading = math.tau * writes[actor, ids["ROTATION_C"]]
            assert 13.999 <= abs(x) <= 40.001
            assert writes[ix[f"Shade{i}"], ids["X_POS"]] == x
            q = (t / period + i * 0.25) * 2 * 62
            step = math.floor(q + 1e-7)
            for side, suffix in enumerate(("L", "R")):

                def angle(name, axis=0):
                    return (
                        math.tau
                        * writes[actor, -100 - 3 * bones.index(name + suffix) - axis]
                    )

                a = angle("Thigh")
                b = a + angle("Shin")
                assert abs(b + angle("Boot")) < 1e-5
                dy = 0.34 * (math.sin(a) + math.sin(b))
                bottom = 0.68 + z - 0.34 * (math.cos(a) + math.cos(b))
                penetration = max(penetration, -bottom)
                if side == step % 2:
                    if abs(q - step - 0.5) < 0.032:
                        clearance = min(clearance, bottom)
                    continue
                # Heel and toe in world XY, including the boot's pivot yaw.
                assert abs(bottom) < 0.001
                yaw = heading + angle("Boot", 2)
                for end in (-0.2775, 0.1555):
                    dx = 0.2 if side else -0.2
                    point = (
                        x
                        + dx * math.cos(heading)
                        - dy * math.sin(heading)
                        - end * math.sin(yaw),
                        3
                        + dx * math.sin(heading)
                        + dy * math.cos(heading)
                        + end * math.cos(yaw),
                    )
                    start = last.setdefault((i, step, end), point)
                    drift = max(drift, math.dist(start, point))
    print(
        "stance drift, penetration and mid-swing clearance (m)",
        drift,
        penetration,
        clearance,
    )
    assert drift < 0.02 and penetration < 0.01 and clearance > 0.03


def check_director(tmp_path, monkeypatch):
    import verify_cuckoo_village_forth as village_vm

    monkeypatch.delitem(sys.modules, "layout_data", raising=False)
    layout, tl, _, director = level_modules.load(
        "shackleton_shift_cuckoo_village", "layout", "timeline", "forth", "director"
    )
    data = json.loads((HERE / "actor-map.json").read_text())
    ix, bones = data["indices"], data["bones"]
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
            return director.script(indices, fields, bones).rsplit("mc-tick", 1)[0]

    monkeypatch.setattr(vm, "forth", Base)
    monkeypatch.setattr(
        vm,
        "HOST",
        village_vm.HOST.replace(
            "if (id == ZF_SYSCALL_EMIT)",
            """
  if ((int)id == 182) {
    int a=zf_pop(c),kind=zf_pop(c),n=zf_pop(c),base=zf_pop(c);
    if (!((kind==8 && n==45 && base==700) || (kind==7 && n==10 && base==750))) abort();
    for (int i=0;i<n;i++) writes.push_back({a,-100-i,mbx[base+i]});
    zf_push(c,0);
  } else if (id == ZF_SYSCALL_EMIT)""",
        ).replace('eval("cv-tick")', 'eval("mc-tick")'),
    )
    monkeypatch.setattr(vm, "CONSTANTS", village_vm.CONSTANTS + ["WALL_UTC_OFFSET"])
    ids, _ = vm.build(tmp_path)
    with (tmp_path / "bootstrap.fth").open("a") as f:
        f.write("\n: property@ 178 sys ; : deform-block 182 sys ;\n")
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

        def wall(day, offset):
            for name, value in (("WALL_DAY", day), ("WALL_UTC_OFFSET", offset)):
                host.proc.stdin.write(f"M {ids[name]} {value}\n")

        # Compare the level's actual camera-relative vectors with the NAIF
        # station calculation at every hour, including north and midnight.
        reference = ROOT / "docs/plans/2026-12-21-shackleton-sky/december-2026.csv"
        worst = 0
        with reference.open() as src:
            for row in csv.DictReader(src):
                stamp = datetime.fromisoformat(row["utc"])
                if row["body"] == "EARTH":
                    wall((stamp.date() - date(2000, 1, 1)).days, 0)
                    sky = sample(stamp.hour, 0, 0)
                    assert cell(814) != 0
                name, radius = (
                    ("Terra", 4.6) if row["body"] == "EARTH" else ("SolDisk", 1.72)
                )
                xyz = [sky[name, a + "_POS"] - sky["Camera", a + "_POS"] for a in "XYZ"]
                for j, axis in enumerate("XYZ"):
                    assert (
                        layout.ROOM[j] < sky[name, axis + "_POS"] < layout.ROOM[j + 3]
                    )
                distance = math.hypot(*xyz)
                if name == "SolDisk":
                    b = math.tau * sky["Sun", "ROTATION_B"]
                    c = math.tau * sky["Sun", "ROTATION_C"]
                    # The light sends its local +X axis towards the ground.
                    incoming = (
                        math.cos(b) * math.cos(c),
                        math.cos(b) * math.sin(c),
                        -math.sin(b),
                    )
                    assert incoming == pytest.approx(
                        [-v / distance for v in xyz], abs=2e-5
                    )

                az, el = map(
                    math.radians, map(float, (row["grid_bearing_deg"], row["el_deg"]))
                )
                expected = (
                    math.cos(el) * math.sin(az),
                    math.cos(el) * math.cos(az),
                    math.sin(el),
                )
                error = math.degrees(math.dist([v / distance for v in xyz], expected))
                worst = max(worst, error)
                assert error < 0.02, (stamp, name, error, xyz)
                assert 2 * math.degrees(math.asin(radius / distance)) == pytest.approx(
                    float(row["diameter_deg"]), rel=0.01
                )
        print("maximum December direction error (deg)", worst)
        wall((date(2026, 12, 21) - date(2000, 1, 1)).days, 420)
        pose_at_midnight = sample(7, 0, 0)
        # SPICE pxfrm2 evaluated on 2026-12-21, converted from basis to
        # active rotations. The Earth turns while the sky follows lunar spin.
        for name, angles in [
            ("Terra", (0.241842, 0.186798, 0.639411)),
            ("FixedStars", (0.993230, 0.186780, 0.638333)),
        ]:
            assert [
                pose_at_midnight[name, "ROTATION_" + axis] for axis in "ABC"
            ] == pytest.approx(angles, abs=0.00015)
        assert sample(13, 0, 0)["Terra", "ROTATION_A"] == pytest.approx(
            0.492302, abs=0.00015
        )
        sample(7, 0, 0)
        local = [cell(k) for k in range(815, 827)]
        wall((date(2026, 12, 20) - date(2000, 1, 1)).days, -300)
        sample(19, 0, 0)
        assert local == pytest.approx([cell(k) for k in range(815, 827)], abs=1e-6)
        for key, index in (("Earth", 580), ("Sun disk", 581), ("Stars", 582)):
            set_field(key, 0)
            sample(19, 0, 0)
            assert cell(index) == 0
            set_field(key, 1)
            sample(19, 0, 0)
            assert cell(index) == 1
        set_field("Solar lighting", 0)
        original = sample(19, 0, 0)
        assert original["Sun", "ROTATION_B"] == pytest.approx(68 / 360)
        assert original["Sun", "ROTATION_C"] == pytest.approx(58 / 360)
        set_field("Solar lighting", 1)
        for day, offset, valid in [
            (date(2025, 1, 1), 1, False),
            (date(2025, 1, 1), 0, True),
            (date(2036, 1, 1), 1, True),
            (date(2036, 1, 1), 0, False),
        ]:
            wall((day - date(2000, 1, 1)).days, offset)
            sample(0, 0, 0)
            assert (cell(814) != 0) == valid
        wall(0, 0)
        sample(0, 0, 0)
        assert all(cell(i) == 0 for i in (580, 581, 582, 583, 814))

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

        def pose(t):
            err, d, r, writes = host.frame(t)
            assert (err, d, r) == (0, 0, 0)
            return [
                [writes[ix[f"Suit{i}"], -100 - k] for k in range(45)] for i in range(2)
            ]

        initial = pose(12.345)
        assert initial[0] != initial[1]
        assert pose(0) == pose(86400)
        assert pose(12.345) == initial
        set_field("Suit animation", 0)
        assert pose(12.345) == [[0] * 45] * 2
        x = sample(0, 0, 12)["Suit0", "X_POS"]
        set_field("Suit animation", 1)
        assert sample(0, 0, 12)["Suit0", "X_POS"] == x
        set_field("EVA crew", 0)
        assert pose(12.345) == [[0] * 45] * 2
        parked = sample(10, 2, 3)
        for i in range(2):
            assert parked[f"Suit{i}", "X_POS"] == (-14, 14)[i]
            assert parked[f"Suit{i}", "ROTATION_C"] == 0
        set_field("EVA crew", 1)
        for minute in range(60):
            h = minute % 24
            sample(h, minute, 0)
            assert cell(layout.DIGITAL) == 1 and cell(layout.ANALOG) == 0
            assert cell(750) == pytest.approx(1 - (h * 60 + minute) / 1440, abs=1e-6)
            assert (
                sum(cell(layout.ARCS + k) for k in range(12)) * 5
                + sum(cell(layout.TIPS + k) for k in range(4))
                == minute
            )
            for i, digit in enumerate(f"{h:02}{minute:02}"):
                mask = sum(int(cell(layout.DIGITS + 7 * i + k)) << k for k in range(7))
                assert mask == (63, 6, 91, 79, 102, 109, 125, 7, 127, 111)[int(digit)]
        verify_gait(host, ix, ids, bones)
        set_field("Clock design", 1)
        sample(18, 59, 0)
        assert cell(layout.ANALOG) == 1 and cell(layout.DIGITAL) == 0
        assert not any(cell(i) for i in range(layout.DIGITS, layout.TIPS + 4))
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


def test_exported_suit():
    """Check the shared POSE in the shipped level, including the signed hip pulse."""
    data = HERE.with_suffix(".iff").read_bytes()
    assert data.count(b"POSE") == 1
    start = data.index(b"POSE") + 4
    size, version, count, joints, flags = struct.unpack_from("<5I", data, start)
    assert (version, joints, flags) == (1, 15, 0)
    assert size == 16 + joints * 52 + count * 8
    offset = start + 20
    bones = list(struct.iter_unpack("<13i", data[offset : offset + joints * 52]))
    assert [b[0] for b in bones] == [-1, 0, 1, 2, 3, 1, 5, 6, 1, 0, 9, 10, 0, 12, 13]
    for b in bones:
        assert b[4:] == (65536, 0, 0, 0, 65536, 0, 0, 0, 65536)
    owners = set()
    for row in struct.iter_unpack("8B", data[offset + joints * 52 : start + 4 + size]):
        assert sum(row[4:]) == 255
        owners.add(tuple(i for i, w in zip(row[:4], row[4:]) if w))
    assert owners == {(i,) for i in range(joints)} | {(2, 3), (5, 6), (9, 10), (12, 13)}
    for hip in (9, 12):
        thigh, shin, boot = bones[hip : hip + 3]
        assert thigh[1:3] == shin[1:3] == boot[1:3]
        assert (thigh[3] - shin[3]) / 65536 == pytest.approx(0.34, abs=0.00002)
        dz = (boot[3] - thigh[3]) / 65536
        assert dz == pytest.approx(-0.68, abs=0.00002)
        pulse = -0.05 * math.tau
        dy = -dz * math.sin(pulse)
        assert dz * math.cos(pulse) > dz
        for turns, direction in [
            (0, (0, -1)),
            (0.25, (1, 0)),
            (0.5, (0, 1)),
            (-0.25, (-1, 0)),
        ]:
            yaw = turns * math.tau
            assert (-dy * math.sin(yaw), dy * math.cos(yaw)) == pytest.approx(
                tuple(component * abs(dy) for component in direction)
            )
