#!/usr/bin/env bash
set -e
d="$PWD/build-docker/beech-ground"; level=gnome_cuckoo_village
export LP_NUM_THREADS=2 WF_LEVEL_DIR="$d/views/$level" WF_LEVEL_OUT_DIR="$d/views" WF_OAD_DIR="$d/oas" WF_ROTATION_TIMER=1
mkdir -p "$d/views"
cp -aT "$d/$level" "$WF_LEVEL_DIR"
python3 - "$WF_LEVEL_DIR/$level.lev" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
assert s.count(r'\nbb-wide\n')==1
p.write_text(s.replace(r'\nbb-wide\n',r'\n132 bb-setting 2 = if -9.45 bb-patch bb-home else 132 bb-setting 3 = if bb-lamp else bb-clock then then\n'))
PY
bash wftools/wf_blender/build_level_binary.sh "$level" >"$d/views/binary.log" 2>&1 || { tail -7 "$d/views/binary.log";exit 1; }
for camera in 1 2 3;do
 for k in 0 3;do
  WF_WALL_CLOCK=12:00:05@0 SDL_VIDEODRIVER=offscreen "$d/wf_game" -L"$d/views/$level-standalone.iff" -width=1920 -height=1080 -rate30 --cycles=1 --pacing-profile --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=2048 --vram-perm-height=2048 "--property=BeechSettings.Ground layout=$k" "--property=BeechSettings.Camera=$camera" "--property=BeechSettings.Show framerate=0" --frame-step-smoke=14 --capture-frame=10="$d/views/$camera-$k.png" >"$d/views/$camera-$k.log" 2>&1
  grep -q "^GT $k 100" "$d/views/$camera-$k.log"
 done
done
