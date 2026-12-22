#!/usr/bin/env bash
# Rebuild just the cast1 library in the prepared visibility APK. Run at repo root.
set -euo pipefail
work=$(realpath "$1")
sdk=${ANDROID_SDK_ROOT:-${ANDROID_HOME:?Set ANDROID_SDK_ROOT or ANDROID_HOME}}
ndk=$sdk/ndk/26.2.11394342
c=$sdk/cmake/3.22.1/bin
"$c/cmake" -G Ninja -S . -B "$work/android" -DCMAKE_MAKE_PROGRAM="$c/ninja" \
  -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=armeabi-v7a -DANDROID_PLATFORM=android-21 -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PROJECT_wf_game_INCLUDE="$PWD/android/screensaver/dream-project-hook.cmake" \
  -DWF_RUNTIME_DIAGNOSTICS=ON
"$c/ninja" -C "$work/android" -j4 wf_dream
"$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip" --strip-unneeded \
  -o "$work/arm.so" "$work/android/libwf_dream.so"
grep -aFq 'Skip unreachable lights' "$work/arm.so"
grep -aFq 'frame-pacing: wall-ns=' "$work/arm.so"
python3 scripts/swap-apk-assets.py --apk "$work/pair/pacing.apk" \
  --file "lib/armeabi-v7a/libwf_dream.so=$work/arm.so" --out "$work/pacing.apk"
sha256sum "$work/pacing.apk"
