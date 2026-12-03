#!/usr/bin/env bash
set -euo pipefail
# Planted Tank screensaver level: Blender generates the plants-only scene and exports the
# .lev, then scripts/build-aquarium-screensaver-levels.py planted compiles it,
# generates the settings-provider metadata and packs wflevels/planted-screensaver-cd.iff.
TANK_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$TANK_ROOT"
# Runs in the Blender container (scripts/level-build.sh); WF_LEVEL_BUILD_HOST=1 for the host.
source scripts/level-build.sh
wf_level_build "$0" "$@"
export TANK_PROFILE="${TANK_PROFILE:-remote}"
cargo build --release --offline --manifest-path wftools/wf_attr_edit/Cargo.toml
blender --background --python-exit-code 1 --python wflevels/aquarium_tanks/generate.py -- planted_tank_screensaver
cargo build --release --offline --manifest-path wftools/oas2oad-rs/Cargo.toml
cargo build --release --offline --manifest-path wftools/cdpack-rs/Cargo.toml
# prep must match the container's C++ toolchain, but its source rarely changes.
export WF_PREP_CXX_VERSION
WF_PREP_CXX_VERSION="$(g++ --version)"
python3 scripts/build_node.py --state build-docker/build-nodes/prep.json \
    --input wftools/prep --input wfsource/source/pigsys --input wfsource/source/cpplib \
    --input wfsource/source/streams --env WF_PREP_CXX_VERSION \
    --exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' \
    --output wftools/prep/prep -- bash wftools/prep/build.sh
python3 scripts/build-aquarium-screensaver-levels.py planted
