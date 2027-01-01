#!/usr/bin/env bash
# Run from the project root after the level and debug-bridge builds in the guide.
set -euo pipefail
here=$(dirname "$0")
base=build/ctperf/proof
mkdir -p "$base"/{native,preview}
python3 "$here/prepare.py"
scripts/in-linux-container.sh env WF_LEVEL_DIR=/src/$base/crab_tanks WF_LEVEL_OUT_DIR=/src/$base \
    bash wftools/wf_blender/build_level_binary.sh crab_tanks
scripts/in-linux-container.sh wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
    "$base/crab_tanks-standalone.iff" -o "$base/cd.iff"
scripts/in-linux-container.sh env WF_GAME="${WF_GAME:-/build/tanks/src/engine/wf_game}" \
    xvfb-run -a python3 "$here/native.py" | tee "$base/native.log"
for option in --measure --render; do
    WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender -b -t 3 --python-exit-code 1 \
        --python "$here/blender_views.py" -- "$option" --save
done
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender -b "$base/preview/CrabTanks.blend" \
    -t 3 --python-exit-code 1 --python "$here/check_lamps.py"
