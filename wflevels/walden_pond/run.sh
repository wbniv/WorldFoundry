#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root/wfsource/source/game"
exec "$root/engine/wf_game" "-L$root/wflevels/walden_pond-standalone.iff" \
  --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=2048 \
  --vram-perm-width=2048 --vram-perm-height=2048 "$@"
