#!/usr/bin/env bash
# Build the Marigold Plaza Phase 0 spike levels into build-docker/mcv-spike/ (Blender container), never into wflevels/.
#   bash wflevels/mexican_cuckoo_village/spikes/build.sh [VARIANT ...]     (default: mip0 mip1 mip0b fx)
# Each level lands as build-docker/mcv-spike/mcvs_<variant>-standalone.iff. MCV_TILE=256 cooks the tiling maps at the
# plan's starting 256 x 256 cells instead of 512 x 512; MCV_PAGE picks the page plan of the `page` variant. Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md (Phase 0).
set -euo pipefail
case "${1:-}" in
    -h|--help) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
cd "$ROOT"
if [ -z "${WF_IN_CONTAINER:-}" ]; then
    # level-build.sh forwards only its own prefixes; pass the spike's knobs through the container env by name
    export WF_CONTAINER_ENV="CARGO_HOME=/build/cargo-home MCV_TILE MCV_PAGE"
    MCV_TILE="${MCV_TILE:-512}" MCV_PAGE="${MCV_PAGE:-2048x2048}" WF_CONTAINER_IMAGE=blender WF_CONTAINER_NETWORK=host \
        exec scripts/in-linux-container.sh bash "wflevels/mexican_cuckoo_village/spikes/build.sh" "$@"
fi
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
OUT="$ROOT/build-docker/mcv-spike"
mkdir -p "$OUT"
variants=("$@")
[ ${#variants[@]} -gt 0 ] || variants=(mip0 mip1 mip0b fx)
for v in "${variants[@]}"; do
    MCV_SPIKE="$v" MCV_OUT="$OUT" blender --background --python-exit-code 1 \
        --python wflevels/mexican_cuckoo_village/spikes/generate.py 2>&1 | grep -E "^mcvs_|Error|error" || true
    [ -f "$OUT/mcvs_$v/mcvs_$v.lev" ] || { echo "no .lev for $v" >&2; exit 1; }
    # the Clocks packer refuses a level without the rotation timer (idle unless a rotating Dream sets its mailbox)
    WF_ROTATION_TIMER=1 WF_LEVEL_DIR="$OUT/mcvs_$v" WF_LEVEL_OUT_DIR="$OUT" \
        bash wftools/wf_blender/build_level_binary.sh "mcvs_$v" | grep -E "✓|textile|error" | tail -3
done
