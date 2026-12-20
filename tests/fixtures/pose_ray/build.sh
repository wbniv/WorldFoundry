#!/usr/bin/env bash
# Build the runnable Blender -> MODL -> zForth example outside the source tree.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
out="$(realpath -m "${1:-$root/build/pose-example}")"
mkdir -p "$out/pose_ray"
blender -b -t 2 --python-exit-code 1 --python "$here/generate.py" -- "$out/pose_ray"
cp "$here/pose_ray-standalone.iff.txt" "$out/pose_ray/"
WF_LEVEL_DIR="$out/pose_ray" WF_LEVEL_OUT_DIR="$out" \
    bash "$root/wftools/wf_blender/build_level_binary.sh" pose_ray
