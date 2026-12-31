#!/usr/bin/env bash
# Build every variant of the prayer-flag spike into wflevels/flag_spike_<variant>/ (Blender container).
set -euo pipefail
case "${1:-}" in
    -h|--help) sed -n '2p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
# shellcheck source=scripts/level-build.sh
source scripts/level-build.sh
wf_level_build "$0" "$@"
variants=("$@")
[[ ${#variants[@]} -gt 0 ]] || variants=(static deform deformlo pivot segment)
for v in "${variants[@]}"; do
    case "$v" in static|deform|deformlo|pivot|segment) ;; *) echo "Unknown flag variant: $v" >&2; exit 2 ;; esac
    WF_FLAG_VARIANT="$v" blender --background --python-exit-code 1 --python wflevels/flag_spike/generate.py | grep "flag actors"
    bash wftools/wf_blender/build_level_binary.sh "flag_spike_$v" | grep "✓" | tail -1
done
