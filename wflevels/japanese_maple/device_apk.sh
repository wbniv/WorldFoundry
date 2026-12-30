#!/usr/bin/env bash
# Pack the reviewed standalone level into its own APK and freeze a copy for the coordinator.
set -euo pipefail
cd "$(dirname "$0")/../.."
cargo build --quiet --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml
wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth \
    wflevels/japanese_maple-standalone.iff -o wflevels/japanese_maple-cd.iff
scripts/android-gradle.sh -PmapleLevel :app:assembleMapleRelease --offline --max-workers=3
apk=android/app/build/outputs/apk/maple/release/worldfoundry-maple-release.apk
unzip -p "$apk" assets/cd.iff | cmp - wflevels/japanese_maple-cd.iff
unzip -t "$apk" lib/armeabi-v7a/libwf_game.so
sha=$(sha256sum "$apk" | cut -d' ' -f1)
out="$PWD/build/coordinator-artifacts/japanese-maple/$sha.apk"
mkdir -p "$(dirname "$out")"
cp "$apk" "$out"
cmp "$apk" "$out"
printf 'Frozen maple APK %s\n' "$out"
