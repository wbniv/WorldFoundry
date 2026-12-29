#!/usr/bin/env bash
# run.sh: run one of the container-side wasm-size scripts in the linux-test image.
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/run.sh [-h|--help] SCRIPT [ARGS...]

Runs scripts/wasm-size/SCRIPT (variant.sh, matrix.sh, analyze.sh or split.sh) inside the
linux-test container, with the repository at /src and build-docker/ at /build. Results go
to build-docker/wasm-size/ (trees in tree/, each variant's three files in out/).

The Emscripten SDK and a Rust toolchain that has the wasm32-unknown-emscripten target are
mounted read-only, because the linux-test image has neither:
  WF_EMSDK            the SDK directory (default: engine/vendor/emsdk-6.0.0 of this checkout,
                      else of the main checkout; `task setup-emsdk` installs it)
  WF_RUST_TOOLCHAIN   a rustup toolchain directory (default:
                      ~/.rustup/toolchains/1.97.1-x86_64-unknown-linux-gnu)
The Emscripten cache is private (build-docker/emcache), so the SDK's own cache is untouched.

Report: docs/investigations/2026-12-29-webassembly-engine-size.md
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
main="$(cd "$(git -C "$root" rev-parse --git-common-dir)/.." && pwd)"
emsdk="${WF_EMSDK:-}"
if [ -z "$emsdk" ]; then
    for candidate in "$root/engine/vendor/emsdk-6.0.0" "$main/engine/vendor/emsdk-6.0.0"; do
        [ -f "$candidate/emsdk_env.sh" ] && { emsdk="$candidate"; break; }
    done
fi
[ -n "$emsdk" ] && [ -f "$emsdk/emsdk_env.sh" ] || { echo "run.sh: no Emscripten SDK found (task setup-emsdk, or set WF_EMSDK)" >&2; exit 1; }
rust="${WF_RUST_TOOLCHAIN:-$HOME/.rustup/toolchains/1.97.1-x86_64-unknown-linux-gnu}"
[ -d "$rust/lib/rustlib/wasm32-unknown-emscripten" ] || { echo "run.sh: $rust has no wasm32-unknown-emscripten target (set WF_RUST_TOOLCHAIN)" >&2; exit 1; }

export WF_CONTAINER_MOUNTS="$emsdk:/src/engine/vendor/emsdk-6.0.0:ro $rust:/opt/rust:ro"
script="$1"; shift
[ -f "$root/scripts/wasm-size/$script" ] || { echo "run.sh: no scripts/wasm-size/$script" >&2; exit 2; }
exec "$root/scripts/in-linux-container.sh" "/src/scripts/wasm-size/$script" "$@"
