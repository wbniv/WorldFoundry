#!/usr/bin/env bash
set -euo pipefail
TANK_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$TANK_ROOT"
# Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host.
source scripts/level-build.sh
wf_level_build "$0" "$@"
export AQUARIUM_TANK=tiger_barbs
export AQUARIUM_SCHOOL_N=49
export AQUARIUM_FOLLOWER_ASSET=barb_refined
blender --background --python-exit-code 1 --python wflevels/aquarium/blender_create_aquarium.py
bash wftools/wf_blender/build_level_binary.sh aquarium_tiger_barbs
# The About card (name, version, picture), after the level's other payloads
python3 scripts/aquarium_about.py aquarium_tiger_barbs wflevels/aquarium_tiger_barbs-standalone.iff wflevels/aquarium_tiger_barbs-standalone.iff
