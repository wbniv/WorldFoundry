#!/usr/bin/env bash
# Pack the reviewed standalone level into its own APK and freeze a copy for the coordinator.
set -euo pipefail
cd "$(dirname "$0")/../.."
cargo build --quiet --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
    wflevels/impasto_study-standalone.iff -o wflevels/impasto_study-cd.iff
scripts/android-gradle.sh -PimpastoLevel :app:assembleImpastoRelease --offline --max-workers=3
apk=android/app/build/outputs/apk/impasto/release/worldfoundry-impasto-release.apk
unzip -p "$apk" assets/cd.iff | cmp - wflevels/impasto_study-cd.iff
unzip -t "$apk" lib/armeabi-v7a/libwf_game.so
unzip -t "$apk" lib/arm64-v8a/libwf_game.so
sha=$(sha256sum "$apk" | cut -d' ' -f1)
out="$PWD/build/coordinator-artifacts/impasto-study/$sha.apk"
mkdir -p "$(dirname "$out")"
cp "$apk" "$out"
cmp "$apk" "$out"
printf 'Frozen impasto APK %s\n' "$out"
