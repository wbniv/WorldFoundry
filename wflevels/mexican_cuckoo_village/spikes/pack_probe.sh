#!/usr/bin/env bash
# Pack the Phase 0 spike levels into a cast1 probe APK: the newest Clocks pack with its cd.iff, levels.manifest and
# wf_args.txt (+ --frame-profile) swapped (the one-level probe method of the Yule Lads' Cove and Gompa plans).
#   bash wflevels/mexican_cuckoo_village/spikes/pack_probe.sh BASE.apk OUT.apk
# The bundle is build-docker/mcv-spike/mcvs-cd.iff (cdpack in the Linux container, shell-menu.fth), its roster
# mcvs.manifest: TOC 0 mcvs_mip0, 1 mcvs_mip1, 2 mcvs_mip0b, 3 mcvs_fx. Launch with the intent extra
# org.worldfoundry.screensaver.LEVEL=<id>, one job for each level. Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md (Phase 0).
set -euo pipefail
case "${1:-}" in
    -h|--help|"") sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
BASE="$1"; OUTAPK="$2"
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
SPK="$ROOT/build-docker/mcv-spike"
cat > "$SPK/mcvs.manifest" <<'EOF'
# Marigold Plaza Phase 0 spike bundle (wflevels/mexican_cuckoo_village/spikes/pack_probe.sh); never shipped.
title Marigold Plaza spikes
prompt Choose a spike
level mcvs_mip0-standalone.iff | Spike mip off | Spike mip off
level mcvs_mip1-standalone.iff | Spike mip on | Spike mip on
level mcvs_mip0b-standalone.iff | Spike mip off again | Spike mip off again
level mcvs_fx-standalone.iff | Spike effects | Spike effects
EOF
"$ROOT/scripts/in-linux-container.sh" bash -c 'set -euo pipefail; cd /src
    cargo build -q --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml --target-dir /build/cdpack-target
    WF_CDPACK=/build/cdpack-target/release/cdpack python3 scripts/pack-clocks-bundle.py \
        --manifest /build/mcv-spike/mcvs.manifest --output /build/mcv-spike/mcvs-cd.iff --no-link'
unzip -p "$BASE" assets/wf_args.txt > "$SPK/wf_args.txt"
grep -qx -- '--frame-profile' "$SPK/wf_args.txt" || printf -- '--frame-profile\n' >> "$SPK/wf_args.txt"
python3 "$ROOT/scripts/swap-apk-assets.py" --apk "$BASE" --out "$OUTAPK" \
    --file "assets/cd.iff=$SPK/mcvs-cd.iff" --file "assets/levels.manifest=$SPK/mcvs.manifest" \
    --file "assets/wf_args.txt=$SPK/wf_args.txt"
sha256sum "$OUTAPK"
