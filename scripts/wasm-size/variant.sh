#!/usr/bin/env bash
# variant.sh: configure and build one web variant of wf_game. Runs inside the container (run.sh).
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/run.sh variant.sh TREE VARIANT [cmake -D arguments...]

Configures /build/wasm-size/tree/TREE (CMake Release, Ninja, Emscripten) with the given
arguments, builds wf_game, and copies wf_game.{wasm,js,html} to /build/wasm-size/out/VARIANT/.
A variant that changes only link options reuses a TREE: only the link reruns. CMake keeps
cache values between runs of a TREE, so name every WF_* option a variant depends on.

  run.sh variant.sh o3 baseline
  run.sh variant.sh o3 names -DWF_WEB_EXTRA_LINK=--profiling-funcs
  run.sh variant.sh oz oz '-DWF_REL_OPT=-Oz;-flto' '-DWF_JOLT_OPT=-Oz;-flto' '-DWF_WEB_LINK_OPT=-Oz;-flto'
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac
[ "$#" -ge 2 ] || { usage >&2; exit 2; }
tree="$1"; variant="$2"; shift 2

set +u   # emsdk_env.sh reads variables that may be unset
# shellcheck disable=SC1091
. "$EMSDK/emsdk_env.sh" >/dev/null 2>&1   # the image's Emscripten 6.0.0 (docker/Dockerfile.linux-test)
set -u
export EM_CACHE=/build/emcache          # after emsdk_env.sh, which clears it
b=/build/wasm-size/tree/$tree; o=/build/wasm-size/out/$variant
mkdir -p "$b" "$o" /build/wasm-size/out/_data
ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
echo "$(ts) configure $tree/$variant: $*"
emcmake cmake -S /src -B "$b" -G Ninja -DCMAKE_BUILD_TYPE=Release "$@" >"$o/configure.log" 2>&1 || { tail -30 "$o/configure.log"; exit 1; }
echo "$(ts) build"
cmake --build "$b" --target wf_game >"$o/build.log" 2>&1 || { grep -v 'Building C' "$o/build.log" | tail -40; exit 1; }
cp "$b"/wf_game.wasm "$b"/wf_game.js "$b"/wf_game.html "$o"/
# the preloaded levels are the same for every variant: one copy serves the browser runs
[ -f /build/wasm-size/out/_data/wf_game.data ] || cp "$b/wf_game.data" /build/wasm-size/out/_data/
printf '%s\n' "$*" >"$o/cmake-args.txt"
echo "$(ts) done $variant: $(stat -c%s "$o/wf_game.wasm") wasm, $(stat -c%s "$o/wf_game.js") js"
