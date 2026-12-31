#!/usr/bin/env python3
"""Verify an APK packages the current bundle and roster bytes, with its level bundles stored.

    check-screensaver-apk-assets.py FLAVOR APK     # launcher badges, bytes, roster, loading art, stored bundles, fresh levels
    check-screensaver-apk-assets.py --audit [APK|DIR ...]
        # storage only, for every APK given or found (default: ~/tmp/wf-apk-frozen and the
        # Gradle outputs under android/*/build/outputs/apk); exits 1 if any .iff is deflated

Level bundles (`assets/*.iff`) must be STORED (uncompressed) and 4-byte aligned. The engine
seeks around in them through AAsset, and Android serves a deflated asset with a streaming
inflater that re-inflates from byte 0 on every backward seek (11.5 s of a 14 s load on cast1).
See docs/level-building.md "Load time on Android: bundle compression and level position".

A roster bundle (Clocks `cd.iff`, the Aquarium's `menu-cd.iff`) holds every committed `<id>-standalone.iff`
of its manifest byte for byte, so the check also requires each one to be inside the packaged bundle. Gradle
does not repack a bundle: it copies whichever `wflevels/*cd.iff` is on disk, and one made before a level
changed used to pass every other check here (2026-12-19: five of 19 Clocks levels were three days old).
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import struct
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
GRADLE = ROOT / "android/screensaver/build.gradle.kts"
sys.path.insert(0, str(ROOT / "scripts"))
import level_manifest  # noqa: E402
import screensaver_loading_art  # noqa: E402


def loading_art(flavor: str, gradle: Path = GRADLE) -> dict[str, str]:
    """The packaged member and repository source of each `<flavor>LoadingArt` pair in the Gradle script."""
    block = re.search(rf"val {flavor}LoadingArt = listOf\((.*?)\n\)", gradle.read_text(), re.S)
    if not block:
        raise ValueError(f"{gradle}: no {flavor}LoadingArt list")
    return {f"assets/{asset}": source for source, asset in re.findall(r'"([^"]+)" to "([^"]+)"', block.group(1))}


def picker_assets(flavor: str) -> dict[str, str]:
    manifest = level_manifest.read(ROOT / f"wflevels/{flavor}-menu.manifest")
    paths = ["picker.json", *(f"previews/{level}.webp" for level in manifest.ids)]
    return {f"assets/{path}": f"android/screensaver/src/{flavor}/assets/{path}" for path in paths}


ASSETS = {
    "clocks": {"assets/cd.iff": "wflevels/clocks-cd.iff",
               "assets/levels.manifest": "wflevels/clocks-menu.manifest",
               **picker_assets("clocks"), **loading_art("clocks")},
    "aquarium": {"assets/cd.iff": "wflevels/aquarium-screensaver-cd.iff",
                 "assets/menu-cd.iff": "wflevels/aquarium-menu-cd.iff",
                 "assets/levels.manifest": "wflevels/aquarium-menu.manifest",
                 **picker_assets("aquarium"), **loading_art("aquarium")},
    "advent": {"assets/cd.iff": "android/screensaver/build/advent-assets/cd.iff",
               "assets/menu-cd.iff": "android/screensaver/build/advent-assets/menu-cd.iff",
               "assets/wf_args.txt": "android/screensaver/build/advent-assets/wf_args.txt"},
    "crabtanks": {"assets/cd.iff": "android/screensaver/build/crabtanks-assets/cd.iff",
                  "assets/levels.manifest": "android/screensaver/src/crabtanks/assets/levels.manifest"},
    "cathedral": {"assets/cd.iff": "android/screensaver/build/cathedral-assets/cd.iff",
                  "assets/levels.manifest": "android/screensaver/src/cathedral/assets/levels.manifest"},
    "choir": {"assets/cd.iff": "android/screensaver/build/choir-assets/cd.iff",
              "assets/levels.manifest": "android/screensaver/src/choir/assets/levels.manifest"},
    "crabs": {"assets/cd.iff": "android/screensaver/build/crabs-assets/cd.iff",
              "assets/levels.manifest": "android/screensaver/src/crabs/assets/levels.manifest",
              "assets/loading/crabs.jpg": loading_art("aquarium")["assets/loading/crabs.jpg"]},
    "seahorse": {"assets/cd.iff": "wflevels/seahorse-screensaver-cd.iff"},
    "planted": {"assets/cd.iff": "wflevels/planted-screensaver-cd.iff",
                "assets/planted-settings.json": "android/screensaver/src/planted/assets/planted-settings.json"},
}


# The packaged bundle that holds the manifest's standalone levels verbatim, by flavor.
LEVEL_BUNDLES = {"clocks": "assets/cd.iff", "aquarium": "assets/menu-cd.iff"}


def stale_levels(bundle: bytes, manifest: Path) -> list[str]:
    """The ids of the manifest's levels whose committed `<id>-standalone.iff` is not inside `bundle` byte for byte."""
    stale = []
    for entry in level_manifest.read(manifest).entries:
        level = manifest.parent / entry.file
        if not level.is_file():
            stale.append(f"{entry.id} (no {entry.file})")
            continue
        data = level.read_bytes()
        head = data[:256]
        at = bundle.find(head)
        while at >= 0 and bundle[at:at + len(data)] != data:
            at = bundle.find(head, at + 1)
        if at < 0:
            stale.append(entry.id)
    return stale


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


LOAD_TIME_DOC = 'docs/level-building.md "Load time on Android: bundle compression and level position"'
ALIGNMENT = 4


def data_offset(apk: Path, info: zipfile.ZipInfo) -> int:
    """Where an entry's bytes start in the APK (after its local header, whose extra field may differ from the central one)."""
    with open(apk, 'rb') as f:
        f.seek(info.header_offset)
        header = f.read(30)
    if header[:4] != b'PK\x03\x04':
        raise ValueError(f"{apk}: bad local header for {info.filename}")
    name_len, extra_len = struct.unpack_from('<HH', header, 26)
    return info.header_offset + 30 + name_len + extra_len


def bundle_storage_errors(apk: Path) -> list[str]:
    """Every level bundle (assets/*.iff) that is deflated or misaligned, as messages."""
    errors = []
    with zipfile.ZipFile(apk) as archive:
        for info in archive.infolist():
            if not (info.filename.startswith('assets/') and info.filename.endswith('.iff')):
                continue
            if info.compress_type != zipfile.ZIP_STORED:
                errors.append(f"{apk}: {info.filename} ({info.file_size} bytes) is compressed; level bundles must be "
                              f"stored (androidResources.noCompress \".iff\"), or every backward seek re-inflates it from "
                              f"byte 0; see {LOAD_TIME_DOC}")
            elif data_offset(apk, info) % ALIGNMENT:
                errors.append(f"{apk}: {info.filename} is stored but not {ALIGNMENT}-byte aligned; run zipalign -p 4")
    return errors


def verify_bundle_storage(apk: Path) -> None:
    errors = bundle_storage_errors(apk)
    if errors:
        raise ValueError('\n'.join(errors))


def audit(paths: list[Path]) -> int:
    """Report the storage of every .iff in every APK found; 1 if any is deflated or misaligned."""
    apks = []
    for path in paths:
        apks += sorted(path.rglob('*.apk')) if path.is_dir() else [path]
    bad = 0
    for apk in apks:
        try:
            with zipfile.ZipFile(apk) as archive:
                bundles = [i for i in archive.infolist() if i.filename.startswith('assets/') and i.filename.endswith('.iff')]
        except zipfile.BadZipFile:
            print(f"SKIP  {apk}: not a zip")
            continue
        if not bundles:
            continue
        errors = bundle_storage_errors(apk)
        bad += bool(errors)
        sizes = ', '.join(f"{i.filename[7:]} {i.file_size / 1e6:.1f} MB "
                          f"{'stored' if i.compress_type == zipfile.ZIP_STORED else 'DEFLATED'}" for i in bundles)
        print(f"{'FAIL' if errors else 'ok  '}  {apk.name}: {sizes}")
    print(f"{len(apks)} APKs scanned, {bad} with a compressed or misaligned level bundle")
    return 1 if bad else 0


def default_audit_paths() -> list[Path]:
    return [p for p in [Path.home() / 'tmp/wf-apk-frozen', *ROOT.glob('android/*/build/outputs/apk')] if p.exists()]


def verify(apk: Path, flavor: str, root: Path = ROOT, check_levels: bool = True) -> None:
    verify_bundle_storage(apk)
    with zipfile.ZipFile(apk) as archive:
        packaged = {}
        art_prefixes = ("assets/loading/", "assets/gompa-loading.")
        expected_art = {name for name in ASSETS[flavor] if name.startswith(art_prefixes)}
        if expected_art:
            seen = set()
            for name in archive.namelist():
                if name.endswith("/") or not name.startswith(art_prefixes):
                    continue
                if name not in expected_art or name in seen:
                    raise ValueError(f"{apk}: unexpected or duplicate loading artwork {name}")
                seen.add(name)
        for member, source in ASSETS[flavor].items():
            try:
                actual = archive.read(member)
            except KeyError as error:
                raise ValueError(f"{apk}: missing {member}") from error
            expected = (screensaver_loading_art.encode(root / source)
                        if member in expected_art else (root / source).read_bytes())
            if actual != expected:
                raise ValueError(f"{apk}: {member} differs from {source}")
            packaged[member] = actual
        if flavor in ('clocks', 'aquarium'):
            verify_rotation(packaged['assets/cd.iff'], packaged['assets/levels.manifest'])
        if check_levels and flavor in LEVEL_BUNDLES:
            member = LEVEL_BUNDLES[flavor]
            stale = stale_levels(packaged[member], root / ASSETS[flavor]['assets/levels.manifest'])
            if stale:
                raise ValueError(f"{apk}: {member} does not hold the committed levels {', '.join(stale)}: the bundle on disk is "
                                 "older than they are. Run task bundles-build (or python3 scripts/pack-clocks-bundle.py), "
                                 "then rebuild the APK")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == '--audit':
        paths = [Path(p) for p in sys.argv[2:]] or default_audit_paths()
        raise SystemExit(audit(paths))
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("flavor", choices=ASSETS)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    verify(args.apk, args.flavor)
    if args.flavor != "advent":  # Advent uses a separate, single-density drawable set.
        from screensaver_brand import verify_launcher
        verify_launcher(args.apk, args.flavor)
        print(f"verified {args.flavor} launcher manifest, adaptive layers and WF badges")
    print(f"verified {args.flavor} APK bundle, roster and loading art ({len(ASSETS[args.flavor])} entries), "
          f"level bundles stored: {args.apk}")


if __name__ == "__main__":
    main()
