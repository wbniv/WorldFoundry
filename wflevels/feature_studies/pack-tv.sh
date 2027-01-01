#!/usr/bin/env bash
# Local probes only. Preserve the original APKs and their host identities.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=build/feature-studies
game=android/app/build/outputs/apk/impasto/release/worldfoundry-impasto-release.apk
companion=android/screensaver/build/outputs/apk/crabtanks/release/screensaver-crabtanks-release.apk
sdk="$HOME/android-sdk-local/build-tools/34.0.0"

pack() {
    local id=$1 apk=$2 dir="$out/$1-tv"
    mkdir -p "$dir"
    wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
        "$out/$id-standalone.iff" -o "$dir/cd.iff"
    local files=(--file "assets/cd.iff=$dir/cd.iff")
    if [[ "$id" == study_reeds ]]; then
        printf '%s\n' 'level study_reeds-standalone.iff | Spectrum garden' > "$dir/levels.manifest"
        files+=(--file "assets/levels.manifest=$dir/levels.manifest")
    fi
    python3 scripts/swap-apk-assets.py --apk "$apk" "${files[@]}" --out "$dir/probe.apk"
    "$sdk/apksigner" verify "$dir/probe.apk"
    "$sdk/zipalign" -c -p 4 "$dir/probe.apk"
    unzip -p "$dir/probe.apk" assets/cd.iff | cmp - "$dir/cd.iff"
    if [[ "$id" == study_reeds ]]; then
        unzip -p "$dir/probe.apk" assets/levels.manifest | cmp - "$dir/levels.manifest"
    else
        unzip -p "$dir/probe.apk" assets/controller.html | cmp - <(unzip -p "$apk" assets/controller.html)
    fi
}

pack study_beacon "$game"
pack study_reeds "$companion"
