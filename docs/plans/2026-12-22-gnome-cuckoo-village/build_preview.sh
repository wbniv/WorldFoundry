#!/bin/bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here/../../.."
if [[ -z "${WF_IN_CONTAINER:-}" ]]; then
  mkdir -p build-docker/beech/gnome_preview
  node "$here/export.cjs" build-docker/beech/primitives.json
fi
source scripts/level-build.sh
wf_level_build "$0" "$@"
if [[ ${1:-} == --study ]]; then
  export WF_LEVEL_OUT_DIR=/build/beech
  for variant in lit move blue both reject emission plain; do
    export WF_LEVEL_DIR="/build/beech/study_$variant"
    mkdir -p "$WF_LEVEL_DIR"
    blender --background --python-exit-code 1 --python "$here/light_study.py" -- "$variant"
    bash wftools/wf_blender/build_level_binary.sh "study_$variant"
  done
  exit 0
fi
if [[ ! -x wftools/wf_attr_edit/target/release/catalog ]]; then
  cargo build -q --release --locked --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog
fi
export WF_LEVEL_OUT_DIR=/build/beech WF_LEVEL_DIR=/build/beech/gnome_preview
blender --background --python-exit-code 1 --python "$here/preview.py"
bash wftools/wf_blender/build_level_binary.sh gnome_preview
