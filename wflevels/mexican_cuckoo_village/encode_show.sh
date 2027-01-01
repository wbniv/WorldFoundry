#!/usr/bin/env bash
# Encode record_show.py's raw frames (the hour, then the three solos, those that exist) as one clip, on the host (ffmpeg).
#   bash wflevels/mexican_cuckoo_village/encode_show.sh DIR OUT.mp4
set -euo pipefail
case "${1:-}" in -h|--help|"") sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
parts=()
for m in 00 15 30 45; do [[ -s "$1/show-$m.rgb" ]] && parts+=("$1/show-$m.rgb"); done
[[ ${#parts[@]} -gt 0 ]] || { echo "no show-*.rgb in $1" >&2; exit 1; }
cat "${parts[@]}" | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 960x500 -r 30 -i - -an -c:v libx264 -preset slow -crf 24 \
    -pix_fmt yuv420p -movflags +faststart "$2"
ls -l "$2"
