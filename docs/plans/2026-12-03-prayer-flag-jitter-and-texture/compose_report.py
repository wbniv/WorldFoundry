"""Cut the report images for the plan from the full-size renders: every shot and variant at 720 x 405, and 2x crops
of the long shots on their flags. Palette PNGs keep the bundle under its 8 MB budget.

    python3 compose_report.py STILLS_DIR ENGINE_DIR       (STILLS_DIR: render_flags.py output, <shot>-<variant>.png;
                                                           ENGINE_DIR: capture.py output, <variant>/<HH-MM-SS>[-still].png)
"""
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / 'report'
VARIANTS = ('grid', 'jitter', 'printed')
SHOTS = ('front', 'bridge', 'tower', 'courtyard', 'detail')
CROPS = {   # x, y, width, height in the 1280 x 720 frame: where the flags are
    'front': (600, 190, 400, 225),
    'bridge': (440, 120, 480, 270),
    'tower': (560, 160, 480, 270),
}
ENGINE = {'10-20-30-still': (600, 190, 400, 225), '10-13-42': (560, 330, 400, 225)}


def save(image, name):
    small = image.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    path = OUT / name
    small.save(path, optimize=True)
    return path


def main(stills, engine):
    OUT.mkdir(exist_ok=True)
    made = []
    for shot in SHOTS:
        for v in VARIANTS:
            src = Image.open(stills / f'{shot}-{v}.png')
            made.append(save(src.resize((720, 405), Image.LANCZOS), f'{shot}-{v}.png'))
            if shot in CROPS:
                x, y, w, h = CROPS[shot]
                made.append(save(src.crop((x, y, x + w, y + h)).resize((720, 405), Image.LANCZOS), f'{shot}-zoom-{v}.png'))
    for stamp, (x, y, w, h) in ENGINE.items():
        for v in VARIANTS:
            src = Image.open(engine / v / f'{stamp}.png')
            made.append(save(src.resize((720, 405), Image.LANCZOS), f'engine-{stamp}-{v}.png'))
            made.append(save(src.crop((x, y, x + w, y + h)).resize((720, 405), Image.LANCZOS), f'engine-{stamp}-zoom-{v}.png'))
    for k in range(5):                     # the colour sets: engine Still view (the set's table first) and Cycles close
        src = Image.open(engine / f'set{k}' / '10-20-30-still.png')
        x, y, w, h = ENGINE['10-20-30-still']
        made.append(save(src.crop((x, y, x + w, y + h)).resize((720, 405), Image.LANCZOS), f'engine-set{k}-zoom.png'))
        still = stills / ('courtyard-printed.png' if k == 0 else f'courtyard-printed-set{k}.png')
        made.append(save(Image.open(still).resize((720, 405), Image.LANCZOS), f'courtyard-set{k}.png'))
    total = sum(p.stat().st_size for p in made)
    print(f'{len(made)} images, {total / 1e6:.2f} MB, largest {max(p.stat().st_size for p in made) / 1e3:.0f} KB')


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
