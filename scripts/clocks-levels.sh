#!/usr/bin/env bash
# clocks-levels.sh: regenerate the committed WF Clocks outputs, or check that they are fresh.
# The aquarium's recipe (scripts/aquarium-levels.sh) for the clocks: `check` runs `regenerate` on a
# clean copy of the committed inputs and compares every tracked output with the commit.
#
#   regenerate  in the Blender container (docker/Dockerfile.blender, scripts/in-linux-container.sh):
#               every clock of wflevels/clocks-menu.manifest with its wflevels/<id>/build.sh, then
#               wflevels/clocks-cd.iff with cdpack (scripts/pack-clocks-bundle.py). It writes tracked level files and the local bundle in this tree.
#   check       git archive of REF's inputs into a scratch directory, `regenerate` there, then
#               scripts/level-outputs-compare.py: exits 1 with the list of stale tracked files.
#
# Built levels are tracked; the bundle is a local generated output. The content-based
# bundle node follows the manifest, each standalone level, the shell, font and packer.
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: scripts/clocks-levels.sh [-h|--help] regenerate|update [CLOCK]
       scripts/clocks-levels.sh [-h|--help] check [--ref REF] [--keep]

  regenerate    rebuild every clock of wflevels/clocks-menu.manifest and wflevels/clocks-cd.iff in
                the Blender container and write tracked levels and a local bundle here
                (task clocks-regenerate); commit changed levels
  update        rebuild changed clocks and the bundle using content-based build nodes;
                with CLOCK, update only that clock and its settings
  check         rebuild REF's committed inputs (default HEAD) in a scratch copy under
                build-docker/level-check/ and compare every tracked output with REF;
                exit 1 and list the stale files (task clocks-check)
    --ref REF   the commit to check (default HEAD)
    --keep      keep the scratch copy (default: removed when the check ends)

Environment: those of scripts/in-linux-container.sh (WF_BLENDER_DOCKERFILE=Dockerfile.blender.public
where the lab registry is unreachable).
EOF
}

# The committed inputs a rebuild reads (git pathspecs); check archives exactly these. A generator's import of a shared
# module has to be listed here or the scratch copy cannot build (tests/test_clock_dependencies.py checks every clock). Minute Machine still
# imports the Snowgoons scaffold (its baseline retrofit is a TODO item), so that level is an input too.
INPUTS=(wftools wfsource/source scripts docker wflevels/snowgoons-blender wflevels/clocks-menu.manifest
        docs/howto/cuckoo-clock-village/village_layout_checks.py
        docs/howto/cuckoo-clock-village/cloth/cloth_strings.py
        docs/howto/cuckoo-clock-village/cloth/cloth_texture.py
        docs/howto/cuckoo-clock-village/day-night-and-sky/day_night.py
        docs/howto/cuckoo-clock-village/seasonal-events/season_calendar.py
        docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py
        docs/howto/cuckoo-clock-village/smoke-and-translucency/translucency.py
        docs/howto/cuckoo-clock-village/smoke-and-translucency/zfight.py
        docs/howto/cuckoo-clock-village/water/water.py
        docs/plans/2026-12-02-icelandic-cuckoo-village/layout_data.py
        docs/plans/2026-12-02-icelandic-cuckoo-village/village-day.png
        docs/plans/2026-12-19-midnight-painters/layout_data.py docs/investigations/cuckoo-village-concepts/van-gogh-auvers.png
        docs/plans/2026-12-19-mondriaan-cuckoo-village/beat.png docs/plans/2026-12-19-mondriaan-cuckoo-village/layout.json
        docs/plans/2026-12-20-shackleton-shift-cuckoo-village/shift.png docs/plans/2026-12-20-shackleton-shift-cuckoo-village/layout.json
        docs/plans/2026-12-21-faery-garden/loading.png
        docs/plans/2026-12-22-gnome-cuckoo-village/art/day.png
        docs/plans/2026-12-22-gnome-cuckoo-village/layout.json
        docs/plans/2026-12-22-gnome-cuckoo-village/geometry.js
        docs/plans/2026-12-22-gnome-cuckoo-village/export.cjs
        docs/plans/2026-12-22-gnome-cuckoo-village/vendor/three.min.js
        docs/plans/2026-12-20-bruegel-winter-village/bruegel-1565-rmfab-8724.jpg docs/plans/2026-12-20-bruegel-winter-village/bruegel-1565-rmfab-8724.json
        wflevels/area_volumes.py wflevels/scatter.py wflevels/planar_reflection.py
        wflevels/walden_duck_assets
        wflevels/marigold_common docs/plans/2026-12-12-mexican-cuckoo-village/layout_data.py docs/plans/2026-12-12-mexican-cuckoo-village/art/dusk.png
        wflevels/japanese_maple
        wflevels/clock_common wflevels/minute_machine wflevels/tide_harbour
        wflevels/moon_site01/earth.tga
        wflevels/cuckoo_village wflevels/cuckoo_village_layout wflevels/cuckoo_village_assets wflevels/monastery_village
        wflevels/dutch_cuckoo_village wflevels/lantern_bridge wflevels/iceland_cuckoo_village
        ':(glob)wflevels/minute_machine*.iff' ':(glob)wflevels/tide_harbour*.iff' ':(glob)wflevels/cuckoo_village*.iff' ':(glob)wflevels/monastery_village*.iff'
        ':(glob)wflevels/dutch_cuckoo_village*.iff' ':(glob)wflevels/lantern_bridge*.iff' ':(glob)wflevels/iceland_cuckoo_village*.iff'
)
REGENERATE_CMD="task clocks-regenerate"

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) clocks-levels: $*" >&2; }

step() {
    local logf="$root/build-docker/clocks-levels.log"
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
    mkdir -p build-docker; : > build-docker/clocks-levels.log
    # shellcheck source=scripts/level-build.sh
    source scripts/level-build.sh
    log "tools (cargo, $(cargo --version | cut -d' ' -f2)); $(blender --version | head -1)"
    step wf_level_build_tools "$root"
    local id
    export WF_BUILD_BLENDER_VERSION
    WF_BUILD_BLENDER_VERSION="$(blender --version)"
    for id in $(python3 -c 'import sys; sys.path.insert(0, "scripts"); import level_manifest; print(" ".join(level_manifest.read("wflevels/clocks-menu.manifest").ids))'); do
        [[ -z "$selected" || "$selected" == "$id" ]] || continue
        log "$id"
        if [[ "$id" == dutch_cuckoo_village ]]; then
            local atlas_inputs=(--input wflevels/dutch_cuckoo_village/house_textures.py)
            local texture
            while IFS= read -r texture; do
                atlas_inputs+=(--input "wflevels/dutch_cuckoo_village/textures/$texture.png")
            done < <(python3 -c 'import runpy; m=runpy.run_path("wflevels/dutch_cuckoo_village/house_textures.py"); print("\n".join(name for _,name in m["TEXTURES"]))')
            export WF_BUILD_PILLOW_VERSION
            WF_BUILD_PILLOW_VERSION="$(python3 -c 'import PIL; print(PIL.__version__)')"
            step python3 scripts/build_node.py --state build-docker/build-nodes/dutch-house-atlas.json \
                "${atlas_inputs[@]}" --env WF_BUILD_PILLOW_VERSION \
                --output wflevels/dutch_cuckoo_village/houses-atlas.png -- \
                python3 wflevels/dutch_cuckoo_village/house_textures.py wflevels/dutch_cuckoo_village/textures
        fi
        if [[ "$mode" == update ]]; then
            local inputs=(--input scripts/level-build.sh --input scripts/rotation_timer.py --input wftools/wf_blender
                --input wftools/iffcomp-rs/target/release/iffcomp
                --input wftools/levcomp-rs/target/release/levcomp
                --input wftools/textile-rs/target/release/textile
                --input wftools/wf_attr_edit/target/release/catalog
                --input wftools/wf_oad/tests/fixtures
                --input docker/Dockerfile.blender)
            case "$id" in
                minute_machine|tide_harbour|train_loops|bamboo_tipper_pond|triple_axis_tourbillon|cuckoo_village|moon_lantern|metronome_forest|lighthouse|anamorphic_shards|hour_tree|corolla_gauge|dutch_cuckoo_village|mirror_haze|globe_sun_ring|lava_lamp|monastery_village|lantern_bridge|iceland_cuckoo_village|mondriaan_cuckoo_village|midnight_painters|shackleton_shift_cuckoo_village|bruegel_winter|faery_garden|gnome_cuckoo_village|walden_ducks|mexican_cuckoo_village|walden_pond)
                    local discovered dependency
                    discovered="$(python3 scripts/clock_dependencies.py "$id")" || return
                    while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$discovered" ;;
                *) inputs+=(--input "wflevels/$id") ;;
            esac
            local module
            for module in clockexpr clock_mesh sky_dome; do
                if grep -R -q -E --include='*.py' "(^|[^[:alnum:]_])${module}([^[:alnum:]_]|$)" "wflevels/$id"; then
                    local common_module="wflevels/clock_common/$module.py" already_present=0 input
                    for input in "${inputs[@]}"; do
                        [[ "$input" != "$common_module" ]] || already_present=1
                    done
                    [[ "$already_present" == 1 ]] || inputs+=(--input "$common_module")
                else
                    local grep_status=$?
                    [[ "$grep_status" == 1 ]] || return "$grep_status"
                fi
            done
            if grep -q 'scripts/attach_indexed_palette\.py' "wflevels/$id/build.sh"; then
                inputs+=(--input scripts/attach_indexed_palette.py)
            fi
            case "$id" in
                minute_machine) inputs+=(--input wflevels/snowgoons-blender) ;;
                cuckoo_village) inputs+=(--input wflevels/cuckoo_village_layout/generate.py
                    --input wflevels/cuckoo_village_layout/tower_art.py --input wflevels/cuckoo_village_layout/tower-carved-wood.tga
                    --input wflevels/cuckoo_village_assets/village_assets.blend --input wflevels/cuckoo_village_assets/village_atlas.tga) ;;
                dutch_cuckoo_village) ;;
                moon_lantern) ;;
                iceland_cuckoo_village) inputs+=(--input wflevels/monastery_village/textures/src/chimney-smoke.png) ;;
                tide_harbour|train_loops|bamboo_tipper_pond|triple_axis_tourbillon|metronome_forest|lighthouse|anamorphic_shards|hour_tree|corolla_gauge|mirror_haze|globe_sun_ring|lava_lamp|monastery_village|lantern_bridge|mondriaan_cuckoo_village|midnight_painters|shackleton_shift_cuckoo_village|bruegel_winter|faery_garden|gnome_cuckoo_village|walden_ducks|mexican_cuckoo_village|walden_pond) ;;
                *) log "no audited dependency mapping for clock: $id"; return 1 ;;
            esac
            local excludes=(--exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' --exclude '*.log.htm')
            [[ "$id" != dutch_cuckoo_village ]] || excludes+=(--exclude textures --exclude .gitignore)
            local tool_environment=()
            local generated_outputs=() has_capabilities=0
            if grep -q 'scripts/gen-settings-capabilities\.py' "wflevels/$id/build.sh"; then
                local actor_map
                actor_map="$(sed -nE 's/.*--actor-map[[:space:]]+([^[:space:]\\]+).*/\1/p' "wflevels/$id/build.sh")"
                if [[ -z "$actor_map" || "$actor_map" == *$'\n'* ]]; then
                    log "cannot identify settings outputs for clock: $id"
                    return 1
                fi
                generated_outputs+=(--output "$actor_map")
                has_capabilities=1
            fi
            if [[ "$id" == corolla_gauge || "$id" == monastery_village || "$id" == iceland_cuckoo_village || "$id" == mondriaan_cuckoo_village || "$id" == midnight_painters || "$id" == shackleton_shift_cuckoo_village || "$id" == bruegel_winter || "$id" == faery_garden || "$id" == gnome_cuckoo_village || "$id" == walden_ducks || "$id" == mexican_cuckoo_village || "$id" == walden_pond ]]; then
                export WF_BUILD_PILLOW_VERSION
                WF_BUILD_PILLOW_VERSION="$(python3 -c 'import PIL; print(PIL.__version__)')"
                tool_environment+=(--env WF_BUILD_PILLOW_VERSION)
            fi
            step python3 scripts/build_node.py --state "build-docker/build-nodes/clock-$id.json" \
                "${inputs[@]}" --env WF_BUILD_BLENDER_VERSION --env WF_LEVCOMP_ARGS \
                --schema-level "wflevels/$id/$id.lev" --trace-schemas \
                --artifact-level "wflevels/$id/$id.lev" \
                --env-prefix LANTERN_ --env-prefix DUTCH_ --env-prefix LAVA_ --env-prefix CUCKOO_ --env-prefix TULPENKADE_ --env-prefix TOURBILLON_ \
                "${tool_environment[@]}" "${excludes[@]}" \
                --output "wflevels/$id/$id.lev" --output "wflevels/$id.iff" --output "wflevels/$id-standalone.iff" "${generated_outputs[@]}" -- \
                env WF_ROTATION_TIMER=1 bash "wflevels/$id/build.sh"
            if [[ "$has_capabilities" == 1 ]]; then
                step python3 scripts/clock_capabilities.py "$id"
            fi
        else
            step env WF_ROTATION_TIMER=1 bash "wflevels/$id/build.sh"
        fi
    done
    [[ -z "$selected" ]] || return 0
    log "bundle: wflevels/clocks-cd.iff"
    local bundle_inputs=(--input scripts/clocks-levels.sh --input scripts/build_node.py
        --input scripts/pack-clocks-bundle.py --input scripts/level_manifest.py --input scripts/clock_rotation.py
        --input wftools/cdpack-rs/target/release/cdpack --input wflevels/clocks-menu.manifest
        --input wfsource/source/game/shell-menu.fth --input wfsource/source/game/ui-font.wfga)
    for id in $(python3 -c 'import sys; sys.path.insert(0, "scripts"); import level_manifest; print(" ".join(level_manifest.read("wflevels/clocks-menu.manifest").ids))'); do
        bundle_inputs+=(--input "wflevels/$id-standalone.iff")
    done
    step python3 scripts/build_node.py --state build-docker/build-nodes/clocks-bundle.json \
        "${bundle_inputs[@]}" --output wflevels/clocks-cd.iff -- \
        env WF_CDPACK=wftools/cdpack-rs/target/release/cdpack python3 scripts/pack-clocks-bundle.py
    # Restore a missing or changed asset link even when the bundle is current.
    step python3 -c 'import runpy; from pathlib import Path; m = runpy.run_path("scripts/pack-clocks-bundle.py"); m["link"](Path("wflevels/clocks-cd.iff").resolve())'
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
            WF_SCHEMA_PROFILE=clocks exec bash "$root/scripts/run-with-schema-view.sh" bash "$root/scripts/clocks-levels.sh" "$mode" "$selected"
        fi
        exec bash "$root/scripts/run-with-schema-view.sh" bash "$root/scripts/clocks-levels.sh" "$mode" "$selected"
    fi
    WF_CONTAINER_IMAGE=blender WF_CONTAINER_NETWORK=host WF_CONTAINER_ENV="CARGO_HOME=/build/cargo-home" \
        "$root/scripts/in-linux-container.sh" bash scripts/clocks-levels.sh "$mode" "$selected"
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
    # Include every clock named by the checked revision, including clocks added
    # since this script's original fixed list was written.
    local id
    while IFS= read -r id; do
        INPUTS+=("wflevels/$id" ":(glob)wflevels/$id*.iff")
    done < <(git -C "$root" show "$sha:wflevels/clocks-menu.manifest" |
        sed -nE 's/^level ([A-Za-z0-9_-]+)-standalone\.iff[[:space:]]*\|.*/\1/p')
    # The About exporter reads concept images outside the level directories.
    # Read the mapping from the revision being checked, not the working tree.
    if git -C "$root" cat-file -e "$sha:scripts/clock_about.py" 2>/dev/null; then
        while IFS= read -r artwork; do
            [[ -z "$artwork" ]] || INPUTS+=("$artwork")
        done < <(git -C "$root" show "$sha:scripts/clock_about.py" | python3 -c '
import ast, sys
tree = ast.parse(sys.stdin.read())
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CARDS" for t in node.targets):
        for _, _, path in ast.literal_eval(node.value).values(): print(path)
        break
')
    fi
    INPUTS+=(docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png
             docs/plans/2026-11-23-train-loops/concept-mockup.png)
    mkdir -p "$root/build-docker/level-check"
    local scratch
    scratch="$(mktemp -d "$root/build-docker/level-check/clocks-${sha:0:12}.XXXXXX")"
    if [ "$keep" = 0 ]; then
        # shellcheck disable=SC2064  # expand now: the trap must remove this scratch copy
        trap "rm -rf '$scratch'" EXIT
    fi
    log "check ${sha:0:12} ($ref) in $scratch"
    git -C "$root" archive "$sha" -- "${INPUTS[@]}" | tar -x -C "$scratch"
    bash "$scratch/scripts/clocks-levels.sh" regenerate
    python3 "$root/scripts/level-outputs-compare.py" --repo "$root" --ref "$sha" --tree "$scratch" \
        --regenerate "$REGENERATE_CMD" -- "${INPUTS[@]}"
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    regenerate|update)
        mode="$1"; shift
        [ $# -le 1 ] || { usage >&2; exit 2; }
        selected="${1:-}"
        if [[ -n "$selected" ]]; then
            [[ "$mode" == update ]] || { usage >&2; exit 2; }
            cd "$root"
            python3 -c 'import sys; sys.path.insert(0, "scripts"); import level_manifest; sys.exit(0 if sys.argv[1] in level_manifest.read("wflevels/clocks-menu.manifest").ids else 1)' "$selected" || { log "unknown clock: $selected"; exit 2; }
        fi
        regenerate "$mode" "$selected" ;;
    check) shift; check "$@" ;;
    *) usage >&2; exit 2 ;;
esac
