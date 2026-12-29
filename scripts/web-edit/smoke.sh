#!/usr/bin/env bash
# smoke.sh: prove the built browser editor runs, in headless Chromium (Playwright container).
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: scripts/web-edit/smoke.sh [-h|--help] [DIR]

Serves the editor build in DIR (default build-web-edit/, from `task build-web-edit`), opens
wf-edit.html in headless Chromium with WebGL 2 on SwiftShader, waits until the editor reports a
live level in its document and engine, lets FRAMES more animation frames pass (default 120), and
saves DIR/wf-edit-smoke.png and every console line to DIR/wf-edit-smoke.log. Then exports the
level with Ctrl+S. Prints one JSON line; exits 1 if the editor threw, aborted, loaded no actors,
drew a blank page or exported nothing.
EOF
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac
log() { printf '%s web-edit smoke: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >&2; }
[ $# -le 1 ] || { usage >&2; exit 2; }
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
dir="${1:-$root/build-web-edit}"
for f in wf-edit.html wf-edit.js wf-edit.wasm wf-edit.data; do
    [ -f "$dir/$f" ] || { log "no $f in $dir (run \`task build-web-edit\`)"; exit 2; }
done
site="$(cd "$dir" && pwd)"
version=1.59.1  # the image tag and the npm package must match
exec docker run --rm --ipc=host --user 0:0 -w /tmp -e NPM_CONFIG_UPDATE_NOTIFIER=false -e "FRAMES=${FRAMES:-120}" \
  --label org.wbniv.project=WorldFoundry-wbniv --label org.wbniv.purpose=web-edit-smoke \
  --label org.wbniv.source=scripts/web-edit/smoke.sh \
  -v "$site:/site" -v "$root/scripts/web-edit:/ws:ro" "mcr.microsoft.com/playwright:v$version-noble" \
  bash -c 'set -euo pipefail; npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --silent "playwright@$0" >/dev/null &&
    cp /ws/smoke.js . && node smoke.js /site' "$version"
