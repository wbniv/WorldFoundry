#!/usr/bin/env python3
"""Verify an APK packages the current bundle and roster bytes."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import struct
import zipfile

ROOT = Path(__file__).resolve().parent.parent
GRADLE = ROOT / "android/screensaver/build.gradle.kts"


def clocks_loading_art(gradle: Path = GRADLE) -> dict[str, str]:
    """The packaged member and repository source of each `clocksLoadingArt` pair in the Gradle script."""
    block = re.search(r"val clocksLoadingArt = listOf\((.*?)\n\)", gradle.read_text(), re.S)
    if not block:
        raise ValueError(f"{gradle}: no clocksLoadingArt list")
    return {f"assets/{asset}": source for source, asset in re.findall(r'"([^"]+)" to "([^"]+)"', block.group(1))}


ASSETS = {
    "clocks": {"assets/cd.iff": "wflevels/clocks-cd.iff",
               "assets/levels.manifest": "wflevels/clocks-menu.manifest",
               **clocks_loading_art()},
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


def verify_rotation(bundle: bytes, manifest: bytes) -> None:
    """Require the per-level timer in every level of a rotating bundle."""
    levels = [line.split('|', 1)[0].strip().split(None, 1)[1]
              for raw in manifest.decode('utf-8').splitlines()
              if (line := raw.strip()).startswith('level ')]
    if len(levels) <= 1:
        return
    if len(bundle) < 16 or bundle[:4] != b'GAME' or bundle[8:12] != b'TOC\0':
        raise ValueError('rotation bundle has an invalid table of contents')
    toc_size = struct.unpack_from('<I', bundle, 12)[0]
    if toc_size % 12 or toc_size < 12 * (len(levels) + 1) or 16 + toc_size > len(bundle):
        raise ValueError('rotation bundle has an invalid table of contents')
    for index, level in enumerate(levels, 1):
        tag = bundle[16 + 12 * index:20 + 12 * index]
        offset, size = struct.unpack_from('<II', bundle, 20 + 12 * index)
        if tag != b'L4\0\0' or offset + size > len(bundle):
            raise ValueError(f'rotation bundle has an invalid entry for {level}')
        if bundle[offset:offset + size].count(b'wf-rotation-tick') < 2:
            raise ValueError(f'rotation timer missing from {level}')


def verify(apk: Path, flavor: str, root: Path = ROOT) -> None:
    with zipfile.ZipFile(apk) as archive:
        packaged = {}
        for member, source in ASSETS[flavor].items():
            try:
                actual = archive.read(member)
            except KeyError as error:
                raise ValueError(f"{apk}: missing {member}") from error
            if actual != (root / source).read_bytes():
                raise ValueError(f"{apk}: {member} differs from {source}")
            packaged[member] = actual
        if flavor in ('clocks', 'aquarium'):
            verify_rotation(packaged['assets/cd.iff'], packaged['assets/levels.manifest'])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flavor", choices=ASSETS)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    verify(args.apk, args.flavor)
    print(f"verified {args.flavor} APK bundle, roster and loading art ({len(ASSETS[args.flavor])} entries): {args.apk}")


if __name__ == "__main__":
    main()
