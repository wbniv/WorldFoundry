"""Write settings-flag-colours.html: the Flag colours row in the Level Settings form (replica), with the engine's frame of
each colour set inlined. Run after the per-set engine captures.

    python3 build_settings.py ENGINE_DIR      (ENGINE_DIR/flagset<K>/10-20-30-still.png, from capture.py --set)
"""
import base64
import io
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
NAMES = ('Traditional', 'Sun-faded', 'Pastel', 'Weathered', 'Deep dye')
CROP = (520, 150, 1080, 465)          # the courtyard string and the tower strings in the Still view


def frame(path):
    im = Image.open(path).convert('RGB').crop(CROP).resize((592, 333), Image.LANCZOS)
    buf = io.BytesIO()
    im.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


engine = Path(sys.argv[1])
frames = {n: frame(engine / f'flagset{k}' / '10-20-30-still.png') for k, n in enumerate(NAMES)}
html = (HERE / 'settings-flag-colours.template.html').read_text()
html = html.replace('__FRAMES__', repr(frames).replace("'", '"')).replace('__CHOICES__', '|'.join(NAMES))
(HERE / 'settings-flag-colours.html').write_text(html)
print(HERE / 'settings-flag-colours.html', len(html), 'bytes')
