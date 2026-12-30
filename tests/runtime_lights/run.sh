#!/usr/bin/env bash
# run.sh: every runtime light on a level that is not the tourbillon. Builds tests/runtime_lights/generate.py's level in the
# Blender container, once for each kind of lamp, then checks the pictures in the linux-test one (check.py).
set -euo pipefail
case "${1:-}" in
    -h|--help) echo "Usage: tests/runtime_lights/run.sh    (needs a desktop engine at build-docker/wf-game, or RUNTIME_LIGHTS_ENGINE)"; exit 0 ;;
    --build) # inside the Blender container
        cd /src; source scripts/level-build.sh; wf_level_build_tools /src
        [ -x wftools/prep/prep ] || bash wftools/prep/build.sh >/dev/null
        RUSTFLAGS=-Awarnings cargo build -q --release --locked --manifest-path wftools/oas2oad-rs/Cargo.toml
        d=/build/runtime-lights; rm -rf "$d"; mkdir -p "$d/schema"; cp wfsource/source/oas/* "$d/schema/" 2>/dev/null || true
        cp tests/runtime_lights/tourbillonsettings.oas "$d/schema/"
        wftools/oas2oad-rs/target/release/oas2oad --types="$d/schema/types3ds.s" --objects-lc="$d/schema/objects.lc" \
            --prep=/src/wftools/prep/prep -o "$d/schema/tourbillonsettings.oad" "$d/schema/tourbillonsettings.oas"
        one() {
            local out="$d/$1/runtime_lights"; mkdir -p "$out"; ln -s "$d/schema" "$out/oas"
            sed 's/triple_axis_tourbillon/runtime_lights/' wflevels/triple_axis_tourbillon/triple_axis_tourbillon-standalone.iff.txt > "$out/runtime_lights-standalone.iff.txt"
            blender --background --factory-startup --python-exit-code 1 --python tests/runtime_lights/generate.py -- "$out" "$1"
            printf 'PAGEX=256\nPAGEY=256\nPERMPAGEX=512\nPERMPAGEY=256\nALTX=256\n' > "$out/textile.flags"
            WF_LEVEL_DIR="$out" WF_LEVEL_OUT_DIR="$d/$1" WF_OAD_DIR="$d/schema" bash wftools/wf_blender/build_level_binary.sh runtime_lights
        }
        pids=()
        for v in near sun spot strip shadow; do one "$v" > "$d/$v.log" 2>&1 & pids+=("$!:$v"); done
        for p in "${pids[@]}"; do wait "${p%%:*}" || { tail -n 15 "$d/${p#*:}.log" >&2; exit 1; }; done
        exit 0 ;;
esac
cd "$(dirname "$0")/../.."
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash tests/runtime_lights/run.sh --build
scripts/in-linux-container.sh python3 tests/runtime_lights/check.py
