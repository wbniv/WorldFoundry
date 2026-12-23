#!/usr/bin/env bash
# Build the desktop Mirror Cove clock study with the normal level tools.
set -euo pipefail
cd "$(dirname "$0")/../.."
source scripts/level-build.sh
wf_level_build "$0" "$@"
if [[ ! -x wftools/wf_attr_edit/target/release/catalog ]]; then
    cargo build -q --release --locked --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog
fi
cp wflevels/walden_duck_assets/walden-ducks-atlas.png wflevels/walden_pond/
blender --background --factory-startup --python-exit-code 1 --python wflevels/walden_pond/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh walden_pond
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/waldensettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/walden_pond/actor-map.json \
    --actor-name WaldenSettings --type WaldenSettings --title "Walden Pond" \
    --out android/screensaver/src/clocks/assets/walden-pond-settings.json
python3 scripts/clock_about.py walden_pond wflevels/walden_pond-standalone.iff wflevels/walden_pond-standalone.iff
