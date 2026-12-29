#!/usr/bin/env bash
# Package the exported shore as level zero of a standalone TV app and Dream.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
assets=android/screensaver/build/crabs-assets
mkdir -p "$assets"
python3 scripts/about_art.py build/crabs/crabs-standalone.iff \
    docs/plans/2026-12-15-aquarium-about/art/crabs.png build/crabs/crabs-about.iff \
    --name Crabs --version 1.0.0
cargo build -q --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
    build/crabs/crabs-about.iff -o "$assets/cd.iff"
# shellcheck disable=SC2086  # empty, or one option
scripts/android-gradle.sh :screensaver:assembleCrabsRelease ${WF_GRADLE_OFFLINE:-}
apk=android/screensaver/build/outputs/apk/crabs/release/screensaver-crabs-release.apk
WF_CONTAINER_IMAGE=android-build scripts/in-linux-container.sh python3 scripts/check-screensaver-apk-assets.py crabs "$apk"
python3 - "$apk" <<'PY'
import sys
import zipfile
from pathlib import Path

with zipfile.ZipFile(sys.argv[1]) as apk:
    for abi in ("armeabi-v7a", "arm64-v8a"):
        apk.getinfo(f"lib/{abi}/libwf_dream.so")
    bundle = apk.read("assets/cd.iff")
    assert Path("build/crabs/crabs-about.iff").read_bytes() in bundle
PY
sha256sum "$apk"
