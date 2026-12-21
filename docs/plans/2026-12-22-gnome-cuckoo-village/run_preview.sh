#!/bin/bash
# Desktop preview. Pass a second in 00..59 to freeze one review camera.
set -eu
root="$(cd "$(dirname "$0")/../../.." && pwd)"
level="$root/build-docker/beech/gnome_preview-standalone.iff"
cd "$root/wfsource/source/game"
ulimit -c 0
export LD_LIBRARY_PATH="$root/engine/libs:${LD_LIBRARY_PATH:-}" WF_REST_PORT=0
if [[ $# -gt 0 && $1 != --* ]]; then
    export WF_WALL_CLOCK="2026-12-22T10:08:$1@0"
    shift
fi
exec "$root/engine/wf_game" "-L$level" -width=1152 -height=648 \
    --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
    --vram-perm-width=2048 --vram-perm-height=2048 --debug-bind 127.0.0.1 --debug-port 17948 "$@"
