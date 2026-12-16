#!/usr/bin/env bash
set -euo pipefail
# dusk-variants.sh NAME: build build-docker/dusk/NAME-cd.iff, a one-level desktop pack of a patched copy of Gompa
# (the experiments of step 7 of ../2026-12-15-gompa-village-climb.md). Needs build-docker/dusk/monastery_village, a
# copy of wflevels/monastery_village. Run each pack with scripts/planted-cycle-desktop-run.sh in the linux-test
# container, WF_WALL_CLOCK=08:07:00 and --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=4096
# --vram-perm-height=2048 --vram-width=8192 --vram-height=4096.
#   day        Time of day Day
#   dusk       Time of day Dusk
#   dusk-nosky Dusk, the day and warm sky layers hidden (night dome only, opaque)
#   dusk-opaque Dusk, the day and warm sky layers drawn at opacity 1
#   dusk-alllit Dusk, every house's windows lit (the merged blocks)
case "${1:-}" in -h|--help|'') sed -n 3,12p "$0"; exit 0 ;; esac
name=$1
W="$(cd "$(dirname "$0")/../../.." && pwd)"
D=$W/build-docker/dusk
lev=$D/monastery_village/monastery_village.lev
cp $W/wflevels/monastery_village/monastery_village.lev "$lev"
python3 - "$lev" "$name" <<'E'
import sys
p, name = sys.argv[1], sys.argv[2]
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
rep("""{ 'DATA' 0l } { 'STR' "Local" } }  //Local|Dawn|Day|Dusk|Night""",
    """{ 'DATA' %dl } { 'STR' "%s" } }  //Local|Dawn|Day|Dusk|Night""" % ((2, 'Day') if name == 'day' else (3, 'Dusk')))
if name == 'dusk-nosky':
    rep('n  612 mg@ 0.01 > if 1 else 0 then 285 mg!', 'n  0 285 mg!')
    rep('n  870 mg@ 0.01 > if 1 else 0 then 286 mg!', 'n  0 286 mg!')
if name == 'dusk-opaque':
    rep('n  612 mg@ 3051 222 write-actor-mailbox', 'n  1 3051 222 write-actor-mailbox')
    rep('n  0.85 870 mg@ * 3051 223 write-actor-mailbox', 'n  1 3051 223 write-actor-mailbox')
if name == 'dusk-alllit':
    rep('n  606 mg@ 0.5 > 603 mg@ 1102.5 >= 603 mg@ 330 < | & if 1 else 0 then 872 mg!', 'n  1 872 mg!')
open(p, 'w').write(s)
E
cd $W
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash -c 'set -euo pipefail; cd /src; export WF_ROTATION_TIMER=1 WF_LEVEL_DIR=/build/dusk/monastery_village WF_LEVEL_OUT_DIR=/build/dusk; bash wftools/wf_blender/build_level_binary.sh monastery_village >/dev/null 2>&1; python3 scripts/attach_indexed_palette.py /build/dusk/monastery_village-standalone.iff /build/dusk/monastery_village/monastery-palettes.bin /build/dusk/monastery_village-standalone.iff >/dev/null; python3 wflevels/monastery_village/about.py /build/dusk/monastery_village-standalone.iff /build/dusk/monastery_village-standalone.iff >/dev/null'
/home/will/WorldFoundry-wbniv/wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth $D/monastery_village-standalone.iff -o $D/$name-cd.iff >/dev/null
echo "$name: $(cmp -l wflevels/monastery_village-standalone.iff $D/monastery_village-standalone.iff | wc -l) bytes differ from the committed level"
