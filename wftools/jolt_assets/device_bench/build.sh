#!/usr/bin/env bash
# Build the Jolt timing APK for a 32-bit Chromecast: boxes and ragdoll figures on one and three cores.
set -euo pipefail
usage() {
    cat <<'EOF'
Usage: wftools/jolt_assets/device_bench/build.sh [-h|--help]

Writes build/coordinator-artifacts/physicsbench.apk. Needs the converter's output in
build-docker/pile/tools (see ../README.md) and ~/.android/debug.keystore.
The app runs for about 75 seconds and lists its results on screen, ending with DONE.
EOF
}
case "${1:-}" in -h|--help) usage; exit 0 ;; "") ;; *) usage >&2; exit 2 ;; esac
here=wftools/jolt_assets/device_bench
if [ "${WF_BENCH_INSIDE:-}" != 1 ]; then
    cd "$(dirname "${BASH_SOURCE[0]}")/../../.."
    WF_CONTAINER_IMAGE=android-build WF_CONTAINER_ENV="WF_BENCH_INSIDE=1" \
    WF_CONTAINER_MOUNTS="$HOME/.android/debug.keystore:/tmp/debug.keystore:ro" \
        scripts/in-linux-container.sh bash "$here/build.sh"
    mkdir -p build/coordinator-artifacts
    cp build-docker/pile/bench/physicsbench.apk build/coordinator-artifacts/
    exit
fi
sdk=$ANDROID_HOME ndk=$ANDROID_HOME/ndk/26.2.11394342 jar=$ANDROID_HOME/platforms/android-34/android.jar
tools=$(printf '%s\n' "$sdk"/build-tools/* | sort -V | tail -1)
jolt=/src/engine/vendor/jolt-physics-5.5.0
out=/build/pile/bench
mkdir -p $out/assets $out/pkg/lib/armeabi-v7a $out/cls
baked=/build/pile/tools
"$baked/wf_jolt_assets" rig $jolt/Assets/Human.tof $out/assets/Human.bin
"$baked/wf_jolt_assets" animation $jolt/Assets/Human/dead_pose1.tof $out/assets/dead_pose1.bin
"$baked/wf_jolt_assets" scene $jolt/Assets/terrain2.bof $out/assets/terrain2.bin
cmake -S $here -B $out/native -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
    -DANDROID_ABI=armeabi-v7a -DANDROID_PLATFORM=26 -DANDROID_STL=c++_static -DCMAKE_BUILD_TYPE=Release -DJ=$jolt
cmake --build $out/native -j4
"$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip" -o $out/pkg/lib/armeabi-v7a/libbench.so $out/native/libbench.so
javac --release 11 -cp "$jar" -d $out/cls $here/Bench.java
"$tools/d8" --min-api 26 --output $out/pkg $out/cls/org/worldfoundry/physicsbench/*.class
"$tools/aapt2" link -o $out/raw.apk --manifest $here/AndroidManifest.xml -I "$jar" -A $out/assets
(cd $out/pkg && python3 - <<'EOF'
import os, zipfile
with zipfile.ZipFile("../raw.apk", "a", zipfile.ZIP_DEFLATED) as apk:
    for folder, _, files in os.walk("."):
        for name in files:
            apk.write(os.path.join(folder, name))
EOF
)
"$tools/zipalign" -f 4 $out/raw.apk $out/aligned.apk
"$tools/apksigner" sign --ks /tmp/debug.keystore --ks-pass pass:android --out $out/physicsbench.apk $out/aligned.apk
