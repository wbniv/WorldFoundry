#!/usr/bin/env bash
# Local probes only. Preserve the original APKs and their host identities.
set -euo pipefail
usage() {
    cat <<'EOF'
Usage: wflevels/feature_studies/pack-tv.sh [-h|--help] [ragdolls]

Writes build/feature-studies/<study>-tv/probe.apk for the beacon and reeds studies.
With `ragdolls`, writes only the ragdoll pile: it needs the current engine, so run
scripts/android-native-libs.sh first. Its probe also logs the engine's frame profile.
WF_PACK_APKS names a checkout that holds the two host APKs (default: this one).
EOF
}
case "${1:-}" in -h|--help) usage; exit 0 ;; ragdolls|"") ;; *) usage >&2; exit 2 ;; esac
cd "$(dirname "$0")/../.."
out=build/feature-studies
apks="${WF_PACK_APKS:-.}"
game=$apks/android/app/build/outputs/apk/impasto/release/worldfoundry-impasto-release.apk
companion=$apks/android/screensaver/build/outputs/apk/crabtanks/release/screensaver-crabtanks-release.apk
sdk="$HOME/android-sdk-local/build-tools/34.0.0"

pack() {
    local id=$1 apk=$2 title=${3:-} dir="$out/$1-tv"
    mkdir -p "$dir"
    wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
        "$out/$id-standalone.iff" -o "$dir/cd.iff"
    local files=(--file "assets/cd.iff=$dir/cd.iff")
    if [[ -n "$title" ]]; then
        printf '%s\n' "level $id-standalone.iff | $title" > "$dir/levels.manifest"
        files+=(--file "assets/levels.manifest=$dir/levels.manifest")
    fi
    if [[ "$id" == study_ragdoll_pile ]]; then
        echo --frame-profile > "$dir/wf_args.txt"
        files+=(--file "assets/wf_args.txt=$dir/wf_args.txt")
        scripts/apk-swap-native-libs.sh "$apk" build-docker/android-native "$dir/engine.apk"
        apk="$dir/engine.apk"
    fi
    python3 scripts/swap-apk-assets.py --apk "$apk" "${files[@]}" --out "$dir/probe.apk"
    "$sdk/apksigner" verify "$dir/probe.apk"
    "$sdk/zipalign" -c -p 4 "$dir/probe.apk"
    unzip -p "$dir/probe.apk" assets/cd.iff | cmp - "$dir/cd.iff"
    if [[ -n "$title" ]]; then
        unzip -p "$dir/probe.apk" assets/levels.manifest | cmp - "$dir/levels.manifest"
    else
        unzip -p "$dir/probe.apk" assets/controller.html | cmp - <(unzip -p "$apk" assets/controller.html)
    fi
}

if [[ "${1:-}" == ragdolls ]]; then
    pack study_ragdoll_pile "$companion" 'Ragdoll pile'
    exit
fi
pack study_beacon "$game"
pack study_reeds "$companion" 'Spectrum garden'
