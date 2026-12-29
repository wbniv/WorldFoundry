#!/usr/bin/env bash
# apk-swap-native-libs.sh: put freshly built native libraries into a copy of an existing
# release APK and sign it with the debug keystore, as the release builds are. For checking a
# native-only change (a link flag, an engine fix) on a device without rebuilding the levels
# an APK carries: a Clocks APK takes hours to rebuild from scratch, its libraries ten minutes
# (scripts/android-native-libs.sh). The Java code and assets stay those of the APK, so only
# use it when neither changed since that APK was built.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/apk-swap-native-libs.sh [-h|--help] APK LIBS_DIR OUT_APK

Copies APK to OUT_APK, replaces every lib/<abi>/<name>.so in it that LIBS_DIR also holds
(LIBS_DIR/lib/<abi>/<name>.so, the layout scripts/android-native-libs.sh writes), aligns the
result with zipalign and signs it with ~/.android/debug.keystore. A library the APK has and
LIBS_DIR lacks is an error: a half-swapped APK would mix two builds. Prints each replaced
library's size before and after, and the new APK's SHA-256.

Environment:
  WF_ANDROID_SDK   SDK holding build-tools/34.0.0 (default: the first of ANDROID_HOME,
                   ~/android-sdk-local and /usr/lib/android-sdk that has it)
EOF2
}
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ $# -eq 3 ] || { usage >&2; exit 2; }
apk="$(realpath "$1")" libs="$(realpath "$2")" out="$(realpath -m "$3")"
[ -f "$apk" ] || { echo "apk-swap-native-libs: no APK at $apk" >&2; exit 2; }
[ "$apk" != "$out" ] || { echo "apk-swap-native-libs: OUT_APK must differ from APK" >&2; exit 2; }
tools=""
for candidate in "${WF_ANDROID_SDK:-}" "${ANDROID_HOME:-}" "$HOME/android-sdk-local" /usr/lib/android-sdk; do
    if [ -n "$candidate" ] && [ -x "$candidate/build-tools/34.0.0/zipalign" ]; then
        tools="$candidate/build-tools/34.0.0"; break
    fi
done
[ -n "$tools" ] || { echo "apk-swap-native-libs: no SDK with build-tools/34.0.0" >&2; exit 2; }
keystore="$HOME/.android/debug.keystore"
[ -f "$keystore" ] || { echo "apk-swap-native-libs: no $keystore" >&2; exit 2; }

work="$(mktemp -d "${TMPDIR:-/tmp}/apk-swap.XXXXXXXX")"
trap 'rm -rf "$work"' EXIT
mapfile -t members < <(unzip -Z1 "$apk" 'lib/*/*.so')
[ "${#members[@]}" -gt 0 ] || { echo "apk-swap-native-libs: $apk holds no lib/<abi>/*.so" >&2; exit 2; }
for member in "${members[@]}"; do
    [ -f "$libs/$member" ] || { echo "apk-swap-native-libs: $libs/$member is missing (the APK has it)" >&2; exit 1; }
done
cp "$apk" "$work/unaligned.apk"
for member in "${members[@]}"; do
    before="$(unzip -Z -v "$apk" "$member" | sed -n 's/^ *uncompressed size: *\([0-9]*\).*/\1/p')"
    mkdir -p "$work/$(dirname "$member")"
    cp "$libs/$member" "$work/$member"
    printf '%s: %s -> %s bytes\n' "$member" "$before" "$(stat -c %s "$work/$member")"
done
(cd "$work" && zip -q -X -9 unaligned.apk "${members[@]}")
# The old signature no longer matches: drop it, then align and sign afresh.
zip -q -d "$work/unaligned.apk" 'META-INF/*.RSA' 'META-INF/*.SF' 'META-INF/MANIFEST.MF' >/dev/null 2>&1 || true
mkdir -p "$(dirname "$out")"
"$tools/zipalign" -f -p 4 "$work/unaligned.apk" "$out"
"$tools/apksigner" sign --ks "$keystore" --ks-pass pass:android --key-pass pass:android "$out"
"$tools/apksigner" verify "$out"
rm -f "$out.idsig"
printf '%s  %s\n' "$(sha256sum "$out" | cut -d' ' -f1)" "$out"
