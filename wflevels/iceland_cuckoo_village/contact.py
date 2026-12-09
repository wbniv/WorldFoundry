"""Tile captures into one labelled contact sheet (PNG), for reviewing a show at a glance.

    python3 wflevels/iceland_cuckoo_village/contact.py OUT.png --columns 4 --width 480 IN.png ...
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
parser.add_argument('out', type=Path)
parser.add_argument('images', nargs='+', type=Path)
parser.add_argument('--columns', type=int, default=4)
parser.add_argument('--width', type=int, default=480, help='width of each tile in pixels')
parser.add_argument('--title', default='')
args = parser.parse_args()

tiles = [Image.open(p).convert('RGB') for p in args.images]
w = args.width
h = round(w * tiles[0].height / tiles[0].width)
label_h, title_h = 18, (26 if args.title else 0)
rows = (len(tiles) + args.columns - 1) // args.columns
sheet = Image.new('RGB', (args.columns * w, title_h + rows * (h + label_h)), (24, 24, 28))
draw = ImageDraw.Draw(sheet)
if args.title:
    draw.text((8, 6), args.title, fill=(240, 240, 240))
for i, (path, tile) in enumerate(zip(args.images, tiles)):
    x, y = (i % args.columns) * w, title_h + (i // args.columns) * (h + label_h)
    sheet.paste(tile.resize((w, h), Image.LANCZOS), (x, y + label_h))
    draw.text((x + 6, y + 3), path.stem.replace('-', ':', 2), fill=(230, 230, 230))
args.out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(args.out)
print(args.out)
