#!/usr/bin/env bash
# Old and new texture packer on six levels. Expects the old source in build-docker/oldtextile and copies of the level folders in build-docker/pk.
set -euo pipefail
export CARGO_HOME=/build/cargo-home
( cd /build/oldtextile/wftools/textile-rs && CARGO_TARGET_DIR=/build/pk/told cargo build --release --offline -q 2>/dev/null )
( cd /src/wftools/textile-rs && CARGO_TARGET_DIR=/build/pk/tnew cargo build --release --offline -q 2>/dev/null )
O=/build/pk/told/release/textile; N=/build/pk/tnew/release/textile; ls -l $O $N
for d in faery_garden midnight_painters baseline lava_lamp cuckoo_village hour_tree; do
  ( cd /build/pk/$d; PAGEX=256 PAGEY=256 PERMPAGEX=256 PERMPAGEY=256 MIPMAP_TEXTURES= SEPARATE_TEXTURES= KEEPROOMPAGE=0
    if [ -f textile.flags ]; then . ./textile.flags; fi
    a=(); if [ -n "$MIPMAP_TEXTURES" ]; then a+=("-mipmap=$MIPMAP_TEXTURES"); fi
    if [ -n "$SEPARATE_TEXTURES" ]; then a+=("-separate=$SEPARATE_TEXTURES"); fi
    if [ "$KEEPROOMPAGE" = 1 ]; then a+=(-keeproompage); fi
    c=(-ini=$d.ini -Tlinux -transparent=0,0,0 -pagex=$PAGEX -pagey=$PAGEY -permpagex=$PERMPAGEX -permpagey=$PERMPAGEY -palx=256 -paly=8 -alignx=w -aligny=h -flipyout -powerof2size)
    mkdir -p o n; r1=0; r2=0
    "$O" "${c[@]}" "${a[@]}" -outdir=o >o.log 2>&1 || r1=$?
    "$N" "${c[@]}" "${a[@]}" -altx=0 -outdir=n >n.log 2>&1 || r2=$?
    s=DIFFERENT; if diff -r o n >/dev/null; then s=SAME; fi
    echo "$d: old exit $r1, new exit $r2, $(ls o | wc -l) files, $(cat o/* | wc -c) bytes, $s" )
done
