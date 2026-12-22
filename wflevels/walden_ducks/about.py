#!/usr/bin/env python3
"""Attach the About card to the standalone level: name, version, thumbnail and the picture that says what the level is.

The card holds no text beside the name and version, so what the level is and its sources are written in the picture that
opens from it (art/about.png). The thumbnail is cut from the clean drawing. Both come from pictures.py.
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art  # noqa: E402

NAME = "Walden Ducks"
VERSION = "1.0.0"
THUMBNAIL = ROOT / "wflevels/walden_ducks/art/loading.png"
ART = ROOT / "wflevels/walden_ducks/art/about.png"


def chunk():
    width, height, pixels = about_art.cut_thumbnail(THUMBNAIL)
    return about_art.pack(NAME, VERSION, width, height, pixels, ART)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: about.py LEVEL.iff")
    path = Path(sys.argv[1])
    path.write_bytes(about_art.attach(path.read_bytes(), chunk()))
