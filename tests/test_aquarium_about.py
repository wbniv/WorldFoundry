"""Every Aquarium tank's About sheet: the field, the card, the build steps and the built levels.

Plan docs/plans/2026-12-15-aquarium-about.md. tests/capture_aquarium_about.py opens the real form.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_aquarium_about.py
"""
import json
from pathlib import Path
import re
import runpy
import struct
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art  # noqa: E402
import aquarium_about  # noqa: E402
import tank_dependencies  # noqa: E402

import level_manifest  # noqa: E402

# The self-running grid uses the global-only LevelSettings holder.
NAMES = {e.id: e.menu_name for e in level_manifest.read().entries if e.id != "seahorse_grid"}
TANKS = list(NAMES)
ROWS = [row for row in runpy.run_path(str(ROOT / "scripts/gen-aquarium-settings-assets.py"))["ROWS"]
        if row[1] != "LevelSettings"]
VERSION = {tank: "1.0.0" for tank in TANKS}


def level(tank):
    return (ROOT / "wflevels" / (tank + "-standalone.iff")).read_bytes()


def test_the_card_table_covers_the_menu_in_order_with_the_menu_names():
    assert len(TANKS) == 13
    assert b"Level Settings\0" in level("seahorse_grid")
    assert {tank: card[0] for tank, card in aquarium_about.CARDS.items()} == NAMES
    assert list(aquarium_about.CARDS) == TANKS


def test_every_tank_has_its_own_picture():
    pictures = [(ROOT / card[2]).read_bytes() for card in aquarium_about.CARDS.values()]
    assert len(set(pictures)) == len(TANKS)
    assert all(data.startswith(b"\x89PNG") for data in pictures)


@pytest.mark.parametrize("tank", TANKS)
def test_the_built_level_carries_the_card_with_its_name_version_and_original_artwork(tank):
    from PIL import Image
    data = level(tank)
    name, version, width, height, rgb = about_art.extract(data)
    assert (name, version, width, height) == (NAMES[tank], VERSION[tank], *about_art.THUMB)
    art = ROOT / aquarium_about.CARDS[tank][2]
    assert rgb == about_art.cut_thumbnail(art)[2]
    original = Image.open(art).convert("RGB")
    chunk = aquarium_about.card(tank)
    size = struct.unpack_from("<I", chunk, 4)[0]
    assert chunk[8:8 + size].endswith(struct.pack("<HH", *original.size) + original.tobytes())
    assert data.endswith(chunk)                       # the card is the level's last payload, unchanged


@pytest.mark.parametrize("tank", TANKS)
def test_the_built_level_offers_the_global_settings_and_about(tank):
    data = level(tank)
    for field in (b"Show framerate\0", b"Mipmapping\0", b"About\0"):
        assert field in data, field


@pytest.mark.parametrize("stem,holder,title,tanks", ROWS)
def test_the_built_level_holds_its_own_settings_type_not_the_generic_one(stem, holder, title, tanks):
    # f7d411732 (2026-12-14) committed older builds over seven tanks: their sources placed BlueShrimpSettings and
    # the like, but the levels had gone back to the generic Level Settings, without Speed or Population.
    header = re.search(r"^TYPEHEADER\((.+?),", (ROOT / "wfsource/source/oas" / (holder.lower() + ".oas")).read_text(), re.M)
    for tank in tanks:
        assert header.group(1).encode() + b"\0" in level(tank), tank
        assert b"Level Settings\0" not in level(tank), tank


@pytest.mark.parametrize("holder", sorted({row[1] for row in ROWS}))
def test_the_about_sheet_is_last_so_no_field_id_moves(holder):
    text = (ROOT / "wfsource/source/oas" / (holder.lower() + ".oas")).read_text()
    assert re.search(r"@include global_settings\.inc\s+@include about_settings\.inc\s+TYPEFOOTER", text)


@pytest.mark.parametrize("stem", [row[0] for row in ROWS])
def test_the_phone_asset_lists_mipmapping_and_one_readonly_about_entry_last(stem):
    asset = json.loads((ROOT / f"android/screensaver/src/aquarium/assets/{stem}-settings.json").read_text())
    settings = asset["objects"][0]["settings"]
    about = [s for s in settings if s["type"] == "about"]
    assert len(about) == 1 and about[0]["readonly"] is True
    ids = [int(s["id"]) for s in settings]
    assert ids == sorted(ids) and int(about[0]["id"]) == max(ids)
    assert "Mipmapping" in [s["key"] for s in settings]


@pytest.mark.parametrize("tank", TANKS)
def test_the_card_is_the_last_build_step_and_its_files_are_build_inputs(tank):
    step = f"scripts/aquarium_about.py {tank} wflevels/{tank}-standalone.iff wflevels/{tank}-standalone.iff"
    if tank == "aquarium":                            # the one tank without its own build.sh
        script = (ROOT / "scripts/aquarium-levels.sh").read_text()
        assert script.count(step) == 2                # regenerate and update
        assert step in re.sub(r'"\s+"', "", (ROOT / "scripts/prepare-schema-view.py").read_text())
    elif tank == "crabs":
        assert (ROOT / "wflevels/crabs/aquarium.sh").read_text().rstrip().endswith(
            "scripts/aquarium_about.py crabs build/crabs/crabs-standalone.iff wflevels/crabs-standalone.iff")
    else:
        assert (ROOT / "wflevels" / tank / "build.sh").read_text().rstrip().endswith(step)
    assert set(aquarium_about.inputs(tank)) <= set(tank_dependencies.dependencies(tank))


def test_the_screensaver_bundle_carries_no_card():
    """The Dream and its preview take no remote input, so nobody can open the form there; 12 cards cost 38 MB."""
    script = (ROOT / "scripts/build-aquarium-screensaver-levels.py").read_text()
    assert "aquarium_about" not in script
    java = ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver"
    assert "setInteractive(false)" in (java / "AquariumDreamService.java").read_text()
    assert "remoteInput(" not in (java / "ScreensaverPreviewActivity.java").read_text()
