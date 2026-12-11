"""The Android Dream's level settings for every level that ships a settings asset, not only Sea Stars.

LevelSettingsRegistry.java names each level's asset, prefs file and wire prefix; LevelOverrides.java turns saved
values into launch overrides; both providers list and set every registered level; LevelLaunch and RotationController
send the starting level's own values. TODO "Android screensaver: level settings for every Clocks level".
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "android/screensaver/src"
JAVA = SRC / "main/java/org/worldfoundry/screensaver"
# Flavors whose Dream reads level settings through LevelSettings (planted has its own PlantedSettings).
FLAVORS = {"aquarium": ROOT / "wflevels/aquarium-menu.manifest", "clocks": ROOT / "wflevels/clocks-menu.manifest"}


def registry():
    """(tank, stem, title) rows of LevelSettingsRegistry.ENTRIES."""
    text = (JAVA / "LevelSettingsRegistry.java").read_text()
    return re.findall(r'new Entry\("([^"]+)", "([^"]+)", "([^"]+)"\)', text)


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
