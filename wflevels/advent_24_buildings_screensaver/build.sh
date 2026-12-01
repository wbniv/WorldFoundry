#!/usr/bin/env bash
# Build the Advent 24 Buildings level (Dream screensaver): Blender (container) -> advent_24_buildings_screensaver.lev -> .lvl/.iff.
#   bash wflevels/advent_24_buildings_screensaver/build.sh
# docs/plans/2026-12-01-advent-24-buildings.md
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
        exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- --mode=dream
bash wftools/wf_blender/build_level_binary.sh advent_24_buildings_screensaver
