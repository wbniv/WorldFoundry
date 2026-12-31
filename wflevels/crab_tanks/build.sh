#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/../.."
out="$PWD/build/crab_tanks"
mkdir -p "$out/crab_tanks"
blender -b -t 2 --python-exit-code 1 --python "$here/tanks.py" -- "$out/crab_tanks"
cp "$here/crab_tanks-standalone.iff.txt" "$out/crab_tanks/"
WF_LEVEL_DIR="$out/crab_tanks" WF_LEVEL_OUT_DIR="$out" bash wftools/wf_blender/build_level_binary.sh crab_tanks
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
    "$out/crab_tanks-standalone.iff" -o "$out/cd.iff"
mkdir -p android/screensaver/build/crabtanks-assets
cp "$out/cd.iff" android/screensaver/build/crabtanks-assets/
