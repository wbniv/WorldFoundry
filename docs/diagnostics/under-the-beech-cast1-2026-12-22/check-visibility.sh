#!/usr/bin/env bash
# Rebuild two scratch-only fixtures and compare eight deterministic desktop GL pairs.
# Run at the repository root after prepare.py --lights and a normal Færy Garden export.
set -euo pipefail
d="$PWD/build-docker/beech-lights"
ulimit -c 0
export WF_LEVEL_OUT_DIR="$d" WF_ROTATION_TIMER=1
cp -aT "$d/beech_bench" "$d/near"
python3 - <<'PY'
from pathlib import Path
from re import subn
p=Path("build-docker/beech-lights/near/beech_bench.lev")
s,n=subn(r'6\.489999[0-9]+\(1\.15\.16\)', '-6.0000000000000000(1.15.16)',p.read_text())
assert n==1,n
p.write_text(s)
PY
WF_OAD_DIR="$d/floor-oas" WF_LEVEL_DIR="$d/near" bash wftools/wf_blender/build_level_binary.sh beech_bench >"$d/near.log" 2>&1 || { tail -9 "$d/near.log";exit 1; }
cp "$d/beech_bench-standalone.iff" "$d/near.iff"
cp -aT wflevels/faery_garden "$d/faery_garden"
cp -aT wfsource/source/oas "$d/garden-oas"
sed -i '/^TYPEFOOTER/i\    @include light_visibility.inc' "$d/garden-oas/faerysettings.oas"
root=$PWD
(
    cd "$d/garden-oas"
    "$root"/wftools/oas2oad-rs/target/debug/oas2oad --prep="$root/wftools/prep/prep" \
        --types=types3ds.s --objects-lc=objects.lc -o faerysettings.oad faerysettings.oas
)
WF_OAD_DIR="$d/garden-oas" WF_LEVEL_DIR="$d/faery_garden" bash wftools/wf_blender/build_level_binary.sh faery_garden >"$d/garden.log" 2>&1 || { tail -9 "$d/garden.log"|cut -c1-146;exit 1; }
cp "$d/faery_garden-standalone.iff" "$d/garden.iff"
for key in plane-12:00:05 near-12:00:05 town-12:00:05 lamp-22:27:16 still-22:27:16 \
           walk-12:23:03 garden0-22:17:48 garden1-22:17:48; do
    label=${key%-*}
    stamp=${key#*-}
    src="$d/beech_${label}base-standalone.iff"
    cls=BeechSettings
    opts=()
    case "$label" in
        still|lamp|walk)
            src=wflevels/gnome_cuckoo_village-standalone.iff
            cam=1
            if [ "$label" = lamp ]; then cam=3; fi
            if [ "$label" = walk ]; then cam=0; fi
            opts+=("--property=BeechSettings.Camera=$cam" "--property=BeechSettings.Houses=100")
            ;;
        garden*)
            src="$d/garden.iff"
            cls=FaerySettings
            opts+=("--property=FaerySettings.Camera motion=0"
                   "--property=FaerySettings.Static batching=${label#garden}"
                   "--property=FaerySettings.Frustum culling=1")
            ;;
        near) src="$d/near.iff" ;;
    esac
    for on in 0 1; do
        f="$d/check-$key.$on"
        WF_WALL_CLOCK="$stamp@0" SDL_VIDEODRIVER=offscreen engine/wf_game \
            -L"$src" -width=1920 -height=1080 -rate30 "--property=$cls.Show framerate=0" \
            "--property=$cls.Skip unreachable lights=$on" "${opts[@]}" \
            --capture-frame=10="$f.png" --frame-step-smoke=14 --cycles=1 --pacing-profile \
            --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=2048 \
            --vram-perm-height=2048 > "$f.log" 2>&1 || { tail -10 "$f.log"; exit 1; }
        grep -q 'capture frame 10' "$f.log"
        test -s "$f.png"
    done
    cmp "$d/check-$key.0.png" "$d/check-$key.1.png"
    echo "$key identical"
done
python3 - <<'PY'
from pathlib import Path
import numpy as np
from PIL import Image
d = Path("build-docker/beech-lights")
a, b = (np.asarray(Image.open(d / f"check-{key}-12:00:05.1.png")) for key in ("plane","near"))
assert a.shape[:2] == b.shape[:2] == (1080, 1920)
n = np.any(a != b, axis=2).sum()
assert n > 0
print("Pixels changed by moving the light", n)
PY
