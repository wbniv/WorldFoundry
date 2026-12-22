#!/usr/bin/env bash
# Build the Walden Ducks level: Blender (container) -> build/walden-ducks-level/walden_ducks-standalone.iff.
#   bash wflevels/walden_ducks/build.sh
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
        echo "Needs wflevels/walden_duck_assets/ built (task walden-ducks). It has its own output directory:"
        echo "build/walden-ducks/ is the models' review level, which has the same level name."
        exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
if [[ ! -x wftools/wf_attr_edit/target/release/catalog ]]; then
    cargo build -q --release --locked --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog
fi
out="$ROOT/build/walden-ducks-level"
mkdir -p "$out/walden_ducks"
cp wflevels/walden_ducks/walden_ducks-standalone.iff.txt wflevels/walden_ducks/textile.flags \
    wflevels/walden_duck_assets/walden-ducks-atlas.png "$out/walden_ducks/"
blender --background --python-exit-code 1 --python wflevels/walden_ducks/generate.py -- "$out/walden_ducks"
WF_LEVEL_DIR="$out/walden_ducks" WF_LEVEL_OUT_DIR="$out" bash wftools/wf_blender/build_level_binary.sh walden_ducks
# DiskTOC rounds the payload up without accounting for the eight-byte header.
size=$(stat -c %s "$out/walden_ducks/walden_ducks.lvl")
if (( size % 2048 > 2040 )); then
    echo "LVL header pushes the settings table past the last sector. See docs/level-design-troubleshooting.md" >&2
    exit 1
fi
