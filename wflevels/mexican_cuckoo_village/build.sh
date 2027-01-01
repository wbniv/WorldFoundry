#!/usr/bin/env bash
# Build Marigold Plaza: Blender (container) -> mexican_cuckoo_village.lev -> .lvl/.iff -> -standalone.iff.
#   bash wflevels/mexican_cuckoo_village/build.sh
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
        echo "The Blender pass runs the plan's layout checks, the timeline self-test and the Journey clearance gate"
        echo "(clearance.py), and stops the build if any fails."
        echo "Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md (Implementation phases)."
        exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
blender --background --python-exit-code 1 --python wflevels/mexican_cuckoo_village/generate.py
bash wftools/wf_blender/build_level_binary.sh mexican_cuckoo_village
python3 wflevels/mexican_cuckoo_village/about.py wflevels/mexican_cuckoo_village-standalone.iff
# What the phone's settings page shows, kept beside the level until it joins the Clocks pack (Phase 7).
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/mexicanvillagesettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/mexican_cuckoo_village/actor-map.json \
    --actor-name MexicanVillageSettings --type MexicanVillageSettings --title "Marigold Plaza" \
    --out wflevels/mexican_cuckoo_village/settings-capabilities.json
