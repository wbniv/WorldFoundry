#!/usr/bin/env bash
set -euo pipefail

if [[ ! -f wflevels/clocks-menu.manifest ]]; then
  echo 'Run from the repository root.' >&2
  exit 2
fi

diagnostics=docs/diagnostics/clocks-checklist-2026-12-13
output="$diagnostics/tablet-roster-current"
apk="$PWD/$diagnostics/clocks-24h-fix.apk"
device=tablet-lenovo-tab-p11-pro-19a57145
mkdir -p "$output"

mapfile -t clock_ids < <(awk '$1 == "level" {sub(/-standalone\.iff$/, "", $2); print $2}' wflevels/clocks-menu.manifest)
for clock_id in "${clock_ids[@]}"; do
  # These three already have completed checks against this exact APK.
  case "$clock_id" in globe_sun_ring|train_loops|corolla_gauge) continue ;; esac
  if [[ ! "$clock_id" =~ ^[a-z0-9_]+$ ]]; then
    echo "Invalid manifest ID: $clock_id" >&2
    exit 2
  fi
  if [[ -f "$output/$clock_id-status.json" ]] &&
     python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["state"] == "completed" and d["error"] is None' "$output/$clock_id-status.json" 2>/dev/null; then
    echo "Already checked $clock_id"
    continue
  fi

  recipe="$output/$clock_id-recipe.json"
  printf '{"workflow":"check","app":"clocks","apk":"%s","duration":45,"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"%s"}}}\n' "$apk" "$clock_id" > "$recipe"
  echo "Checking $clock_id on $device"
  submitted="$(WF_CC_LARGE_APK=110000000 task chromecast:check DEVICE="$device" RECIPE="$recipe" ASYNC=true)"
  echo "$submitted" | tee "$output/$clock_id-submit.txt"
  if [[ ! "$submitted" =~ J-[0-9a-f]+ ]]; then
    echo "No coordinator job ID for $clock_id" >&2
    exit 1
  fi
  job_id="${BASH_REMATCH[0]}"
  task chromecast:watch JOB="$job_id" | tee "$output/$clock_id-watch.txt"
  task chromecast:status JOB="$job_id" > "$output/$clock_id-status.json"
  python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["state"] == "completed" and d["error"] is None, d' "$output/$clock_id-status.json"
  task chromecast:evidence JOB="$job_id" OUT="$output/$clock_id"
  printf '%s\t%s\n' "$clock_id" "$job_id" | tee -a "$output/jobs.tsv"
done
