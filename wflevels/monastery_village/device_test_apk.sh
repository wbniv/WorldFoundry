#!/usr/bin/env bash
# Isolated Cloudgate Gompa review APK, with FPS visible; does not replace WF Clocks.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
TOOLS="${ANDROID_BUILD_TOOLS:-/home/will/android-sdk-local/build-tools/34.0.0}"
BASE="$ROOT/android/screensaver/build/outputs/apk/lavaspike/release/screensaver-lavaspike-release.apk"
OUT="$ROOT/build/coordinator-artifacts/gompa-prayer-wheel-review"
mkdir -p "$OUT" build-docker/gompa-review
scripts/in-linux-container.sh bash -c 'set -euo pipefail
  test -x wftools/cdpack-rs/target/release/cdpack || cargo build --release --quiet --manifest-path wftools/cdpack-rs/Cargo.toml
  wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth wflevels/monastery_village-standalone.iff -o /build/gompa-review/cd.iff'
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp build-docker/gompa-review/cd.iff "$WORK/cd.iff"
printf '%s\n' '--property=MonasterySettings.Show framerate=1' '--vram-slot-width=1024' '--vram-slot-height=1024' \
    '--vram-perm-width=1024' '--vram-perm-height=1024' '--vram-width=4096' '--vram-height=2048' > "$WORK/wf_args.txt"
python3 -I - "$BASE" "$WORK" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import sys
base, out = map(Path, sys.argv[1:])
old, new = 'org.worldfoundry.lavaspike', 'org.worldfoundry.gompatest'
assert len(old) == len(new)
with ZipFile(base) as src, ZipFile(out / 'unsigned.apk', 'w') as dst:
    for entry in src.infolist():
        if entry.filename.startswith('META-INF/') and entry.filename.upper().endswith(('.RSA', '.DSA', '.EC', '.SF', 'MANIFEST.MF')):
            continue
        payload = ((out / 'cd.iff').read_bytes() if entry.filename == 'assets/cd.iff' else
                   (out / 'wf_args.txt').read_bytes() if entry.filename == 'assets/wf_args.txt' else src.read(entry.filename))
        if entry.filename in ('AndroidManifest.xml', 'resources.arsc'):
            for enc in ('utf-16-le', 'utf-8'):
                payload = payload.replace(old.encode(enc), new.encode(enc))
        dst.writestr(entry, payload)
    if 'assets/wf_args.txt' not in src.namelist():
        dst.writestr('assets/wf_args.txt', (out / 'wf_args.txt').read_bytes())
PY
"$TOOLS/zipalign" -p -f 4 "$WORK/unsigned.apk" "$WORK/aligned.apk"
"$TOOLS/apksigner" sign --ks "$HOME/.android/debug.keystore" --ks-key-alias androiddebugkey --ks-pass pass:android \
    --key-pass pass:android --out "$OUT/gompa-review.apk" "$WORK/aligned.apk"
"$TOOLS/apksigner" verify "$OUT/gompa-review.apk"
sha256sum "$OUT/gompa-review.apk"
