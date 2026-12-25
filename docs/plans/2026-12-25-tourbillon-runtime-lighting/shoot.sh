#!/usr/bin/env bash
# Shoot the sketch's stills: lighting.png and the step strip steps.png.
#   bash docs/plans/2026-12-25-tourbillon-runtime-lighting/shoot.sh
set -euo pipefail
case "${1:-}" in -h|--help) sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
cd "$(dirname "$0")"
chrome=$(command -v google-chrome || command -v chromium)
work=$(mktemp -d "$HOME/tmp/tourbillon-lighting.XXXXXX"); trap 'rm -rf "$work"' EXIT
shot() { timeout 60 "$chrome" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$work/p$1" --hide-scrollbars \
    --window-size=1440,900 --virtual-time-budget=4000 --screenshot="$work/$1.png" "file://$PWD/lighting.html?$2" >/dev/null 2>&1; }
t=${T:-9.2}
shot 0 "t=$t&tex=0&hi=0&re=0&rf=0" & shot 1 "t=$t&tex=1&hi=0&re=0&rf=0" & shot 2 "t=$t&tex=1&hi=2&re=0&rf=0" & wait
shot 3 "t=$t&tex=1&hi=3&re=0&rf=0" & shot 4 "t=$t&tex=1&hi=3&re=100&rf=0" & shot 5 "t=$t&tex=1&hi=3&re=100&rf=60" & wait
cp "$work/5.png" lighting.png
python3 - "$work" <<'P'
import sys
from PIL import Image, ImageDraw, ImageFont
w = sys.argv[1]; font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
names = ['0  Painted light (ships now)', '1  Flat maps, today\u2019s lighting', '2  + highlights (GGX)', '3  + brushed highlights', '4  + relief', '5  + reflections']
out = Image.new('RGB', (1500, 1060), (13, 15, 20)); d = ImageDraw.Draw(out)
for i, n in enumerate(names):
    im = Image.open(f'{w}/{i}.png').convert('RGB').crop((165, 5, 915, 755)).resize((484, 484), Image.LANCZOS)
    x, y = (i % 3)*500+8, 6+(i//3)*530
    if max(hi-lo for lo, hi in im.getextrema()) < 60:
        sys.exit(f'still {i} is blank: the shader did not run')
    out.paste(im, (x, y+34)); d.text((x, y), n, font=font, fill=(232, 230, 223))
out.save('steps.png')
P
