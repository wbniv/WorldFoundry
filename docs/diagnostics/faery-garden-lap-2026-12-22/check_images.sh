#!/usr/bin/env bash
# Usage from repository root: bash check_images.sh MATERIALS_WORK_DIR ENGINE OUT [HOUR] [HOUSES]
set -eu
ulimit -c 0
input=$(realpath "$1")
engine=$(realpath "$2")
out=$(realpath -m "$3")
hour=${4:-22}
houses=${5:-12}
mkdir -p "$out/level"
cp -a "$input/level/." "$out/level/"
dir=$(dirname "$(realpath "$0")")
cc -shared -fPIC -O2 "$dir/frame_digest.c" -o "$out/probe.so" -ldl -lcrypto -lGL
# Only the image check advances the director by one garden second per frame.
# Do not use the readback runs to estimate FPS.
python3 - "$out/level/faery_garden.lev" "$hour" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
old='dup 325 >='
assert s.count(old)==1
s=s.replace(old,'drop 688 mc@ dup 1 + 688 mc! '+old)
assert s.count('22 mc-hr mc!')==1
p.write_text(s.replace('22 mc-hr mc!',f'{int(sys.argv[2])} mc-hr mc!'))
PY
WF_LEVEL_DIR="$out/level" WF_LEVEL_OUT_DIR="$out" WF_OAD_DIR="$input/oas" WF_ROTATION_TIMER=1 \
    bash wftools/wf_blender/build_level_binary.sh faery_garden >"$out/build.log" 2>&1
cd wfsource/source/game
export SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 WF_REST_PORT=0
export WF_WALL_CLOCK=2026-12-22T22:05:10@0
LD_PRELOAD="$out/probe.so" "$engine" "-L$out/faery_garden-standalone.iff" \
      -width=1920 -height=1080 -rate20 --static-mesh-bake-budget=0 \
      --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
      --vram-perm-width=2048 --vram-perm-height=2048 --scene-size=800x450 --frame-step-smoke=625 "--capture-frame=9=$out/pair.png" \
      --no-fps "--property=FaerySettings.Houses=$houses" '--property=FaerySettings.Show framerate=0' '--property=FaerySettings.Group cottages=2' \
      >"$out/pair.log" 2>&1
python3 "$dir/check_images.py" "$out" "$hour" "$houses"
