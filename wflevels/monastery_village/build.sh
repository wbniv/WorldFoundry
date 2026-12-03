#!/usr/bin/env bash
# Build the Cloudgate Gompa clock: Blender (container) -> monastery_village.lev -> .lvl/.iff.
#   bash wflevels/monastery_village/build.sh
set -euo pipefail
case "${1:-}" in
    -h|--help)
        sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'
        echo "Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host."
        exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
if [[ ! -x wftools/wf_attr_edit/target/release/catalog ]]; then
    cargo build -q --release --locked --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog
fi
blender --background --python-exit-code 1 --python wflevels/monastery_village/generate.py
bash wftools/wf_blender/build_level_binary.sh monastery_village
if [[ "${GOMPA_FLAGS:-printed}" == printed ]]; then
    # the prayer flags' palette tables (one colour set each; table 0 shows), attached as Discus's are
    python3 wflevels/monastery_village/flags.py palettes wflevels/monastery_village/flag-palettes.bin
    python3 scripts/attach_indexed_palette.py wflevels/monastery_village-standalone.iff \
        wflevels/monastery_village/flag-palettes.bin wflevels/monastery_village-standalone.iff
fi
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/monasterysettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/monastery_village/actor-map.json \
    --actor-name MonasterySettings --type MonasterySettings --title "Cloudgate Gompa" \
    --out wflevels/monastery_village/settings-capabilities.json
