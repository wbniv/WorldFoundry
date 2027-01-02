#!/usr/bin/env bash
set -euo pipefail
TANK_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$TANK_ROOT"
# Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host.
source scripts/level-build.sh
wf_level_build "$0" "$@"
# One-button remote plus desktop depth keys; touch can still be selected explicitly.
export TANK_PROFILE="${TANK_PROFILE:-remote}"
if [[ -n "${TANK_SAVE_RIG:-}" ]]; then
  export AROWANA_TURN="$(mktemp)"
  trap 'rm -f -- "$AROWANA_TURN"' EXIT
  python3 scripts/arowana-turn.py "$AROWANA_TURN"
fi
blender --background --factory-startup -t 3 --python-exit-code 1 --python wflevels/aquarium_arowana/generate.py
bash wftools/wf_blender/build_level_binary.sh aquarium_arowana
# The About card (name, version, picture), after the level's other payloads
python3 scripts/aquarium_about.py aquarium_arowana wflevels/aquarium_arowana-standalone.iff wflevels/aquarium_arowana-standalone.iff
