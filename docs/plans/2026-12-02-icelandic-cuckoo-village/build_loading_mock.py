#!/usr/bin/env python3
"""Mock the Android loading overlay for Yule Lads' Cove at 1920x1080 and 1280x720.

Replays GompaLoadingView.onDraw's layout for a level that is not Gompa (fit-scaled art,
the 150-unit translucent gradient panel, the title, the label and the plain progress bar,
unit = max(1, imageWidth / 800)) over loading-1280x720.png decoded as RGB_565, the
config the view asks BitmapFactory for. DejaVu Sans stands in for Android's sans-serif.
Writes the panel region of each, loading-mock-<w>x<h>-panel.png, beside this script; --full DIR
also writes the whole frames (3.2 MB and 1.6 MB, too big for the plan bundle) into DIR.

    python3 docs/plans/2026-12-02-icelandic-cuckoo-village/build_loading_mock.py [--full DIR] [PROGRESS]
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ART = HERE / "loading-1280x720.png"
TITLE = "Yule Lads' Cove"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def to_565(image: Image.Image) -> Image.Image:
    r, g, b = image.split()
    r = r.point(lambda v: round((v >> 3) * 255 / 31))
    g = g.point(lambda v: round((v >> 2) * 255 / 63))
    b = b.point(lambda v: round((v >> 3) * 255 / 31))
    return Image.merge("RGB", (r, g, b))


def render(width: int, height: int, progress: float) -> Image.Image:
    art = to_565(Image.open(ART).convert("RGB"))
    canvas = Image.new("RGBA", (width, height), (14, 23, 31, 255))
    scale = min(width / art.width, height / art.height)
    iw, ih = art.width * scale, art.height * scale
    left, top = (width - iw) / 2, (height - ih) / 2
    canvas.paste(art.resize((round(iw), round(ih)), Image.Resampling.BILINEAR), (round(left), round(top)))
    bottom, right = top + ih, left + iw
    unit = max(1.0, iw / 800)
    bar_bottom = bottom - 25 * unit
    cord_y = bar_bottom - 31 * unit
    start_x, end_x = left + 38 * unit, right - 38 * unit
    # LinearGradient(0, bottom-150u, 0, bottom, {transparent, 0xbb101719, 0xe6101719}), evenly spaced stops.
    panel = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(panel)
    y0 = bottom - 150 * unit
    for y in range(max(0, int(y0)), min(height, int(bottom) + 1)):
        t = (y - y0) / (150 * unit)
        alpha = 0xbb * (t / 0.5) if t < 0.5 else 0xbb + (0xe6 - 0xbb) * ((t - 0.5) / 0.5)
        draw.line([(left, y), (right, y)], fill=(0x10, 0x17, 0x19, round(max(0, min(255, alpha)))))
    canvas = Image.alpha_composite(canvas, panel)
    draw = ImageDraw.Draw(canvas)
    cream = (250, 239, 216, 255)
    draw.text((start_x, cord_y - 35 * unit), TITLE, font=ImageFont.truetype(BOLD, round(21 * unit)), fill=cream, anchor="ls")
    label = "Loading…" if progress < 0 else f"Loading assets {round(progress * 100)}%"
    draw.text((start_x, cord_y - 13 * unit), label, font=ImageFont.truetype(REGULAR, round(15 * unit)), fill=cream, anchor="ls")
    if progress > 0:
        draw.rectangle([start_x, cord_y, start_x + (end_x - start_x) * min(1, progress), cord_y + 5 * unit], fill=(226, 205, 164, 255))
    return canvas.convert("RGB")


# The lower-left region holding the panel, title, label and bar, kept at full resolution
# for legibility while staying under the plan bundle's 512 KB per file.
PANEL_CROP = {(1920, 1080): (0, 760, 1120, 1080), (1280, 720): (0, 506, 746, 720)}


def main() -> None:
    args = sys.argv[1:]
    if any(arg in ("-h", "--help") for arg in args):
        print(__doc__)
        return
    full = None
    if "--full" in args:
        index = args.index("--full")
        full = Path(args[index + 1])
        del args[index:index + 2]
    progress = float(args[0]) if args else 0.46
    for size, box in PANEL_CROP.items():
        mock = render(*size, progress)
        if full:
            full.mkdir(parents=True, exist_ok=True)
            mock.save(full / f"loading-mock-{size[0]}x{size[1]}.png", optimize=True)
        out = HERE / f"loading-mock-{size[0]}x{size[1]}-panel.png"
        mock.crop(box).save(out, optimize=True)
        print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
