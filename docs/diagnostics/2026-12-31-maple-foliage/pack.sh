#!/usr/bin/env bash
# Run at the repository root after rebuilding both levels and running foliage.py.
set -euo pipefail
d=build-docker/maple-foliage
mkdir -p "$d"
sed "s/'pondfilter','maplefilter'/'pondmaple','pondfoliage'/;s/maple-filter/maple-foliage/g" docs/diagnostics/2026-12-31-maple/filter.gradle > "$d/pond.gradle"
pack() {
    local variant=$1 label=$2 level=$3
    mkdir -p "$d/$variant/assets" "$d/$variant/res/values"
    printf '<resources><string name="app_name">%s</string><string name="log_viewer_label">%s log</string></resources>\n' "$label" "$label" > "$d/$variant/res/values/strings.xml"
    wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth "$level" -o "$d/$variant/assets/cd.iff"
}
pack pondmaple 'Bamboo Tipper and Pond' wflevels/bamboo_tipper_pond-standalone.iff
pack pondfoliage 'Maple foliage benchmark' "$d/bamboo_tipper_pond-standalone.iff"
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth wflevels/japanese_maple-standalone.iff -o wflevels/japanese_maple-cd.iff
scripts/android-gradle.sh -PmapleLevel --init-script /src/build-docker/maple-foliage/pond.gradle \
    :app:assemblePondfoliageRelease :app:assemblePondmapleRelease :app:assembleMapleRelease --offline --max-workers=3
for variant in pondfoliage pondmaple maple; do
    apk="android/app/build/outputs/apk/$variant/release/worldfoundry-$variant-release.apk"
    cdfile="$d/$variant/assets/cd.iff"
    if [[ $variant == maple ]]; then cdfile=wflevels/japanese_maple-cd.iff; fi
    unzip -p "$apk" assets/cd.iff | cmp - "$cdfile"
    unzip -t "$apk" lib/armeabi-v7a/libwf_game.so
    out="$PWD/build/coordinator-artifacts/$variant/$(sha256sum "$apk" | cut -d' ' -f1).apk"
    mkdir -p "$(dirname "$out")"
    cp "$apk" "$out"
    cmp "$out" "$apk"
    echo "$out" | tee "$d/$variant.path"
done
