#!/usr/bin/env bash
# profile.sh: record which wasm functions a level runs (Playwright container).
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/profile.sh [-h|--help] VARIANT LEVEL...

Runs build-docker/wasm-size/out/VARIANT-prof (made by `run.sh split.sh instrument VARIANT`)
once per LEVEL in headless Chromium for FRAMES animation frames (default 600) and saves
out/VARIANT-prof/LEVEL.prof, the input of `run.sh split.sh split`.
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac
[ "$#" -ge 2 ] || { usage >&2; exit 2; }
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
variant="$1"; shift
version=1.59.1  # the image tag and the npm package must match
exec docker run --rm --ipc=host --user 0:0 -w /tmp -e "FRAMES=${FRAMES:-600}" \
  --label org.wbniv.project=WorldFoundry-wbniv --label org.wbniv.purpose=wasm-size-profile \
  --label org.wbniv.source=scripts/wasm-size/profile.sh \
  -v "$root/build-docker/wasm-size/out:/out" -v "$root/scripts/wasm-size:/ws:ro" "mcr.microsoft.com/playwright:v$version-noble" \
  bash -c 'npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --silent "playwright@$0" >/dev/null &&
    cp /ws/profile.js . && v="$1"; shift; rc=0; for l in "$@"; do node profile.js "/out/$v-prof" /out/_data/wf_game.data "$l" "/out/$v-prof/$l.prof" || rc=1; done; exit $rc' "$version" "$variant" "$@"
