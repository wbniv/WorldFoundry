#!/usr/bin/env bash
# Isolated interactive build whose Depth haze checkbox starts unticked, to compare the village with the haze on and off in the desktop engine.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export ADVENT_NO_HAZE=1
source scripts/level-build.sh
wf_level_build "$0" "$@"
NAME=advent_24_buildings_nohaze
OUT="wflevels/$NAME"
mkdir -p "$OUT"
printf '*\n' > "$OUT/.gitignore"
cp wflevels/advent_24_buildings/textile.flags "$OUT/textile.flags"
sed "s/advent_24_buildings\.iff/$NAME.iff/" wflevels/advent_24_buildings/advent_24_buildings-standalone.iff.txt > "$OUT/$NAME-standalone.iff.txt"
blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- --mode=app
bash wftools/wf_blender/build_level_binary.sh "$NAME"
