"""Put render_cast.py's pictures on the cast's design sheets, for the cultural review.

    python3 wflevels/marigold_common/cast_sheet.py build-docker/mcv-p3 OUT      writes OUT/cast-designs.png, cast-lineup.png
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import marigold_cast as C  # noqa: E402

if len(sys.argv) != 3 or sys.argv[1] in ('-h', '--help'):
    sys.exit(__doc__)
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
W, H, TOP = 390, 540, 30
INK, PAPER = (40, 40, 48), (250, 250, 248)
font = ImageFont.load_default(size=17)
rows = [[(f'{n.split()[0]}-{v}', t) for v, t in (('front', f'{n.capitalize()}: front'), ('side', 'its left side'), ('back', 'back'),
                                                 ('move', C.signature(make())[0]))] for n, make in C.PERFORMERS.items()]
dog = [('xolo-front', 'Xoloitzcuintli: front'), ('xolo-three-quarter', 'three-quarter'), ('xolo-side', 'its left side')]
sheet = Image.new('RGB', (4 * (W + 10) + 10, 4 * (H + TOP) + W + TOP + 10), PAPER)
d = ImageDraw.Draw(sheet)
for j, row in enumerate([*rows, dog]):
    for i, (name, text) in enumerate(row):
        h = H if j < 4 else W
        x, y = 10 + i * (W + 10), j * (H + TOP)
        d.text((x, y + 6), text, fill=INK, font=font)
        sheet.paste(Image.open(SRC / f'{name}.png').convert('RGB').resize((W, h), Image.LANCZOS), (x, y + TOP))
sheet.save(OUT / 'cast-designs.png')
Image.open(SRC / 'lineup.png').convert('RGB').save(OUT / 'cast-lineup.png')
