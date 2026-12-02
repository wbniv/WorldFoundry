#!/usr/bin/env bash
# Isolated Dream build with the existing global FPS setting enabled for camera review.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export ADVENT_SHOW_FPS=1
source scripts/level-build.sh
wf_level_build "$0" "$@"
NAME=advent_24_buildings_screensaver_fps
OUT="wflevels/$NAME"
mkdir -p "$OUT"
cp wflevels/advent_24_buildings_screensaver/textile.flags "$OUT/textile.flags"
sed "s/advent_24_buildings_screensaver\.iff/$NAME.iff/" wflevels/advent_24_buildings_screensaver/advent_24_buildings_screensaver-standalone.iff.txt > "$OUT/$NAME-standalone.iff.txt"
blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- --mode=dream
bash wftools/wf_blender/build_level_binary.sh "$NAME"
