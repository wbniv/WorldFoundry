#!/usr/bin/env bash
# analyze.sh: attribute a variant's wasm to objects and libraries. Runs inside the container (run.sh).
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/run.sh analyze.sh TREE VARIANT

Runs scripts/wasm-size-breakdown.py on /build/wasm-size/out/VARIANT/wf_game.wasm, which must
have been linked with --profiling-funcs, against the objects of tree/TREE and the Emscripten
system libraries. A wf_game.map beside it (-Wl,--Map=...) attributes the data section too.
Prints the report and writes out/VARIANT/breakdown.json.
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac
[ "$#" -eq 2 ] || { usage >&2; exit 2; }
tree="$1"; variant="$2"
bin=/src/engine/vendor/emsdk-6.0.0/upstream/bin
map=()
[ -f "/build/wasm-size/out/$variant/wf_game.map" ] && map=(--map "/build/wasm-size/out/$variant/wf_game.map")
python3 /src/scripts/wasm-size-breakdown.py "/build/wasm-size/out/$variant/wf_game.wasm" \
  --objects "/build/wasm-size/tree/$tree/CMakeFiles" --objects "/build/wasm-size/tree/$tree/runtime-properties" \
  --libs /build/emcache/sysroot/lib/wasm32-emscripten "${map[@]}" \
  --nm "$bin/llvm-nm" --json "/build/wasm-size/out/$variant/breakdown.json" --top 40
