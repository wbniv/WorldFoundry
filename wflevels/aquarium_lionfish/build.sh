#!/usr/bin/env bash
set -euo pipefail
TANK_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$TANK_ROOT"
# Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host.
source scripts/level-build.sh
wf_level_build "$0" "$@"
export TANK_PROFILE="${TANK_PROFILE:-remote}"
blender --background --python-exit-code 1 --python wflevels/aquarium_tanks/generate.py -- aquarium_lionfish
bash wftools/wf_blender/build_level_binary.sh aquarium_lionfish
# The About card (name, version, picture), after the level's other payloads
python3 scripts/aquarium_about.py aquarium_lionfish wflevels/aquarium_lionfish-standalone.iff wflevels/aquarium_lionfish-standalone.iff
