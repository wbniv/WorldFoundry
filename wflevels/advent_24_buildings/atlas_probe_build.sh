#!/usr/bin/env bash
# Isolated multi-facade Dream, with FPS visible for device profiling.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export ADVENT_SHOW_FPS=1 ADVENT_ATLAS_PROBE=1
source scripts/level-build.sh
wf_level_build "$0" "$@"
NAME=advent_24_buildings_screensaver_fps_atlas_probe
if [[ "${ADVENT_COMPOSITE_WINDOWS:-0}" == 1 ]]; then NAME+=_composite; fi
OUT="wflevels/$NAME"
mkdir -p "$OUT"
printf '*\n' > "$OUT/.gitignore"
printf 'PAGEX=2048\nPAGEY=2048\nPERMPAGEX=1024\nPERMPAGEY=1024\n' > "$OUT/textile.flags"
sed "s/advent_24_buildings_screensaver\.iff/$NAME.iff/" wflevels/advent_24_buildings_screensaver/advent_24_buildings_screensaver-standalone.iff.txt > "$OUT/$NAME-standalone.iff.txt"
blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- --mode=dream
bash wftools/wf_blender/build_level_binary.sh "$NAME"
