#!/usr/bin/env bash
# From the repository root, after prepare.py --lights. Use fresh scratch space.
set -eu
report=docs/diagnostics/under-the-beech-cast1-2026-12-22/spill
d=$PWD/build-docker/beech-spill
base=$PWD/build-docker/beech-lights
level=gnome_cuckoo_village
mkdir "$d"
cp -a "$base/$level" "$base/oas" "$d/"
cp "$base/$level/$level.lev" "$d/base.lev"
export WF_LEVEL_DIR="$d/$level" WF_LEVEL_OUT_DIR="$d" WF_OAD_DIR="$d/oas" WF_ROTATION_TIMER=1
export WF_WALL_CLOCK=12:00:05@0 SDL_VIDEODRIVER=offscreen
flags=(-width=1920 -height=1080 -rate30 --cycles=1 --pacing-profile
       --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=2048 --vram-perm-height=2048)
gcc -shared -fPIC -O2 "$report/probe.c" -lGL -ldl -o "$d/probe.so"
python3 "$report/probe.py"
bash wftools/wf_blender/build_level_binary.sh "$level"
for pass in full clip; do
    if [[ $pass == clip ]]; then
        rect=$(python3 "$report/rect.py")
        export BEECH_RECT="$rect"
    fi
    LD_PRELOAD="$d/probe.so" engine/wf_game -L"$d/$level-standalone.iff" "${flags[@]}" \
        --capture-frame=10="$d/$pass.png" --frame-step-smoke=107 >"$d/$pass.log" 2>&1
done
unset BEECH_RECT
python3 "$report/decode.py"
python3 "$report/build.py"
bash wftools/wf_blender/build_level_binary.sh "$level"
cp "$d/$level-standalone.iff" "$d/beech_spill-standalone.iff"
python3 scripts/pack-clocks-bundle.py --manifest "$d/clocks-menu.manifest" --output "$d/assets/cd.iff" --no-link
for mode in {0..7}; do
    run=(engine/wf_game -L"$d/beech_spill-standalone.iff" "${flags[@]}" "--property=BeechSettings.Spill test=$mode")
    LD_PRELOAD="$d/probe.so" "${run[@]}" --frame-step-smoke=96 >"$d/group$mode.log" 2>&1
    "${run[@]}" "--property=BeechSettings.Show framerate=0" --frame-step-smoke=14 \
        --capture-frame=10="$d/fixed$mode.png" >"$d/fixed$mode.log" 2>&1
    "${run[@]}" "--property=BeechSettings.Show framerate=0" --frame-step-smoke=96 \
        --capture-frame=93="$d/late$mode.png" >"$d/late$mode.log" 2>&1
done
python3 "$report/desktop.py"
