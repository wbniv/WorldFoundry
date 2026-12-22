#!/usr/bin/env bash
# Supply an APK with the requested native profiler already built in.
set -euo pipefail
scratch=$(realpath "$1")
mode=$2
base=$3
shift 3
case $mode in
    render|pacing) ;;
    *) echo "Expected render or pacing" >&2; exit 2 ;;
esac
bundle=$scratch/$mode
{
    printf 'title WF Clocks\nprompt Choose a clock\n'
    for name in "$@"; do
        echo "level fg_$name-standalone.iff | Garden $name"
    done
} > "$bundle.manifest"
python3 scripts/pack-clocks-bundle.py --manifest "$bundle.manifest" --output "$bundle.iff" --no-link
printf '%s\n' --vram-slot-width=2048 --vram-slot-height=1024 "--$mode-profile" > "$bundle.txt"
python3 scripts/swap-apk-assets.py --apk "$base" --file "assets/cd.iff=$bundle.iff" \
    --file "assets/levels.manifest=$bundle.manifest" --file "assets/wf_args.txt=$bundle.txt" \
    --out "$bundle.apk"
