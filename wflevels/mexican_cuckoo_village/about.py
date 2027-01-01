#!/usr/bin/env python3
"""Attach the About card to the standalone level: name, version, thumbnail and the concept painting it opens to (Codex's,
docs/plans/2026-12-12-mexican-cuckoo-village/concept-painting.png; never an engine capture)."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art  # noqa: E402

NAME = "Marigold Plaza"
VERSION = "1.0.0"
ART = ROOT / "docs/plans/2026-12-12-mexican-cuckoo-village/concept-painting.png"
THUMBNAIL = ART


def chunk():
    width, height, pixels = about_art.cut_thumbnail(THUMBNAIL)
    return about_art.pack(NAME, VERSION, width, height, pixels, ART)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: about.py LEVEL.iff")
    path = Path(sys.argv[1])
    path.write_bytes(about_art.attach(path.read_bytes(), chunk()))
