#!/usr/bin/env bash
# advent-levels.sh: update the Advent 24 Buildings levels and the Android asset bundles from their
# content-based dependencies, as scripts/clocks-levels.sh does for the clocks.
#
#   update   in the Blender container (docker/Dockerfile.blender, scripts/in-linux-container.sh):
#            the interactive level (wflevels/advent_24_buildings) and the Dream level
#            (wflevels/advent_24_buildings_screensaver), each a build node whose inputs come from
#            scripts/advent_dependencies.py; then android/screensaver/build/advent-assets/ (cd.iff,
#            menu-cd.iff, wf_args.txt), with a separate node for each output. A node whose inputs,
#            command, environment and outputs are unchanged is skipped (scripts/build_node.py).
#   pack-release  force-repack all asset bundles without rebuilding levels
#
# There is no `check` mode: Advent commits its generator outputs (.lev, .blend, actor-map.json) but not
# its engine files, so there is no committed bundle to compare. The FPS review and probe builds
# (fps_build.sh, fps_app_build.sh, probe_build.sh, atlas_probe_build.sh, texture_probe_build.sh) are
# separate and unchanged; they set ADVENT_* knobs, which this script refuses (see below).
#
# Plan: docs/plans/2026-12-01-advent-24-buildings.md. How-to: docs/howto/rebuild-aquarium-and-clocks.md.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: scripts/advent-levels.sh [-h|--help] update|pack-release

  update        build the changed Advent levels and repack the Android asset bundles in the Blender
                container, using content-based build nodes in build-docker/build-nodes/ (task advent-update)
  pack-release  force-repack android/screensaver/build/advent-assets/ from the current standalone
                levels (needs wftools/cdpack-rs/target/release/cdpack)

The ADVENT_* generator knobs (ADVENT_SHOW_FPS, ADVENT_TEXTURE_PROBE and so on) build differently named
probe and review levels, so update stops if any is set; use the matching fps_build.sh or probe script.

Environment: those of scripts/in-linux-container.sh (WF_BLENDER_DOCKERFILE=Dockerfile.blender.public
where the lab registry is unreachable).
EOF
}

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) advent-levels: $*" >&2; }

step() {
    local logf="$root/build-docker/advent-levels.log"
    "$@" >>"$logf" 2>&1 || {
        local rc=$?
        if [[ "$rc" == 75 ]]; then
            log "level needs additional schema inputs"
        else
            tail -30 "$logf" >&2
            log "FAILED ($rc): $*"
        fi
        return "$rc"
    }
}

refuse_probe_knobs() {
    local name found=()
    while IFS= read -r name; do
        case "$name" in ADVENT_*) found+=("$name") ;; esac
    done < <(compgen -e)
    if [ "${#found[@]}" -gt 0 ]; then
        log "refusing to update with ${found[*]} set: those knobs build differently named review levels; unset them or use the matching build script"
        return 1
    fi
}

pack_release() {
    cd "$root"
    local out=android/screensaver/build/advent-assets
    local cdpack=wftools/cdpack-rs/target/release/cdpack
    [ -x "$cdpack" ] || { log "missing $cdpack; run cargo build --release in wftools/cdpack-rs"; return 1; }
    mkdir -p "$out"
    # Only the room slot: the perm page and the page-edge ceiling take the engine defaults (8192), which the
    # one-room level's cooked perm page (2048 x 1920 since b7ebf8f5d) needs; a 1024 x 1024 perm limit aborts
    # the app at load (docs/plans/2026-12-04-single-room-levels-use-perm-vram.md, "Defaults change").
    printf '%s\n' '--vram-slot-width=2048' '--vram-slot-height=2048' > "$out/wf_args.txt"
    "$cdpack" wfsource/source/game/shell.fth wflevels/advent_24_buildings_screensaver-standalone.iff -o "$out/cd.iff"
    "$cdpack" wfsource/source/game/shell-menu.fth --manifest wflevels/advent-menu.manifest -o "$out/menu-cd.iff"
}

update_in_container() {
    cd "$root"
    mkdir -p build-docker; : > build-docker/advent-levels.log
    # shellcheck source=scripts/level-build.sh
    source scripts/level-build.sh
    log "tools (cargo, $(cargo --version | cut -d' ' -f2)); $(blender --version | head -1)"
    step wf_level_build_tools "$root"
    step cargo build -q --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml
    step cargo build -q --release --locked --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog
    export WF_BUILD_BLENDER_VERSION
    WF_BUILD_BLENDER_VERSION="$(blender --version)"

    local common=(--input scripts/level-build.sh --input wftools/wf_blender
        --input wftools/iffcomp-rs/target/release/iffcomp
        --input wftools/levcomp-rs/target/release/levcomp
        --input wftools/textile-rs/target/release/textile
        --input wftools/wf_attr_edit/target/release/catalog
        --input wftools/wf_oad/tests/fixtures
        --input docker/Dockerfile.blender)
    local mode name path discovered
    for mode in app dream; do
        local inputs=("${common[@]}") outputs=()
        discovered="$(python3 scripts/advent_dependencies.py inputs "$mode")" || return
        while IFS= read -r path; do [[ -z "$path" ]] || inputs+=(--input "$path"); done <<< "$discovered"
        discovered="$(python3 scripts/advent_dependencies.py outputs "$mode")" || return
        while IFS= read -r path; do [[ -z "$path" ]] || outputs+=(--output "$path"); done <<< "$discovered"
        case "$mode" in app) name=advent_24_buildings ;; dream) name=advent_24_buildings_screensaver ;; esac
        log "$name"
        step python3 scripts/build_node.py --state "build-docker/build-nodes/advent-$mode.json" \
            "${inputs[@]}" --env WF_BUILD_BLENDER_VERSION --env WF_LEVCOMP_ARGS --env-prefix ADVENT_ \
            --schema-level "wflevels/$name/$name.lev" --artifact-level "wflevels/$name/$name.lev" --trace-schemas \
            --exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' --exclude '*.log.htm' \
            "${outputs[@]}" -- bash "wflevels/$name/build.sh"
    done

    log "asset bundles: android/screensaver/build/advent-assets"
    local out=android/screensaver/build/advent-assets
    local cdpack=wftools/cdpack-rs/target/release/cdpack
    mkdir -p "$out"
    step python3 scripts/build_node.py --state build-docker/build-nodes/advent-dream-bundle.json \
        --input "$cdpack" --input wfsource/source/game/shell.fth --input wfsource/source/game/ui-font.wfga \
        --input wflevels/advent_24_buildings_screensaver-standalone.iff \
        --output "$out/cd.iff" -- "$cdpack" wfsource/source/game/shell.fth \
        wflevels/advent_24_buildings_screensaver-standalone.iff -o "$out/cd.iff"
    local bundle_inputs=(--input "$cdpack" --input wfsource/source/game/shell-menu.fth
        --input wfsource/source/game/ui-font.wfga --input wflevels/advent-menu.manifest)
    local id
    for id in $(python3 -c 'import sys; sys.path.insert(0, "scripts"); import level_manifest; print(" ".join(level_manifest.read("wflevels/advent-menu.manifest").ids))'); do
        bundle_inputs+=(--input "wflevels/$id-standalone.iff")
    done
    step python3 scripts/build_node.py --state build-docker/build-nodes/advent-menu-bundle.json \
        "${bundle_inputs[@]}" --output "$out/menu-cd.iff" -- \
        "$cdpack" wfsource/source/game/shell-menu.fth --manifest wflevels/advent-menu.manifest -o "$out/menu-cd.iff"
    step python3 scripts/build_node.py --state build-docker/build-nodes/advent-args.json \
        --output "$out/wf_args.txt" -- python3 -c \
        'from pathlib import Path; Path("android/screensaver/build/advent-assets/wf_args.txt").write_text("--vram-slot-width=2048\n--vram-slot-height=2048\n")'
    log "done"
}

update() {
    refuse_probe_knobs
    if [ -n "${WF_IN_CONTAINER:-}" ]; then
        update_in_container
        return
    fi
    if [[ "${WF_SCHEMA_VIEW_ACTIVE:-}" != 1 ]]; then
        WF_SCHEMA_PROFILE=advent exec bash "$root/scripts/run-with-schema-view.sh" bash "$root/scripts/advent-levels.sh" update
    fi
    WF_CONTAINER_IMAGE=blender WF_CONTAINER_NETWORK=host WF_CONTAINER_ENV="CARGO_HOME=/build/cargo-home" \
        "$root/scripts/in-linux-container.sh" bash scripts/advent-levels.sh update
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    update) [ $# -eq 1 ] || { usage >&2; exit 2; }; update ;;
    pack-release) [ $# -eq 1 ] || { usage >&2; exit 2; }; pack_release ;;
    *) usage >&2; exit 2 ;;
esac
