#!/usr/bin/env bash
# Build The Midnight Painters level: Blender (container) -> midnight_painters.lev -> .lvl/.iff.
#   bash wflevels/midnight_painters/build.sh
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
blender --background --python-exit-code 1 --python wflevels/midnight_painters/generate.py
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh midnight_painters
# DiskTOC rounds the payload up without accounting for the eight-byte header.
size=$(stat -c %s wflevels/midnight_painters/midnight_painters.lvl)
if (( size % 2048 > 2040 )); then
    echo "LVL header pushes the settings table past the last sector. See docs/level-design-troubleshooting.md" >&2
    exit 1
fi
python3 scripts/gen-settings-capabilities.py --oad wfsource/source/oas/midnightpainterssettings.oad \
    --inherited-oad wfsource/source/oas/actor.oad --actor-map wflevels/midnight_painters/actor-map.json \
    --actor-name MidnightPaintersSettings --type MidnightPaintersSettings --title "The Midnight Painters" \
    --out wflevels/midnight_painters/settings-capabilities.json
python3 wflevels/midnight_painters/about.py wflevels/midnight_painters-standalone.iff
