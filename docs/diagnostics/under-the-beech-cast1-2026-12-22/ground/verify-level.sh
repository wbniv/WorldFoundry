#!/usr/bin/env bash
# Fixed-time visual/geometry checks only. All timing data comes from Cast1.
set -eu
ulimit -c 0
d="$PWD/build-docker/beech-winter-check"
mkdir -p "$d"
gcc -DBEECH_COUNT_ONLY -fPIC -O2 -shared "$(dirname "$0")/../spill/probe.c" -lGL -ldl -o "$d/count.so"
cp engine/wf_game "$d/wf_game"
export OPENBLAS_NUM_THREADS=1 SDL_VIDEODRIVER=offscreen LP_NUM_THREADS=3
run=("$d/wf_game" -L"$PWD/wflevels/gnome_cuckoo_village-standalone.iff"
     -width=1920 -height=1080 -rate30 --cycles=1 --pacing-profile
     --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=2048 --vram-perm-height=2048
     "--property=BeechSettings.Show framerate=0" --frame-step-smoke=14)
capture() {
    local label=$1 season=$2 camera=$3 houses=$4 stamp=$5
    for choice in 0 1;do
        local f="$d/$label-$choice"
        LD_PRELOAD="$d/count.so" WF_WALL_CLOCK="$stamp@0" "${run[@]}" "--property=BeechSettings.Camera=$camera" \
            "--property=BeechSettings.Houses=$houses" "--property=BeechSettings.Season=$season" \
            "--property=BeechSettings.Adaptive winter ground=$choice" \
            "--property=BeechSettings.Skip unreachable lights=1" --capture-frame=10="$f.png" >"$f.log" 2>&1
        if grep -Ei 'zforth (compile )?error|^ERROR:|assertion failed' "$f.log"; then exit 1;fi
        test -s "$f.png"
    done
    python3 - "$d" "$label" "$season" <<'PY'
import sys,re
from PIL import Image
import numpy as np
from pathlib import Path
d,label,season=sys.argv[1:]
def counts(k):
    p=Path(d)/f"{label}-{k}.log"
    logs=p.read_text()
    frame=logs.split("frame-pacing:")[-2]
    return len(re.findall(r"^P ",frame,re.M))
a,b=counts(0),counts(1)
delta=b-a
# The camera in the burrow sees only the sides of four cells. Other
# cells may have no front-facing triangles and issue no GL command.
assert (0 < delta <= 16 if season=="2" else delta==0),(label,a,b)
if label=="tour":assert delta==16
left,right=[Image.open(Path(d)/f"{label}-{k}.png").convert("RGB") for k in range(2)]
diff=abs(np.array(left,dtype=int)-np.array(right,dtype=int)).max(axis=2)
changed=int((diff!=0).sum())
if season=="1":assert not changed
print(label,delta,changed,(diff>1).sum(),flush=True)
PY
}
capture woodland 1 1 100 12:00:05
capture clock 2 1 100 12:00:05
capture burrow 2 2 100 12:00:05
capture lantern 2 3 100 12:00:05
capture nohouses 2 0 0 12:12:43
capture tour 2 4 100 12:00:56
capture route1 2 0 100 00:02:33
capture route2 2 0 100 06:06:18
capture route3 2 0 100 17:10:12
capture route4 2 0 100 23:17:51
