#!/usr/bin/env bash
# Run from the repository root after the FIXTURES=1 or BANKS=1 or OAK=1 desktop image check.
set -eu
dir=$(dirname "$(realpath "$0")")
src=$(realpath "$1")
engine=$(realpath "$2")
out=$(realpath -m "$3")
mkdir -p "$out/level"
cp -a "$src/level/." "$out/level/"
# Replay five windows exactly, with a few lead-in frames to initialize the scene.
python3 - "$out/level/faery_garden.lev" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text()
key="688 mc! 310 + dup 683 mc!"
assert s.count(key)==1
p.write_text(s.replace(key, "688 mc! dup 10 < if 431 + else dup 20 < if 471 + else dup 40 < if 506 + else 526 + then then then dup 683 mc!"))
PY
WF_LEVEL_DIR="$out/level" WF_LEVEL_OUT_DIR="$out" WF_ROTATION_TIMER=1 \
  bash wftools/wf_blender/build_level_binary.sh faery_garden >"$out/build.log" 2>&1
minimum=4
if [[ ${BANKS:-0} == 1 || ${OAK:-0} == 1 ]]; then minimum=0; fi
cc -DTRACE_RECEIVERS -DMIN_FIXTURES=$minimum -shared -fPIC -O2 "$dir/coverage.c" -o "$out/trace.so" -ldl -lGL
cd wfsource/source/game
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WF_REST_PORT=0
export WF_WALL_CLOCK=2026-12-22T22:05:10@0
trace_receivers() {
  LD_PRELOAD="$out/trace.so:$src/probe.so${LD_PRELOAD:+:$LD_PRELOAD}" "$engine" "-L$out/faery_garden-standalone.iff" \
  -width=1920 -height=1080 -rate20 --static-mesh-bake-budget=0 \
  --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
  --vram-perm-width=2048 --vram-perm-height=2048 --scene-size=800x450 \
  --frame-step-smoke=52 "--capture-frame=9=$out/$2.png" --no-fps \
  '--property=FaerySettings.Show framerate=0' \
  "$3" >"$out/$1.log" 2>&1
}
if [[ ${OAK:-0} == 1 ]]; then
  trace_receivers control control '--property=FaerySettings.Split old oak=0'
  trace_receivers trace check '--property=FaerySettings.Split old oak=1'
else
  trace_receivers trace check '--property=FaerySettings.Filter lights per draw=1'
fi
