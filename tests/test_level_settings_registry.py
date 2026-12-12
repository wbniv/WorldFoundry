"""The Android Dream's level settings for every level that ships a settings asset, not only Sea Stars.

LevelSettingsRegistry.java names each level's asset, prefs file and wire prefix; LevelOverrides.java turns saved
values into launch overrides; both providers list and set every registered level; LevelLaunch and RotationController
send the starting level's own values. TODO "Android screensaver: level settings for every Clocks level".
"""
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "android/screensaver/src"
JAVA = SRC / "main/java/org/worldfoundry/screensaver"
# Flavors whose Dream reads level settings through LevelSettings (planted has its own PlantedSettings).
FLAVORS = {"aquarium": ROOT / "wflevels/aquarium-menu.manifest", "clocks": ROOT / "wflevels/clocks-menu.manifest"}


def entries():
    """(tank, stem, title, [other tanks]) rows of LevelSettingsRegistry.ENTRIES."""
    text = (JAVA / "LevelSettingsRegistry.java").read_text()
    rows = re.findall(r'new Entry\("([^"]+)", "([^"]+)", "([^"]+)"((?:,\s*"[^"]+")*)\)', text)
    return [(t, s, title, re.findall(r'"([^"]+)"', more)) for t, s, title, more in rows]


def registry():
    """(tank, stem, title) rows of LevelSettingsRegistry.ENTRIES."""
    return [(t, s, title) for t, s, title, _ in entries()]


def test_every_shipped_settings_asset_has_a_registry_row_in_its_flavors_manifest():
    rows = {stem: tank for tank, stem, _ in registry()}
    assert len(rows) == len(registry()) >= 4
    for flavor, manifest in FLAVORS.items():
        tanks = re.findall(r"(?m)^level\s+(\S+)-standalone\.iff\s*\|", manifest.read_text())
        for asset in sorted((SRC / flavor / "assets").glob("*-settings.json")):
            stem = asset.name[:-len("-settings.json")]
            assert stem in rows, f"{flavor}/{asset.name} ships but no LevelSettingsRegistry row reads it"
            assert rows[stem] in tanks, f"{rows[stem]} is not a level of the {flavor} manifest"


def test_each_registered_asset_is_one_holder_whose_schema_no_other_row_uses():
    # The engine keys launch overrides by schema, so a unique schema per level is what keeps one level's
    # values out of the next level in a rotation.
    schemas = {}
    for tank, stem, _ in registry():
        assets = sorted(SRC.glob(f"*/assets/{stem}-settings.json"))
        assert len(assets) == 1, (stem, assets)
        document = json.loads(assets[0].read_text())
        assert document["schema"] == 2 and len(document["objects"]) == 1, stem
        owner = document["objects"][0]
        assert owner["type"] not in schemas.values(), (tank, owner["type"])
        schemas[tank] = owner["type"]
        keys = [s["key"] for s in owner["settings"]]
        assert len(keys) == len(set(keys)), stem
    assert schemas["iceland_cuckoo_village"] == "IcelandVillageSettings"
    houses = next(s for s in json.loads((SRC / "clocks/assets/iceland-cuckoo-village-settings.json").read_text())
                  ["objects"][0]["settings"] if s["key"] == "Houses")
    assert (houses["type"], houses["minimum"], houses["maximum"], houses["value"]) == ("integer", "0", "24", "13")


def test_sea_stars_keeps_its_names():
    assert ("aquarium_sea_stars", "sea-stars", "Sea Stars") in registry()
    settings = (JAVA / "LevelSettings.java").read_text()
    for constant in ('SEA_STARS_TANK = "aquarium_sea_stars"', 'SEA_STARS_PREFS = "sea-stars"',
                     'SEA_STARS_PREFIX = "sea-stars."', 'SEA_STARS_ASSET = "sea-stars-settings.json"'):
        assert constant in settings


def test_no_call_site_is_hard_coded_to_one_level():
    for name in ("LevelLaunch", "RotationController", "TankSettingsProvider", "ClocksSettingsProvider"):
        text = (JAVA / f"{name}.java").read_text()
        assert "SEA_STARS" not in text and "seaStars(" not in text, name
    for name in ("LevelLaunch", "RotationController"):
        assert "LevelOverrides.triples(" in (JAVA / f"{name}.java").read_text(), name
    for name in ("TankSettingsProvider", "ClocksSettingsProvider"):
        text = (JAVA / f"{name}.java").read_text()
        assert "LevelSettings.appendCapabilities(" in text and "LevelSettings.handleSet(" in text, name


def test_the_plain_java_registry_and_overrides_test_passes():
    java = next((p for p in ("/usr/lib/jvm/java-21-openjdk-amd64/bin/java", "/usr/lib/jvm/java-17-openjdk-amd64/bin/java",
                             shutil.which("java") or "") if p and Path(p).exists()), None)
    if not java:
        pytest.skip("no java here; run it where a JDK or a JRE with jdk.compiler exists")
    if "jdk.compiler" not in subprocess.run([java, "--list-modules"], capture_output=True, text=True).stdout:
        pytest.skip("this java has no compiler module")
    with tempfile.TemporaryDirectory() as tmp:
        sources = [JAVA / "LevelSettingField.java", JAVA / "LevelSettingsRegistry.java", JAVA / "LevelOverrides.java",
                   SRC / "test/java/org/worldfoundry/screensaver/LevelOverridesTest.java"]
        subprocess.run([java, "-m", "jdk.compiler/com.sun.tools.javac.Main", "-d", tmp, *map(str, sources)],
                       check=True, capture_output=True)
        run = subprocess.run([java, "-cp", tmp, "org.worldfoundry.screensaver.LevelOverridesTest"],
                             capture_output=True, text=True)
        assert run.returncode == 0 and " 0 failures" in run.stdout, run.stdout


# ---- every row has an asset that matches its holder (TODO "Phone settings assets for the levels that have a type")
OAS = ROOT / "wfsource/source/oas"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"


def catalog(oad):
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog")
    return {f["key"]: f for f in json.loads(subprocess.run([str(CATALOG), str(oad)], check=True, capture_output=True,
                                                             text=True).stdout)["fields"]}


def test_every_row_ships_an_asset_in_the_flavor_whose_manifest_lists_its_levels():
    for tank, stem, _, also in entries():
        flavors = [f for f, manifest in FLAVORS.items()
                   if (SRC / f / "assets" / f"{stem}-settings.json").exists()]
        assert len(flavors) == 1, (stem, flavors)
        levels = re.findall(r"(?m)^level\s+(\S+)-standalone\.iff\s*\|", FLAVORS[flavors[0]].read_text())
        for level in [tank, *also]:
            assert level in levels, f"{level} reads {stem}-settings.json but is not a {flavors[0]} level"


def test_every_asset_offers_its_holders_fields_with_the_oad_ranges_and_defaults():
    """Each asset field is a field of the holder's OAD with the same kind, range and default, so a phone value
    reaches the field the level reads. (A Clocks asset may lack a global field added after it was made.)"""
    for _, stem, _, _ in entries():
        asset = next(SRC.glob(f"*/assets/{stem}-settings.json"))
        owner = json.loads(asset.read_text())["objects"][0]
        oad = OAS / f"{owner['type'].lower()}.oad"
        assert oad.exists(), (stem, owner["type"])
        fields = catalog(oad)
        for setting in owner["settings"]:
            f = fields.get(setting["key"])
            assert f is not None, f"{stem}: {setting['key']} is not a field of {owner['type']}"
            assert setting["id"] == str(f["index"]), (stem, setting["key"])
            if setting["type"] in ("integer", "choice"):
                low, high = (int(setting["minimum"]), int(setting["maximum"])) if setting["type"] == "integer" else \
                    (int(setting["options"][0]["id"]), int(setting["options"][-1]["id"]))
                assert (low, high) == (f["min"], f["max"]), (stem, setting["key"])
                assert setting["value"] == str(f["default"]), (stem, setting["key"])
            elif setting["type"] == "boolean":
                assert setting["value"] == ("true" if f["default"] else "false"), (stem, setting["key"])
            assert setting["readonly"] == (not f["live"]), (stem, setting["key"])


def test_the_aquarium_assets_are_what_the_generator_makes_from_the_levels():
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first")
    run = subprocess.run([sys.executable, str(ROOT / "scripts/gen-aquarium-settings-assets.py"), "--check"],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    generator = runpy.run_path(str(ROOT / "scripts/gen-aquarium-settings-assets.py"), run_name="rows")
    stems = {stem for stem, *_ in generator["ROWS"]}
    assert stems == {stem for _, stem, _, _ in entries() if (SRC / "aquarium/assets" / f"{stem}-settings.json").exists()}
    assert {title for _, _, title, _ in generator["ROWS"]} == \
        {title for _, stem, title, _ in entries() if stem in stems}, "the asset titles are the registry titles"

