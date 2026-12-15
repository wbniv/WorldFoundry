"""Attach Train Loops' versioned concept-art card to its standalone level."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import about_art

NAME = "Train Loops"
VERSION = "1.0.0"
ART = ROOT / "docs/plans/2026-11-23-train-loops/concept-mockup.png"


def chunk():
    width, height, rgb = about_art.cut_thumbnail(ART)
    return about_art.pack(NAME, VERSION, width, height, rgb, ART)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: about.py LEVEL.iff OUTPUT.iff")
    source, output = map(Path, sys.argv[1:])
    output.write_bytes(about_art.attach(source.read_bytes(), chunk()))
