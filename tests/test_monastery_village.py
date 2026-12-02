"""Cloudgate Gompa: the reference model's own checks, the director in the real zForth VM, and the settings type.

Plan docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md (Acceptance; HOWTO T1 to T4 and the six settings
pieces). The VM comparison is tests/verify_monastery_village_forth.py; the scenery and Journey clearance run at
build time (wflevels/monastery_village/clearance.py, inside Blender).
"""
import json
from pathlib import Path
import re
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
TYPE = "MonasterySettings"
FIELDS = {"Camera motion": (0, 1, 0), "Window lights": (0, 1, 1), "Snowfall": (0, 2, 0)}


def test_the_reference_model_checks_itself():
    tl = level_modules.load("monastery_village", "layout", "timeline")[1]
    tl.selftest()


def test_prayer_wheels_rest_on_the_upper_landing():
    layout = level_modules.load("monastery_village", "layout")
    x0, x1, y0, y1, height = layout.LANDINGS[-1]
    for x, y, z in layout.STAIR_WHEELS:
        assert x0 <= x - .3 and x + .3 <= x1
        assert y0 <= y - .3 and y + .3 <= y1
        assert z == height
    cx0, cy0, cx1, cy1 = layout.COURT
    for x, y, z in layout.COURT_WHEELS:
        assert cx0 <= x - .3 and x + .3 <= cx1
        assert cy0 <= y - .3 and y + .3 <= cy1
        assert z == layout.COURT_Z


def test_bridge_meets_the_cliff_edges_and_flags_clear_the_dancers():
    layout = level_modules.load("monastery_village", "layout")
    shoulder, far_cliff = layout.ROCK[-3:-1]
    assert layout.BRIDGE['x0'] == shoulder[2]
    assert layout.BRIDGE['x1'] == far_cliff[0]
    stage_flags = layout.STRINGS[4]
    lowest_flag = min(stage_flags[2], stage_flags[5]) - stage_flags[6] - layout.FLAG_H
    assert lowest_flag > layout.COURT_Z + 2.2
    assert min(stage_flags[1], stage_flags[4]) > layout.DANCE_C[1] + 2.4


def test_waterfall_has_a_stable_lip_and_separate_depth_layers():
    layout, town = level_modules.load("monastery_village", "layout", "town")
    scene = town.Town()
    town.waterfall(scene)
    lip = scene.models['WaterfallLip'][0]
    assert min(v[2] for v in lip.vertices) <= layout.FALL['z0'] - 2.4
    assert max(v[2] for v in lip.vertices) == layout.FALL['z0']
    depths = [scene.models[f'Fall{i}'][0].vertices[0][1] for i in range(layout.FALL_GROUPS)]
    assert len(set(depths)) == layout.FALL_GROUPS
    assert max(depths) < min(v[1] for v in lip.vertices)


def test_the_director_matches_the_reference_model_in_the_real_vm():
    import verify_monastery_village_forth as v
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = v.run(Path(tmp))
    assert not bad, "\n".join(bad[:20])
    assert count > 3000


def test_the_exported_actor_map_names_every_actor_the_director_writes():
    L, tl, D = level_modules.load("monastery_village", "layout", "timeline", "director")
    data = json.loads((ROOT / "wflevels/monastery_village/actor-map.json").read_text())
    missing = [n for n in D.ACTORS if n not in data["indices"]]
    assert not missing
    assert data["indices"][TYPE] > 0, "the shipped level carries its settings holder"
    assert set(data["fields"]) >= set(FIELDS)


def catalog():
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path "
                    "wftools/wf_attr_edit/Cargo.toml --bin catalog")
    out = subprocess.run([str(CATALOG), str(OAS / "monasterysettings.oad")], check=True, capture_output=True,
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
    for line in (OAS / "monasterysettings.oas").read_text().splitlines():
        m = re.search(r',"([^"]*)"\)$', line)
        if m:
            assert "," not in m.group(1), m.group(1)


def test_the_type_is_registered_once_and_appended_after_balcony_settings():
    """objects.mac appends, never inserts: the position is the type id compiled into every level."""
    mac = re.findall(r"^\s*OBJECTENTRY\((\w+),", (OAS / "objects.mac").read_text(), re.M)
    assert mac.count(TYPE) == 1 and mac.index(TYPE) == mac.index("LanternBridgeSettings") + 1
    for path, pattern in (("objects.h", r"^\s*(\w+)_KIND,"), ("objects.e", r"^\s*(\w+)_KIND,"),
                          ("objects.names", r'^\s*"(\w+)",'), ("objects.col", r"//\s*(\w+)\s*$")):
        found = re.findall(pattern, (OAS / path).read_text(), re.M)
        assert found.index(TYPE) == found.index("LanternBridgeSettings") + 1, path
    lc = (OAS / "objects.lc").read_text().split()
    assert lc.index("monasterysettings") == lc.index("lanternbridgesettings") + 1
    assert '#include "monasterysettings.hp"' in (OAS / "objects.inc").read_text()
    objects_c = (OAS / "objects.c").read_text()
    assert objects_c.count(f"case Actor::{TYPE}_KIND:") == 2
    assert objects_c.count(f"Oad{TYPE}(startData)") == 2


def test_the_actor_class_is_a_trivial_settings_holder():
    source = (GAME / "monasterysettings.cc").read_text()
    assert f"Actor* Oad{TYPE}(const SObjectStartupData* startupData);" in (GAME / "monasterysettings.hp").read_text()
    assert f"bool {TYPE}::CanRender() const {{ return false; }}" in source
    assert f"bool {TYPE}::CanUpdate() const {{ return false; }}" in source


def test_the_oad_is_what_the_tool_makes_from_the_oas():
    if not (OAS2OAD.exists() and PREP.exists()):
        pytest.skip("build oas2oad and prep first")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "monasterysettings.oad"
        subprocess.run([str(OAS2OAD), f"--prep={PREP}", "-o", str(out), str(OAS / "monasterysettings.oas")],
                       check=True, capture_output=True, cwd=str(OAS))
        assert out.read_bytes() == (OAS / "monasterysettings.oad").read_bytes(), "regenerate it with oas2oad"
