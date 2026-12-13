#!/usr/bin/env python3
"""Compare the level entries in two frozen Clocks APK cd.iff bundles."""

import hashlib
import struct
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE / "clocks-24h-fix.apk"
NEW = HERE / "clocks-source-credit.apk"
MANIFEST = HERE.parents[2] / "wflevels/clocks-menu.manifest"
IDS = [line.split()[1].removesuffix("-standalone.iff") for line in MANIFEST.read_text().splitlines() if line.startswith("level ")]


def entries(apk):
    with zipfile.ZipFile(apk) as archive:
        bundle = archive.read("assets/cd.iff")
    assert bundle[:4] == b"GAME" and bundle[8:12] == b"TOC\0"
    count = struct.unpack_from("<I", bundle, 12)[0] // 12
    found = []
    for index in range(1, 1 + len(IDS)):
        assert index < count
        tag, offset, length = struct.unpack_from("<4sII", bundle, 16 + index * 12)
        found.append((tag, hashlib.sha256(bundle[offset:offset + length]).hexdigest()))
    return found


before, after = entries(OLD), entries(NEW)
changed = []
for level, a, b in zip(IDS, before, after):
    assert a[0] == b[0], level
    same = a[1] == b[1]
    print(f"{level}: {'same' if same else 'changed'}")
    if not same:
        changed.append(level)
print(f"{len(IDS) - len(changed)}/{len(IDS)} level entries byte-identical; changed: {', '.join(changed) or 'none'}")
