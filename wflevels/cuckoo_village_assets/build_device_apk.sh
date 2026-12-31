#!/usr/bin/env bash
# Test-only APK uses the registered Seahorse host; restore the real APK afterward.
set -euo pipefail
case "${1:-}" in -h|--help) sed -n '2p' "$0" | sed 's/^# \{0,1\}//'; echo "Env: ANDROID_BUILD_TOOLS, SEAHORSE_APK, CUCKOO_TEST_DIR, CUCKOO_LEVEL"; exit 0 ;; esac
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
TOOLS="${ANDROID_BUILD_TOOLS:-/home/will/android-sdk-local/build-tools/34.0.0}"
ORIGINAL="${SEAHORSE_APK:-$ROOT/android/screensaver/build/outputs/apk/seahorse/release/screensaver-seahorse-release.apk}"
OUT="${CUCKOO_TEST_DIR:-/tmp/cuckoo-asset-device}"
LEVEL="${CUCKOO_LEVEL:-$ROOT/wflevels/cuckoo_village_assets-standalone.iff}"
mkdir -p "$OUT"
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth "$LEVEL" -o "$OUT/cd.iff"
python3 - "$ORIGINAL" "$OUT" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import sys
src=Path(sys.argv[1]);out=Path(sys.argv[2]);level=(out/'cd.iff').read_bytes();count=0
with ZipFile(src) as a, ZipFile(out/'unsigned.apk','w') as b:
    for entry in a.infolist():
        if entry.filename.startswith('META-INF/') and entry.filename.upper().endswith(('.RSA','.DSA','.EC','.SF','MANIFEST.MF')):
            continue
        if entry.filename=='assets/cd.iff':
            count+=1;payload=level
        else: payload=a.read(entry.filename)
        b.writestr(entry,payload)
assert count==1, count
PY
"$TOOLS/zipalign" -p -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
"$TOOLS/apksigner" sign --ks "$HOME/.android/debug.keystore" --ks-key-alias androiddebugkey --ks-pass pass:android --key-pass pass:android --out "$OUT/cuckoo-assets.apk" "$OUT/aligned.apk"
"$TOOLS/apksigner" verify "$OUT/cuckoo-assets.apk"
sha256sum "$OUT/cuckoo-assets.apk" "$ORIGINAL"
