#!/usr/bin/env bash
# Build the Cuckoo Village asset prototype: atlas, Blender scene (container) and test level.
#   bash wflevels/cuckoo_village_assets/build.sh
set -euo pipefail
case "${1:-}" in -h|--help) sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source scripts/level-build.sh
wf_level_build "$0" "$@"
python3 wflevels/cuckoo_village_assets/atlas.py
blender --background --python-exit-code 1 --python wflevels/cuckoo_village_assets/generate.py
bash wftools/wf_blender/build_level_binary.sh cuckoo_village_assets
