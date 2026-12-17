"""The About card in each clock's standalone level shows that clock's own picture (scripts/clock_about.py)."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art  # noqa: E402
import clock_about  # noqa: E402


def test_lantern_bridge_card_is_the_painting_not_the_sky_backdrop():
    assert clock_about.CARDS["lantern_bridge"][2].endswith("art/lantern_bridge.png")


def test_lantern_bridge_level_carries_that_card():
    pytest.importorskip("PIL")
    level = ROOT / "wflevels/lantern_bridge-standalone.iff"
    assert clock_about.card("lantern_bridge") in level.read_bytes()


@pytest.mark.parametrize("clock", sorted(clock_about.CARDS))
def test_no_clock_card_uses_a_backdrop_texture(clock):
    assert "panorama" not in clock_about.CARDS[clock][2]
