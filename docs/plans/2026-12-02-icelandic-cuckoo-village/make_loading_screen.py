#!/usr/bin/env python3
"""Make Yule Lads' Cove's loading screen from the day concept art.

village-day.png (1672x941, 3.7 MB) stays unchanged as the source. The loading copy is
resized to 1280x720 with Lanczos and saved as an optimised PNG, the same order of size
as Cloudgate Gompa's 1200x675 bridge-view.png. Android packages it as
assets/loading/iceland_cuckoo_village.png (android/screensaver/build.gradle.kts,
copyClocksLoadingArt). Plan: docs/plans/2026-12-02-icelandic-cuckoo-village.md,
"Loading screen".

    python3 docs/plans/2026-12-02-icelandic-cuckoo-village/make_loading_screen.py
"""
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "village-day.png"
TARGET = HERE / "loading-1280x720.png"
SIZE = (1280, 720)


def main() -> None:
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return
    with Image.open(SOURCE) as image:
        image.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS).save(TARGET, optimize=True)
    print(f"{TARGET} {TARGET.stat().st_size} bytes")


if __name__ == "__main__":
    main()
