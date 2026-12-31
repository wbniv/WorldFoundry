#!/usr/bin/env bash
# Isolated comparison apps. Run after replay.py from the repository root.
set -euo pipefail
d=build-docker/maple-filter
cp "$(dirname "$0")/filter.gradle" "$d/filter.gradle"
for variant in pondfilter maplefilter; do
  if [[ "$variant" == pondfilter ]]; then level=bamboo_tipper_pond; label='Pond filter test'; else level=japanese_maple; label='Maple filter test'; fi
  mkdir -p "$d/$variant/assets" "$d/$variant/res/values"
  printf '<resources><string name="app_name">%s</string><string name="log_viewer_label">%s log</string></resources>\n' "$label" "$label" > "$d/$variant/res/values/strings.xml"
  wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth "$d/$level-standalone.iff" -o "$d/$variant/assets/cd.iff"
done
scripts/android-gradle.sh --init-script /src/build-docker/maple-filter/filter.gradle :app:assemblePondfilterRelease :app:assembleMaplefilterRelease --offline --max-workers=3
for variant in pondfilter maplefilter; do
  apk="android/app/build/outputs/apk/$variant/release/worldfoundry-$variant-release.apk"
  unzip -p "$apk" assets/cd.iff | cmp - "$d/$variant/assets/cd.iff"
  unzip -t "$apk" lib/armeabi-v7a/libwf_game.so
  out="$PWD/build/coordinator-artifacts/$variant/$(sha256sum "$apk" | cut -d' ' -f1).apk"
  mkdir -p "$(dirname "$out")"
  cp "$apk" "$out"
  cmp "$out" "$apk"
  echo "$out"
done
