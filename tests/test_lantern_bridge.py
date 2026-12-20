"""Lantern Bridge: the reference model's own checks, the director in the real zForth VM, and the settings type.

Plan docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md (Acceptance; HOWTO T1 to T4 and the six settings
pieces). The VM comparison is tests/verify_lantern_bridge_forth.py; the scenery and Journey clearance run at
build time (wflevels/lantern_bridge/clearance.py, inside Blender).
"""
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

OAS = ROOT / "wfsource/source/oas"
GAME = ROOT / "wfsource/source/game"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"
OAS2OAD = ROOT / "wftools/oas2oad-rs/target/release/oas2oad"
PREP = ROOT / "wftools/prep/prep"
TYPE = "LanternBridgeSettings"
FIELDS = {"Camera motion": (0, 1, 0), "Window and lantern lights": (0, 1, 1), "Trees": (1, 6, 1), "Time of day": (0, 4, 0)}


def test_clock_tower_trim_has_no_coplanar_overlaps(monkeypatch):
    """The stone plinth and plaster once shared both jamb faces inside every bay."""
    monkeypatch.syspath_prepend(str(ROOT / "docs/howto/cuckoo-clock-village/smoke-and-translucency"))
    from zfight import coplanar_overlaps
    _, town = level_modules.load("lantern_bridge", "layout", "town")
    scene = town.Town()
    town.back_wall(scene)
    wall = scene.models["BackWall"][0]
    assert {"stone", "white", "red"} <= set(wall.colors)
    assert coplanar_overlaps(wall) == []


def test_bridge_has_a_continuous_deck_and_no_flush_overlaps(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "docs/howto/cuckoo-clock-village/smoke-and-translucency"))
    from zfight import check_scene
    layout, town = level_modules.load("lantern_bridge", "layout", "town")
    scene = town.Town()
    town.bridge(scene)
    mesh, origin, _ = scene.models["Bridge"]
    check_scene([("Bridge", mesh, origin)])
    panels = [[mesh.vertices[i] for i in face] for face, key in zip(mesh.faces, mesh.colors)
              if key == "walkway"]
    assert panels[0][0][1] == layout.BRIDGE["y0"]
    assert panels[-1][-1][1] == layout.BRIDGE["y1"]
    for left, right in zip(panels, panels[1:]):
        assert left[2:][::-1] == right[:2]


def test_tree_slider_controls_whole_willows():
    layout, town = level_modules.load("lantern_bridge", "layout", "town")
    assert len(layout.WILLOWS) == FIELDS["Trees"][1]
    scene = town.Town()
    for tree in range(len(layout.WILLOWS)):
        town.willow(scene, tree)
        for name in (f"WillowTrunk{tree}", *layout.willow_groups(tree)):
            mesh, origin, cell = scene.models[name]
            assert cell == layout.WILLOW_CELL0 + tree
            if name.startswith("WillowTrunk"):
                continue
            # Even the lowest tip stays above the paving at maximum sway.
            for x, y, z in mesh.vertices:
                assert origin[2] + z - .063 * abs(y) - .051 * abs(x) > .02


def test_willow_cutouts_survive_packing(monkeypatch):
    """Each tree’s three swaying groups need two-sided leaves and holes in the actual game atlas."""
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    from audit_face_hand import chunks, find_models
    from clock_dependencies import dependencies

    assert ROOT / "wflevels/lantern_bridge/willow.png" in dependencies("lantern_bridge")
    data = (ROOT / "wflevels/lantern_bridge-standalone.iff").read_bytes()
    start = data.index(b"LVAS")
    end = start + 8 + struct.unpack_from("<I", data, start + 4)[0]
    flags = []
    for _, model in find_models(data, start, end):
        for tag, _, a, b in chunks(model, 8, len(model)):
            if tag == b"MATL":
                flags.extend(bits for bits, _, name in struct.iter_unpack("<II256s", model[a:b])
                             if name.rstrip(b"\0") == b"willow.tga")
    assert flags == [2 | 8 | 16] * (3 * FIELDS["Trees"][1])  # textured, double-sided, alpha cutout

    _, _, a, b = next(c for c in chunks(data, start + 8, end) if c[0] == b"PERM")
    assets = {struct.unpack_from("<I", data, i)[0]: data[i + 4:j]
              for tag, _, i, j in chunks(data, a, b) if tag == b"ASS\0"}
    page, table = assets[0x01ffffff], assets[0x05ffffff]
    assert struct.unpack_from("<HHB", page, 12) == (1024, 1024, 16)
    entries = (struct.unpack_from("<34s4H", table, 12 + n * 48)
               for n in range(struct.unpack_from("<I", table, 8)[0]))
    x, y, w, h = next(rect for name, *rect in entries if name.rstrip(b"\0") == b"willow.tga")
    assert (w, h) == (512, 256)
    for col in range(x, x + w, 128):
        # Textile encodes a hole as a zero texel. Check every spray independently.
        holes = sum(struct.unpack_from("<128H", page, 18 + 2 * (1024 * row + col)).count(0)
                    for row in range(y, y + h))
        assert 0 < holes < 128 * h


def test_the_reference_model_checks_itself():
    tl = level_modules.load("lantern_bridge", "layout", "timeline")[1]
    tl.selftest()


def test_the_director_matches_the_reference_model_in_the_real_vm():
    import verify_lantern_bridge_forth as v
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = v.run(Path(tmp))
    assert not bad, "\n".join(bad[:20])
    assert count > 3000


def test_the_exported_actor_map_names_every_actor_the_director_writes():
    L, tl, D = level_modules.load("lantern_bridge", "layout", "timeline", "director")
    data = json.loads((ROOT / "wflevels/lantern_bridge/actor-map.json").read_text())
    missing = [n for n in D.ACTORS if n not in data["indices"]]
    assert not missing
    assert data["indices"][TYPE] > 0, "the shipped level carries its settings holder"
    assert set(data["fields"]) >= set(FIELDS)


def catalog():
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path "
                    "wftools/wf_attr_edit/Cargo.toml --bin catalog")
    out = subprocess.run([str(CATALOG), str(OAS / "lanternbridgesettings.oad")], check=True, capture_output=True,
                         text=True).stdout
    return json.loads(out)


def test_the_settings_have_the_plan_ranges_and_defaults_and_are_live():
    fields = {f["key"]: f for f in catalog()["fields"]}
    for label, (low, high, default) in FIELDS.items():
        f = fields[label]
        assert (f["min"], f["max"], f["default"]) == (low, high, default), label
        assert f["live"], label
    assert "Show framerate" in fields, "the holder ends with @include global_settings.inc"


def test_help_text_has_no_commas_the_preprocessor_would_split_on():
    for line in (OAS / "lanternbridgesettings.oas").read_text().splitlines():
        m = re.search(r',"([^"]*)"\)$', line)
        if m:
            assert "," not in m.group(1), m.group(1)


def test_the_type_is_registered_once_and_appended_after_balcony_settings():
    """objects.mac appends, never inserts: the position is the type id compiled into every level."""
    mac = re.findall(r"^\s*OBJECTENTRY\((\w+),", (OAS / "objects.mac").read_text(), re.M)
    assert mac.count(TYPE) == 1 and mac.index(TYPE) == mac.index("BalconySettings") + 1
    for path, pattern in (("objects.h", r"^\s*(\w+)_KIND,"), ("objects.e", r"^\s*(\w+)_KIND,"),
                          ("objects.names", r'^\s*"(\w+)",'), ("objects.col", r"//\s*(\w+)\s*$")):
        found = re.findall(pattern, (OAS / path).read_text(), re.M)
        assert found.index(TYPE) == found.index("BalconySettings") + 1, path
    lc = (OAS / "objects.lc").read_text().split()
    assert lc.index("lanternbridgesettings") == lc.index("balconysettings") + 1
    assert '#include "lanternbridgesettings.hp"' in (OAS / "objects.inc").read_text()
    objects_c = (OAS / "objects.c").read_text()
    assert objects_c.count(f"case Actor::{TYPE}_KIND:") == 2
    assert objects_c.count(f"Oad{TYPE}(startData)") == 2


def test_the_actor_class_is_a_trivial_settings_holder():
    source = (GAME / "lanternbridgesettings.cc").read_text()
    assert f"Actor* Oad{TYPE}(const SObjectStartupData* startupData);" in (GAME / "lanternbridgesettings.hp").read_text()
    assert f"bool {TYPE}::CanRender() const {{ return false; }}" in source
    assert f"bool {TYPE}::CanUpdate() const {{ return false; }}" in source


def test_the_oad_is_what_the_tool_makes_from_the_oas():
    if not (OAS2OAD.exists() and PREP.exists()):
        pytest.skip("build oas2oad and prep first")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "lanternbridgesettings.oad"
        subprocess.run([str(OAS2OAD), f"--prep={PREP}", f"--types={OAS / 'types3ds.s'}",
                        f"--objects-lc={OAS / 'objects.lc'}", "-o", str(out),
                        str(OAS / "lanternbridgesettings.oas")],
                       check=True, capture_output=True, cwd=str(OAS))
        assert out.read_bytes() == (OAS / "lanternbridgesettings.oad").read_bytes(), "regenerate it with oas2oad"
