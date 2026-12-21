#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/../.."
out="$PWD/build/crab_choir"
mkdir -p "$out/crab_choir"
blender -b -t 2 --python-exit-code 1 --python "$here/level.py" -- "$out/crab_choir"
cp "$here/crab_choir-standalone.iff.txt" "$out/crab_choir/"
WF_LEVEL_DIR="$out/crab_choir" WF_LEVEL_OUT_DIR="$out" bash wftools/wf_blender/build_level_binary.sh crab_choir
mkdir -p android/screensaver/build/choir-assets
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth "$out/crab_choir-standalone.iff" -o android/screensaver/build/choir-assets/cd.iff
