#!/usr/bin/env bash
# Build the spawn template study: Blender (container) -> spawn_study.lev -> .lvl/.iff and spawn_study-standalone.iff.
#   bash wflevels/spawn_study/build.sh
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
blender --background --factory-startup -t 4 --python-exit-code 1 --python wflevels/spawn_study/generate.py
sed -i 's/[[:blank:]]*$//' wflevels/spawn_study/spawn_study.lev
bash wftools/wf_blender/build_level_binary.sh spawn_study
