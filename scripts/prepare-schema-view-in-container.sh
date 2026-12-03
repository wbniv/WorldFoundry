#!/usr/bin/env bash
# Build the schema tools and print one reusable schema view path.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -z "${WF_IN_CONTAINER:-}" ]]; then
    echo "run inside the Blender container" >&2
    exit 1
fi
cargo build -q --release --locked --manifest-path wftools/oas2oad-rs/Cargo.toml
export WF_PREP_CXX_VERSION
WF_PREP_CXX_VERSION="$(g++ --version)"
python3 scripts/build_node.py --state build-docker/build-nodes/prep.json \
    --input wftools/prep --input wfsource/source/pigsys --input wfsource/source/cpplib \
    --input wfsource/source/streams --env WF_PREP_CXX_VERSION \
    --exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' \
    --output wftools/prep/prep -- bash wftools/prep/build.sh >&2
python3 scripts/verify-schema-registry.py >&2
if [[ "${1:-}" == planted || "${1:-}" == advent || "${1:-}" == clocks || "${1:-}" == seahorse || "${1:-}" == aquarium* ]]; then
    export WF_BUILD_BLENDER_VERSION
    WF_BUILD_BLENDER_VERSION="$(blender --version)"
    if [[ "$1" == clocks || "$1" == aquarium || "$1" == aquarium:* ]]; then
        export WF_BUILD_PILLOW_VERSION
        WF_BUILD_PILLOW_VERSION="$(python3 -c 'import PIL; print(PIL.__version__)')"
    fi
    python3 scripts/prepare-schema-view.py --profile "$1"
else
    python3 scripts/prepare-schema-view.py
fi
