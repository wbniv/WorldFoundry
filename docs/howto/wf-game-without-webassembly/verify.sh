#!/usr/bin/env bash
# verify.sh: run the JavaScript-only build in headless Chromium (Playwright container) with the
# browser's native WebAssembly API removed. The steps are in verify.js.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: verify.sh [-h|--help] WORK [--player WEBSITE_CHECKOUT]

WORK is the directory build.py filled (WORK/site holds wf_game.{html,js,data}). Writes
WORK/standalone.png and WORK/standalone.log and prints PASS, or exits 1.

  --player DIR  run the same test inside the website's player, taken from the checkout DIR
                (public/v2/play/component); writes player.png and player.log instead
EOF
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac
log() { printf '%s wf-js verify: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >&2; }
work="$1"; shift
player=""
if [ $# -gt 0 ]; then
    [ $# -eq 2 ] && [ "$1" = --player ] || { usage >&2; exit 2; }
    player="$2/public/v2/play/component"
    [ -f "$player/manifest.json" ] || { log "no $player/manifest.json"; exit 2; }
    player="$(cd "$player" && pwd)"
fi
for f in wf_game.html wf_game.js wf_game.data; do
    [ -f "$work/site/$f" ] || { log "no $work/site/$f (run build.py first)"; exit 2; }
done
work="$(cd "$work" && pwd)"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mounts=(-v "$work/site:/site:ro" -v "$work:/out" -v "$here/verify.js:/ws/verify.js:ro")
args=(/site /out)
if [ -n "$player" ]; then
    mounts+=(-v "$player:/player:ro")
    args+=(/player)
fi
version=1.59.1  # the image tag and the npm package must match
exec docker run --rm --ipc=host --user 0:0 -w /tmp -e NPM_CONFIG_UPDATE_NOTIFIER=false \
  --label org.wbniv.project=WorldFoundry-wbniv --label org.wbniv.purpose=wasm2js-verify \
  --label org.wbniv.source=docs/howto/wf-game-without-webassembly/verify.sh \
  "${mounts[@]}" "mcr.microsoft.com/playwright:v$version-noble" \
  bash -c 'set -euo pipefail; npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --silent "playwright@$0" >/dev/null &&
    cp /ws/verify.js . && node verify.js "$@"' "$version" "${args[@]}"
