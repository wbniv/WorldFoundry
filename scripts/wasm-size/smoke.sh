#!/usr/bin/env bash
# smoke.sh: prove a built web variant runs, in headless Chromium (Playwright container).
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/smoke.sh [-h|--help] VARIANT [LEVEL...]

Serves build-docker/wasm-size/out/VARIANT with the shared out/_data/wf_game.data, opens
wf_game.html?level=LEVEL (default snowgoons-standalone) in headless Chromium with WebGL 2
on SwiftShader, waits for FRAMES animation frames (default 240), and saves the canvas to
out/VARIANT/smoke-LEVEL.png. Prints one JSON line per level; exits 1 if a level trapped,
aborted, or drew a blank canvas.
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
variant="$1"; shift
levels=("$@"); [ "${#levels[@]}" -gt 0 ] || levels=(snowgoons-standalone)
version=1.59.1  # the image tag and the npm package must match
exec docker run --rm --ipc=host --user 0:0 -w /tmp -e "FRAMES=${FRAMES:-240}" \
  --label org.wbniv.project=WorldFoundry-wbniv --label org.wbniv.purpose=wasm-size-smoke \
  --label org.wbniv.source=scripts/wasm-size/smoke.sh \
  -v "$root/build-docker/wasm-size/out:/out" -v "$root/scripts/wasm-size:/ws:ro" "mcr.microsoft.com/playwright:v$version-noble" \
  bash -c 'npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --silent "playwright@$0" >/dev/null &&
    cp /ws/smoke.js . && v="$1"; shift; rc=0; for l in "$@"; do node smoke.js "/out/$v" /out/_data/wf_game.data "$l" "/out/$v/smoke-$l.png" || rc=1; done; exit $rc' "$version" "$variant" "${levels[@]}"
