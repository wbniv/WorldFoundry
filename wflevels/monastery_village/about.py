#!/usr/bin/env python3
"""Cloudgate Gompa's About card: its name, version and concept-art thumbnail, attached to the built level.

Bump VERSION whenever the level changes (docs/plans/2026-12-12-gompa-about-sheet.md; the village HOWTO's
"About sheet"). build.sh runs this after the palette table:
    python3 wflevels/monastery_village/about.py LEVEL.iff [OUT.iff]
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import about_art  # noqa: E402

NAME = 'Cloudgate Gompa'          # the settings holder's Editor Label (generate.py); test_gompa_about.py checks they agree
VERSION = '1.3.0'
ART = ROOT / 'docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png'


def chunk():
    w, h, rgb = about_art.cut_thumbnail(ART)
    return about_art.pack(NAME, VERSION, w, h, rgb, ART)


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ('-h', '--help'):
        print(__doc__.strip())
        sys.exit(0 if sys.argv[1:2] in (['-h'], ['--help']) else 2)
    source = Path(sys.argv[1])
    Path(sys.argv[-1]).write_bytes(about_art.attach(source.read_bytes(), chunk()))
