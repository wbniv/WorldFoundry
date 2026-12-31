#!/usr/bin/env bash
# in-linux-container.sh: run a command in the Linux test image (docker/Dockerfile.linux-test),
# in the Blender level-build image (docker/Dockerfile.blender: Ubuntu 26.04 with the host's Blender),
# or in the Android build image (docker/Dockerfile.android-build: the test image plus SDK and NDK;
# Gradle builds go through scripts/android-gradle.sh, which adds the Gradle cache and the signing key).
#
#   scripts/in-linux-container.sh ctest --test-dir /build
#   WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender --version
#
# The repo is mounted at /src and build-docker/ at /build, both as the calling
# user (no root-owned files). Core dumps are off and memory is capped, per the
# house rule for batch engine runs. Builds the image on first use.
#
# --init runs a minimal init as PID 1, so orphaned processes are reaped. Without
# it the command itself was PID 1 and never reaped them: a detached child that had
# exited stayed a zombie, `kill -0` still found it, and the macOS close-paths
# test's "gone within 10 s of Cmd-Q" check failed here though it passes on a Mac
# (triage 2026-11-26, docs/diagnostics/2026-11-26-pytest-triage.md).
set -euo pipefail

usage() {
    cat <<'EOF2'
Usage: scripts/in-linux-container.sh [-h|--help] COMMAND [ARGS...]

Runs COMMAND in a container with the repo at /src and build-docker/ at /build.
Environment:
  WF_CONTAINER_IMAGE    linux-test (default: wf-linux-test:local), blender
                        (wf-blender:local, docker/Dockerfile.blender: Foundry Linux's Blender 5.0.1)
                        or android-build (wf-android-build:local, docker/Dockerfile.android-build:
                        linux-test plus the Android SDK and NDK; for Gradle use scripts/android-gradle.sh)
  WF_CONTAINER_MEMORY   memory cap (default 12g)
  WF_CONTAINER_CPUS     CPU cap (default all)
  WF_CONTAINER_ENV      space-separated docker -e entries, NAME or NAME=VALUE (no
                        spaces inside an entry); NAME alone forwards the caller's value
  WF_CONTAINER_LABELS   space-separated docker --label entries, KEY=VALUE (no spaces
                        inside an entry), e.g. org.wbniv.purpose=local-ci
  WF_CONTAINER_NETWORK  docker --network value (default: Docker's default bridge)
  WF_CONTAINER_MOUNTS   space-separated extra bind mounts, HOST:CONTAINER[:ro] (no spaces
                        inside an entry), e.g. the Android SDK for the native-test APK:
                        /home/will/android-sdk-local:/opt/android-sdk:ro
  WF_LEVEL_TOOLS_STORE  the compiled level tools all checkouts share (default
                        ~/.cache/wf-level-tools, mounted at /level-tools; "off" for none):
                        scripts/level_tools.py
  WF_BLENDER_DOCKERFILE the Dockerfile for blender's first build (default Dockerfile.blender;
                        Dockerfile.blender.public where the lab registry is unreachable)
  WF_BLENDER_IMAGE      the blender image tag (default wf-blender:local)
EOF2
}
case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    "") usage >&2; exit 2 ;;
esac

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Build an image from its Dockerfile if it is not in the local store yet.
# Host networking for the build: package downloads then do not depend on Docker's bridge
# and its firewall rules (a stale ufw/iptables setup breaks the bridge's outbound traffic).
ensure_image() {
    local tag="$1" dockerfile="$2"
    docker image inspect "$tag" >/dev/null 2>&1 && return 0
    docker build --network=host -f "$root/docker/$dockerfile" -t "$tag" "$root/docker" >&2
}
case "${WF_CONTAINER_IMAGE:-linux-test}" in
    linux-test)
        image="wf-linux-test:local"
        ensure_image "$image" Dockerfile.linux-test ;;
    blender)
        image="${WF_BLENDER_IMAGE:-wf-blender:local}"
        docker image inspect "$image" >/dev/null 2>&1 \
            || WF_BLENDER_IMAGE="$image" "$root/scripts/build-blender-image.sh" --tools "${WF_BLENDER_DOCKERFILE:-Dockerfile.blender}" >&2 ;;
    android-build)
        image="wf-android-build:local"
        ensure_image wf-linux-test:local Dockerfile.linux-test   # its base
        ensure_image "$image" Dockerfile.android-build ;;
    *)
        echo "in-linux-container.sh: unknown WF_CONTAINER_IMAGE '${WF_CONTAINER_IMAGE}' (linux-test|blender|android-build)" >&2
        exit 2 ;;
esac
mkdir -p "$root/build-docker"
extra=()
[ -n "${WF_CONTAINER_CPUS:-}" ] && extra+=(--cpus "$WF_CONTAINER_CPUS")
[ -n "${WF_CONTAINER_NETWORK:-}" ] && extra+=(--network "$WF_CONTAINER_NETWORK")
for entry in ${WF_CONTAINER_ENV:-}; do
    extra+=(-e "$entry")
done
if [[ -n "${WF_SCHEMA_MISSING_FILE:-}" ]]; then
    extra+=(-e WF_SCHEMA_MISSING_FILE)
fi
for entry in ${WF_CONTAINER_LABELS:-}; do
    extra+=(--label "$entry")
done
for entry in ${WF_CONTAINER_MOUNTS:-}; do
    extra+=(-v "$entry")
done
# The level tools every checkout shares (scripts/level_tools.py).
tools_store="${WF_LEVEL_TOOLS_STORE:-$HOME/.cache/wf-level-tools}"
if [ "$tools_store" = off ]; then
    extra+=(-e WF_LEVEL_TOOLS_STORE=off)
else
    mkdir -p "$tools_store"
    extra+=(-v "$tools_store":/level-tools -e WF_LEVEL_TOOLS_STORE=/level-tools)
fi
# Files must come out owned by the calling user. A rootful daemon maps container
# uids 1:1, so run as $(id -u). A rootless daemon maps container uid 0 to the
# calling user and every other uid to an unprivileged sub-uid that cannot write
# the bind mounts, so there the calling user is --user 0:0.
user=(--user "$(id -u):$(id -g)")
security="$(docker info --format '{{.SecurityOptions}}' 2>/dev/null || true)"
case "$security" in *rootless*) user=(--user 0:0) ;; esac
exec docker run --rm --init \
    "${user[@]}" \
    --ulimit core=0 --memory "${WF_CONTAINER_MEMORY:-12g}" "${extra[@]}" \
    -v "$root":/src -v "$root/build-docker":/build -w /src \
    "$image" "$@"
