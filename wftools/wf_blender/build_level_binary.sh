#!/usr/bin/env bash
# build_level_binary.sh — end-to-end single-level build pipeline
#
# Chains the Rust tools that turn a Blender-exported .lev into a level
# binary IFF and, when a -standalone.iff.txt wrapper exists, the
# engine-loadable L4-wrapped standalone form:
#
#   iffcomp-rs .lev                  → .lev.bin
#   levcomp-rs .lev.bin              → .lvl + asset.inc + .iff.txt + .ini
#   textile-rs .ini                  → palN.tga / RoomN.{tga,ruv,cyc} / Perm.{tga,ruv,cyc}
#   iffcomp-rs .iff.txt              → .iff (inner)
#   iffcomp-rs -standalone.iff.txt   → -standalone.iff (optional; if present)
#
# Usage:
#   wftools/wf_blender/build_level_binary.sh <level-name>
#   wftools/wf_blender/build_level_binary.sh snowgoons
#
# The level-name arg picks the directory under wflevels/. Sources live in
# `wflevels/<level-name>/` with `<level-name>.lev` and the per-mesh .iff
# files Blender (or the historical max2lev pipeline) produced. Final
# output is written to `wflevels/<level-name>.iff`.
# WF_LEVEL_DIR optionally selects a different source directory (absolute, or
# relative to the repository); final outputs still use wflevels/<level-name>.
# WF_LEVEL_OUT_DIR optionally moves the final <level>.iff and <level>-standalone.iff
# out of wflevels/ (a test building a level variant in a temp dir); the standalone
# wrapper includes "../<level>.iff", so it must be the source directory's parent.
# WF_TEXTILE_OUT_DIR optionally isolates atlas output when source models are
# shared with another level; generated IFF includes point into that directory.
# WF_LEVCOMP_ARGS optionally passes extra levcomp flags (space-separated), e.g.
# --no-default-settings to rebuild a level without levcomp's default Level Settings
# holder (a repair that must not also add the global settings).

set -euo pipefail

LEVEL="${1:?usage: build_level_binary.sh <level-name>}"

# Resolve key paths relative to repo root (script is under wftools/wf_blender/).
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$SCRIPT_DIR/../.." && pwd)"

LEVEL_DIR="${WF_LEVEL_DIR:-$REPO/wflevels/$LEVEL}"
[[ "$LEVEL_DIR" = /* ]] || LEVEL_DIR="$REPO/$LEVEL_DIR"
LEVEL_DIR="$(cd "$LEVEL_DIR" && pwd)"
OUT_DIR="${WF_LEVEL_OUT_DIR:-$REPO/wflevels}"
# Diagnostic builds may supply an isolated copy of the settings descriptors.
OAD_DIR="${WF_OAD_DIR:-$REPO/wfsource/source/oas}"
OAD_DIR="$(cd "$OAD_DIR" && pwd)"
OBJECTS_LC="$OAD_DIR/objects.lc"

IFFCOMP="$REPO/wftools/iffcomp-rs/target/release/iffcomp"
LEVCOMP="$REPO/wftools/levcomp-rs/target/release/levcomp"
TEXTILE="$REPO/wftools/textile-rs/target/release/textile"

for bin in "$IFFCOMP" "$LEVCOMP" "$TEXTILE"; do
  [[ -x "$bin" ]] || { echo "missing $bin — run \`cargo build --release\` in its crate" >&2; exit 1; }
done
[[ -d "$LEVEL_DIR" ]]      || { echo "no level dir: $LEVEL_DIR" >&2; exit 1; }
[[ -f "$LEVEL_DIR/$LEVEL.lev" ]] || { echo "no .lev source: $LEVEL_DIR/$LEVEL.lev" >&2; exit 1; }
[[ -f "$OBJECTS_LC" ]]     || { echo "no objects.lc: $OBJECTS_LC" >&2; exit 1; }

cd "$LEVEL_DIR"

echo "[1/5] iffcomp-rs  $LEVEL.lev  →  $LEVEL.lev.bin"
level_input="$LEVEL.lev"
if [[ "${WF_ROTATION_TIMER:-0}" == 1 ]]; then
  level_input="$(mktemp "$LEVEL_DIR/.rotation.XXXXXX.lev")"
  trap 'rm -f "$level_input"' EXIT
  python3 "$REPO/scripts/rotation_timer.py" "$LEVEL.lev" "$level_input"
fi
"$IFFCOMP" -binary -o="$LEVEL.lev.bin" "$level_input" >/dev/null

echo "[2/5] levcomp-rs  $LEVEL.lev.bin  →  $LEVEL.lvl + asset.inc + $LEVEL.iff.txt + $LEVEL.ini"
# Optional shared mesh dir: wflevels/<level>/mesh.flags may set MESH_DIR (where the
# per-mesh .iff files live, relative to the level dir — for bbox reads) and
# MESH_REF_PREFIX (path prepended to the .iff.txt file-include refs so iffcomp embeds
# from there). Default = self-contained level dir. SMB levels point both at ../smb/.
# See docs/plans/2026-06-03-smb-shared-mesh-dir.md.
MESH_DIR="."
MESH_REF_PREFIX=""
SHARE_MODELS=0
if [[ -f "$LEVEL_DIR/mesh.flags" ]]; then
  # shellcheck disable=SC1091
  source "$LEVEL_DIR/mesh.flags"
  echo "    mesh.flags: MESH_DIR=$MESH_DIR MESH_REF_PREFIX=$MESH_REF_PREFIX"
fi
LEVCOMP_ARGS=("$LEVEL.lev.bin" "$OBJECTS_LC" "$LEVEL.lvl" "$OAD_DIR"
  --mesh-dir "$MESH_DIR"
  --iff-txt "$LEVEL.iff.txt"
  --textile-ini "$LEVEL.ini")
[[ -n "$MESH_REF_PREFIX" ]] && LEVCOMP_ARGS+=(--mesh-ref-prefix "$MESH_REF_PREFIX")
[[ "$SHARE_MODELS" == 1 ]] && LEVCOMP_ARGS+=(--share-models)
# shellcheck disable=SC2206
[[ -n "${WF_LEVCOMP_ARGS:-}" ]] && LEVCOMP_ARGS+=(${WF_LEVCOMP_ARGS})
"$LEVCOMP" "${LEVCOMP_ARGS[@]}"

echo "[3/5] textile-rs  -ini=$LEVEL.ini  →  palN.tga / RoomN.{tga,ruv,cyc} / Perm.{tga,ruv,cyc}"
# Options mirror the historical Makefile recipe at
# wfsource/levels.src/unixmakelvl.pl:130-137.
#
# Per-level texture-page-size override: if wflevels/<level>/textile.flags
# exists, source it to set PAGEX / PAGEY / PERMPAGEX / PERMPAGEY. Existing
# levels with no flags file keep the historical 256² defaults. See
# docs/plans/2026-05-30-runtime-vram-cli-overrides.md.
PAGEX=256
PAGEY=256
PERMPAGEX=256
PERMPAGEY=256
ALTX=0           # METL's other pictures go right of this column of the page, the ordinary ones left of it
KEEPROOMPAGE=0   # 1: a one-room level keeps its room page instead of joining the perm page
MIPMAP_TEXTURES=""
SEPARATE_TEXTURES=""
COMPACT_BINARY_ALPHA=0
if [[ -f "$LEVEL_DIR/textile.flags" ]]; then
  # shellcheck disable=SC1091
  source "$LEVEL_DIR/textile.flags"
  echo "    textile.flags overrides: PAGEX=$PAGEX PAGEY=$PAGEY PERMPAGEX=$PERMPAGEX PERMPAGEY=$PERMPAGEY"
fi
TEXTILE_OUT_DIR="${WF_TEXTILE_OUT_DIR:-.}"
TEXTILE_MIP_ARGS=()
if [[ -n "$MIPMAP_TEXTURES" ]]; then
  TEXTILE_MIP_ARGS+=("-mipmap=$MIPMAP_TEXTURES")
fi
if [[ -n "$SEPARATE_TEXTURES" ]]; then
  TEXTILE_MIP_ARGS+=("-separate=$SEPARATE_TEXTURES")
fi
TEXTILE_SAID="$(mktemp)"
"$TEXTILE" -ini="$LEVEL.ini" -Tlinux -outdir="$TEXTILE_OUT_DIR" \
  -transparent=0,0,0 \
  -pagex=$PAGEX -pagey=$PAGEY \
  -permpagex=$PERMPAGEX -permpagey=$PERMPAGEY -altx=$ALTX \
  -palx=256 -paly=8 \
  -alignx=w -aligny=h \
  -flipyout -powerof2size \
  $([[ "$KEEPROOMPAGE" == 1 ]] && echo -keeproompage) \
  "${TEXTILE_MIP_ARGS[@]}" \
  >"$TEXTILE_SAID" 2>&1 || { rc=$?; cat "$TEXTILE_SAID" >&2; rm -f "$TEXTILE_SAID"; exit "$rc"; }
rm -f "$TEXTILE_SAID"

if [[ -n "$MIPMAP_TEXTURES" ]]; then
  python3 "$REPO/wftools/wf_blender/add-texture-mip-assets.py" "$LEVEL.iff.txt" "$TEXTILE_OUT_DIR" "$COMPACT_BINARY_ALPHA"
fi

if [[ "$TEXTILE_OUT_DIR" != "." ]]; then
  python3 - "$LEVEL.iff.txt" "$TEXTILE_OUT_DIR" <<'PY'
import pathlib, re, sys
path = pathlib.Path(sys.argv[1])
prefix = pathlib.Path(sys.argv[2])
pattern = r'\[ "((?:Room\d+|Perm|pal\d+|palPerm)\.(?:tga|ruv|cyc))" \]'
path.write_text(re.sub(pattern, lambda m: '[ "' + (prefix / m[1]).as_posix() + '" ]', path.read_text()))
PY
fi

echo "[4/5] iffcomp-rs  $LEVEL.iff.txt  →  $OUT_DIR/$LEVEL.iff"
"$IFFCOMP" -binary -o="$OUT_DIR/$LEVEL.iff" "$LEVEL.iff.txt" >/dev/null

SIZE=$(stat -c %s "$OUT_DIR/$LEVEL.iff")
echo
echo "✓ built $OUT_DIR/$LEVEL.iff ($SIZE bytes)"

STANDALONE_TXT="$LEVEL-standalone.iff.txt"
if [[ -f "$STANDALONE_TXT" ]]; then
  echo
  echo "[5/5] iffcomp-rs  $STANDALONE_TXT  →  ../$LEVEL-standalone.iff"
  "$IFFCOMP" -binary -o="$OUT_DIR/$LEVEL-standalone.iff" "$STANDALONE_TXT" >/dev/null
  # The largest room page beside SLOT, so the engine creates the room slots at level load.
  python3 "$REPO/scripts/attach_room_page_size.py" "$OUT_DIR/$LEVEL-standalone.iff" "$TEXTILE_OUT_DIR"/Room*.tga
  SIZE_S=$(stat -c %s "$OUT_DIR/$LEVEL-standalone.iff")
  echo "✓ built $OUT_DIR/$LEVEL-standalone.iff ($SIZE_S bytes)"
fi
