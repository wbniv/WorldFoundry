#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source scripts/level-build.sh
wf_level_build "$0" "$@"
cargo build -q --release --offline --manifest-path wftools/wf_attr_edit/Cargo.toml
blender --background --python-exit-code 1 --python wflevels/triple_axis_tourbillon/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh triple_axis_tourbillon
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/tourbillonsettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/triple_axis_tourbillon/actor-map.json \
    --actor-name TourbillonSettings --type TourbillonSettings --title "Triple-axis Tourbillon" \
    --out wflevels/triple_axis_tourbillon/settings-capabilities.json
python3 scripts/clock_about.py triple_axis_tourbillon wflevels/triple_axis_tourbillon-standalone.iff wflevels/triple_axis_tourbillon-standalone.iff
