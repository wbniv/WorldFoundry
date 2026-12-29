#!/usr/bin/env bash
# matrix.sh: the variants measured in docs/investigations/2026-12-29-webassembly-engine-size.md.
# Runs inside the container (run.sh).
set -uo pipefail

usage() {
    cat <<'U'
Usage: scripts/wasm-size/run.sh matrix.sh GROUP...

Builds the named groups of variants, one after another (a failed variant does not stop
the rest). Each new tree recompiles everything, about 15 minutes on eight idle cores.

  link      tree o3: baseline, names (+ link map), link-oz, link-os, closure, js-trim, emmalloc
  flags     jolt-lto (tree o3), then os and oz (their own trees)
  features  tree o3: f-joltmin (+names), f-noneural, f-kinds-clocks, f-kinds-webdemo,
            f-legacy-physics
  stack     trees oz and os: general (+names) and webdemo, the smallest builds
U
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac

V=/src/scripts/wasm-size/variant.sh
K=/src/scripts/wasm-size/kinds
JS='--closure;1;-sENVIRONMENT=web;-sTEXTDECODER=2;-sMALLOC=emmalloc;-sGL_TRACK_ERRORS=0;-sGL_SUPPORT_AUTOMATIC_ENABLE_EXTENSIONS=0;-sGL_EXTENSIONS_IN_PREFIXED_FORMAT=0'
# every option a variant depends on, at its default
OFF=(-DWF_JOLT_MINIMAL_TYPES=OFF -DWF_NEURAL_FORTH=ON -DWF_LEVEL_SET_KINDS= -DWF_PHYSICS_ENGINE=jolt)
O3=(-DWF_REL_OPT='-O3;-flto=thin' -DWF_JOLT_OPT=-O2 -DWF_WEB_LINK_OPT='-O3;-flto=thin')
O3J=(-DWF_REL_OPT='-O3;-flto=thin' -DWF_JOLT_OPT='-O2;-flto=thin' -DWF_WEB_LINK_OPT='-O3;-flto=thin')

for group in "$@"; do
  case "$group" in
    link)
      $V o3 baseline "${O3[@]}" "${OFF[@]}" -DWF_WEB_EXTRA_LINK=
      $V o3 names    "${O3[@]}" "${OFF[@]}" -DWF_WEB_EXTRA_LINK='--profiling-funcs;-Wl,--Map=/build/wasm-size/out/names/wf_game.map'
      $V o3 link-oz  -DWF_REL_OPT='-O3;-flto=thin' -DWF_JOLT_OPT=-O2 -DWF_WEB_LINK_OPT='-Oz;-flto=thin' "${OFF[@]}" -DWF_WEB_EXTRA_LINK=
      $V o3 link-os  -DWF_REL_OPT='-O3;-flto=thin' -DWF_JOLT_OPT=-O2 -DWF_WEB_LINK_OPT='-Os;-flto=thin' "${OFF[@]}" -DWF_WEB_EXTRA_LINK=
      $V o3 closure  "${O3[@]}" "${OFF[@]}" -DWF_WEB_EXTRA_LINK='--closure;1'
      $V o3 js-trim  "${O3[@]}" "${OFF[@]}" -DWF_WEB_EXTRA_LINK="$JS"
      $V o3 emmalloc "${O3[@]}" "${OFF[@]}" -DWF_WEB_EXTRA_LINK='-sMALLOC=emmalloc' ;;
    flags)
      $V o3 jolt-lto "${O3J[@]}" "${OFF[@]}" -DWF_WEB_EXTRA_LINK=
      $V os os -DWF_REL_OPT='-Os;-flto' -DWF_JOLT_OPT='-Os;-flto' -DWF_WEB_LINK_OPT='-Os;-flto' "${OFF[@]}" -DWF_WEB_EXTRA_LINK=
      $V oz oz -DWF_REL_OPT='-Oz;-flto' -DWF_JOLT_OPT='-Oz;-flto' -DWF_WEB_LINK_OPT='-Oz;-flto' "${OFF[@]}" -DWF_WEB_EXTRA_LINK= ;;
    features)
      $V o3 f-joltmin        "${O3J[@]}" -DWF_WEB_EXTRA_LINK=                  -DWF_JOLT_MINIMAL_TYPES=ON  -DWF_NEURAL_FORTH=ON  -DWF_LEVEL_SET_KINDS= -DWF_PHYSICS_ENGINE=jolt
      $V o3 f-joltmin-names  "${O3J[@]}" -DWF_WEB_EXTRA_LINK=--profiling-funcs -DWF_JOLT_MINIMAL_TYPES=ON  -DWF_NEURAL_FORTH=ON  -DWF_LEVEL_SET_KINDS= -DWF_PHYSICS_ENGINE=jolt
      $V o3 f-noneural       "${O3J[@]}" -DWF_WEB_EXTRA_LINK=                  -DWF_JOLT_MINIMAL_TYPES=OFF -DWF_NEURAL_FORTH=OFF -DWF_LEVEL_SET_KINDS= -DWF_PHYSICS_ENGINE=jolt
      $V o3 f-kinds-clocks   "${O3J[@]}" -DWF_WEB_EXTRA_LINK=                  -DWF_JOLT_MINIMAL_TYPES=OFF -DWF_NEURAL_FORTH=ON  -DWF_LEVEL_SET_KINDS=$K/kinds-clocks.txt  -DWF_PHYSICS_ENGINE=jolt
      $V o3 f-kinds-webdemo  "${O3J[@]}" -DWF_WEB_EXTRA_LINK=                  -DWF_JOLT_MINIMAL_TYPES=OFF -DWF_NEURAL_FORTH=ON  -DWF_LEVEL_SET_KINDS=$K/kinds-webdemo.txt -DWF_PHYSICS_ENGINE=jolt
      $V o3 f-legacy-physics "${O3J[@]}" -DWF_WEB_EXTRA_LINK=                  -DWF_JOLT_MINIMAL_TYPES=OFF -DWF_NEURAL_FORTH=ON  -DWF_LEVEL_SET_KINDS= -DWF_PHYSICS_ENGINE=legacy ;;
    stack)
      for t in oz os; do
        F=(-DWF_REL_OPT="-O${t#o};-flto" -DWF_JOLT_OPT="-O${t#o};-flto" -DWF_WEB_LINK_OPT="-O${t#o};-flto" -DWF_PHYSICS_ENGINE=jolt)
        $V $t $t-general       "${F[@]}" -DWF_WEB_EXTRA_LINK="$JS" -DWF_JOLT_MINIMAL_TYPES=ON -DWF_NEURAL_FORTH=ON  -DWF_LEVEL_SET_KINDS=
        $V $t $t-general-names "${F[@]}" -DWF_WEB_EXTRA_LINK='--profiling-funcs;-sMALLOC=emmalloc' -DWF_JOLT_MINIMAL_TYPES=ON -DWF_NEURAL_FORTH=ON -DWF_LEVEL_SET_KINDS=
        $V $t $t-webdemo       "${F[@]}" -DWF_WEB_EXTRA_LINK="$JS" -DWF_JOLT_MINIMAL_TYPES=ON -DWF_NEURAL_FORTH=OFF -DWF_LEVEL_SET_KINDS=$K/kinds-webdemo.txt
      done ;;
    *) echo "matrix.sh: unknown group '$group'" >&2; usage >&2; exit 2 ;;
  esac
done
echo "matrix finished: $*"
