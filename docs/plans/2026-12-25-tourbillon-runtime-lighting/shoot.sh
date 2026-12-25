#!/usr/bin/env bash
# Shoot the sketches' stills: lighting.png, steps.png, light.png, scenes.png, ideas.png, form.png and forms.png. Run mockup.py first.
#   bash docs/plans/2026-12-25-tourbillon-runtime-lighting/shoot.sh
set -euo pipefail
case "${1:-}" in -h|--help) sed -n '2,3p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac
cd "$(dirname "$0")"
chrome=$(command -v google-chrome || command -v chromium)
work=$(mktemp -d "$HOME/tmp/tourbillon-lighting.XXXXXX"); trap 'rm -rf "$work"' EXIT
shot() { timeout 60 "$chrome" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$work/p$1" --hide-scrollbars \
    --window-size=1440,900 --virtual-time-budget=4000 --screenshot="$work/$1.png" "file://$PWD/$2" >/dev/null 2>&1; }
t=${T:-9.2}
n=0; while read -r name query; do
    shot "$name" "$query&t=$t" & n=$((n+1)); [ $((n % 4)) -ne 0 ] || wait
done <<'L'
step0 lighting.html?tex=0&hi=0&re=0&rf=0
step1 lighting.html?tex=1&hi=0&re=0&rf=0
step2 lighting.html?tex=1&hi=2&re=0&rf=0
step3 lighting.html?tex=1&hi=3&re=0&rf=0
step4 lighting.html?tex=1&hi=3&re=100&rf=0
step5 lighting.html?tex=1&hi=3&re=100&rf=60
scene0 light.html?idea=all&scene=0
scene1 light.html?idea=all&scene=1
scene2 light.html?idea=all&scene=2
scene3 light.html?idea=all&scene=3
scene4 light.html?idea=all&scene=4
scene5 light.html?idea=all&scene=5
ideab light.html?idea=b
ideac light.html?idea=c
idead light.html?idea=all&move=3&clock=10:15
ideae light.html?idea=e&steer=1
form0 form.html?depth=0&opacity=100&at=1
form1 form.html?depth=0&opacity=55&at=1
form2 form.html?depth=50&opacity=100&at=1
form3 form.html?depth=50&opacity=70&at=1
L
wait
cp "$work/step5.png" lighting.png; cp "$work/scene1.png" light.png; cp "$work/form3.png" form.png
python3 - "$work" <<'P'
import sys
from PIL import Image, ImageDraw, ImageFont
w = sys.argv[1]; font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
def sheet(out, crop, cols, size, names):
    rows = -(-len(names)//cols); W, H = size
    page = Image.new('RGB', (cols*(W+16), rows*(H+46)), (13, 15, 20)); d = ImageDraw.Draw(page)
    for i, (key, n) in enumerate(names):
        im = Image.open(f'{w}/{key}.png').convert('RGB').crop(crop).resize(size, Image.LANCZOS)
        if max(hi-lo for lo, hi in im.getextrema()) < 60:
            sys.exit(f'{key} is blank: the shader did not run')
        x, y = i % cols*(W+16)+8, i//cols*(H+46)+6
        page.paste(im, (x, y+34)); d.text((x, y), n, font=font, fill=(232, 230, 223))
    page.save(out)
sheet('steps.png', (165, 5, 915, 755), 3, (484, 484), [('step0', '0  Painted light (ships now)'), ('step1', '1  Flat maps, today\u2019s lighting'),
    ('step2', '2  + highlights (GGX)'), ('step3', '3  + brushed highlights'), ('step4', '4  + relief'), ('step5', '5  + pure light reflected')])
sheet('scenes.png', (150, 5, 855, 710), 3, (484, 484), [(f'scene{i}', n) for i, n in enumerate(
    ('As now', 'One lamp', 'Two lamps', 'Showcase', 'From behind', 'Candlelight'))])
sheet('ideas.png', (0, 0, 1440, 900), 2, (720, 450), [('ideab', 'B  Place the lamp'), ('ideac', 'C  Moving light'),
    ('idead', 'D  Light from the minute hand, at 10:15'), ('ideae', 'E  Steer it live')])
sheet('forms.png', (0, 0, 1440, 810), 2, (720, 405), [('form0', 'Today: depth 0%, opacity 100%'), ('form1', 'Opacity 55%'),
    ('form2', 'Depth 50%'), ('form3', 'Depth 50%, opacity 70%')])
P
