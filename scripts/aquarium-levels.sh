#!/usr/bin/env bash
# aquarium-levels.sh: regenerate the committed Aquarium level outputs, or check that
# they are fresh. One recipe for both: `check` runs `regenerate` on a clean copy of
# the committed inputs and compares every tracked file with the commit.
#
#   regenerate  in the Blender container (docker/Dockerfile.blender, scripts/in-linux-container.sh):
#               the tanks of wflevels/aquarium-menu.manifest, then wflevels/aquarium-cd.iff and wflevels/aquarium-menu-cd.iff
#               with cdpack. It writes tracked level files and local bundles in this tree.
#   check       git archive of REF's inputs into a scratch directory, `regenerate` there,
#               then scripts/level-outputs-compare.py: exits 1 with the list of stale
#               tracked files and the command that regenerates them.
#
# Why: a level's committed .lvl/.iff/actor-map.json silently went stale when an input
# changed (exporter, schema, generator, Forth script) and nobody rebuilt it.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: scripts/aquarium-levels.sh [-h|--help] regenerate|update [TANK]
       scripts/aquarium-levels.sh [-h|--help] check [--ref REF] [--keep]

  regenerate    rebuild the Aquarium tanks and both aquarium bundles in the
                Blender container and write tracked levels and local bundles here
                (task aquarium-regenerate); commit changed levels
  update        rebuild changed tanks and bundles using content-based build nodes
                optionally update one named tank without packing bundles
  check         rebuild REF's committed inputs (default HEAD) in a scratch copy under
                build-docker/level-check/ and compare every tracked file with REF;
                exit 1 and list the stale files (task aquarium-check)
    --ref REF   the commit to check (default HEAD)
    --keep      keep the scratch copy (default: removed when the check ends)

Generator knobs (TANK_*, AQUARIUM_*, ...) are not forwarded by default. Set
WF_AQUARIUM_FORWARD_OPTIONS=1 for an explicitly requested variant. Environment:
those of scripts/in-linux-container.sh
(WF_BLENDER_DOCKERFILE=Dockerfile.blender.public where the lab registry is unreachable).
EOF
}

# The committed inputs a rebuild reads (git pathspecs); check archives exactly these.
INPUTS=(wftools wfsource/source scripts docker wflevels/snowgoons-blender wflevels/discus_asset
        wflevels/crabs wflevels/crabs-standalone.iff wflevels/scatter.py
        android/screensaver/art-src/seahorse-grid-frame.png
        wflevels/seahorse_grid wflevels/seahorse_grid-standalone.iff
        wflevels/aquarium-menu.manifest ':(glob)wflevels/aquarium*/**' ':(glob)wflevels/aquarium*.iff')
REGENERATE_CMD="task aquarium-regenerate"

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) aquarium-levels: $*" >&2; }

# Build steps log to build-docker/aquarium-levels.log; a failing step prints its tail.
step() {
    local logf="$root/build-docker/aquarium-levels.log"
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

regenerate_in_container() {
    local mode="${1:-regenerate}"
    local selected="${2:-}"
    cd "$root"
    mkdir -p build-docker; : > build-docker/aquarium-levels.log
    # shellcheck source=scripts/level-build.sh
    source scripts/level-build.sh
    # The manifest is the authoritative roster, including tanks added after
    # this script was written. The clownfish tank uses its own recipe below.
    local -a TANKS
    mapfile -t TANKS < <(python3 -c 'import sys; sys.path.insert(0, "scripts"); import level_manifest; print("\n".join(i for i in level_manifest.read().ids if i != "aquarium"))')
    [[ ${#TANKS[@]} -gt 0 ]] || { log "manifest has no non-clownfish tanks"; return 1; }
    if [[ -n "$selected" && "$selected" != aquarium ]]; then
        local found=0 item
        for item in "${TANKS[@]}"; do [[ "$item" == "$selected" ]] && found=1; done
        [[ "$found" == 1 ]] || { log "tank not in manifest: $selected"; return 1; }
    fi
    log "tools (cargo, $(cargo --version | cut -d' ' -f2)); $(blender --version | head -1)"
    step wf_level_build_tools "$root"
    step cargo build -q --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml
    step cargo build -q --release --locked --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog
    export WF_BUILD_BLENDER_VERSION
    WF_BUILD_BLENDER_VERSION="$(blender --version)"
    # Every tank's About card is cut with Pillow (scripts/aquarium_about.py).
    export WF_BUILD_PILLOW_VERSION
    WF_BUILD_PILLOW_VERSION="$(python3 -c 'import PIL; print(PIL.__version__)')"
    local common=(--input scripts/level-build.sh --input wftools/wf_blender
        --input wftools/iffcomp-rs/target/release/iffcomp
        --input wftools/levcomp-rs/target/release/levcomp
        --input wftools/textile-rs/target/release/textile
        --input wftools/wf_attr_edit/target/release/catalog
        --input wftools/wf_oad/tests/fixtures
        --input wflevels/snowgoons-blender --input docker/Dockerfile.blender)
    # The clownfish tank: task aquarium-level's recipe (keyboard profile), here in the container.
    if [[ -z "$selected" || "$selected" == aquarium ]]; then
      log "aquarium (clownfish)"
      if [[ "$mode" == update ]]; then
        local aquarium_inputs=("${common[@]}") dependency shared
        shared="$(python3 scripts/tank_dependencies.py aquarium)" || return
        while IFS= read -r dependency; do [[ -z "$dependency" ]] || aquarium_inputs+=(--input "$dependency"); done <<< "$shared"
        step python3 scripts/build_node.py --state build-docker/build-nodes/tank-aquarium.json \
            "${aquarium_inputs[@]}" --env WF_BUILD_BLENDER_VERSION --env WF_LEVCOMP_ARGS --env WF_BUILD_PILLOW_VERSION \
            --schema-level wflevels/aquarium/aquarium.lev --trace-schemas \
            --artifact-level wflevels/aquarium/aquarium.lev \
            --env-prefix AQUARIUM_ --env-prefix TANK_ \
            --exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' --exclude '*.log.htm' \
            --exclude '*screensaver*.fth' \
            --output wflevels/aquarium/aquarium.lev --output wflevels/aquarium/aquarium.lvl --output wflevels/aquarium.iff --output wflevels/aquarium-standalone.iff -- \
            bash -c 'set -e; AQUARIUM_PROFILE=keyboard blender --background --python-exit-code 1 --python wflevels/aquarium/blender_create_aquarium.py; test -s wflevels/aquarium/aquarium.lev; bash wftools/wf_blender/build_level_binary.sh aquarium; python3 scripts/aquarium_about.py aquarium wflevels/aquarium-standalone.iff wflevels/aquarium-standalone.iff'
      else
        step env AQUARIUM_PROFILE=keyboard blender --background --python-exit-code 1 \
            --python wflevels/aquarium/blender_create_aquarium.py
        test -s wflevels/aquarium/aquarium.lev
        step bash wftools/wf_blender/build_level_binary.sh aquarium
        step python3 scripts/aquarium_about.py aquarium wflevels/aquarium-standalone.iff wflevels/aquarium-standalone.iff
      fi
    fi
    local t
    for t in "${TANKS[@]}"; do
        [[ -z "$selected" || "$t" == "$selected" ]] || continue
        log "$t"
        if [[ "$t" == seahorse_grid ]]; then
            if [[ "$mode" == update ]]; then
                step python3 scripts/update-seahorse-grid.py --level-only
            else
                step python3 scripts/build-seahorse-grid-level.py
            fi
            continue
        fi
        local recipe="wflevels/$t/build.sh" level_dir="wflevels/$t" binary="wflevels/$t.iff"
        if [[ "$t" == crabs ]]; then
            recipe=wflevels/crabs/aquarium.sh
            level_dir=build/crabs/crabs
            binary=build/crabs/crabs.iff
        fi
        if [[ "$t" == aquarium_plants ]]; then
            step python3 scripts/update-plant-atlas.py
        fi
        if [[ "$mode" == update ]]; then
            local inputs=("${common[@]}")
            case "$t" in
                aquarium_blue_shrimp)
                    local dependency shared
                    shared="$(python3 scripts/tank_dependencies.py "$t")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared" ;;
                aquarium_betta|aquarium_jellyfish|aquarium_lionfish|aquarium_plants)
                    local shared dependency
                    shared="$(python3 scripts/tank_dependencies.py "$t")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared" ;;
                aquarium_arowana)
                    local shared dependency
                    shared="$(python3 scripts/tank_dependencies.py "$t")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared" ;;
                aquarium_tiger_barbs|aquarium_discus)
                    local shared dependency
                    shared="$(python3 scripts/tank_dependencies.py "$t")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared" ;;
                aquarium_thai_reef|aquarium_thai_reef_anime)
                    local shared dependency
                    shared="$(python3 scripts/tank_dependencies.py "$t")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared" ;;
                aquarium_sea_stars|crabs)
                    local shared dependency
                    shared="$(python3 scripts/tank_dependencies.py "$t")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared" ;;
                *) log "no audited dependency mapping for tank: $t"; return 1 ;;
            esac
            local excludes=(--exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' --exclude '*.log.htm')
            [[ "$t" == aquarium_sea_stars ]] || excludes+=(--exclude '*screensaver*.fth')
            step python3 scripts/build_node.py --state "build-docker/build-nodes/tank-$t.json" \
                "${inputs[@]}" --env WF_BUILD_BLENDER_VERSION --env WF_LEVCOMP_ARGS \
                --schema-level "$level_dir/$t.lev" --trace-schemas \
                --artifact-level "$level_dir/$t.lev" \
                --env-prefix AQUARIUM_ --env-prefix TANK_ --env-prefix LIONFISH_ --env-prefix BETTA_ \
                --env-prefix PLANTED_ --env-prefix SHRIMP_ \
                "${excludes[@]}" --env WF_BUILD_PILLOW_VERSION \
                --output "wflevels/$t/$t.lev" --output "$level_dir/$t.lvl" --output "$binary" --output "wflevels/$t-standalone.iff" -- bash "$recipe"
        else
            step bash "$recipe"
        fi
    done
    if [[ -n "$selected" ]]; then log "done: $selected"; return; fi
    log "bundles: wflevels/aquarium-cd.iff, wflevels/aquarium-menu-cd.iff"
    local packer=wftools/cdpack-rs/target/release/cdpack
    local pack_common=(--input scripts/aquarium-levels.sh --input scripts/build_node.py
        --input "$packer" --input wfsource/source/game/ui-font.wfga)
    step python3 scripts/build_node.py --state build-docker/build-nodes/aquarium-single-bundle.json \
        "${pack_common[@]}" --input wfsource/source/game/shell.fth --input wflevels/aquarium-standalone.iff \
        --output wflevels/aquarium-cd.iff -- "$packer" wfsource/source/game/shell.fth wflevels/aquarium-standalone.iff \
        -o wflevels/aquarium-cd.iff
    local menu_inputs=("${pack_common[@]}" --input scripts/level_manifest.py --input wfsource/source/game/shell-menu.fth
        --input wflevels/aquarium-menu.manifest --input wflevels/aquarium-standalone.iff)
    local menu_ids
    menu_ids="$(python3 -c 'import sys; sys.path.insert(0, "scripts"); import level_manifest; print("\n".join(level_manifest.read("wflevels/aquarium-menu.manifest").ids))' )" || return
    while IFS= read -r t; do
        [[ -n "$t" ]] || continue
        menu_inputs+=(--input "wflevels/$t-standalone.iff")
    done <<< "$menu_ids"
    step python3 scripts/build_node.py --state build-docker/build-nodes/aquarium-menu-bundle.json \
        "${menu_inputs[@]}" --output wflevels/aquarium-menu-cd.iff -- \
        "$packer" wfsource/source/game/shell-menu.fth \
        --manifest wflevels/aquarium-menu.manifest -o wflevels/aquarium-menu-cd.iff
    log "done"
}

regenerate() {
    local mode="${1:-regenerate}"
    local selected="${2:-}"
    if [ -n "${WF_IN_CONTAINER:-}" ]; then
        regenerate_in_container "$mode" "$selected"
        return
    fi
    if [[ "${WF_SCHEMA_VIEW_ACTIVE:-}" != 1 ]]; then
        if [[ "$mode" == update ]]; then
            local profile=aquarium
            [[ -z "$selected" ]] || profile="aquarium:$selected"
            WF_SCHEMA_PROFILE="$profile" exec bash "$root/scripts/run-with-schema-view.sh" bash "$root/scripts/aquarium-levels.sh" "$mode" "$selected"
        fi
        exec bash "$root/scripts/run-with-schema-view.sh" bash "$root/scripts/aquarium-levels.sh" "$mode" "$selected"
    fi
    # Task-level individual builds may explicitly forward their generator knobs;
    # the roster and APK updates remain canonical by default.
    local -a container_env=(CARGO_HOME=/build/cargo-home)
    local name
    if [[ "${WF_AQUARIUM_FORWARD_OPTIONS:-0}" == 1 ]]; then
        while IFS= read -r name; do
            case "$name" in
                TANK_*|AQUARIUM_*|LIONFISH_*|BETTA_*|PLANTED_*|SHRIMP_*) container_env+=("$name") ;;
            esac
        done < <(compgen -e)
    fi
    WF_CONTAINER_IMAGE=blender WF_CONTAINER_NETWORK=host WF_CONTAINER_ENV="${container_env[*]}" \
        "$root/scripts/in-linux-container.sh" bash scripts/aquarium-levels.sh "$mode" "$selected"
}

check() {
    local ref=HEAD keep=0
    while [ $# -gt 0 ]; do
        case "$1" in
            --ref) ref="${2:?--ref needs a commit}"; shift 2 ;;
            --keep) keep=1; shift ;;
            *) usage >&2; exit 2 ;;
        esac
    done
    local sha
    sha="$(git -C "$root" rev-parse --verify "$ref^{commit}")"
    # The About cards are made from pictures outside the level directories. Read the
    # table from the revision being checked, not the working tree.
    if git -C "$root" cat-file -e "$sha:scripts/aquarium_about.py" 2>/dev/null; then
        local artwork
        while IFS= read -r artwork; do
            [[ -z "$artwork" ]] || INPUTS+=("$artwork")
        done < <(git -C "$root" show "$sha:scripts/aquarium_about.py" | python3 -c '
import sys
scope = {"__name__": "aquarium_about", "__file__": sys.argv[1]}
sys.path.insert(0, sys.argv[2])
exec(compile(sys.stdin.read(), sys.argv[1], "exec"), scope)
for _, _, path in scope["CARDS"].values(): print(path)
' "$root/scripts/aquarium_about.py" "$root/scripts")
    fi
    mkdir -p "$root/build-docker/level-check"
    local scratch
    scratch="$(mktemp -d "$root/build-docker/level-check/${sha:0:12}.XXXXXX")"
    if [ "$keep" = 0 ]; then
        # shellcheck disable=SC2064  # expand now: the trap must remove this scratch copy
        trap "rm -rf '$scratch'" EXIT
    fi
    log "check ${sha:0:12} ($ref) in $scratch"
    git -C "$root" archive "$sha" -- "${INPUTS[@]}" | tar -x -C "$scratch"
    bash "$scratch/scripts/aquarium-levels.sh" regenerate
    python3 "$root/scripts/level-outputs-compare.py" --repo "$root" --ref "$sha" --tree "$scratch" \
        --regenerate "$REGENERATE_CMD" -- "${INPUTS[@]}"
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    regenerate|update) mode="$1"; shift; [ $# -le 1 ] || { usage >&2; exit 2; };
        [[ "$mode" == update || -z "${1:-}" ]] || { usage >&2; exit 2; }; regenerate "$mode" "${1:-}" ;;
    check) shift; check "$@" ;;
    *) usage >&2; exit 2 ;;
esac
