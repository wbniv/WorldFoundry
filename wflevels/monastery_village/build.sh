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
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh monastery_village
# The level's palette table (generate.py wrote it with palettes.py: yak coats x prayer-flag colour sets), after the ordinary assets, as the Discus tank does
python3 scripts/attach_indexed_palette.py wflevels/monastery_village-standalone.iff \
    wflevels/monastery_village/monastery-palettes.bin wflevels/monastery_village-standalone.iff
# The About card (name, version, concept-art thumbnail) in the level's own chunks, after the palette table
python3 wflevels/monastery_village/about.py wflevels/monastery_village-standalone.iff wflevels/monastery_village-standalone.iff
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/monasterysettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/monastery_village/actor-map.json \
    --actor-name MonasterySettings --type MonasterySettings --title "Cloudgate Gompa" \
    --out wflevels/monastery_village/settings-capabilities.json
