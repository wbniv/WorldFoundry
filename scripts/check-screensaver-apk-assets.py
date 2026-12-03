#!/usr/bin/env python3
"""Verify an APK packages the current bundle and roster bytes."""
from __future__ import annotations

import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
ASSETS = {
    "clocks": {"assets/cd.iff": "wflevels/clocks-cd.iff",
               "assets/levels.manifest": "wflevels/clocks-menu.manifest"},
    "aquarium": {"assets/cd.iff": "wflevels/aquarium-screensaver-cd.iff",
                 "assets/menu-cd.iff": "wflevels/aquarium-menu-cd.iff",
                 "assets/levels.manifest": "wflevels/aquarium-menu.manifest"},
    "advent": {"assets/cd.iff": "android/screensaver/build/advent-assets/cd.iff",
               "assets/menu-cd.iff": "android/screensaver/build/advent-assets/menu-cd.iff",
               "assets/wf_args.txt": "android/screensaver/build/advent-assets/wf_args.txt"},
    "seahorse": {"assets/cd.iff": "wflevels/seahorse-screensaver-cd.iff"},
    "planted": {"assets/cd.iff": "wflevels/planted-screensaver-cd.iff",
                "assets/planted-settings.json": "android/screensaver/src/planted/assets/planted-settings.json"},
}


def verify(apk: Path, flavor: str, root: Path = ROOT) -> None:
    with zipfile.ZipFile(apk) as archive:
        for member, source in ASSETS[flavor].items():
            try:
                actual = archive.read(member)
            except KeyError as error:
                raise ValueError(f"{apk}: missing {member}") from error
            if actual != (root / source).read_bytes():
                raise ValueError(f"{apk}: {member} differs from {source}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flavor", choices=ASSETS)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    verify(args.apk, args.flavor)
    print(f"verified {args.flavor} APK bundle and roster: {args.apk}")


if __name__ == "__main__":
    main()
