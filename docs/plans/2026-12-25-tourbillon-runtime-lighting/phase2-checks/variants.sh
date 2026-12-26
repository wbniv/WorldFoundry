#!/usr/bin/env bash
# Works on commit 1640749fb. Phase 3 replaced the test lights by the Lighting row: TOURBILLON_SETTINGS='Lighting=One lamp'.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
out=build-docker/variants; mkdir -p $out
one() { env "$2" bash wflevels/triple_axis_tourbillon/build.sh > $out/$1.log 2>&1; cp wflevels/triple_axis_tourbillon-standalone.iff $out/$1.iff; cp wflevels/triple_axis_tourbillon/actor-map.json $out/$1.json; echo built $1; }
one aimed TOURBILLON_TEST_LIGHT=aimed
one two TOURBILLON_TEST_LIGHT=two
one default TOURBILLON_TEST_LIGHT=
