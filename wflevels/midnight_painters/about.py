#!/usr/bin/env python3
"""Attach the level's version and concept-art thumbnail to its standalone IFF."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art  # noqa: E402

NAME = "The Midnight Painters"
VERSION = "0.2.0"
ART = ROOT / "docs/investigations/cuckoo-village-concepts/van-gogh-auvers.png"


def chunk():
    width, height, pixels = about_art.cut_thumbnail(ART)
    return about_art.pack(NAME, VERSION, width, height, pixels, ART)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: about.py LEVEL.iff")
    path = Path(sys.argv[1])
    path.write_bytes(about_art.attach(path.read_bytes(), chunk()))
