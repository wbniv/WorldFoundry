#!/usr/bin/env bash
# Build the ragdoll test levels. Run in the Blender container.
set -euo pipefail
if [[ "${1:-}" == -h || "${1:-}" == --help ]]; then
    echo "Usage: build.sh [OUTDIR]   (default build/ragdoll); writes OUTDIR/ragdoll-standalone.iff"
    echo "and nopose-standalone.iff. Also checks that the exporter refuses a Ragdoll without a rig."
    exit 0
fi
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
out="$(realpath -m "${1:-$root/build/ragdoll}")"
generate() {   # generate CASE OUT
    mkdir -p "$2/ragdoll"
    WF_RAGDOLL_CASE="$1" PYTHONPATH="$here" blender -b -t 2 --factory-startup --python-use-system-env \
        --python-exit-code 1 --python "$root/wflevels/feature_studies/generate.py" -- "$2/ragdoll"
}
build() {   # build CASE NAME
    local work="$out/$2"
    generate "$1" "$work"
    sed 's/pose_ray/ragdoll/g; s/1000000l/8000000l/' "$here/../pose_ray/pose_ray-standalone.iff.txt" \
        > "$work/ragdoll/ragdoll-standalone.iff.txt"
    WF_LEVEL_DIR="$work/ragdoll" WF_LEVEL_OUT_DIR="$work" \
        bash "$root/wftools/wf_blender/build_level_binary.sh" ragdoll
    mv "$work/ragdoll-standalone.iff" "$out/$2-standalone.iff"
}

if refusal="$(generate boneless "$out/boneless" 2>&1)" || ! grep -q "needs a mesh with a rig (wf_ragdoll): Crate" <<<"$refusal"; then
    echo "the exporter accepted a Ragdoll without a rig" >&2
    exit 1
fi
build nopose nopose &
build "" ragdoll
wait $!
