#!/usr/bin/env bash
# The builds measured on cast1 in Phase 3, then the shipped one again: build-docker/cast3/<name>.iff.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out=build-docker/cast3; mkdir -p $out
one() { TOURBILLON_SETTINGS="$2" bash wflevels/triple_axis_tourbillon/build.sh > $out/$1.log 2>&1; cp wflevels/triple_axis_tourbillon-standalone.iff $out/$1.iff; echo built $1; }
P='Rings=Brushed,Wheels=Brushed,Base and arms=Brushed,Dial=Brushed'    # on the painted pictures, the best look of Phase 2
R="Metal=Runtime light,$P"
one lamp1 "$P,Lighting=One lamp"
one lamp2 "$P,Lighting=Two lamps"
one lamp3 "$P,Lighting=Showcase"
one lamp3rt "$R,Lighting=Showcase"
for depth in 0 50; do for opacity in 100 70; do
    one ship-d$depth-o$opacity "Form depth=$depth,Form opacity=$opacity"
    one lamp3-d$depth-o$opacity "$P,Lighting=Showcase,Form depth=$depth,Form opacity=$opacity"
done; done
one lamp1-d50-o70 "$P,Lighting=One lamp,Form depth=50,Form opacity=70"
one lamp3plain-d50-o70 "Lighting=Showcase,Form depth=50,Form opacity=70"
one ship ""
sha256sum $out/*.iff
