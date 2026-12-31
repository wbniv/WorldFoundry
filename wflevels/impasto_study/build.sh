#!/usr/bin/env bash
# Build the impasto study: Blender (container) -> impasto_study.lev -> .lvl/.iff and impasto_study-standalone.iff.
#   bash wflevels/impasto_study/build.sh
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
blender --background --python-exit-code 1 --python wflevels/impasto_study/generate.py
sed -i 's/[[:blank:]]*$//' wflevels/impasto_study/impasto_study.lev
bash wftools/wf_blender/build_level_binary.sh impasto_study
