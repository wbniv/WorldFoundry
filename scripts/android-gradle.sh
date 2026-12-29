#!/usr/bin/env bash
# android-gradle.sh: run the Android Gradle build in the Android build container. Every APK of this
# repository is built through it: the Taskfile's APK tasks, scripts/android-device-run.sh --build and
# the level scripts that package one. Plan: docs/plans/2026-12-29-android-apk-container-build.md.
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/android-gradle.sh [-h|--help] GRADLE_ARGS...

  scripts/android-gradle.sh :app:assembleQbertRelease
  scripts/android-gradle.sh :screensaver:assembleClocksRelease --offline

Runs `cd android && ./gradlew --console=plain GRADLE_ARGS...` in wf-android-build:local
(docker/Dockerfile.android-build; built on first use, or by `task android-build-image`). APKs land where
they always did: android/<module>/build/outputs/apk/<flavor>/<type>/. An argument that names a path in
this repository (-PwfClocksManifest=/home/.../clocks-menu.manifest) is rewritten to the container's /src.

A release APK has to be built this way: the release gate, which Gradle runs on each one, fails an APK
that a host's Gradle built (check container-build).

What it sets up:
  signing     ~/.android/debug.keystore, read-only. The release APKs are signed with it; without it the
              script stops, because a new key would make APKs that do not install over the existing apps.
  Gradle home the Docker volume wf-gradle-cache (Gradle itself and the dependencies). The first online
              run fills it; `task android-gradle-prime` does that without building an APK. Two builds
              cannot share it, so a second one waits for the first and says so.
  CMake cache android/<module>/.cxx is removed when it was made outside the container (it names host
              paths, and CMake refuses it). It is regenerable.
  SDK path    docker/android-local.properties stands in for android/local.properties, which is not changed.

Environment: those of scripts/in-linux-container.sh (WF_CONTAINER_MEMORY, WF_CONTAINER_CPUS,
WF_CONTAINER_NETWORK, WF_CONTAINER_ENV, WF_CONTAINER_MOUNTS).
EOF2
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
volume=wf-gradle-cache
log() { printf '%s android-gradle: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }

keystore="$HOME/.android/debug.keystore"
if [ ! -f "$keystore" ]; then
    log "FAIL no $keystore. A new key would sign an APK that cannot be installed over the apps already on the devices. Copy the keystore from the machine that built them." >&2
    exit 1
fi

# Gradle hands its cache locks over by a message on the loopback network, which two containers do not
# share: the second build would time out on a lock. So one build at a time, for every worktree of this user.
lock="${XDG_RUNTIME_DIR:-$HOME/.cache}/$volume.lock"
mkdir -p "$(dirname "$lock")"
exec 9>"$lock"
if ! flock -n 9; then
    log "waiting for another Android build to finish (it holds the Gradle cache $volume)"
    flock 9
fi

for cxx in "$root"/android/*/.cxx; do
    [ -d "$cxx" ] || continue
    while IFS= read -r cache; do
        home="$(sed -n 's/^CMAKE_HOME_DIRECTORY:INTERNAL=//p' "$cache")"
        if [ "$home" != /src ]; then
            rm -rf "$cxx"
            log "removed ${cxx#"$root"/} (its CMake cache was made in ${home:-an unknown directory}, not in the container)"
            break
        fi
    done < <(/usr/bin/find "$cxx" -name CMakeCache.txt)
done

mounts="$volume:/gradle $keystore:/android-user/debug.keystore:ro"
# Only over an existing file: mounting on a missing one would leave an empty file on the host.
if [ -f "$root/android/local.properties" ]; then
    mounts+=" $root/docker/android-local.properties:/src/android/local.properties:ro"
fi

args=()
for arg in "$@"; do args+=("${arg//"$root/"//src/}"); done

export WF_CONTAINER_IMAGE=android-build
export WF_CONTAINER_LABELS="${WF_CONTAINER_LABELS:-org.wbniv.project=WorldFoundry-wbniv org.wbniv.purpose=android-build org.wbniv.source=scripts/android-gradle.sh}"
export WF_CONTAINER_MOUNTS="${WF_CONTAINER_MOUNTS:+$WF_CONTAINER_MOUNTS }$mounts"
# shellcheck disable=SC2016  # expanded in the container
exec "$root/scripts/in-linux-container.sh" bash -c 'set -euo pipefail; cd /src/android && exec ./gradlew --console=plain "$@"' android-gradle "${args[@]}"
