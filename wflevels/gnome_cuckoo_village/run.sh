#!/usr/bin/env bash
set -eu
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root/wfsource/source/game"
export LD_LIBRARY_PATH="$root/engine/libs:${LD_LIBRARY_PATH:-}" WF_REST_PORT=0
exec "$root/engine/wf_game" "-L$root/wflevels/gnome_cuckoo_village-standalone.iff" \
  -width=1152 -height=648 --vram-width=4096 --vram-height=2048 \
  --vram-slot-width=2048 --vram-slot-height=1024 \
  --vram-perm-width=2048 --vram-perm-height=2048 "$@"
