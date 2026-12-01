#!/usr/bin/env bash
# Screenshot each mockup HTML beside this script to a same-basename 1440x900 PNG with headless Chrome.
set -euo pipefail
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  echo "usage: render_pngs.sh   (run build_mockups.py first)"; exit 0
fi
cd "$(dirname "$0")"
ulimit -c 0
mkdir -p "$HOME/tmp"
profile=$(mktemp -d "$HOME/tmp/water-town-mock-XXXX")
trap 'rm -rf "$profile"' EXIT
for f in *.html; do
  env -u TMPDIR google-chrome --headless=new --disable-gpu --no-sandbox --hide-scrollbars --user-data-dir="$profile" \
    --window-size=1440,900 --screenshot="$PWD/${f%.html}.png" "file://$PWD/$f" 2>&1 | grep "bytes written" >/dev/null || { echo "chrome failed on $f" >&2; exit 1; }
  echo "${f%.html}.png"
done
