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
                for axis in (
                    "X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C"
                )
                if (index, ids[axis]) in writes
            }

        def cell(index):
            host.proc.stdin.write(f"R {index}\n")
            host.proc.stdin.flush()
            return float(host.proc.stdout.readline().split()[-1])

        def set_field(key, value):
            host.proc.stdin.write(f"P {owner['owner']} {fields[key]} {value}\n")

        def check_sun(second, degrees):
            pose = sample(12, 0, second)
            assert pose["Sun", "ROTATION_C"] == pytest.approx(degrees / 360, abs=1e-4)

        check_sun(5, 58)
        set_field("Sun bearing", 90)
        check_sun(5, 90)
        set_field("Sweep light", 1)
        for second, degrees in [(5, 155), (15, 25), (25, 155), (60, 90)]:
            check_sun(second, degrees)
        set_field("Sun bearing", 350)
        check_sun(5, 55)
        set_field("Sun bearing", 10)
        check_sun(15, 305)
        set_field("Sweep light", 0)
        check_sun(15, 10)
        set_field("Sun bearing", 58)
        sample(12, 0, 0)
        assert cell(574) == pytest.approx(0.95, abs=1e-4)
        assert cell(578) == 1
        set_field("Surface relief", 0)
        sample(12, 0, 0)
        assert cell(578) == 0 and cell(574) == pytest.approx(0.95, abs=1e-4)
        set_field("Surface relief", 100)
        visible = [site for i, site in enumerate(layout.D.houses) if cell(layout.HOUSES + i)]
        assert len(visible) == layout.D.settings["Houses"]["default"] == 16
        assert sum(site[-1] == "farm" for site in visible) == 4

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
            ("Cypresses", layout.TREES, 192),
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
        assert p["Camera", "Y_POS"] == pytest.approx(layout.FRONT[1])
        assert cell(layout.SKY[0]) == 1
        assert p["HandMinute", "ROTATION_B"] == pytest.approx(8 / 60)
        # The matte follows the time override, not the displayed hand positions.
        assert cell(573) == 23 and cell(575) == 1
        set_field("Time of day", 0)
        for h, m, s, weight in [
            (5, 0, 0, 1),
            (5, 15, 0, 0.5),
            (5, 30, 0, 0),
            (12, 0, 0, 0),
            (18, 29, 59, 0),
            (18, 30, 0, 0),
            (18, 45, 0, 0.5),
            (19, 0, 0, 1),
            (23, 59, 59, 1),
            (0, 0, 0, 1),
        ]:
            sample(h, m, s)
            assert cell(575) == pytest.approx(weight, abs=1e-4)
            assert cell(573) == pytest.approx(h + m / 60 + s / 3600, abs=1e-4)
            assert cell(layout.SKY[2]) == int(weight > 0)
        for preset, expected in enumerate([6.25, 12, 18.1, 23], 1):
            set_field("Time of day", preset)
            sample(3, 0, 0)
            assert cell(573) == pytest.approx(expected)
            assert cell(575) == int(preset == 4)
        set_field("Night stars", 0)
        set_field("Sky relief", 75)
        sample(1, 0, 0)
        assert cell(575) == 0 and cell(574) == pytest.approx(0.75)
    finally:
        host.close()


def test_paving_has_no_overlapping_triangles():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        sys.modules.pop("layout_data", None)
        layout, scene = level_modules.load("midnight_painters", "layout", "scene")
        site = scene.Scene()
        scene.landscape(site)
        mesh, origin, _ = site.models["Roads"]
        points = np.asarray(mesh.vertices) + origin
        ground = np.array([layout.D.ground(y) for y in points[:, 1]])
        np.testing.assert_allclose(points[:, 2] - ground, 0.055, atol=1e-9)
        triangles = points[mesh.faces, :2]

    # Only compare intersecting bounding boxes. Touching along an edge
    # is fine, but every pair must have a separating axis in plan view.
    lo, hi = triangles.min(axis=1), triangles.max(axis=1)
    pairs = []
    for i in range(len(triangles)):
        hits = np.all((lo[:i] < hi[i]) & (hi[:i] > lo[i]), axis=1)
        pairs.extend((i, j) for j in np.flatnonzero(hits))
    a, b = triangles[np.asarray(pairs)].transpose(1, 0, 2, 3)
    edges = np.concatenate([p - np.roll(p, 1, axis=1) for p in (a, b)], axis=1)
    axes = edges[:, :, ::-1] * [-1, 1]
    pa, pb = [p @ axes.transpose(0, 2, 1) for p in (a, b)]
    gap = np.maximum(pa.min(axis=1) - pb.max(axis=1), pb.min(axis=1) - pa.max(axis=1))
    assert np.all(gap.max(axis=1) >= -1e-9)


def test_painted_sites():
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        sys.modules.pop("layout_data", None)
        layout, scene, relief = level_modules.load(
            "midnight_painters", "layout", "scene", "relief"
        )
        layout.D.validate()
        models = scene.build().models
        assert len([k for k in models if k.startswith("Cypress")]) == 192
        assert len([k for k in models if k.startswith("House")]) == 24
        tower, origin, _ = models["Square0"]
        points = [
            (x + origin[0], y + origin[1], z + origin[2]) for x, y, z in tower.vertices
        ]
        assert max(p[2] for p in points) == 25.0
        # At the base of the spire only the cornice should face upwards.
        eave = layout.D.spire["eave"]
        cap = [
            color
            for face, color in zip(tower.faces, tower.colors)
            if all(abs(points[i][2] - eave) < 1e-8 for i in face)
        ]
        assert cap == ["ink", "ink"]
        for height, width in [(10, 1.2), (25.0, 0)]:
            xs = [x for x, y, z in points if z == height]
            assert max(xs) - min(xs) == pytest.approx(width)
        # Check both endpoints in the held shot, with at least 5% sky above.
        import math

        ex, ey, ez, _, ay, az = layout.FRONT
        pitch = math.atan2(az - ez, ay - ey)
        for y, z in [(layout.D.spire["centre_y"], 25.0), (-0.8, 0)]:
            angle = math.atan2(z - ez, y - ey) - pitch
            assert abs(math.tan(angle)) < 0.9 * math.tan(math.radians(layout.FOV_V / 2))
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


def test_painted_sky_separates_stars_from_strokes(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    sky = level_modules.load("midnight_painters", "painted_sky")
    pigment = sky.currents(512)
    data = sky.companion(pigment)
    assert data.shape == (64, 256, 3)
    assert np.isfinite(data).all()
    assert 0 < np.count_nonzero(data[:, :, 2]) < data[:, :, 2].size // 3
    monkeypatch.setattr(sky, "STARS", ())
    starless = sky.companion(pigment)
    assert not starless[:, :, 2].any()
    np.testing.assert_array_equal(data[:, :, :2], starless[:, :, :2])
    np.testing.assert_array_equal(pigment, sky.currents(512))
