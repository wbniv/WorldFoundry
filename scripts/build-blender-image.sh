#!/usr/bin/env bash
# Build the Blender level-build image: Blender and the compilers, then this checkout's level tools.
set -euo pipefail
usage() {
    cat <<'EOF'
Usage: scripts/build-blender-image.sh [-h|--help] [--tools] [DOCKERFILE]

Builds docker/DOCKERFILE (default Dockerfile.blender; Dockerfile.blender.public where the lab
registry is unreachable) as wf-blender-base:local, then adds this checkout's level tools
(docker/Dockerfile.level-tools) and tags the result wf-blender:local, or WF_BLENDER_IMAGE.

  --tools   keep an existing wf-blender-base:local and only add the current level tools
            (a few minutes, where the base takes up to an hour)

scripts/in-linux-container.sh runs this with --tools when the image is missing.
EOF
}
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
tools_only=0
if [ "${1:-}" = --tools ]; then tools_only=1; shift; fi
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
base=wf-blender-base:local
if [ "$tools_only" = 0 ] || ! docker image inspect "$base" >/dev/null 2>&1; then
    docker build --network=host -f "$root/docker/${1:-Dockerfile.blender}" -t "$base" "$root/docker"
fi
source_dir="$(mktemp -d)"
trap 'rm -rf "${source_dir:?}"' EXIT
python3 "$root/scripts/level_tools.py" --export "$source_dir"
docker build --network=host --build-context "level-tools=$source_dir" --build-arg "BASE=$base" \
    -f "$root/docker/Dockerfile.level-tools" -t "${WF_BLENDER_IMAGE:-wf-blender:local}" "$root/docker"
