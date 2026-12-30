#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
source scripts/level-build.sh
wf_level_build "$0" "$@"
cargo build -q --release --offline --manifest-path wftools/wf_attr_edit/Cargo.toml
python3 wflevels/japanese_maple/spray.py
blender --background --python-exit-code 1 --python wflevels/japanese_maple/generate.py
bash wftools/wf_blender/build_level_binary.sh japanese_maple
grep -q "spray.tga" wflevels/japanese_maple/textile.log.htm || { echo "Missing leaf spray texture" >&2; exit 1; }
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/maplesettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/japanese_maple/actor-map.json \
    --actor-name MapleSettings --type MapleSettings --title "Japanese maple" \
    --out wflevels/japanese_maple/settings-capabilities.json
level=wflevels/japanese_maple-standalone.iff
python3 scripts/about_art.py "$level" docs/reference/japanese-maple-poster/autumn-maple.png "$level" \
    --name "Japanese maple" --version 1.0
