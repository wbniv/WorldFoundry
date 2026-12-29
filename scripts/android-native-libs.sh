#!/usr/bin/env bash
# android-native-libs.sh: build the two Android native libraries (libwf_game.so for the game
# apps, libwf_dream.so for the screensavers) for both ABIs, Release, the way Gradle builds
# them, without assembling an APK. The release gate checks the result
# (scripts/release-gate.sh --android-libs), so a link change can be checked in ten minutes
# and without any level's assets. Plan: docs/plans/2026-12-29-release-gate.md.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/android-native-libs.sh [-h|--help] [--abi ABI]... [--out DIR]

Configures CMakeLists.txt with the NDK toolchain file (Release, android-21, the screensaver's
dream-project-hook.cmake so wf_dream exists) and builds the targets wf_game and wf_dream, once
per ABI. Stripped copies, as an APK carries them, land in
  DIR/lib/<abi>/libwf_game.so and DIR/lib/<abi>/libwf_dream.so

  --abi ABI   arm64-v8a or armeabi-v7a; repeat for both (default: both)
  --out DIR   work and output directory (default build-docker/android-native)

Runs on the host, like the Gradle APK builds: the NDK is not in the build container.
Environment:
  WF_ANDROID_SDK   the SDK to use. Default: the first of ANDROID_HOME, ~/android-sdk-local and
                   /usr/lib/android-sdk that holds ndk/26.2.11394342 (and cmake/3.22.1)
EOF2
}

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$root/build-docker/android-native"
abis=()
while [ $# -gt 0 ]; do
    case "$1" in
        -h|--help) usage; exit 0 ;;
        --abi) [ $# -ge 2 ] || { usage >&2; exit 2; }; abis+=("$2"); shift 2 ;;
        --out) [ $# -ge 2 ] || { usage >&2; exit 2; }; out="$2"; shift 2 ;;
        *) usage >&2; exit 2 ;;
    esac
done
[ "${#abis[@]}" -gt 0 ] || abis=(arm64-v8a armeabi-v7a)

ndk_version=26.2.11394342          # android/app/build.gradle.kts ndkVersion
sdk=""
for candidate in "${WF_ANDROID_SDK:-}" "${ANDROID_HOME:-}" "$HOME/android-sdk-local" /usr/lib/android-sdk; do
    if [ -n "$candidate" ] && [ -f "$candidate/ndk/$ndk_version/build/cmake/android.toolchain.cmake" ]; then
        sdk="$candidate"; break
    fi
done
[ -n "$sdk" ] || { echo "android-native-libs: no SDK with ndk/$ndk_version (looked in WF_ANDROID_SDK, ANDROID_HOME, ~/android-sdk-local, /usr/lib/android-sdk; task android-sdk-install)" >&2; exit 2; }
ndk="$sdk/ndk/$ndk_version"
cmake_dir="$sdk/cmake/3.22.1/bin"
[ -x "$cmake_dir/cmake" ] || { echo "android-native-libs: no CMake at $cmake_dir" >&2; exit 2; }
[ -d "$root/engine/vendor/jolt-physics-5.5.0" ] || { echo "android-native-libs: Jolt is not unpacked (task vendor-unpack)" >&2; exit 2; }
strip="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip"

log() { printf '%s android-native-libs: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }

for abi in "${abis[@]}"; do
    case "$abi" in arm64-v8a|armeabi-v7a) ;; *) echo "android-native-libs: unknown ABI $abi" >&2; exit 2 ;; esac
    build="$out/build/$abi"
    mkdir -p "$build" "$out/lib/$abi"
    log "$abi: configure"
    "$cmake_dir/cmake" -S "$root" -B "$build" -G Ninja -DCMAKE_MAKE_PROGRAM="$cmake_dir/ninja" \
        -DCMAKE_TOOLCHAIN_FILE="$ndk/build/cmake/android.toolchain.cmake" \
        -DANDROID_ABI="$abi" -DANDROID_PLATFORM=android-21 -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_LIBRARY_OUTPUT_DIRECTORY="$build/lib" \
        -DCMAKE_PROJECT_wf_game_INCLUDE="$root/android/screensaver/dream-project-hook.cmake" \
        >"$build/configure.log" 2>&1 || { tail -30 "$build/configure.log" >&2; exit 1; }
    log "$abi: build wf_game and wf_dream"
    if ! "$cmake_dir/cmake" --build "$build" --target wf_game wf_dream >"$build/build.log" 2>&1; then
        grep -m1 -A25 '^FAILED' "$build/build.log" >&2 || tail -30 "$build/build.log" >&2
        exit 1
    fi
    for lib in libwf_game.so libwf_dream.so; do
        "$strip" --strip-unneeded -o "$out/lib/$abi/$lib" "$build/lib/$lib"
        log "$abi: $lib $(stat -c %s "$out/lib/$abi/$lib") bytes stripped"
    done
done
