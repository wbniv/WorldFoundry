#!/usr/bin/env python3
"""Re-render day 13's card of the sweep (sweep-2.png) from the before and after engine captures: model beside its art.

docs/plans/2026-12-03-advent-building-detail.md, "Day 13 fitted front". Inputs are capture_day13.py's front captures
(day13-before-front.png, day13-after-front.png) in --caps; the painted front comes from the generator's texture source.
The crop box is the region of the 1280 x 720 front capture that holds building 13 (both captures share the camera).

    python3 docs/plans/2026-12-03-advent-building-detail/build_day13_row.py --caps build-docker/advent-24/day13
"""
import argparse
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = ROOT / 'wflevels/advent_24_buildings/textures/src/gothic-unlit-concept.png'
BG, CARD, INK, SUB, ACC = (242, 240, 235), (255, 255, 255), (30, 30, 30), (90, 90, 90), (170, 100, 20)


def font(size, bold=False):
    for name in (('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),):
        for d in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/TTF'):
            p = Path(d) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument('--caps', type=Path, required=True)
    ap.add_argument('--box', default='0,0,1280,720', help='crop of the front capture: x0,y0,x1,y1')
    args = ap.parse_args()
    box = tuple(int(v) for v in args.box.split(','))
    H = 300
    art = Image.open(ART).convert('RGB').resize((H, H), Image.LANCZOS)
    rows = []
    for tag, title, note in (('before', 'Day 13 before: 6.4 x 7.0 m box',
                              'Desktop engine, 13 December 18:00. The square art stretched to 1.09 of its width; five stone blocks stand where the art paints a gable and pinnacles.'),
                             ('after', 'Day 13 after: fitted, 6.4 x 6.4 m face',
                              'The face at the art\'s own proportions; the pinnacles, finials and gable finial cut from the art; a hip roof for the painted slate.')):
        cap = Image.open(args.caps / f'day13-{tag}-front.png').convert('RGB').crop(box)
        cap = cap.resize((round(cap.width * H / cap.height), H), Image.LANCZOS)
        lines = textwrap.wrap(note, 78)
        card = Image.new('RGB', (cap.width + H + 48, H + 64 + 20 * len(lines)), CARD)
        d = ImageDraw.Draw(card)
        d.text((16, 12), title, fill=ACC, font=font(18, True))
        card.paste(cap, (16, 44))
        card.paste(art, (cap.width + 32, 44))
        for i, line in enumerate(lines):
            d.text((16, H + 54 + 20 * i), line, fill=SUB, font=font(14))
        rows.append(card)
    W = max(c.width for c in rows) + 48
    out = Image.new('RGB', (W, sum(c.height for c in rows) + 24 * (len(rows) + 1) + 40), BG)
    ImageDraw.Draw(out).text((24, 16), 'Sweep, day 13 re-rendered: the model beside its painted front',
                             fill=INK, font=font(18, True))
    y = 56
    for c in rows:
        out.paste(c, (24, y))
        y += c.height + 24
    path = HERE / 'day13-sweep-row.png'
    out.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)
    print(path, path.stat().st_size)
    return 0


if __name__ == '__main__':
    sys.exit(main())
