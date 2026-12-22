#!/usr/bin/env bash
# Build Yule Lads' Cove (grey-box): Blender (container) -> iceland_cuckoo_village.lev -> .lvl/.iff -> -standalone.iff.
#   bash wflevels/iceland_cuckoo_village/build.sh
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
        echo "The Blender pass runs the Journey clearance gate (clearance.py) and stops the build if it fails."
        exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
blender --background --python-exit-code 1 --python wflevels/iceland_cuckoo_village/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh iceland_cuckoo_village
python3 wflevels/iceland_cuckoo_village/about.py wflevels/iceland_cuckoo_village-standalone.iff
# The phone form's capabilities asset (docs/level-building.md, settings recipe step 8).
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/icelandvillagesettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/iceland_cuckoo_village/actor-map.json \
    --actor-name IcelandVillageSettings --type IcelandVillageSettings --title "Yule Lads' Cove" \
    --out android/screensaver/src/clocks/assets/iceland-cuckoo-village-settings.json
