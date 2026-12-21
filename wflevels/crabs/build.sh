#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
out="$(realpath -m "${1:-$root/build/crabs}")"
mkdir -p "$out/crabs"
blender -b -t 2 --python-exit-code 1 --python "$here/generate.py" -- "$out/crabs"
cp "$here/crabs-standalone.iff.txt" "$out/crabs/"
WF_LEVEL_DIR="$out/crabs" WF_LEVEL_OUT_DIR="$out" bash "$root/wftools/wf_blender/build_level_binary.sh" crabs
