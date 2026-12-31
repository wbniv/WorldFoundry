#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
source scripts/level-build.sh
wf_level_build "$0" "$@"
cargo build -q --release --offline --manifest-path wftools/wf_attr_edit/Cargo.toml
python3 wflevels/bamboo_tipper_pond/thicket.py
python3 wflevels/japanese_maple/spray.py wflevels/bamboo_tipper_pond/spray.tga
blender --background --python-exit-code 1 --python wflevels/bamboo_tipper_pond/generate.py
# The Blender exporter leaves a space after every opening object tag.
sed -i 's/[[:blank:]]*$//' wflevels/bamboo_tipper_pond/bamboo_tipper_pond.lev
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh bamboo_tipper_pond
grep -q "spray.tga" wflevels/bamboo_tipper_pond/textile.log.htm || { echo "Missing maple texture" >&2; exit 1; }
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/bamboopondsettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/bamboo_tipper_pond/actor-map.json \
    --actor-name BambooPondSettings --type BambooPondSettings --title "Bamboo Tipper and Pond" \
    --out wflevels/bamboo_tipper_pond/settings-capabilities.json
python3 scripts/clock_about.py bamboo_tipper_pond wflevels/bamboo_tipper_pond-standalone.iff wflevels/bamboo_tipper_pond-standalone.iff
