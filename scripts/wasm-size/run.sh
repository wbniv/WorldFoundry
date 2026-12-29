#!/usr/bin/env bash
# run.sh: run one of the container-side wasm-size scripts in the linux-test image.
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/run.sh [-h|--help] SCRIPT [ARGS...]

Runs scripts/wasm-size/SCRIPT (variant.sh, matrix.sh, analyze.sh or split.sh) inside the
linux-test container, with the repository at /src and build-docker/ at /build. Results go
to build-docker/wasm-size/ (trees in tree/, each variant's three files in out/).

The image carries Emscripten 6.0.0 (/opt/emsdk) and Rust 1.85.1 with the
wasm32-unknown-emscripten target (docker/Dockerfile.linux-test), so nothing of the host's is
mounted. The Emscripten cache is build-docker/emcache.

Report: docs/investigations/2026-12-29-webassembly-engine-size.md
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
script="$1"; shift
[ -f "$root/scripts/wasm-size/$script" ] || { echo "run.sh: no scripts/wasm-size/$script" >&2; exit 2; }
exec "$root/scripts/in-linux-container.sh" "/src/scripts/wasm-size/$script" "$@"
