#!/usr/bin/env bash
# tourbillon-lighting-probe.sh: a WF Clocks probe pack for the tourbillon's runtime lighting study, made from an
# existing Clocks APK by swapping its bundle. No Gradle, so the engine is exactly the one in APK.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/tourbillon-lighting-probe.sh APK OUT.apk ID=STANDALONE.iff [ID=STANDALONE.iff ...]

Packs the given levels, in order, into a copy of APK with --frame-profile on, so the log carries CPU and GPU time.
OPEN_FORM=Sheet in the environment also opens each level's settings form on that sheet, with no button pressed
(OPEN_FORM=- for the first sheet).
Each ID is what the org.worldfoundry.screensaver.LEVEL extra takes.
Plan: docs/plans/2026-12-25-tourbillon-runtime-lighting.md
EOF2
}
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ $# -ge 3 ] || { usage >&2; exit 2; }
cd "$(dirname "$0")/.."
apk=$1 out=$2; shift 2
d=build-docker/tourbillon-lighting/pack
rm -rf "$d"; mkdir -p "$d"
printf '%s\n' 'title WF Clocks (tourbillon lighting study)' 'prompt Choose a clock' > "$d/levels.manifest"
for pair in "$@"; do
    cp "${pair#*=}" "$d/${pair%%=*}-standalone.iff"
    echo "level ${pair%%=*}-standalone.iff | ${pair%%=*} | ${pair%%=*}" >> "$d/levels.manifest"
done
# A test APK (task build-clocks-tourbillon-test-apk) carries no engine flags: take the ones the pack ships with.
unzip -p "$apk" assets/wf_args.txt > "$d/wf_args.txt" 2>/dev/null || git show HEAD:android/screensaver/src/clocks/assets/wf_args.txt > "$d/wf_args.txt"
echo '--frame-profile' >> "$d/wf_args.txt"
case "${OPEN_FORM:-}" in '') ;; -) echo '--open-form' >> "$d/wf_args.txt" ;; *) echo "--open-form=$OPEN_FORM" >> "$d/wf_args.txt" ;; esac
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh python3 scripts/pack-clocks-bundle.py --manifest "$d/levels.manifest" --output "$d/cd.iff" --no-link
python3 scripts/swap-apk-assets.py --apk "$apk" --file "assets/cd.iff=$d/cd.iff" --file "assets/wf_args.txt=$d/wf_args.txt" --file "assets/levels.manifest=$d/levels.manifest" --out "$out"
sha256sum "$out"
