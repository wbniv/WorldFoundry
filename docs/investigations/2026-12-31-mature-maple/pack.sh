#!/usr/bin/env bash
# From the repository root, after replay.py. Keep the normal clock APK untouched.
set -euo pipefail
d=build-docker/maple-wood
v=pondwood
mkdir -p "$d/$v/assets" "$d/$v/res/values"
printf '<resources><string name="app_name">Maple wood test</string><string name="log_viewer_label">Maple wood log</string></resources>\n' > "$d/$v/res/values/strings.xml"
sed "s/'pondfilter','maplefilter'/'pondwood'/;s/maple-filter/maple-wood/g" docs/diagnostics/2026-12-31-maple/filter.gradle > "$d/wood.gradle"
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth "$d/bamboo_tipper_pond-standalone.iff" -o "$d/$v/assets/cd.iff"
scripts/android-gradle.sh --init-script /src/build-docker/maple-wood/wood.gradle :app:assemblePondwoodRelease --offline --max-workers=3
apk="android/app/build/outputs/apk/$v/release/worldfoundry-$v-release.apk"
unzip -p "$apk" assets/cd.iff | cmp - "$d/$v/assets/cd.iff"
unzip -t "$apk" lib/armeabi-v7a/libwf_game.so
out="$PWD/build/coordinator-artifacts/$v/$(sha256sum "$apk" | cut -d' ' -f1).apk"
mkdir -p "$(dirname "$out")"
cp "$apk" "$out"
cmp "$out" "$apk"
echo "$out"
