#!/usr/bin/env bash
# Run the local desktop build with the Shackleton Shift settings type.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root/wfsource/source/game"
exec "${WF_GAME:-$root/build-docker/wf-game-dev/src/engine/wf_game}" \
    "-L$root/wflevels/shackleton_shift_cuckoo_village-standalone.iff" -width=1280 -height=720 \
    --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
    --vram-perm-width=2048 --vram-perm-height=2048 "$@"
