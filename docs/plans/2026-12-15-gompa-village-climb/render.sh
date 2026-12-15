#!/usr/bin/env bash
# Rebuild every drawing of this plan from layout_data.py: layout.json, the SVGs, climb-3d.html and its pictures.
set -euo pipefail
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then echo "usage: render.sh   (no arguments)"; exit 0; fi
cd "$(dirname "${BASH_SOURCE[0]}")"
ulimit -c 0
python3 layout_data.py
python3 draw.py
python3 - <<'P'
from pathlib import Path
Path('climb-3d.html').write_text(Path('climb-3d.template.html').read_text().replace('__DATA__', Path('layout.json').read_text()))
P
profile=$(mktemp -d "$HOME/tmp/gompa-climb-XXXX"); trap 'rm -rf "$profile"' EXIT
shot() { # output name, hash
  env -u TMPDIR google-chrome --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --no-sandbox --hide-scrollbars \
    --user-data-dir="$profile" --window-size=1440,900 --screenshot="$PWD/$1.png" "file://$PWD/climb-3d.html#$2" 2>&1 | grep -q "bytes written" || { echo "chrome failed: $1" >&2; exit 1; }
}
shot climb-3d 'view=oblique&mode=wire&t=4'
shot climb-blocks 'view=oblique&mode=blocks&t=4'
shot journey3-blocks 'view=journey3&mode=blocks&t=9'
shot still-wire 'view=still&mode=wire&t=4'
shot still-blocks 'view=still&mode=blocks&houses=14&t=4'
shot gate-wire 'view=gate&mode=wire&t=12.5'
shot court-blocks 'view=court&mode=blocks&t=14'
shot lane-blocks 'view=lane&mode=blocks&t=0.8'
