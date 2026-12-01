#!/usr/bin/env bash
# Texture-budget probe: build the grey-box app level (it holds the wide shot) with one N x N test card behind the set,
# into its own level
# wflevels/advent_24_buildings_probeN/ (N-sized room pages), for desktop and cast1 runs.
#   bash wflevels/advent_24_buildings/probe_build.sh 2048
# docs/plans/2026-12-01-advent-24-buildings.md, Phase 0 result item 4.
set -euo pipefail
case "${1:-}" in
    -h|--help|'') sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
N="$1"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
NAME="advent_24_buildings_probe$N"
DIR="wflevels/$NAME"
mkdir -p "$DIR"
printf '*\n' > "$DIR/.gitignore"
printf 'PAGEX=%s\nPAGEY=%s\nPERMPAGEX=1024\nPERMPAGEY=1024\n' "$N" "$N" > "$DIR/textile.flags"
# Engine heap (64 MB on Android) at load: PERM + SLOT x ROOM, held for the level's life, plus one temporary buffer
# holding a whole room chunk while it is read (AssetManager::LoadRoomSlot). The texture page goes from that buffer
# straight to its video slot (AssetSlot -> LoadTexture), never into ROOM, so ROOM stays at the stock 12 MB (meshes),
# and 'SLOT' 1 (a single-room level; the default 3 is for streaming) leaves the heap free for the read buffer.
ROOM=12000000
sed -e "s|../lava_lamp.iff|../$NAME.iff|" -e "s|'ROOM' 12000000l|'ROOM' ${ROOM}l|" -e "s|'FLAG' 1l 1l|'FLAG' 1l 1l\n        'SLOT' 1l|" \
    wflevels/lava_lamp/lava_lamp-standalone.iff.txt > "$DIR/$NAME-standalone.iff.txt"
# the card needs Pillow: the Linux test image has it, the Blender image runs the rest (it re-runs this script, the card then exists)
[[ -f "$DIR/probe_$N.tga" ]] || scripts/in-linux-container.sh python3 wflevels/advent_24_buildings/probe_texture.py --size "$N" --out "$DIR/probe_$N.tga"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
export ADVENT_PROBE_TEX="$N"
wf_level_build "$0" "$@"
blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- --mode=app
bash wftools/wf_blender/build_level_binary.sh "$NAME"
