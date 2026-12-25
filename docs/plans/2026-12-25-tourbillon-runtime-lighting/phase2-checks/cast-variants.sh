#!/usr/bin/env bash
# The builds measured on cast1, then the shipped one again.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out=build-docker/cast; mkdir -p $out
one() { TOURBILLON_SETTINGS="$2" bash wflevels/triple_axis_tourbillon/build.sh > $out/$1.log 2>&1; cp wflevels/triple_axis_tourbillon-standalone.iff $out/$1.iff; echo built $1; }
R='Metal=Runtime light'
all() { echo "Rings=$1,Wheels=$1,Base and arms=$1,Dial=$1"; }
one hybrid "$(all Brushed)"
one rings "$R,Rings=Brushed"
one brushed "$R,$(all Brushed)"
one ggx "$R,$(all GGX)"
one mixed "$R,Rings=Brushed,Wheels=GGX,Base and arms=Watercolor,Dial=Cel"
one shipped ""
sha256sum $out/*.iff
