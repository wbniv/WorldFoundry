"""Cut the report images for the plan from the full-size renders and engine frames: every shot at 640 x 360, and 2x
crops of the long shots on their flags. Palette PNGs keep the bundle under its 8 MB budget.

    python3 compose_report.py STILLS_DIR ENGINE_DIR
      STILLS_DIR: render_flags.py output, <shot>-<tag>.png (grid, jitter1, printed1: round 1; jitter, printed: round 2,
                  the 20 % cap and the tatters; jitter12: the 12 % cap, for comparison)
      ENGINE_DIR: capture.py output, <variant>/<HH-MM-SS>[-still].png and flagset<K>/... (round 2, Flag colours = K)
"""
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / 'report'
SIZE = (640, 360)
VARIANTS = ('grid', 'jitter1', 'jitter', 'printed1', 'printed')
SHOTS = ('front', 'bridge', 'tower', 'courtyard', 'detail')
CROPS = {   # x, y, width, height in the 1280 x 720 frame: where the flags are
    'front': (600, 190, 400, 225),
    'bridge': (440, 120, 480, 270),
    'tower': (560, 160, 480, 270),
}
CAP12 = ('courtyard', 'detail', 'front')           # the 12 % comparison
ENGINE = {'10-20-30-still': (600, 190, 400, 225), '10-13-42': (560, 330, 400, 225)}
ENGINE_VARIANTS = ('grid', 'jitter1', 'printed1', 'jitter', 'printed')


def save(image, name):
    small = image.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    path = OUT / name
    small.save(path, optimize=True)
    return path


def crop(src, box):
    x, y, w, h = box
    return src.crop((x, y, x + w, y + h)).resize(SIZE, Image.LANCZOS)


def main(stills, engine):
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob('*.png'):
        old.unlink()
    made = []
    for shot in SHOTS:
        for v in VARIANTS + (('jitter12',) if shot in CAP12 else ()):
            src = Image.open(stills / f'{shot}-{v}.png')
            if shot in CROPS:
                made.append(save(crop(src, CROPS[shot]), f'{shot}-zoom-{v}.png'))
                if v not in VARIANTS:
                    continue
            made.append(save(src.resize(SIZE, Image.LANCZOS), f'{shot}-{v}.png'))
    for stamp, box in ENGINE.items():
        for v in ENGINE_VARIANTS:
            src = Image.open(engine / v / f'{stamp}.png')
            made.append(save(crop(src, box), f'engine-{stamp}-zoom-{v}.png'))
            if v == 'printed':
                made.append(save(src.resize(SIZE, Image.LANCZOS), f'engine-{stamp}-{v}.png'))
        for k in range(5):
            made.append(save(crop(Image.open(engine / f'flagset{k}' / f'{stamp}.png'), box), f'engine-{stamp}-set{k}.png'))
    sheet = Image.new('RGB', (5 * 320, 2 * 180 + 30), 'white')     # the colour-set contact sheet: long and mid, per set
    for k in range(5):
        for r, stamp in enumerate(ENGINE):
            sheet.paste(Image.open(OUT / f'engine-{stamp}-set{k}.png').convert('RGB').resize((320, 180)), (k * 320, r * 180))
    made.append(save(sheet.crop((0, 0, 1600, 360)), 'flag-colours-contact-sheet.png'))
    for k in range(5):                    # the mid shots per set live only on the contact sheet (bundle budget)
        path = OUT / f'engine-10-13-42-set{k}.png'
        made.remove(path)
        path.unlink()
    total = sum(p.stat().st_size for p in made)
    print(f'{len(made)} images, {total / 1e6:.2f} MB, largest {max(p.stat().st_size for p in made) / 1e3:.0f} KB')


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
