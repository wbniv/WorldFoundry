#!/usr/bin/env bash
# Build both versions from the worktree root; needs textured.patch and common.py beside this script.
set -euo pipefail
case "${1:-}" in -h|--help) sed -n 2p "$0"; exit 0;; esac
O=$(cd "$(dirname "$0")" && pwd); L=wflevels/mondriaan_cuckoo_village; export WF_ROTATION_TIMER=1
for v in textured solid; do
  git checkout -q -- $L
  [ $v = solid ] || git apply "$O/textured.patch"
  python3 "$O/common.py"
  bash $L/build.sh > "$O/build-$v.log" 2>&1 || { echo "$v FAILED"; grep -nE 'Error|File "' "$O/build-$v.log" | tail -6; exit 1; }
  cp $L-standalone.iff "$O/$v-standalone.iff"; cp $L/mondriaan_cuckoo_village.lev "$O/$v.lev"; cp $L/actor-map.json "$O/$v-map.json"
  [ $v = solid ] || cp $L/Perm.tga "$O/textured-Perm.tga"
  tail -3 "$O/build-$v.log"
done
cmp "$O/solid-map.json" "$O/textured-map.json" && echo "same actors"
ls -la "$O"/*.iff
