#!/usr/bin/env bash
# Coverage only. The GL queries serialize the desktop driver.
set -eu
d="$PWD/build-docker/beech-ground"
p=docs/diagnostics/under-the-beech-cast1-2026-12-22/ground
if [[ ${WF_GROUND_SHARED_PIVOT:-0} == 1 ]];then d="$d-common";fi
export LP_NUM_THREADS=2 SDL_VIDEODRIVER=offscreen
ulimit -c 0
cp engine/wf_game "$d/wf_game"
run=("$d/wf_game" -L"$d/beech_ground-standalone.iff" -width=1920 -height=1080 -rate30
     --cycles=1 --pacing-profile --vram-slot-width=2048 --vram-slot-height=1024
     --vram-perm-width=2048 --vram-perm-height=2048 "--property=BeechSettings.Show framerate=0")
gcc -O2 -fPIC -shared "$p/../spill/probe.c" -lGL -ldl -o "$d/lateprobe.so"
for k in 0 3 1 2;do
    setting="--property=BeechSettings.Ground layout=$k"
    WF_WALL_CLOCK=12:00:05@0 "${run[@]}" "$setting" --frame-step-smoke=14 \
        --capture-frame=10="$d/fixed$k.png" >"$d/fixed$k.log" 2>&1
    grep -q "^GT $k 100" "$d/fixed$k.log"
    # Check the automatic cycle independently of property overrides.
    stamp=$(printf '12:00:%02d@0' "$((15*k+5))")
    WF_WALL_CLOCK="$stamp" "${run[@]}" --frame-step-smoke=14 \
        --capture-frame=10="$d/probe$k.png" >"$d/probe$k.log" 2>&1
    grep -q "^GT $k 100" "$d/probe$k.log"
    LD_PRELOAD="$d/lateprobe.so" WF_WALL_CLOCK=12:00:05@0 "${run[@]}" "$setting" \
        --frame-step-smoke=96 --capture-frame=93="$d/late$k.png" >"$d/late$k.log" 2>&1
done
