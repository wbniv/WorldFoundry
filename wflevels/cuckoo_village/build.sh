#!/usr/bin/env bash
# Build the Cuckoo Village level: Blender (container) -> cuckoo_village.lev -> .lvl/.iff.
#   bash wflevels/cuckoo_village/build.sh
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
blender --background --python-exit-code 1 --python wflevels/cuckoo_village/blender_create_cuckoo_village.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh cuckoo_village
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/cuckoovillagesettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/cuckoo_village/actor-map.json \
    --actor-name CuckooVillageSettings --type CuckooVillageSettings --title "Cuckoo Village" \
    --out wflevels/cuckoo_village/settings-capabilities.json
python3 scripts/clock_about.py cuckoo_village wflevels/cuckoo_village-standalone.iff wflevels/cuckoo_village-standalone.iff
