#!/usr/bin/env bash
# Usage: ECJ=/path/to/ecj-3.38.0.jar bash build-probe.sh CLOCKS.apk
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
apk=$(realpath "${1:?supply the Walden Clocks APK}")
ecj=$(realpath "${ECJ:?supply the Eclipse compiler jar}")
sdk=${ANDROID_HOME:-$HOME/android-sdk-local}
b=$sdk/build-tools/34.0.0
jar=$sdk/platforms/android-34/android.jar
work=$(mktemp -d)
echo "Building in $work"
cd "$work"
mkdir -p assets lib/armeabi-v7a classes
g++ -O3 -std=c++17 "$src/lzss.cpp" -lpng -o lzss
for f in walden_pond.png tide_harbour.png midnight_painters.png; do
    unzip -jq "$apk" "assets/loading/$f"
    magick "$f" -strip -quality 92 "$f.92.webp"
    magick "$f" -strip -sampling-factor 4:4:4 -quality 90 "$f.90.jpg"
    SAVE_565=1 ./lzss "$f"
    cp "$f" "$f".{raw,rgb565,rgb565-up,90.jpg,92.webp} assets/
done
"$sdk"/ndk/26.2.11394342/toolchains/llvm/prebuilt/linux-x86_64/bin/armv7a-linux-androideabi24-clang++ -O3 -static-libstdc++ -fPIC -shared "$src/probe.cpp" -ljnigraphics -landroid -o lib/armeabi-v7a/libartprobe.so
java -jar "$ecj" -proc:none -8 -bootclasspath "$jar" -d classes "$src/Probe.java"
"$b/d8" --lib "$jar" --min-api 24 classes/org/worldfoundry/artprobe/Probe.class
"$b/aapt" package -f -M "$src/AndroidManifest.xml" -I "$jar" -F base.apk
zip -q -0 -r base.apk lib assets classes.dex
"$b/zipalign" -f 4 base.apk aligned.apk
"$b/apksigner" sign --ks "$HOME/.android/debug.keystore" --ks-pass pass:android --out probe.apk aligned.apk
"$b/aapt" dump badging probe.apk |grep -E 'launchable|package:'
