#!/usr/bin/env python3
"""Attach an Aquarium tank's versioned About card: its menu name, version and own picture.

    python3 scripts/aquarium_about.py TANK LEVEL.iff OUTPUT.iff

The last step of each tank's build, and of its Dream variant (scripts/build-aquarium-screensaver-levels.py).
Plan: docs/plans/2026-12-15-aquarium-about.md.
"""
from pathlib import Path
import sys

import about_art

ROOT = Path(__file__).resolve().parents[1]
ART = "docs/plans/2026-12-15-aquarium-about/art/"
# Name matches the tank's row in wflevels/aquarium-menu.manifest; raise the version when the tank changes.
CARDS = {
    "aquarium": ("Clownfish & Sea Anemone", "1.0.0", "docs/plans/2026-09-30-aquarium-chromecast/frame-b-1920x1080.png"),
    "aquarium_blue_shrimp": ("Blue Shrimp", "1.0.0", ART + "blue-shrimp.png"),
    "aquarium_betta": ("Calm Betta", "1.0.0", ART + "betta.png"),
    "aquarium_jellyfish": ("Jellyfish", "1.0.0", ART + "jellyfish.png"),
    "aquarium_lionfish": ("Lionfish", "1.0.0", ART + "lionfish.png"),
    "aquarium_plants": ("Planted Tank", "1.0.0", ART + "planted-tank.png"),
    "aquarium_arowana": ("Asian Arowana", "1.0.0", ART + "arowana.png"),
    "aquarium_tiger_barbs": ("Tiger Barbs", "1.0.0", ART + "tiger-barbs.png"),
    "aquarium_thai_reef": ("Gulf of Thailand Reef", "1.0.0", ART + "thai-reef.png"),
    "aquarium_thai_reef_anime": ("Gulf of Thailand Reef - Anime", "1.0.0", ART + "thai-reef-anime.png"),
    "aquarium_sea_stars": ("Sea Stars", "1.0.0", ART + "sea-stars.png"),
    "aquarium_discus": ("Discus", "1.0.0", ART + "discus.png"),
    "crabs": ("Crabs", "1.0.0", ART + "crabs.png"),
}


def inputs(tank: str, root: Path = ROOT) -> list[Path]:
    """The files a tank's card is made from: build inputs of every level that carries it."""
    return [root / "scripts/aquarium_about.py", root / "scripts/about_art.py", root / CARDS[tank][2]]


def card(tank: str) -> bytes:
    name, version, art = CARDS[tank]
    width, height, rgb = about_art.cut_thumbnail(ROOT / art)
    return about_art.pack(name, version, width, height, rgb, ROOT / art)


def attach(tank: str, level: bytes) -> bytes:
    return about_art.attach(level, card(tank))


if __name__ == "__main__":
    if sys.argv[1:] in (["-h"], ["--help"]):
        print(__doc__.strip())
        raise SystemExit(0)
    if len(sys.argv) != 4 or sys.argv[1] not in CARDS:
        raise SystemExit("usage: aquarium_about.py TANK LEVEL.iff OUTPUT.iff")
    source, output = map(Path, sys.argv[2:])
    output.write_bytes(attach(sys.argv[1], source.read_bytes()))
