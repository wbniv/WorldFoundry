#!/usr/bin/env bash
# Incremental plants-only Dream level. Full rebuild remains available via its build.sh.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
if [[ -z "${WF_IN_CONTAINER:-}" ]]; then
    if [[ "${WF_SCHEMA_VIEW_ACTIVE:-}" != 1 ]]; then
        WF_SCHEMA_PROFILE=planted exec bash scripts/run-with-schema-view.sh bash scripts/update-planted-level.sh
    fi
    WF_CONTAINER_IMAGE=blender WF_CONTAINER_NETWORK=host WF_CONTAINER_ENV="CARGO_HOME=/build/cargo-home" \
        exec scripts/in-linux-container.sh bash scripts/update-planted-level.sh
fi
export WF_BUILD_BLENDER_VERSION
WF_BUILD_BLENDER_VERSION="$(blender --version)"
cargo build -q --release --locked --offline --manifest-path wftools/cdpack-rs/Cargo.toml
python3 scripts/update-plant-atlas.py
inputs=(--input scripts/update-planted-level.sh --input scripts/level-build.sh
    --input scripts/build-aquarium-screensaver-levels.py --input scripts/level_asset_links.py
    --input scripts/gen-settings-capabilities.py
    --input wflevels/snowgoons-blender
    --input wftools/wf_blender --input wftools/wf_oad/tests/fixtures --input wftools/prep
    --input docker/Dockerfile.blender)
shared="$(python3 scripts/tank_dependencies.py planted_tank_screensaver)"
while IFS= read -r dependency; do [[ -z "$dependency" ]] || inputs+=(--input "$dependency"); done <<< "$shared"
for crate in iffcomp-rs levcomp-rs textile-rs wf_py wf_attr_edit oas2oad-rs cdpack-rs; do
    inputs+=(--input "wftools/$crate/src" --input "wftools/$crate/Cargo.toml" --input "wftools/$crate/Cargo.lock")
done
python3 scripts/build_node.py --state build-docker/build-nodes/planted-dream.json \
    "${inputs[@]}" --env WF_BUILD_BLENDER_VERSION --env WF_LEVCOMP_ARGS \
    --schema-level wflevels/planted_tank_screensaver/planted_tank_screensaver.lev --trace-schemas \
    --env-prefix TANK_ --env-prefix PLANTED_ --env-prefix AQUARIUM_ \
    --exclude __pycache__ --exclude '*.pyc' --exclude '*.md' --exclude '*.log' --exclude '*.log.htm' \
    --output wflevels/planted_tank_screensaver.iff --output wflevels/planted_tank_screensaver-standalone.iff \
    --output android/screensaver/src/planted/assets/planted-settings.json -- \
    env WF_PLANTED_SKIP_BUNDLE=1 bash wflevels/planted_tank_screensaver/build.sh
python3 scripts/build_node.py --state build-docker/build-nodes/planted-bundle.json \
    --input wftools/cdpack-rs/target/release/cdpack --input wfsource/source/game/shell.fth \
    --input wfsource/source/game/ui-font.wfga --input wflevels/planted_tank_screensaver-standalone.iff \
    --output wflevels/planted-screensaver-cd.iff -- wftools/cdpack-rs/target/release/cdpack \
    wfsource/source/game/shell.fth wflevels/planted_tank_screensaver-standalone.iff -o wflevels/planted-screensaver-cd.iff
python3 - <<'PY'
from pathlib import Path
import os
bundle = Path('wflevels/planted-screensaver-cd.iff').resolve()
if b'UIFT' not in bundle.read_bytes()[:2048]:
    raise RuntimeError('planted bundle is missing the UI font')
assets = Path('android/screensaver/src/planted/assets')
assets.mkdir(parents=True, exist_ok=True)
link = assets / 'cd.iff'
relative = Path(os.path.relpath(bundle, assets))
if not link.is_symlink() or Path(os.readlink(link)) != relative:
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(relative)
PY
