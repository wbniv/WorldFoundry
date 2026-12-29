#!/usr/bin/env bash
# build-web-container.sh: build the browser engine (wf_game.html/.js/.wasm/.data) INSIDE the
# Linux test container, with the image's own Emscripten and Rust, so the result does not depend
# on what a developer's host has installed. `task build-web` runs it:
#
#   scripts/in-linux-container.sh scripts/build-web-container.sh
#   -> build-web/wf_game.{html,js,wasm,data} and build-web/wf-build-stamp.json
#
# Then it runs the release gate's static checks on the engine it built, and fails if one fails.
# Plan: docs/plans/2026-12-29-release-gate.md (finding 2).
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/build-web-container.sh [-h|--help] [--tree DIR] [--out DIR] [--no-gate] [-- CMAKE_ARGS...]

Inside the Linux test container (repo at /src, build-docker/ at /build): configure CMake with
Emscripten 6.0.0 (/opt/emsdk) in Release, build wf_game, copy the four files a web page needs
to the output directory and write wf-build-stamp.json beside them (image, compiler versions,
the wasm's SHA-256). Incremental on reruns. Last, run
`scripts/release-gate.py binary OUT/wf_game.wasm`.

  --tree DIR   CMake build tree (default /build/web-tree, build-docker/web-tree on the host)
  --out DIR    where the files go (default /src/build-web)
  --no-gate    build only: for experiments that are not release builds, such as the size
               variants of scripts/wasm-size/
  CMAKE_ARGS   extra configure flags
EOF2
}
tree=/build/web-tree out=/src/build-web gate=1 cmake_args=()
while [ $# -gt 0 ]; do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --tree) [ $# -ge 2 ] || { usage >&2; exit 2; }; tree="$2"; shift 2 ;;
        --out) [ $# -ge 2 ] || { usage >&2; exit 2; }; out="$2"; shift 2 ;;
        --no-gate) gate=0; shift ;;
        --) shift; cmake_args=("$@"); break ;;
        *) usage >&2; exit 2 ;;
    esac
done
if [ ! -d /src/engine ] || [ ! -f "${EMSDK:-/nonexistent}/emsdk_env.sh" ]; then
    echo "build-web-container: run inside the container: scripts/in-linux-container.sh scripts/build-web-container.sh" >&2
    echo "build-web-container: (no /src/engine, or no Emscripten at \$EMSDK; an image from before 2026-12-29 needs \`task linux-test-image\`)" >&2
    exit 2
fi
log() { printf '%s build-web: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }

# Jolt ships as a tarball (what `task vendor-unpack` does).
if [ ! -d /src/engine/vendor/jolt-physics-5.5.0 ]; then
    tar -xzf /src/engine/vendor/jolt-physics-5.5.0.tar.gz -C /src/engine/vendor
    extracted="$(find /src/engine/vendor -maxdepth 1 -type d -name 'jrouwe-JoltPhysics-*' | head -n 1)"
    mv "$extracted" /src/engine/vendor/jolt-physics-5.5.0
fi

set +u   # emsdk_env.sh reads variables that may be unset
# shellcheck disable=SC1091
. "$EMSDK/emsdk_env.sh" >/dev/null 2>&1
set -u
# After emsdk_env.sh, which clears it. The SDK's own cache is read-only for the build's user.
export EM_CACHE=/build/emcache
mkdir -p "$tree" "$out" "$EM_CACHE"

log "configure (emcc $(emcc -dumpversion), rustc $(rustc --version | cut -d' ' -f2))"
emcmake cmake -S /src -B "$tree" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    ${cmake_args[@]+"${cmake_args[@]}"} >"$tree/configure.log" 2>&1 || { tail -30 "$tree/configure.log" >&2; exit 1; }
log "build"
if ! cmake --build "$tree" --target wf_game >"$tree/build.log" 2>&1; then
    grep -m1 -A25 '^FAILED' "$tree/build.log" >&2 || tail -30 "$tree/build.log" >&2
    exit 1
fi
cp "$tree"/wf_game.html "$tree"/wf_game.js "$tree"/wf_game.wasm "$tree"/wf_game.data "$out"/

container=false
if [ -e /.dockerenv ] || [ -e /run/.containerenv ]; then container=true; fi
python3 - "$out" "$container" "$(emcc -dumpversion)" "$(rustc --version | cut -d' ' -f2)" "${cmake_args[*]-}" <<'PY'
import hashlib, json, sys, time
from pathlib import Path
out, container, emcc, rustc, cmake_args = sys.argv[1:6]
wasm = (Path(out) / "wf_game.wasm").read_bytes()
stamp = {
    "container": container == "true",
    "image": "wf-linux-test:local (docker/Dockerfile.linux-test)",
    "emcc": emcc,
    "rustc": rustc,
    "cmake_args": cmake_args,
    "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "wasm_bytes": len(wasm),
    "wasm_sha256": hashlib.sha256(wasm).hexdigest(),
}
(Path(out) / "wf-build-stamp.json").write_text(json.dumps(stamp, indent=2) + "\n")
PY
log "done: $(stat -c %s "$out/wf_game.wasm") bytes of wasm, $(stat -c %s "$out/wf_game.js") of JavaScript in $out"

if [ "$gate" = 1 ]; then
    python3 /src/scripts/release-gate.py binary "$out/wf_game.wasm"
fi
