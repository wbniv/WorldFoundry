#!/usr/bin/env bash
# build-web-edit-container.sh: build the browser editor (wf-edit.html/.js/.wasm/.data) INSIDE the
# Linux test container, with the image's own Emscripten and Rust, so the result does not depend
# on what a developer's host has installed. `task build-web-edit` runs it:
#
#   scripts/in-linux-container.sh scripts/build-web-edit-container.sh
#     -> build-web-edit/wf-edit.{html,js,wasm,data}
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: scripts/build-web-edit-container.sh [-h|--help] [--tree DIR] [--out DIR] [-- CMAKE_ARGS...]

Inside the Linux test container (repo at /src, build-docker/ at /build): apply the yrs emscripten
patch to the wftools/y-crdt submodule (idempotent), build the native levtree that pre-parses the
demo level, configure CMake with Emscripten 6.0.0 (/opt/emsdk) in Release with
WF_ENABLE_WEB_EDITOR=ON, build wf_edit_web and copy the four files its page needs to the output
directory. Incremental on reruns. Cargo downloads crates on the first run (/build/cargo-home).

  --tree DIR   CMake build tree (default /build/web-edit-tree, build-docker/web-edit-tree on the host)
  --out DIR    where the files go (default /src/build-web-edit, served by `task serve-web-edit`)
  CMAKE_ARGS   extra configure flags
EOF
}
tree=/build/web-edit-tree out=/src/build-web-edit cmake_args=()
while [ $# -gt 0 ]; do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --tree) [ $# -ge 2 ] || { usage >&2; exit 2; }; tree="$2"; shift 2 ;;
        --out) [ $# -ge 2 ] || { usage >&2; exit 2; }; out="$2"; shift 2 ;;
        --) shift; cmake_args=("$@"); break ;;
        *) usage >&2; exit 2 ;;
    esac
done
log() { printf '%s build-web-edit: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
fail() { log "$*" >&2; exit 1; }
if [ ! -d /src/engine ] || [ ! -f "${EMSDK:-/nonexistent}/emsdk_env.sh" ]; then
    log "run inside the container: scripts/in-linux-container.sh scripts/build-web-edit-container.sh" >&2
    log "(no /src/engine, or no Emscripten at \$EMSDK; an image from before 2026-12-29 needs \`task linux-test-image\`)" >&2
    exit 2
fi

for need in cmake/Corrosion/CMakeLists.txt wftools/y-crdt/yffi/Cargo.toml third_party/imgui/imgui.cpp; do
    [ -f "/src/$need" ] || fail "missing $need: run \`task vendor-unpack\` (submodules)"
done
# The page preloads these; in a sparse checkout the level directory has to be added.
for need in wflevels/snowgoons-blender/snowgoons-blender.lev wflevels/snowgoons-standalone.iff \
            wfsource/source/game/ui-font.wfga docs/patches/yrs-0.26-undo-options-default-emscripten.patch; do
    [ -f "/src/$need" ] || fail "missing $need"
done

# Jolt ships as a tarball (what `task vendor-unpack` does).
if [ ! -d /src/engine/vendor/jolt-physics-5.5.0 ]; then
    tar -xzf /src/engine/vendor/jolt-physics-5.5.0.tar.gz -C /src/engine/vendor
    extracted="$(find /src/engine/vendor -maxdepth 1 -type d -name 'jrouwe-JoltPhysics-*' | head -n 1)"
    mv "$extracted" /src/engine/vendor/jolt-physics-5.5.0
fi

# yrs leaves emscripten without Options::default(), which yffi's undo manager needs (the patch's
# header says why). GIT_DIR=/dev/null makes `git apply` treat the submodule as plain files: its
# .git names a directory outside the /src mount.
yrs_patch=/src/docs/patches/yrs-0.26-undo-options-default-emscripten.patch
yrs_apply() { (cd /src/wftools/y-crdt && GIT_DIR=/dev/null git apply "$@" "$yrs_patch"); }
if yrs_apply --reverse --check >/dev/null 2>&1; then
    log "yrs emscripten patch already applied"
elif yrs_apply --check; then
    yrs_apply
    log "applied the yrs emscripten patch"
else
    fail "the yrs patch neither applies nor is applied: wftools/y-crdt has drifted from yrs 0.26"
fi

set +u   # emsdk_env.sh reads variables that may be unset
# shellcheck disable=SC1091
. "$EMSDK/emsdk_env.sh" >/dev/null 2>&1
set -u
# After emsdk_env.sh, which clears it. The SDK's own cache is read-only for the build's user.
export EM_CACHE=/build/emcache
export CARGO_HOME=/build/cargo-home   # keeps the downloaded crates between runs
levtree=/build/web-edit-levtree
mkdir -p "$tree" "$out" "$EM_CACHE" "$CARGO_HOME"

# The header generator runs wftools/prep/prep from the source tree and builds it when absent. One
# built on the host against a newer glibc does not start here.
prep=/src/wftools/prep/prep
if [ -x "$prep" ] && ldd "$prep" 2>&1 | grep -q 'not found'; then
    log "rebuilding wftools/prep/prep: the one there does not run in this image"
    bash /src/wftools/prep/build.sh
fi

# CMake runs the native levtree at configure time to turn the demo .lev into JSON (wasm has no popen).
log "native levtree"
cargo build --quiet --release --locked --manifest-path /src/wftools/levtree-rs/Cargo.toml --target-dir "$levtree"

log "configure (emcc $(emcc -dumpversion), rustc $(rustc --version | cut -d' ' -f2))"
emcmake cmake -S /src -B "$tree" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DWF_ENABLE_WEB_EDITOR=ON -DRust_CARGO_TARGET=wasm32-unknown-emscripten \
    -DWF_LEVTREE_TARGET_DIR="$levtree" \
    ${cmake_args[@]+"${cmake_args[@]}"} >"$tree/configure.log" 2>&1 || { tail -30 "$tree/configure.log" >&2; exit 1; }
# CMake only warns when the pre-parse fails, and the page would then show an empty Outliner.
[ -s "$tree/snowgoons-blender.lev.json" ] && ! grep -q 'web Outliner will be empty' "$tree/configure.log" \
    || fail "levtree did not pre-parse the demo level (see $tree/configure.log)"
log "build"
if ! cmake --build "$tree" --target wf_edit_web >"$tree/build.log" 2>&1; then
    grep -m1 -A25 '^FAILED' "$tree/build.log" >&2 || tail -30 "$tree/build.log" >&2
    exit 1
fi
cp "$tree"/wf-edit.html "$tree"/wf-edit.js "$tree"/wf-edit.wasm "$tree"/wf-edit.data "$out"/
log "done: $(stat -c %s "$out/wf-edit.wasm") bytes of wasm, $(stat -c %s "$out/wf-edit.js") of JavaScript in $out"
