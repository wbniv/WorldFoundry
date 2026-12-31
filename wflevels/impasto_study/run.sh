#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root/wfsource/source/game"
export LD_LIBRARY_PATH="$root/engine/libs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "${WF_GAME:-$root/engine/wf_game}" \
    "-L$root/wflevels/impasto_study-standalone.iff" -width=1280 -height=720 "$@"
