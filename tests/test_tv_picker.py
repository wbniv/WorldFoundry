"""Check both real TV picker inputs, including the menu and Dream label split."""
import json
from pathlib import Path
import re
import sys

from PIL import Image
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import level_manifest


@pytest.mark.parametrize("pack", ["aquarium", "clocks"])
def test_presentation(pack):
    roster = level_manifest.read(ROOT / f"wflevels/{pack}-menu.manifest")
    assets = ROOT / "android/screensaver/src" / pack / "assets"
    theme = json.loads((assets / "picker.json").read_text())
    for color in ("accent", "background", "gradient"):
        assert re.fullmatch(r"#[0-9a-fA-F]{6}", theme[color])
    assert set(theme["descriptions"]) <= set(roster.ids)
    for level in roster.ids:
        with Image.open(assets / "previews" / f"{level}.webp") as image:
            image.load()
            assert image.format == "WEBP"
            assert image.width <= 960 and image.height <= 540


def test_selector_uses_capabilities():
    game = (ROOT / "wfsource/source/game/game.cc").read_text()
    selector = game.split("WFGame::RunLevelMenu()", 1)[1].split("SetSelectorVisible(false)", 1)[0]
    assert "ui.draw(ui.context, -1, 0, false)" in selector
    for literal in ("Planted Tank", "aquarium_plants", "planted::", "PlantedTankSettings"):
        assert literal not in selector
