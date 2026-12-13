#!/usr/bin/env python3
"""Compare a coordinated screensaver-list capture with all Clocks settings assets."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "tablet-dream-list-current/screensaver.json"
ASSETS = ROOT / "android/screensaver/src/clocks/assets"

observed = json.loads(EVIDENCE.read_text())["screensaver"]["content_settings"]["settings"]
by_prefix = {}
for setting in observed:
    if "." in setting["id"]:
        prefix, _ = setting["id"].split(".", 1)
        by_prefix.setdefault(prefix, []).append(setting)

errors = []
total = 0
for asset in sorted(ASSETS.glob("*-settings.json")):
    prefix = asset.name.removesuffix("-settings.json")
    (owner,) = json.loads(asset.read_text())["objects"]
    expected = {field["label"]: field for field in owner["settings"] if not field["readonly"]}
    actual = {field["label"].split(": ", 1)[-1]: field for field in by_prefix.pop(prefix, [])}
    if expected.keys() != actual.keys():
        errors.append(f"{prefix}: field names differ: missing={sorted(expected.keys() - actual.keys())}, extra={sorted(actual.keys() - expected.keys())}")
    for label in expected.keys() & actual.keys():
        source, device = expected[label], actual[label]
        if source["type"] != device["type"]:
            errors.append(f"{prefix}/{label}: type differs")
        if source.get("options") != device.get("options"):
            errors.append(f"{prefix}/{label}: options differ")
        if str(source.get("value")) != str(device.get("value")):
            errors.append(f"{prefix}/{label}: current device value differs from the source default")
    total += len(actual)
    print(f"{prefix}: {len(actual)} writable fields advertised")

if by_prefix:
    errors.append(f"unexpected provider prefixes: {sorted(by_prefix)}")
print(f"Total: {total} writable fields across 19 level assets")
if errors:
    raise SystemExit("\n".join(errors))
print("PASS: names, types, options, and current default values match the frozen APK's source assets")
