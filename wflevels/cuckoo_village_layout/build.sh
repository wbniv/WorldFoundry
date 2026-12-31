#!/usr/bin/env bash
# Build the Cuckoo Village layout prototype: Blender (container) -> village_layout.blend, .lev -> .iff.
#   bash wflevels/cuckoo_village_layout/build.sh
# tower-carved-wood.tga is committed. After editing carved-wood-source.png, remake it with ImageMagick:
#   convert carved-wood-source.png -resize 1024x1024! -type TrueColor tower-carved-wood.tga
set -euo pipefail
case "${1:-}" in -h|--help) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source scripts/level-build.sh
wf_level_build "$0" "$@"
blender --background --python-exit-code 1 --python wflevels/cuckoo_village_layout/generate.py
bash wftools/wf_blender/build_level_binary.sh cuckoo_village_layout
