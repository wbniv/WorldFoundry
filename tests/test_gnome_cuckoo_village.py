"""Under the Beech shared layout, route schedule and packaged actors."""

import gzip
import hashlib
import json
import math
import re
from pathlib import Path

import level_modules

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/gnome_cuckoo_village"
PLAN = ROOT / "docs/plans/2026-12-22-gnome-cuckoo-village"
layout = json.loads((PLAN / "layout.json").read_text())
timeline = level_modules.load("gnome_cuckoo_village", "timeline")


def test_woodland_inputs_and_placement():
    with gzip.open(LEVEL / "woodland.json.gz") as f:
        model = json.load(f)
    for name, digest in model["inputs"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    assert layout["burrow"]["site"] == 1
    assert layout["houses"][0][:2] == [-13.5, -15.2]
    assert len(layout["houses"]) == 100
    for house, district in zip(
        layout["houses"][96:], layout["districts"][::2], strict=True
    ):
        assert abs(house[0] - district[0]) <= 16 and abs(house[1] - district[1]) <= 13
    layers = {m["layer"] for m in model["groups"]}
    for i in range(100):
        assert {f"home{i}", f"cap{i}", f"ice{i}"} <= layers


def test_quarter_rotation_and_calls():
    for hour in range(24):
        for minute in (0, 15, 30, 45):
            assert timeline.schedule(hour, minute, 0)[0] is None
            assert timeline.schedule(hour, minute + 12, 30)[0] is None
            for slot in range(3):
                route, phase, _ = timeline.schedule(hour, minute + slot * 4, 30)
                assert route == (minute // 15 * 3 + slot) % 4 and phase == 0
        for i in range(12):
            when = 1 + (i + 0.5) * timeline.CALL
            expected = i + 1 if i < (hour % 12 or 12) else 0
            assert timeline.schedule(hour, 0, when)[2] == expected
            assert timeline.schedule(hour, 15, when)[2] == 0


def test_camera_joins_and_poses():
    paths = list(timeline.shots(layout))
    assert len(paths) == 5
    for i, path in enumerate(paths):
        assert path[0][1] == path[-1][1] == paths[0][0][1]
        assert path[-1][0] == (240 if i < 4 else 120)
        for (start, a), (end, b) in zip(path, path[1:]):
            assert start < end
            for step in range(101):
                v = [x + (y - x) * step / 100 for x, y in zip(a, b)]
                assert math.dist(v[:2], v[3:5]) > 1
                assert math.dist(v[:2], (0, 9)) > 9
    actor_map = json.loads((LEVEL / "actor-map.json").read_text())
    data = (LEVEL.parent / "gnome_cuckoo_village-standalone.iff").read_bytes()
    assert data.count(b"wf-rotation-tick") == 2
    assert data.count(b"POSE") >= 7
    for i in range(4):
        assert actor_map["bones"][f"Worker{i}"] == [
            "Root",
            "ArmL",
            "ArmR",
            "HipL",
            "HipR",
        ]
    for i in range(3):
        assert actor_map["bones"][f"ClockBird{i}"] == ["Root", "Neck", "Beak", "Tail"]

def test_reset_values_match_the_exported_beech_settings():
    # Android removes the launch override when the advertised default is selected.
    asset = ROOT / "android/screensaver/src/clocks/assets/gnome-cuckoo-village-settings.json"
    (owner,) = json.loads(asset.read_text())["objects"]
    actors = (LEVEL / "gnome_cuckoo_village.lev").read_text().split("{ 'OBJ'")
    actor = actors[owner["owner"]]
    assert actor.lstrip().startswith("""{ 'NAME' "BeechSettings" }""")
    fields = dict(
        re.findall(r"""\{ 'I32' \{ 'NAME' "([^"]+)" \} \{ 'DATA' (-?\d+)l \}""", actor)
    )
    defaults = {s["key"]: s["value"] for s in owner["settings"] if "value" in s}
    assert defaults["Skip unreachable lights"] == "true"
    assert defaults["Adaptive winter ground"] == "true"
    expected = {"Scene resolution": "1", "Bloom intensity": "45", "Bloom radius": "34"}
    assert {k: fields[k] for k in expected} == expected
    assert {k: defaults[k] for k in expected} == expected
    for key, value in defaults.items():
        assert {"true": "1", "false": "0"}.get(value, value) == fields[key], key

    # The runtime stores the OAD header and the fields after the inherited actor.
    schemas = ROOT / "wfsource/source/oas"
    schema = (schemas / "beechsettings.oad").read_bytes()
    inherited = (schemas / "actor.oad").stat().st_size
    descriptor = schema[:80] + schema[inherited:]
    standalone = LEVEL.parent / "gnome_cuckoo_village-standalone.iff"
    assert descriptor in standalone.read_bytes()


def test_adaptive_winter_ground_matches_original_transform_and_cutaway():
    # One transform keeps shared edges identical through camera projection.
    actors = (LEVEL / "gnome_cuckoo_village.lev").read_text().split("{ 'OBJ'")[1:]
    objects = {re.search(r"""'NAME' "([^"]+)" """, a)[1]: a for a in actors}
    indices = json.loads((LEVEL / "actor-map.json").read_text())["indices"]

    def gate(actor):
        return int(re.search(r'''"Visibility Mailbox" } { 'DATA' (\d+)l''', actor)[1])

    def vector(actor, name):
        line = next(line for line in actor.splitlines() if f'"{name}"' in line)
        return [float(v) for v in re.findall(r"(-?\d+\.\d+)\(1\.15\.16\)", line)]

    original, = (a for a in actors if '"Visibility Mailbox"' in a and gate(a) == 790)
    pivot = vector(original, "Position")
    xs = [-300, -4, 6, 16, 300]
    ys = [-200, -13, -3, 7, 200]
    for i in range(4):
        for j in range(4):
            name = f"Tile1{i}{j}"
            tile = objects[name]
            assert actors[indices[name] - 1] == tile
            assert gate(tile) == 791
            assert vector(tile, "Position") == pivot
            x0, y0, z0, x1, y1, z1 = vector(tile, "Global Bounding Box")
            assert [x0, y0, x1, y1] == [xs[i], ys[j], xs[i+1], ys[j+1]]
            assert math.isclose(z0 + pivot[2], -.89, abs_tol=1e-5)
            assert math.isclose(z1 + pivot[2], -.01, abs_tol=1e-5)
    assert gate(objects["SnowDecor"]) == 791
    assert vector(objects["SnowDecor"], "Position") == pivot
    assert sum(gate(a) == 791 for a in actors if '"Visibility Mailbox"' in a) == 17
    script = objects["Director"]
    assert "710 bb@ 791 bb@ - 790 bb!" in script
    assert "bb-setting * 791 bb!" in script


def test_beech_mip_sources(tmp_path):
    import struct

    textures = level_modules.load("gnome_cuckoo_village", "beech_textures")
    maps = textures.write_maps(tmp_path)
    assert set(maps) == {"door", "timber", "frost", "snow", "bark", "farbark"}
    assert textures.surface("home0", 0xFFBB49) is None  # Preserve window emission.
    assert textures.surface("TreeFace", 0x704832) is None
    assert textures.surface("woods", 0x704832) == "bark"
    assert textures.surface("home99", 0x365542) == "door"
    hashes = {}
    for name, path in maps.items():
        data = path.read_bytes()
        assert struct.unpack_from("<BBB9xHHBB", data) == (0, 0, 2, 256, 256, 24, 0)
        assert len(data) == 18 + 256 * 256 * 3
        assert min(data[18:]) > 0
        assert len(set(data[18::3])) > 12
        hashes[name] = hashlib.sha256(data).digest()
    assert len(set(hashes.values())) == len(maps)
    for name, path in textures.write_maps(tmp_path).items():
        assert hashlib.sha256(path.read_bytes()).digest() == hashes[name]
