#!/usr/bin/env bash
# After FIXTURES=1 check_visibility.sh, reuse the same desktop build and two controls.
# Usage from repository root: bash check_toggle.sh IMAGE_DIRECTORY [BUILD_DIRECTORY]
set -eu
out=$(realpath "$1")
build=$(realpath "${2:-build-wf-game}")
dir=$(dirname "$(realpath "$0")")
c++ -std=c++17 -Iengine -c "$dir/toggle_fixtures.cpp" -o "$out/toggle.o"
(
  cd "$build"
  c++ -Wl,--wrap=glBlitFramebuffer -pthread "$out/toggle.o" \
    CMakeFiles/wf_game.dir/wfsource/source/hal/linux/platform_main.cc.o \
    -o "$out/toggle" libwfengine.a runtime-properties/libwf_attr_edit.a \
    liblua54.a libzforth.a libJolt.a -lGL -lGLU -lX11 -lm -lpthread -ldl
)
(
  cd wfsource/source/game
  export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 WF_REST_PORT=0
  export WF_WALL_CLOCK=2026-12-22T22:05:10@0
  LD_PRELOAD="$out/coverage.so:$out/probe.so" "$out/toggle" "-L$out/faery_garden-standalone.iff" \
    -width=1920 -height=1080 -rate20 --static-mesh-bake-budget=0 \
    --vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 \
    --vram-perm-width=2048 --vram-perm-height=2048 --scene-size=800x450 \
    --frame-step-smoke=305 "--capture-frame=9=$out/toggle.png" \
    --no-fps '--property=FaerySettings.Show framerate=0' \
    '--property=FaerySettings.Filter lights per draw=0' >"$out/toggle-live.log" 2>&1
)
python3 "$dir/check_fixtures.py" "$out" --toggle
