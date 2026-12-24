#!/usr/bin/env bash
# From repository root: bash check_visibility.sh VISIBILITY_WORK ENGINE OUT
set -eu
input=$(realpath "$1")
engine=$(realpath "$2")
out=$(realpath -m "$3")
dir=$(dirname "$(realpath "$0")")
mkdir -p "$out/level"
cp -a "$input/level/." "$out/level/"
setting="Skip unreachable lights"
flags=()
if [[ ${OAK:-0} == 1 ]]; then
  setting="Split old oak"
elif [[ ${BANKS:-0} == 1 ]]; then
  setting="Split riverbanks"
  export BANKS=1
elif [[ ${FIXTURES:-0} == 1 ]]; then
  setting="Filter lights per draw"
  export FIXTURES=1
  set -- "$1" "$2" "$3" "${4:-$dir/fixture-images.json}"
elif [[ ${INTERPOLATED:-0} == 1 ]]; then
  setting="Specialize vertex lighting"
  flags=(-DCOUNT_INTERPOLATED)
  set -- "$1" "$2" "$3" "${4:-$dir/interpolated-images.json}"
fi
cc "${flags[@]}" -shared -fPIC -O2 -DCOUNT_LIGHT_PROGRAMS "$dir/frame_digest.c" -o "$out/probe.so" -ldl -lcrypto -lGL
# Drive one second per frame, keeping all twelve light gates intact.
python3 - "$out/level/faery_garden.lev" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
s = p.read_text()
old = "266 + dup 683 mc!"
assert s.count(old) == 1
p.write_text(s.replace(old, "drop 688 mc@ dup 1 + 688 mc! 310 + dup 683 mc!"))
PY
WF_LEVEL_DIR="$out/level" WF_LEVEL_OUT_DIR="$out" WF_ROTATION_TIMER=1 \
  bash wftools/wf_blender/build_level_binary.sh faery_garden >"$out/build.log" 2>&1
cd wfsource/source/game
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WF_REST_PORT=0
export WF_WALL_CLOCK=2026-12-22T22:05:10@0
for mode in 0 1; do
  libs="$out/probe.so"
  if [[ ${OAK:-0} == 1 || ${BANKS:-0} == 1 || ${FIXTURES:-0} == 1 || ( ${COVERAGE:-0} == 1 && $mode == 1 ) ]]; then
    cc -shared -fPIC -O2 "$dir/coverage.c" -o "$out/coverage.so" -ldl -lGL
    libs="$out/coverage.so:$libs"
  fi
  LD_PRELOAD="$libs${LD_PRELOAD:+:$LD_PRELOAD}" "$engine" "-L$out/faery_garden-standalone.iff" \
    -width=1920 -height=1080 -rate20 --static-mesh-bake-budget=0 \
    --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
    --vram-perm-width=2048 --vram-perm-height=2048 --scene-size=800x450 \
    --frame-step-smoke=305 "--capture-frame=9=$out/$mode.png" \
    --no-fps '--property=FaerySettings.Show framerate=0' "--property=FaerySettings.$setting=$mode" \
    >"$out/$mode.log" 2>&1
done
cd "$OLDPWD"
python3 "$dir/check_visibility.py" "$out" "${@:4}"
