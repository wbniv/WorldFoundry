#!/usr/bin/env bash
# Keep the full-resolution About picture out of the standalone Dream.
set -euo pipefail
bash wflevels/crabs/build.sh
cp build/crabs/crabs/crabs.lev wflevels/crabs/crabs.lev
python3 scripts/aquarium_about.py crabs build/crabs/crabs-standalone.iff wflevels/crabs-standalone.iff
