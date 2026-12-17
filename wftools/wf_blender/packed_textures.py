"""Pictures packed inside a .blend, written out for the texture packer at export.

A mesh .iff holds only a picture's file name; textile (wftools/textile-rs) then reads a file
of that name beside the mesh. For a picture packed in the Blender file the exporter writes
that file itself, byte for byte as packed, so a level can live in one .blend.

A file the exporter did not write is never overwritten: somebody may have edited it. The
files it did write are listed with their SHA-256 in MANIFEST, beside them.

No `bpy` here, so the rules are testable outside Blender (tests/test_packed_textures.py).
Plan: docs/plans/2026-12-17-packed-textures-in-the-blend.md.
"""
from __future__ import annotations

import hashlib
import json
import os
from typing import Iterable

MANIFEST = "packed-textures.json"


def picture_suffix(data: bytes) -> str | None:
    """'.png', '.bmp' or '.tga' from the bytes themselves, or None when textile cannot read them."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if data[:2] == b"BM":
        return ".bmp"
    # TGA has no magic number: check the colour map type, image type and pixel depth.
    if len(data) > 18 and data[16] in (8, 15, 16, 24, 32):
        if (data[1], data[2]) in ((1, 1), (1, 9)) or (data[1] in (0, 1) and data[2] in (2, 3, 10, 11)):
            return ".tga"
    return None


def packed_file_name(filepath: str, name: str, data: bytes) -> str:
    """The file name a mesh uses for a packed picture: the name it was packed from, or the
    image's own name for one painted in Blender, with the suffix its bytes need."""
    base = (filepath or name).replace("\\", "/").rsplit("/", 1)[-1]
    suffix = picture_suffix(data)
    if suffix and not base.lower().endswith(suffix):
        base += suffix
    return base


def plan_writes(pictures: Iterable[tuple[str, str, bytes]], directory: str) -> tuple[dict[str, bytes], list[str]]:
    """What to write for (image name, file name, packed bytes), and why not.

    Returns ({file name: bytes}, [reasons to refuse the export]); touches nothing."""
    recorded = _read_manifest(directory)
    owners: dict[str, tuple[str, bytes]] = {}
    writes: dict[str, bytes] = {}
    errors: list[str] = []
    for image, name, data in pictures:
        if picture_suffix(data) is None:
            errors.append(f'packed picture "{image}" is not a TGA, BMP or PNG; convert it and pack it again')
            continue
        if not name.isascii() or len(name) > 255 or any(ord(c) < 32 for c in name):
            errors.append(f'packed picture "{image}" needs a plain ASCII file name of at most 255 characters, '
                          f'not "{name}"')
            continue
        if name in owners:
            other, other_data = owners[name]
            if other_data != data:
                errors.append(f'packed pictures "{other}" and "{image}" differ but share the file name {name}; '
                              "rename one")
            continue
        owners[name] = (image, data)
        path = os.path.join(directory, name)
        if not os.path.lexists(path):
            writes[name] = data
            continue
        with open(path, "rb") as f:
            present = f.read()
        if present == data:
            continue
        if recorded.get(name) == _sha(present):
            writes[name] = data                  # our own older copy
        else:
            errors.append(f'{path} differs from the copy packed as "{image}", and this exporter did not write it; '
                          "pack the file again to use it, or delete it to use the packed copy")
    return writes, errors


def write_files(writes: dict[str, bytes], directory: str) -> None:
    """Write what plan_writes returned and list it in MANIFEST."""
    if not writes:
        return
    recorded = _read_manifest(directory)
    for name, data in writes.items():
        with open(os.path.join(directory, name), "wb") as f:
            f.write(data)
        recorded[name] = _sha(data)
    with open(os.path.join(directory, MANIFEST), "w", encoding="utf-8") as f:
        json.dump(recorded, f, indent=2, sort_keys=True)
        f.write("\n")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_manifest(directory: str) -> dict[str, str]:
    path = os.path.join(directory, MANIFEST)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)
