#!/usr/bin/env bash
# Review build of the interactive level with every Level Settings texture checkbox starting at N (0: all plain, 1: all
# textured), into its own level advent_24_buildings_looks; scripts/check-advent-24-buildings.py --looks N runs it.
#   bash wflevels/advent_24_buildings/looks_build.sh 0|1
# docs/plans/2026-12-01-advent-24-buildings.md, "Texture settings". Not part of the normal build.
set -euo pipefail
case "${1:-}" in
    0|1) ;;
    *) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; [[ "${1:-}" == -h || "${1:-}" == --help ]] && exit 0; exit 2 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export ADVENT_LOOKS="all=$1"
source scripts/level-build.sh
wf_level_build "$0" "$@"
NAME=advent_24_buildings_looks
OUT="wflevels/$NAME"
mkdir -p "$OUT"
cp wflevels/advent_24_buildings/textile.flags "$OUT/textile.flags"
sed "s/advent_24_buildings\.iff/$NAME.iff/" wflevels/advent_24_buildings/advent_24_buildings-standalone.iff.txt > "$OUT/$NAME-standalone.iff.txt"
blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- --mode=app
bash wftools/wf_blender/build_level_binary.sh "$NAME"
