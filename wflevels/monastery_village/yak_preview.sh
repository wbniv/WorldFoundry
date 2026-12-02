#!/usr/bin/env bash
# Render the Gompa yak close-ups (Cycles CPU, Blender container): bash wflevels/monastery_village/yak_preview.sh OUT_PREFIX
set -euo pipefail
case "${1:-}" in -h|--help|"") sed -n '2p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
mkdir -p "$ROOT/build-docker/gompa-yaks"
export YAK_OUT="$ROOT/build-docker/gompa-yaks/$(basename "$1")"
case "$(basename "$1")" in before*) export YAK_SRC="$ROOT/build-docker/gompa-yaks/before-src" ;; esac
case "$(basename "$1")" in gait*) export YAK_PHASE=0,.25,.5,.75 ;; pairs*) export YAK_PHASE=0,.25,.5,.75 YAK_PAIRS=1 ;; esac     # the four-leg gait frames
source scripts/level-build.sh
wf_level_build "$0" "$@"
blender --background --python-exit-code 1 --python wflevels/monastery_village/yak_preview.py
