#!/usr/bin/env bash
# Build the rigid-body test level. Run in the Blender container.
set -euo pipefail
if [[ "${1:-}" == -h || "${1:-}" == --help ]]; then
    echo "Usage: build.sh [OUTDIR]   (default build/rigid-bodies); writes OUTDIR/rigid_bodies-standalone.iff"
    echo "and crowd-standalone.iff. Also checks that the exporter refuses a crate without mass."
    exit 0
fi
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
out="$(realpath -m "${1:-$root/build/rigid-bodies}")"
generate() {   # generate CASE: writes $out/rigid_bodies/rigid_bodies.lev
    mkdir -p "$out/rigid_bodies"
    WF_RIGID_CASE="$1" PYTHONPATH="$here" blender -b -t 2 --factory-startup --python-use-system-env \
        --python-exit-code 1 --python "$root/wflevels/feature_studies/generate.py" -- "$out/rigid_bodies"
}
build() {
    generate "$1"
    sed 's/pose_ray/rigid_bodies/g; s/1000000l/4000000l/' "$here/../pose_ray/pose_ray-standalone.iff.txt" \
        > "$out/rigid_bodies/rigid_bodies-standalone.iff.txt"
    WF_LEVEL_DIR="$out/rigid_bodies" WF_LEVEL_OUT_DIR="$out" \
        bash "$root/wftools/wf_blender/build_level_binary.sh" rigid_bodies
}

if refusal="$(generate massless 2>&1)" || ! grep -q "needs a Mass above zero: Crate" <<<"$refusal"; then
    echo "the exporter accepted a rigid body without mass" >&2
    exit 1
fi
build crowd
mv "$out/rigid_bodies-standalone.iff" "$out/crowd-standalone.iff"
build ""
