#!/usr/bin/env bash
# Build Winter on the Ice level: Blender (container) -> bruegel_winter.lev -> .lvl/.iff.
#   bash wflevels/bruegel_winter/build.sh
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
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
python3 wflevels/bruegel_winter/materials.py
blender --background --python-exit-code 1 --python wflevels/bruegel_winter/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh bruegel_winter
# DiskTOC rounds the payload up without accounting for the eight-byte header.
size=$(stat -c %s wflevels/bruegel_winter/bruegel_winter.lvl)
if (( size % 2048 > 2040 )); then
    echo "LVL header pushes the settings table past the last sector. See docs/level-design-troubleshooting.md" >&2
    exit 1
fi
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/bruegelsettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/bruegel_winter/actor-map.json \
    --actor-name BruegelSettings --type BruegelSettings --title "Winter on the Ice" \
    --out android/screensaver/src/clocks/assets/bruegel-winter-settings.json
python3 wflevels/bruegel_winter/about.py wflevels/bruegel_winter-standalone.iff
