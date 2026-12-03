#!/usr/bin/env bash
# Build the yak gait study: Blender (container) -> yak_gait_study.lev -> .lvl/.iff and yak_gait_study-standalone.iff.
#   bash wflevels/yak_gait_study/build.sh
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
python3 wflevels/yak_gait_study/gait.py
blender --background --python-exit-code 1 --python wflevels/yak_gait_study/generate.py
bash wftools/wf_blender/build_level_binary.sh yak_gait_study
