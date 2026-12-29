#!/usr/bin/env bash
# smoke.sh: prove a built web variant runs, in headless Chromium (Playwright container).
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/smoke.sh [-h|--help] VARIANT [LEVEL...]
       scripts/wasm-size/smoke.sh [-h|--help] --site DIR [LEVEL...]

Serves one web build, opens wf_game.html?level=LEVEL (default snowgoons-standalone) in
headless Chromium with WebGL 2 on SwiftShader, waits for FRAMES animation frames (default
240), and saves the canvas to smoke-LEVEL.png and every console line, with the frame it was
printed in, to smoke-LEVEL.log, both in the build's directory. Prints one JSON line per level;
exits 1 if a level trapped, aborted, or drew a blank canvas.

  VARIANT      a size variant: build-docker/wasm-size/out/VARIANT, with the shared
               out/_data/wf_game.data
  --site DIR   a complete build directory holding wf_game.{html,js,wasm,data}, such as
               build-web (task build-web); scripts/release-gate.sh uses this
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
if [ "$1" = --site ]; then
    [ $# -ge 2 ] || { usage >&2; exit 2; }
    site="$(cd "$2" && pwd)"; data_dir="$site"; shift 2
else
    site="$root/build-docker/wasm-size/out/$1"; data_dir="$root/build-docker/wasm-size/out/_data"; shift
fi
[ -f "$site/wf_game.wasm" ] || { echo "smoke.sh: no wf_game.wasm in $site" >&2; exit 2; }
[ -f "$data_dir/wf_game.data" ] || { echo "smoke.sh: no wf_game.data in $data_dir" >&2; exit 2; }
levels=("$@"); [ "${#levels[@]}" -gt 0 ] || levels=(snowgoons-standalone)
version=1.59.1  # the image tag and the npm package must match
exec docker run --rm --ipc=host --user 0:0 -w /tmp -e "FRAMES=${FRAMES:-240}" \
  --label org.wbniv.project=WorldFoundry-wbniv --label org.wbniv.purpose=wasm-size-smoke \
  --label org.wbniv.source=scripts/wasm-size/smoke.sh \
  -v "$site:/site" -v "$data_dir:/data:ro" -v "$root/scripts/wasm-size:/ws:ro" "mcr.microsoft.com/playwright:v$version-noble" \
  bash -c 'set -euo pipefail; npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --silent "playwright@$0" >/dev/null &&
    cp /ws/smoke.js . && rc=0; for l in "$@"; do node smoke.js /site /data/wf_game.data "$l" "/site/smoke-$l.png" || rc=1; done; exit $rc' "$version" "${levels[@]}"
