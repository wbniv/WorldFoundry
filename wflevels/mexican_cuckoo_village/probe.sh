#!/usr/bin/env bash
# Pack Marigold Plaza's built level into a one-level cast1 probe APK: BASE (a Clocks pack) with its cd.iff,
# levels.manifest and wf_args.txt (+ --frame-profile) swapped (the one-level probe method of the measuring HOWTO).
#   bash wflevels/mexican_cuckoo_village/probe.sh BASE.apk OUT.apk [MINUTE|-] [SETTINGS]
# MINUTE (0, 15, 30 or 45) plays that show over and over, every 24 s from each whole minute, so a run need not wait for
# the clock: only the probe's copy of the director is changed.
# SETTINGS fixes settings in the probe's copy, as a comma-separated list by marigold_life.SETTINGS' names: houses=35,tod=4.
# 'ab' among them turns one effect off in each odd minute and everything on in each even one (A/B/A from one run):
# :x1 papel picado, :x3 candle glow, :x5 fountain, :x7 marigolds, :x9 window lights.
# LIBS=DIR (build-docker/android-native) also swaps in that build's engine libraries, when BASE's engine is older.
# Build the level first (build.sh); its copy here gets the rotation timer the Clocks packer requires. The bundle and roster land in build-docker/mcv-p1/probe/. Launch the probe with
# the intent extra org.worldfoundry.screensaver.LEVEL=mexican_cuckoo_village. The APK replaces the Clocks app
# (same package): restore the device's own Clocks build afterwards. Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md.
set -euo pipefail
case "${1:-}" in
    -h|--help|"") sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
BASE="$(realpath "$1")"; OUTAPK="$(realpath -m "$2")"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
P="$ROOT/build-docker/mcv-p1/probe"
rm -rf "$P/level"
mkdir -p "$P"
cp -r "$ROOT/wflevels/mexican_cuckoo_village" "$P/level"
if [[ -n "${3:-}" && "$3" != - ]]; then
    python3 - "$P/level/mexican_cuckoo_village.lev" "$3" <<'EOF'
import sys
path, minute = sys.argv[1], int(sys.argv[2])
text = open(path).read()
for was, now in (('INDEXOF_WALL_SECOND mc@', 'INDEXOF_WALL_SECOND mc@ 24 mc-mod'), ('INDEXOF_WALL_MINUTE mc@', str(minute))):
    assert text.count(was) == 1, was
    text = text.replace(was, now)
open(path, 'w').write(text)
EOF
fi
if [[ -n "${4:-}" ]]; then
    python3 - "$P/level/mexican_cuckoo_village.lev" "$4" <<'EOF'
import json, re, sys
path, wanted = sys.argv[1], sys.argv[2].split(',')
sys.path.insert(0, 'wflevels/marigold_common')
import marigold_life as M
fields = json.load(open('wflevels/mexican_cuckoo_village/actor-map.json'))['fields']
text, values = open(path).read(), dict(w.split('=') for w in wanted if w != 'ab')
if 'ab' in wanted:
    for k, (name, off) in enumerate((('paper', 0), ('glow', 0), ('falls', 0), ('density', 2), ('windows', 0))):
        values[name] = f'INDEXOF_WALL_MINUTE mc@ 10 mc-mod {2 * k + 1} = if {off} else {M.DEFAULTS[name]} then'
for name, label, default in M.SETTINGS:
    if name in values:
        text, n = re.subn(rf'\d+ {fields[label]} property@ if else drop {default} then', values.pop(name), text)
        assert n == 1, name
assert not values, values
open(path, 'w').write(text)
EOF
fi
cat > "$P/mcv.manifest" <<'EOF'
# Marigold Plaza Phase 1 cast1 probe (wflevels/mexican_cuckoo_village/probe.sh); never shipped.
title Marigold Plaza probe
prompt Choose a level
level mexican_cuckoo_village-standalone.iff | Marigold Plaza | Marigold Plaza
EOF
"$ROOT/scripts/in-linux-container.sh" bash -c 'set -euo pipefail; cd /src
    python3 scripts/level_tools.py >/dev/null
    WF_ROTATION_TIMER=1 WF_LEVEL_DIR=/build/mcv-p1/probe/level WF_LEVEL_OUT_DIR=/build/mcv-p1/probe \
        bash wftools/wf_blender/build_level_binary.sh mexican_cuckoo_village >/dev/null
    cargo build -q --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml --target-dir /build/cdpack-target
    WF_CDPACK=/build/cdpack-target/release/cdpack python3 scripts/pack-clocks-bundle.py \
        --manifest /build/mcv-p1/probe/mcv.manifest --output /build/mcv-p1/probe/mcv-cd.iff --no-link'
# the base pack may carry its own VRAM lines (optional; dream_host.cc reads them); keep them, add the profile
if unzip -l "$BASE" assets/wf_args.txt >/dev/null 2>&1; then unzip -p "$BASE" assets/wf_args.txt > "$P/wf_args.txt"; else : > "$P/wf_args.txt"; fi
grep -qx -- '--frame-profile' "$P/wf_args.txt" || printf -- '--frame-profile\n' >> "$P/wf_args.txt"
libs=()
if [[ -n "${LIBS:-}" ]]; then
    for so in "$LIBS"/lib/*/libwf_dream.so; do libs+=(--file "${so#"$LIBS"/}=$so"); done
fi
python3 "$ROOT/scripts/swap-apk-assets.py" --apk "$BASE" --out "$OUTAPK" \
    --file "assets/cd.iff=$P/mcv-cd.iff" --file "assets/levels.manifest=$P/mcv.manifest" \
    --file "assets/wf_args.txt=$P/wf_args.txt" "${libs[@]}"
sha256sum "$OUTAPK"
