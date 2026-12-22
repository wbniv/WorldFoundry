#!/usr/bin/env bash
# Build Færy Garden level: Blender (container) -> faery_garden.lev -> .lvl/.iff.
#   bash wflevels/faery_garden/build.sh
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
python3 wflevels/faery_garden/materials.py
blender --background --python-exit-code 1 --python wflevels/faery_garden/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh faery_garden
# DiskTOC rounds the payload up without accounting for the eight-byte header.
size=$(stat -c %s wflevels/faery_garden/faery_garden.lvl)
if (( size % 2048 > 2040 )); then
    echo "LVL header pushes the settings table past the last sector. See docs/level-design-troubleshooting.md" >&2
    exit 1
fi
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/faerysettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/faery_garden/actor-map.json \
    --actor-name FaerySettings --type FaerySettings --title "Færy Garden" \
    --out android/screensaver/src/clocks/assets/faery-garden-settings.json
python3 wflevels/faery_garden/about.py wflevels/faery_garden-standalone.iff
