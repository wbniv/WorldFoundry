#!/usr/bin/env bash
# Throwaway Phase 0 device APK: the lava lamp spike APK (the tidespike activities: level 0) with assets/cd.iff replaced
# by one Advent level and its package renamed org.worldfoundry.lavaspike -> org.worldfoundry.adventspk (the same length,
# swapped in the binary manifest and resource table), re-aligned and signed with the debug key. Not the Advent package.
#   bash wflevels/advent_24_buildings/device_test_apk.sh [dream|app|sky|sky-app|sky-low|fps|texture|atlas|probeN]   (probeN: the texture probe, with N-sized
#   room slots in assets/wf_args.txt; build it first with probe_build.sh N)
# docs/plans/2026-12-01-advent-24-buildings.md, Phase 0.
set -euo pipefail
case "${1:-}" in
    -h|--help) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; echo "Env: BASE_APK, OUT_DIR, ANDROID_BUILD_TOOLS"; exit 0 ;;
esac
MODE="${1:-dream}"
ADVENT_PACKAGE_ID="${ADVENT_PACKAGE_ID:-org.worldfoundry.adventspk}"
case "$MODE" in dream) LEVEL=advent_24_buildings_screensaver ;; app) LEVEL=advent_24_buildings ;;
    sky) LEVEL=advent_24_buildings_screensaver_night_sky_review ;;
    sky-app) LEVEL=advent_24_buildings_night_sky_review ;;
    sky-low) LEVEL=advent_24_buildings_screensaver_night_sky_diagnostic ;;
    fps) LEVEL=advent_24_buildings_screensaver_fps ;;
    texture) LEVEL=advent_24_buildings_screensaver_fps_texture_probe ;;
    atlas) LEVEL=advent_24_buildings_screensaver_fps_atlas_probe ;;
    probe[0-9]*) LEVEL=advent_24_buildings_$MODE ;; *) echo "mode: dream|app|sky|sky-app|sky-low|fps|texture|atlas|probeN" >&2; exit 2 ;; esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
TOOLS="${ANDROID_BUILD_TOOLS:-/home/will/android-sdk-local/build-tools/34.0.0}"
BASE_APK="${BASE_APK:-$ROOT/android/screensaver/build/outputs/apk/lavaspike/release/screensaver-lavaspike-release.apk}"
OUT_DIR="${OUT_DIR:-$ROOT/build/coordinator-artifacts/advent-24-phase0}"
mkdir -p "$OUT_DIR" build-docker/advent-24
scripts/in-linux-container.sh bash -c "set -euo pipefail; test -x wftools/cdpack-rs/target/release/cdpack || cargo build --release --quiet --manifest-path wftools/cdpack-rs/Cargo.toml
  wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth wflevels/$LEVEL-standalone.iff -o /build/advent-24/$LEVEL-cd.iff"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp "build-docker/advent-24/$LEVEL-cd.iff" "$WORK/cd.iff"
: > "$WORK/wf_args.txt"
if [[ "$MODE" == sky || "$MODE" == sky-app || "$MODE" == sky-low ]]; then
    # Match the release bundle: the one-room atlas is on the permanent page,
    # whose engine default accommodates it. Do not impose the old 1024 limit.
    printf '%s\n' '--vram-slot-width=2048' '--vram-slot-height=2048' > "$WORK/wf_args.txt"
elif [[ "$MODE" != texture ]]; then
    if [[ "$MODE" == probe* ]]; then N="${MODE#probe}"; else N=2048; fi
    printf -- '--vram-slot-width=%s\n--vram-slot-height=%s\n--vram-perm-width=1024\n--vram-perm-height=1024\n--vram-width=%s\n--vram-height=%s\n' \
        "$N" "$N" "$((2 * N))" "$N" > "$WORK/wf_args.txt"
else
    printf '%s\n' '--vram-slot-width=1024' '--vram-slot-height=1024' '--vram-perm-width=1024' \
        '--vram-perm-height=1024' '--vram-width=2048' '--vram-height=1024' > "$WORK/wf_args.txt"
fi
python3 -I - "$BASE_APK" "$WORK" "$ADVENT_PACKAGE_ID" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import sys
src = Path(sys.argv[1]); out = Path(sys.argv[2]); package = sys.argv[3]; level = (out / 'cd.iff').read_bytes(); count = 0
assert len(package) == len('org.worldfoundry.lavaspike') and package.startswith('org.worldfoundry.')
args = (out / 'wf_args.txt').read_bytes()
with ZipFile(src) as a, ZipFile(out / 'unsigned.apk', 'w') as b:
    for entry in a.infolist():
        if entry.filename.startswith('META-INF/') and entry.filename.upper().endswith(('.RSA', '.DSA', '.EC', '.SF', 'MANIFEST.MF')):
            continue
        payload = level if entry.filename == 'assets/cd.iff' else args if entry.filename == 'assets/wf_args.txt' else a.read(entry.filename)
        count += entry.filename == 'assets/cd.iff'
        if entry.filename in ('AndroidManifest.xml', 'resources.arsc'):
            for enc in ('utf-16-le', 'utf-8'):
                old_, new_ = 'org.worldfoundry.lavaspike'.encode(enc), package.encode(enc)
                assert len(old_) == len(new_)
                payload = payload.replace(old_, new_)
            assert 'org.worldfoundry.lavaspike'.encode('utf-16-le') not in payload
        b.writestr(entry, payload)
    if args and 'assets/wf_args.txt' not in a.namelist():
        b.writestr('assets/wf_args.txt', args)
assert count == 1, count
PY
"$TOOLS/zipalign" -p -f 4 "$WORK/unsigned.apk" "$WORK/aligned.apk"
"$TOOLS/apksigner" sign --ks "$HOME/.android/debug.keystore" --ks-key-alias androiddebugkey --ks-pass pass:android --key-pass pass:android \
    --out "$OUT_DIR/advent-$MODE.apk" "$WORK/aligned.apk"
"$TOOLS/apksigner" verify "$OUT_DIR/advent-$MODE.apk"
sha256sum "$OUT_DIR/advent-$MODE.apk"
