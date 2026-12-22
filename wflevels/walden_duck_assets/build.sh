#!/usr/bin/env bash
# build.sh: paint the Walden ducks' textures, build their meshes and render the review sheet.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: wflevels/walden_duck_assets/build.sh [-h|--help]

Writes, beside this script:
  textures/<kind>.png, walden-ducks-atlas.png, atlas.json   (textures.py, on the host with Chrome)
  walden-ducks.blend, models.json, review/{side,quarter,top,front}.png
                                                            (generate.py, in the Blender container)
  review/sheet.png                                          (sheet.py, on the host)
Needs Python 3 with Playwright, numpy, scipy and Pillow, Chrome or Chromium, the IBM Plex Sans font
and the wf-blender image (task blender-image).
EOF2
}

case "${1:-}" in
    -h | --help)
        usage
        exit 0
        ;;
esac

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
python3 wflevels/walden_duck_assets/textures.py
WF_CONTAINER_IMAGE=blender WF_CONTAINER_MEMORY=6g scripts/in-linux-container.sh \
    blender --background --python-exit-code 1 --python wflevels/walden_duck_assets/generate.py
python3 wflevels/walden_duck_assets/sheet.py
