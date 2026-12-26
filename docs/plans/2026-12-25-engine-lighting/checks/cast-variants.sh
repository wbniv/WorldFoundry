#!/usr/bin/env bash
# The builds to measure on cast1 for steps 1 to 3, then the shipped one again: build-docker/cast4/<name>.iff.
# Every step alone, on one lamp and Brushed metal everywhere (the best look of Phase 2); then all together.
set -euo pipefail
case "${1:-}" in -h|--help) sed -n '2,3p' "$0"; exit 0 ;; esac
cd "$(git rev-parse --show-toplevel)"
out=build-docker/cast4; mkdir -p "$out"
one() { TOURBILLON_SETTINGS="$2" bash wflevels/triple_axis_tourbillon/build.sh > "$out/$1.log" 2>&1; cp wflevels/triple_axis_tourbillon-standalone.iff "$out/$1.iff"; echo "built $1"; }
B='Rings=Brushed,Wheels=Brushed,Base and arms=Brushed,Dial=Brushed'
one sun1 "$B,Lighting=One lamp"                                       # the first half of Phase 3, to compare with
one sun3 "$B,Lighting=Showcase"
one near "$B,Lighting=One lamp,Lamp distance=20"                      # step 1
one spot "$B,Lighting=One lamp,Lamp distance=20,Spread=40"
one nearplain "Lighting=One lamp,Lamp distance=20"                    # step 1 without metal
one shade1 "$B,Lighting=One lamp,Ring shadows=1"                     # step 2
one shade3 "$B,Lighting=Showcase,Ring shadows=1"
one strip "$B,Lighting=One lamp,Lamp shape=Strip"                     # step 3
one all1 "$B,Lighting=One lamp,Lamp distance=20,Spread=60,Lamp shape=Strip,Ring shadows=1"
one all3 "$B,Lighting=Showcase,Lamp distance=20,Spread=60,Lamp shape=Strip,Ring shadows=1"
one ship ""
sha256sum "$out"/*.iff
