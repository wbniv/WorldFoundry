"""Every illustrated level in both menus resolves to one full About entry."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art
import level_manifest


def test_about_copy_matches_embedded_titles():
    levels = ROOT / "wflevels"
    # The C++ initializer uses quoted UTF-8 strings. Parse it as data so a
    # renamed embedded card cannot silently fall back to picture-only mode.
    rows = (levels / "about_copy.inc").read_text().splitlines()[1:]
    cards = json.loads("[" + "\n".join(rows).rstrip(",").replace(
        '{"', '["').replace('"}', '"]') + "]")
    titles = set()
    for title, description, credit, change, techniques in cards:
        assert title and title not in titles
        assert description and techniques
        assert bool(credit) == bool(change)
        titles.add(title)
    embedded = []
    for bundle in ("aquarium", "clocks"):
        for key in level_manifest.read(levels / f"{bundle}-menu.manifest").ids:
            level = (levels / f"{key}-standalone.iff").read_bytes()
            card = about_art.extract(level)
            assert card, key
            embedded.append(card[0])
    assert sorted(embedded) == sorted(titles)
