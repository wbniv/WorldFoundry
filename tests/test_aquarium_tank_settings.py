"""The settings holders of the seven Aquarium tanks that had only the generic LevelSettings.

Plan docs/plans/2026-12-11-aquarium-tank-settings.md (Step 0 decides the fields; verification step 2).
Recipe docs/level-building.md, "Adding a settings object to a level". That each field changes the running
tank is tests/verify_aquarium_tank_settings_forth.py (the scripts in the real VM) and the plan's desktop
captures.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_aquarium_tank_settings.py
"""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]

OAS = ROOT / "wfsource/source/oas"
GAME = ROOT / "wfsource/source/game"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"
OAS2OAD = ROOT / "wftools/oas2oad-rs/target/debug/oas2oad"
PREP = ROOT / "wftools/prep/prep"
SPEED = (0, 2, 1)
# tank: {label: (min, max, default)}; Step 0 dropped Caustics everywhere and Seed for Arowana, Betta and Lionfish.
FIELDS = {
    "aquarium": {"Speed": SPEED},
    "aquarium_blue_shrimp": {"Speed": SPEED, "Population": (0, 23, 23)},
    "aquarium_betta": {"Speed": SPEED, "Plants": (0, 1, 0)},
    "aquarium_lionfish": {"Speed": SPEED},
    "aquarium_arowana": {"Speed": SPEED, "Turn width": (0, 1, 0), "Body bend": (0, 1, 0),
                         "Start height": (0, 1, 0), "Demo": (0, 1, 0)},
    "aquarium_tiger_barbs": {"Speed": SPEED, "Population": (0, 49, 49)},
    "aquarium_discus": {"Palette": (0, 11, 0), "Speed": SPEED},
}
NEW_TYPES = ["ClownfishSettings", "BlueShrimpSettings", "BettaSettings", "LionfishSettings", "ArowanaSettings",
             "TigerBarbsSettings"]
TANKS = list(FIELDS)
TYPE = dict(zip(TANKS, NEW_TYPES[:6] + ["DiscusSettings"]))


def oad(tank):
    return OAS / (TYPE[tank].lower() + ".oad")
NAME = re.compile(r"""\{ 'NAME' "([^"]+)" \}""")


def catalog(tank):
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path "
                    "wftools/wf_attr_edit/Cargo.toml --bin catalog")
    out = subprocess.run([str(CATALOG), str(oad(tank))], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


@pytest.mark.parametrize("tank", TANKS)
def test_the_fields_have_the_step_0_ranges_and_defaults_and_are_live(tank):
    fields = {f["key"]: f for f in catalog(tank)["fields"]}
    for label, (low, high, default) in FIELDS[tank].items():
        f = fields[label]
        assert (f["min"], f["max"], f["default"]) == (low, high, default), label
        assert f["live"], label
    live = {k for k, f in fields.items() if f["live"]}
    assert live - set(FIELDS[tank]) <= {"Show framerate", "Mipmapping"}, "no field without a reader (Step 0)"
    for dropped in ("Caustics", "Seed", "Seasonal events"):
        assert dropped not in fields, f"{dropped}: dropped in Step 0"


@pytest.mark.parametrize("tank", TANKS)
def test_speed_names_the_three_choices(tank):
    line = next(l for l in (OAS / (TYPE[tank].lower() + ".oas")).read_text().splitlines() if "(Speed," in l)
    assert '"Slow|Normal|Fast"' in line and "SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE" in line


@pytest.mark.parametrize("tank", TANKS)
def test_help_and_names_have_no_commas_or_apostrophes(tank):
    """prep splits macro arguments on commas, and an apostrophe opens a character literal (2026-12-10)."""
    for line in (OAS / (TYPE[tank].lower() + ".oas")).read_text().splitlines():
        m = re.search(r',"([^"]*)"\)$', line)
        if m:
            assert "," not in m.group(1), m.group(1)
        if line.strip().startswith(("TYPEENTRY", "PROPERTY_SHEET_HEADER", "TYPEHEADER")):
            assert "'" not in line, line
    tail = (OAS / (TYPE[tank].lower() + ".oas")).read_text().split("\n")[-4:]
    assert [line.strip() for line in tail] == [
        "@include global_settings.inc", "@include about_settings.inc", "TYPEFOOTER", ""], "Display, then About, go last"


def test_the_types_are_appended_after_iceland_village_settings_in_manifest_order():
    """objects.mac appends, never inserts: the position is the type id compiled into every level."""
    mac = re.findall(r"^\s*OBJECTENTRY\((\w+),", (OAS / "objects.mac").read_text(), re.M)
    start = mac.index("IcelandVillageSettings") + 1
    assert mac[start:start + len(NEW_TYPES)] == NEW_TYPES
    for path, pattern in (("objects.h", r"^\s*(\w+)_KIND,"), ("objects.e", r"^\s*(\w+)_KIND,"),
                          ("objects.names", r'^\s*"(\w+)",'), ("objects.col", r"//\s*(\w+)\s*$")):
        found = re.findall(pattern, (OAS / path).read_text(), re.M)
        at = found.index("IcelandVillageSettings") + 1
        assert found[at:at + len(NEW_TYPES)] == NEW_TYPES, path
    lc = (OAS / "objects.lc").read_text().split()
    at = lc.index("icelandvillagesettings") + 1
    assert lc[at:at + len(NEW_TYPES)] == [t.lower() for t in NEW_TYPES]
    objects_c = (OAS / "objects.c").read_text()
    for t in NEW_TYPES:
        assert f'#include "{t.lower()}.hp"' in (OAS / "objects.inc").read_text()
        assert objects_c.count(f"case Actor::{t}_KIND:") == 2 and objects_c.count(f"Oad{t}(startData)") == 2


@pytest.mark.parametrize("cls", NEW_TYPES)
def test_the_actor_class_is_a_trivial_settings_holder(cls):
    source = (GAME / f"{cls.lower()}.cc").read_text()
    assert f"Actor* Oad{cls}(const SObjectStartupData* startupData);" in (GAME / f"{cls.lower()}.hp").read_text()
    assert f"bool {cls}::CanRender() const {{ return false; }}" in source
    assert f"bool {cls}::CanUpdate() const {{ return false; }}" in source


@pytest.mark.parametrize("tank", TANKS)
def test_the_oad_is_what_the_tool_makes_from_the_oas(tank):
    if not (OAS2OAD.exists() and PREP.exists()):
        pytest.skip("build oas2oad (cargo build --manifest-path wftools/oas2oad-rs/Cargo.toml) and prep first")
    stem = TYPE[tank].lower()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / f"{stem}.oad"
        subprocess.run([str(OAS2OAD), f"--prep={PREP}", f"--types={OAS / 'types3ds.s'}",
                        f"--objects-lc={OAS / 'objects.lc'}", "-o", str(out), str(OAS / f"{stem}.oas")],
                       check=True, capture_output=True, cwd=str(OAS))
        assert out.read_bytes() == (OAS / f"{stem}.oad").read_bytes(), "regenerate it with oas2oad"
