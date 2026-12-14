#!/usr/bin/env bash
# Pack the interactive and automatic variants for the Android Advent flavor.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
case "${1:-release}" in
  # The release bundles come from content-based build nodes: scripts/advent-levels.sh.
  release) exec bash scripts/advent-levels.sh update ;;
  fps) OUT=advent-fps-assets; DREAM=advent_24_buildings_screensaver_fps; MENU=advent-fps-menu ;;
  *) echo 'usage: package_assets.sh [release|fps]' >&2; exit 2 ;;
esac
mkdir -p "android/screensaver/build/$OUT"
printf '%s\n' '--vram-slot-width=2048' '--vram-slot-height=2048' '--vram-perm-width=1024' \
  '--vram-perm-height=1024' '--vram-width=4096' '--vram-height=2048' > "android/screensaver/build/$OUT/wf_args.txt"
scripts/in-linux-container.sh bash -c "set -euo pipefail
  test -x wftools/cdpack-rs/target/release/cdpack || cargo build --release --quiet --manifest-path wftools/cdpack-rs/Cargo.toml
  wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell.fth wflevels/$DREAM-standalone.iff -o android/screensaver/build/$OUT/cd.iff
  wftools/cdpack-rs/target/release/cdpack wfsource/source/game/shell-menu.fth --manifest wflevels/$MENU.manifest -o android/screensaver/build/$OUT/menu-cd.iff"
