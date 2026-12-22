#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/../.."
out="$PWD/build/signal_cathedral"
mkdir -p "$out/signal_cathedral"
blender -b -t 2 --python-exit-code 1 --python "$here/level.py" -- "$out/signal_cathedral"
cp "$here/signal_cathedral-standalone.iff.txt" "$out/signal_cathedral/"
WF_LEVEL_DIR="$out/signal_cathedral" WF_LEVEL_OUT_DIR="$out" bash wftools/wf_blender/build_level_binary.sh signal_cathedral
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
    "$out/signal_cathedral-standalone.iff" -o "$out/cd.iff"
mkdir -p android/screensaver/build/cathedral-assets
cp "$out/cd.iff" android/screensaver/build/cathedral-assets/
