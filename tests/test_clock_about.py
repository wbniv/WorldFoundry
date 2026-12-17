"""The About card in each clock's standalone level shows that clock's own picture (scripts/clock_about.py)."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art  # noqa: E402
import clock_about  # noqa: E402


# Cards that once showed the wrong picture: a sky backdrop (Lantern Bridge), an engine capture (Anamorphic Shards).
PAINTED = ["anamorphic_shards", "lantern_bridge"]


@pytest.mark.parametrize("clock", PAINTED)
def test_card_is_the_painting(clock):
    assert clock_about.CARDS[clock][2].endswith(f"art/{clock}.png")


@pytest.mark.parametrize("clock", PAINTED)
def test_level_carries_that_card(clock):
    pytest.importorskip("PIL")
    assert clock_about.card(clock) in (ROOT / f"wflevels/{clock}-standalone.iff").read_bytes()


@pytest.mark.parametrize("clock", sorted(clock_about.CARDS))
def test_no_clock_card_uses_a_backdrop_texture(clock):
    assert "panorama" not in clock_about.CARDS[clock][2]
