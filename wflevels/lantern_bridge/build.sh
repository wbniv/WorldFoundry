#!/usr/bin/env bash
# Build the Lantern Bridge clock: Blender (container) -> lantern_bridge.lev -> .lvl/.iff.
#   bash wflevels/lantern_bridge/build.sh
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
blender --background --python-exit-code 1 --python wflevels/lantern_bridge/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh lantern_bridge
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/lanternbridgesettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/lantern_bridge/actor-map.json \
    --actor-name LanternBridgeSettings --type LanternBridgeSettings --title "Lantern Bridge" \
    --out wflevels/lantern_bridge/settings-capabilities.json
python3 scripts/clock_about.py lantern_bridge wflevels/lantern_bridge-standalone.iff wflevels/lantern_bridge-standalone.iff
