#!/usr/bin/env bash
# build.sh: export the four Walden ducks and the duckling through the standard exporter, level compiler and
# texture cook into a small review level.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: wflevels/walden_duck_assets/engine/build.sh [-h|--help] [OUT_DIR]

Runs in the Blender container (task walden-ducks-engine does it for you):
  WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh wflevels/walden_duck_assets/engine/build.sh

Reads ../walden-ducks.blend and ../walden-ducks-atlas.png (task walden-ducks). Writes OUT_DIR
(default build/walden-ducks):
  walden_ducks/                  .lev, the five mesh .iff files, director.fth, actor-map.json, Perm.tga
  walden_ducks-standalone.iff    the level the desktop engine runs with -L
EOF2
}

case "${1:-}" in
    -h | --help)
        usage
        exit 0
        ;;
esac

here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
out="$(realpath -m "${1:-$root/build/walden-ducks}")"
mkdir -p "$out/walden_ducks"
cp "$here/walden_ducks-standalone.iff.txt" "$here/textile.flags" "$here/../walden-ducks-atlas.png" "$out/walden_ducks/"
blender -b -t 2 --python-exit-code 1 --python "$here/generate.py" -- "$out/walden_ducks"
WF_LEVEL_DIR="$out/walden_ducks" WF_LEVEL_OUT_DIR="$out" \
    bash "$root/wftools/wf_blender/build_level_binary.sh" walden_ducks
