#!/usr/bin/env bash
set -euo pipefail
SHRIMP_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$SHRIMP_ROOT"
# Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host.
source scripts/level-build.sh
wf_level_build "$0" "$@"
export TANK_PROFILE="${TANK_PROFILE:-remote}"
blender --background --python-exit-code 1 --python wflevels/aquarium_blue_shrimp/blender_create_aquarium_blue_shrimp.py
bash wftools/wf_blender/build_level_binary.sh aquarium_blue_shrimp
# The About card (name, version, picture), after the level's other payloads
python3 scripts/aquarium_about.py aquarium_blue_shrimp wflevels/aquarium_blue_shrimp-standalone.iff wflevels/aquarium_blue_shrimp-standalone.iff
