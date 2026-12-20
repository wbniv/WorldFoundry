#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source scripts/level-build.sh
wf_level_build "$0" "$@"
cargo build -q --release --offline --manifest-path wftools/wf_attr_edit/Cargo.toml
blender --background --python-exit-code 1 --python wflevels/wind_orchard/generate.py
bash wftools/wf_blender/build_level_binary.sh wind_orchard
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/windorchardsettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/wind_orchard/actor-map.json \
    --actor-name WindOrchardSettings --type WindOrchardSettings --title "Wind Orchard" \
    --out wflevels/wind_orchard/settings-capabilities.json
python3 scripts/clock_about.py wind_orchard wflevels/wind_orchard-standalone.iff wflevels/wind_orchard-standalone.iff
