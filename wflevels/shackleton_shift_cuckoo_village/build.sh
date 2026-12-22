#!/usr/bin/env bash
# Build Shackleton Shift level: Blender (container) -> shackleton_shift_cuckoo_village.lev -> .lvl/.iff.
#   bash wflevels/shackleton_shift_cuckoo_village/build.sh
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
python3 wflevels/shackleton_shift_cuckoo_village/materials.py
blender --background --python-exit-code 1 --python wflevels/shackleton_shift_cuckoo_village/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh shackleton_shift_cuckoo_village
# DiskTOC rounds the payload up without accounting for the eight-byte header.
size=$(stat -c %s wflevels/shackleton_shift_cuckoo_village/shackleton_shift_cuckoo_village.lvl)
if (( size % 2048 > 2040 )); then
    echo "LVL header pushes the settings table past the last sector. See docs/level-design-troubleshooting.md" >&2
    exit 1
fi
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/shackletonsettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/shackleton_shift_cuckoo_village/actor-map.json \
    --actor-name ShackletonSettings --type ShackletonSettings --title "Shackleton Shift" \
    --out android/screensaver/src/clocks/assets/shackleton-shift-cuckoo-village-settings.json
python3 wflevels/shackleton_shift_cuckoo_village/about.py wflevels/shackleton_shift_cuckoo_village-standalone.iff
