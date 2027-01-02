#!/usr/bin/env bash
# One-level cast1 probe of a built Cloudgate Gompa that replays the hour show every minute, with the frame profile on.
#   bash cast1_probe.sh LEVEL-standalone.iff BASE-clocks.apk OUT.apk
# The level's text is patched in place (minute 0 always), so a level built earlier can be compared with today's. The APK
# replaces the Clocks app (same package): restore the device's own Clocks build afterwards.
set -euo pipefail
case "${1:-}" in -h|--help|"") sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
LEVEL="$(realpath "$1")"; BASE="$(realpath "$2")"; OUT="$(realpath -m "$3")"
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT"
NAME="$(basename "$OUT" .apk)"; P="build-docker/gompa-probe-$NAME"; mkdir -p "$P"
python3 - "$LEVEL" "$P/monastery_village-standalone.iff" <<'PY'
import sys
data, was = open(sys.argv[1], 'rb').read(), b'INDEXOF_WALL_MINUTE read-mailbox'
assert data.count(was) >= 1
open(sys.argv[2], 'wb').write(data.replace(was, b'0'.ljust(len(was))))
PY
printf 'title Gompa probe\nprompt Choose a level\nlevel monastery_village-standalone.iff | Cloudgate Gompa | Cloudgate Gompa\n' > "$P/probe.manifest"
scripts/in-linux-container.sh bash -c "set -euo pipefail; cd /src
    cargo build -q --release --locked --manifest-path wftools/cdpack-rs/Cargo.toml --target-dir /build/cdpack-target
    WF_CDPACK=/build/cdpack-target/release/cdpack python3 scripts/pack-clocks-bundle.py --manifest /build/${P#build-docker/}/probe.manifest --output /build/${P#build-docker/}/cd.iff --no-link" </dev/null
unzip -p "$BASE" assets/wf_args.txt > "$P/wf_args.txt" 2>/dev/null || : > "$P/wf_args.txt"
grep -qx -- '--frame-profile' "$P/wf_args.txt" || printf -- '--frame-profile\n' >> "$P/wf_args.txt"
python3 scripts/swap-apk-assets.py --apk "$BASE" --out "$OUT" --file "assets/cd.iff=$P/cd.iff" \
    --file "assets/levels.manifest=$P/probe.manifest" --file "assets/wf_args.txt=$P/wf_args.txt"
sha256sum "$OUT"
