"""Cropped, quantized PNGs of the Phase 0 spike captures for the plan's bundle (docs/plans/2026-12-12-mexican-cuckoo-
village/phase0/). Reads build-docker/mcv-spike/captures/ (capture.py) and the pose drawing (string_check.py).

    python3 bundle_images.py [OUT_DIR]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAP = ROOT / 'build-docker/mcv-spike/captures'
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] not in ('-h', '--help') else \
    ROOT / 'docs/plans/2026-12-12-mexican-cuckoo-village/phase0'
INK, PAPER = (34, 30, 40), (250, 248, 243)


def im(name):
    return Image.open(CAP / f'{name}.png').convert('RGB')


def labelled(tiles, cols, title, w, h, scale=Image.LANCZOS):
    """tiles: [(image, caption)], each resized to w x h, under one title."""
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 8) + 8, rows * (h + 26) + 34), PAPER)
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), title, fill=INK)
    for k, (img, cap) in enumerate(tiles):
        x, y = 8 + (k % cols) * (w + 8), 30 + (k // cols) * (h + 26)
        sheet.paste(img.resize((w, h), scale), (x, y))
        d.text((x, y + h + 4), cap, fill=INK)
    return sheet


def save(img, name, colours=128):
    path = OUT / name
    img.quantize(colours, dither=Image.Dither.NONE).save(path, optimize=True)
    print(f'{path.relative_to(ROOT)}: {path.stat().st_size // 1024} KB')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    along = (560, 330, 720, 470)                      # PapelW1 end-on, in the 1280 x 720 'along' captures
    above = (420, 310, 700, 400)                      # PapelW1's near sheets in the 'above' capture
    save(labelled([(im('strings-along-0').crop(along), 'down the cord, t'),
                   (im('strings-along-1').crop(along), 'down the cord, t + 0.55 s'),
                   (im('strings-above-1').crop(above), 'from above its side: holes see through')], 3,
                  'Engine (desktop): PapelW1, authored along local X, actor turned 90 degrees', 300, 262,
                  Image.NEAREST), 'strings-engine.png')
    if (ROOT / 'build-docker/mcv-spike-strings.png').exists():
        save(Image.open(ROOT / 'build-docker/mcv-spike-strings.png').convert('RGB'), 'strings-pose.png', 32)
    save(labelled([(im('fx-phase01'), 'A: every effect on'), (im('fx-phase02'), 'B: papel picado off'),
                   (im('fx-phase04'), 'B: candle clusters off'), (im('fx-phase06'), 'B: halos off'),
                   (im('fx-phase08'), 'B: marigolds off'), (im('fx-phase10'), 'B: all four off')], 3,
                  'Spike level, held view (desktop, Mesa): each effect on its own switch', 400, 225), 'fx-switches.png')
    sq = (300, 470, 980, 720)                         # the square and ground in the front view
    lk = (0, 380, 640, 720)                           # the lake and shore in the lakeshore view
    save(labelled([(im('mcvs_mip0-front').crop(sq), 'held view, Mipmapping 0'),
                   (im('mcvs_mip1-front').crop(sq), 'held view, Mipmapping 1'),
                   (im('mcvs_mip0-lake').crop(lk), 'lakeshore, Mipmapping 0'),
                   (im('mcvs_mip1-lake').crop(lk), 'lakeshore, Mipmapping 1')], 2,
                  'Minified surfaces, desktop: the square and the lake without and with mip levels (512-texel cells)',
                  480, 200), 'mip-desktop.png')
    save(labelled([(im('q13-mcvs_proposed-front'), 'proposed: held view'), (im('q13-mcvs_mip1-front'), 'alternative: held view'),
                   (im('q13-mcvs_proposed-lookout'), 'proposed: lookout (hillside behind)'),
                   (im('q13-mcvs_mip1-lookout'), 'alternative: lookout (hillside east)')], 2,
                  'Open question 13: the proposed lookout and the alternative (desktop engine, grey-box)', 480, 270),
         'lookout-compare.png')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    main()
