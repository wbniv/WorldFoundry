#!/usr/bin/env bash
# split.sh: instrument a variant to record which functions run, or split it by such a
# profile. Runs inside the container (run.sh); uses Binaryen's wasm-split from the SDK.
set -euo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/run.sh split.sh instrument VARIANT
       scripts/wasm-size/run.sh split.sh split VARIANT NAME PROFILE...

instrument  writes out/VARIANT-prof/: the variant with an instrumented wf_game.wasm.
            Run it with scripts/wasm-size/profile.sh to get out/VARIANT-prof/LEVEL.prof.
split       merges the PROFILE files (container paths) and writes
            out/VARIANT-split-NAME/primary.wasm (the functions that ran) and secondary.wasm
            (the rest), plus .opt.wasm copies shrunk with wasm-opt -O2.
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac
[ "$#" -ge 2 ] || { usage >&2; exit 2; }
bin=/src/engine/vendor/emsdk-6.0.0/upstream/bin
o=/build/wasm-size/out
cmd="$1"; v="$2"; shift 2
case "$cmd" in
  instrument)
    mkdir -p "$o/$v-prof"
    cp "$o/$v/wf_game.js" "$o/$v/wf_game.html" "$o/$v-prof/"
    "$bin/wasm-split" --instrument -all "$o/$v/wf_game.wasm" -o "$o/$v-prof/wf_game.wasm"
    echo "instrumented: $(stat -c%s "$o/$v-prof/wf_game.wasm") bytes" ;;
  split)
    [ "$#" -ge 2 ] || { usage >&2; exit 2; }
    name="$1"; shift
    d="$o/$v-split-$name"; mkdir -p "$d"
    if [ "$#" -gt 1 ]; then "$bin/wasm-split" --merge-profiles "$@" -o "$d/merged.prof"; else cp "$1" "$d/merged.prof"; fi
    # -g keeps the name section, so analyze.sh can attribute the primary module
    "$bin/wasm-split" --split -all -g "$o/$v/wf_game.wasm" --profile="$d/merged.prof" -o1 "$d/primary.wasm" -o2 "$d/secondary.wasm" -v >"$d/split.log" 2>&1 || { tail -5 "$d/split.log"; exit 1; }
    for h in primary secondary; do "$bin/wasm-opt" -all -O2 --strip-debug "$d/$h.wasm" -o "$d/$h.opt.wasm"; done
    stat -c '%s %n' "$d"/*.wasm ;;
  *) usage >&2; exit 2 ;;
esac
