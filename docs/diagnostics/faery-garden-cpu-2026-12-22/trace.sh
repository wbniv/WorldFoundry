#!/usr/bin/env bash
# From the repository root, pass desktop wf_game, the fixed Still IFF and an output folder.
set -euo pipefail
bin=$(realpath "$1")
fixed=$(realpath "$2")
mkdir -p "$3"
out=$(realpath "$3")
here=$(dirname "$(realpath "$0")")
walk=$PWD/wflevels/faery_garden-standalone.iff
cc -shared -fPIC -O2 "$here/trace.c" -o "$out/trace.so" -ldl -lcrypto -lGL
cd wfsource/source/game
export SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 WF_REST_PORT=0
for name in still ticking walk Houses "Window lights" "Bank trios" "Oak clusters" "Dial markers" "Hour blooms"; do
    level=$fixed
    export WF_WALL_CLOCK=2026-12-22T10:08:33@0
    extra=(--frame-step-smoke=30 "--capture-frame=9=$out/$name.png")
    case "$name" in
        still) ;;
        ticking) export WF_WALL_CLOCK=2026-12-22T10:08:33@1 ;;
        walk) level=$walk; export WF_WALL_CLOCK=2026-12-22T10:17:48@1 ;;
        *) extra=(--frame-step-smoke=10 "--property=FaerySettings.$name=0") ;;
    esac
    LD_PRELOAD="$out/trace.so" "$bin" "-L$level" --no-fps -width=1920 -height=1080 \
      -rate20 --static-mesh-bake-budget=0 --vram-width=4096 --vram-height=2048 \
      --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=2048 --vram-perm-height=2048 \
      '--property=FaerySettings.Show framerate=0' '--property=FaerySettings.Garden seed=121' \
      --scene-size=800x450 "${extra[@]}" >"$out/$name.log" 2>&1
done
python3 "$here/reuse.py" "$out"
