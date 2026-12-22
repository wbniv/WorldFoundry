#!/usr/bin/env bash
# Build the Walden Ducks level: Blender (container) -> wflevels/walden_ducks-standalone.iff, copied to build/walden-ducks-level/.
#   bash wflevels/walden_ducks/build.sh
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
        echo "Needs wflevels/walden_duck_assets/ built (task walden-ducks). The Clocks pack takes the level from wflevels/;"
        echo "the engine test and the desktop task read the copy. build/walden-ducks/ is the models' review level, which"
        echo "has the same level name. WF_ROTATION_TIMER=0 leaves out the pack's rotation timer."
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
cp wflevels/walden_duck_assets/walden-ducks-atlas.png wflevels/walden_ducks/
blender --background --python-exit-code 1 --python wflevels/walden_ducks/generate.py -- wflevels/walden_ducks
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh walden_ducks
# DiskTOC rounds the payload up without accounting for the eight-byte header.
size=$(stat -c %s wflevels/walden_ducks/walden_ducks.lvl)
if (( size % 2048 > 2040 )); then
    echo "LVL header pushes the settings table past the last sector. See docs/level-design-troubleshooting.md" >&2
    exit 1
fi
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/waldenduckssettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/walden_ducks/actor-map.json \
    --actor-name WaldenDucksSettings --type WaldenDucksSettings --title "Walden Ducks" \
    --out android/screensaver/src/clocks/assets/walden-ducks-settings.json
python3 wflevels/walden_ducks/about.py wflevels/walden_ducks-standalone.iff
out=build/walden-ducks-level
mkdir -p "$out/walden_ducks"
cp wflevels/walden_ducks-standalone.iff "$out/"
cp wflevels/walden_ducks/walden_ducks.lev wflevels/walden_ducks/actor-map.json wflevels/walden_ducks/*.iff "$out/walden_ducks/"
