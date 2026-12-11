#!/usr/bin/env python3
"""Mock the Android loading overlay for Yule Lads' Cove.

Replays GompaLoadingView.onDraw over loading-1280x720.png decoded as RGB_565 (the config the view
asks BitmapFactory for): the fit-scaled art, the 150-unit translucent gradient panel, the title and
label (unit = max(1, imageWidth / 800)), then the level's indicator. The level's style is the lava
crack with a halo at its head (LoadingIndicator.LAVA_HALO, variation 4.13 "Night halo"); there is no
separate bar. The tuning constants are read from LoadingIndicator.java, so a change there shows up
here. DejaVu Sans stands in for Android's Roboto.

    build_loading_mock.py [--full DIR] [--contrast]

Writes loading-lava-p<NN>-panel.png beside this script (the lower strip at 0.6 scale, under 400 KB, for the plan),
and with --full DIR the whole 1920x1080 frames: progress .12, .5, .9 and 1, the indeterminate start,
and a colour-cycle pair at .5. --contrast prints the title's contrast with the halo present.
"""
from pathlib import Path
import math
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = HERE / "loading-1280x720.png"
INDICATOR = ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver/LoadingIndicator.java"
TITLE = "Yule Lads' Cove"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
CREAM = (250, 239, 216)


def constants() -> dict[str, float]:
    """The `static final` numbers of LoadingIndicator.java (floats and hex ints)."""
    found = {}
    for kind, name, value in re.findall(r"static final (float|int) (\w+) = (0x[0-9a-fA-F]+|[\d.]+)f?;", INDICATOR.read_text()):
        found[name] = int(value, 16) if value.startswith("0x") else float(value)
    return found


K = constants()


def hsl(h: float, s: float, l: float) -> tuple[int, int, int]:
    """Same as LoadingIndicator.hsl (CSS hsl())."""
    h = (h % 360) / 360
    q = l * (1 + s) if l < .5 else l + s - l * s
    p = 2 * l - q

    def ch(t):
        t = t + 1 if t < 0 else t - 1 if t > 1 else t
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < .5:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p
    return tuple(round(ch(x) * 255) for x in (h + 1 / 3, h, h - 1 / 3))


def lava_stops(t: float):
    o = math.sin(t * K["CYCLE_RATE"]) * .5 + .5
    return [hsl(4 + o * 20, .90, .28), hsl(14 + o * 20, 1, .50), hsl(40 + o * 18, 1, .62)]


def argb(value: int) -> tuple[int, int, int, int]:
    return (value >> 16) & 255, (value >> 8) & 255, value & 255, (value >> 24) & 255


def to_565(image: Image.Image) -> Image.Image:
    r, g, b = image.split()
    r = r.point(lambda v: round((v >> 3) * 255 / 31))
    g = g.point(lambda v: round((v >> 2) * 255 / 63))
    b = b.point(lambda v: round((v >> 3) * 255 / 31))
    return Image.merge("RGB", (r, g, b))


def wobble(x, y, unit, t):
    return y + math.sin(x / unit * K["LAVA_WAVE"] + t * 2) * K["LAVA_WOBBLE"] * unit


def coverage(size, x0, x1, y, unit, t, width):
    """Antialiased coverage (0..1) of a round-capped stroke along the wobbling crack from x0 to x1."""
    w, h = size
    pad = int(width) + 4
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    clamped = np.clip(xs, x0, x1)
    centre = y + np.sin(clamped / unit * K["LAVA_WAVE"] + t * 2) * K["LAVA_WOBBLE"] * unit
    d = np.hypot(xs - clamped, ys - centre)
    cov = np.clip(width / 2 - d + .5, 0, 1)
    cov[:, :max(0, int(x0) - pad)] = 0
    cov[:, int(x1) + pad:] = 0
    return cov


def layer(size, cov, rgb, alpha):
    out = np.zeros((size[1], size[0], 4), np.float32)
    out[..., :3] = rgb
    out[..., 3] = cov * alpha
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def draw_lava(canvas: Image.Image, start_x, end_x, y, unit, filled, t) -> Image.Image:
    """Same order and sizes as GompaLoadingView.drawLavaHalo."""
    size = canvas.size
    head_x = start_x + (end_x - start_x) * filled
    stops = lava_stops(t)
    head = stops[2]
    width = K["LAVA_WIDTH"] * unit
    if end_x - head_x > width:  # dotted cooled crust (DashPathEffect on, off = .9w, 5w)
        crust = argb(int(K["CRUST_COLOR"]))
        cov = np.zeros((size[1], size[0]), np.float32)
        x, on, off = head_x, width * .9, width * 5
        while x < end_x:
            cov = np.maximum(cov, coverage(size, x, min(end_x, x + on), y, unit, t, width))
            x += on + off
        canvas = Image.alpha_composite(canvas, layer(size, cov, crust[:3], crust[3]))
    if head_x - start_x > 1:
        layers = int(K["LAVA_GLOW_LAYERS"])
        for k in range(layers, 0, -1):
            gw = width * (1 + (K["LAVA_GLOW_WIDTH"] - 1) * k / layers)
            canvas = Image.alpha_composite(canvas, layer(size, coverage(size, start_x, head_x, y, unit, t, gw), argb(int(K["GLOW_COLOR"]))[:3], K["LAVA_GLOW_ALPHA"]))
        canvas = Image.alpha_composite(canvas, layer(size, coverage(size, start_x, head_x, y, unit, t, width + K["LAVA_UNDER"] * unit), (0, 0, 0), 0x73))
        cov = coverage(size, start_x, head_x, y, unit, t, width)
        gx1 = max(head_x, start_x + 20 * unit)
        xs = np.clip((np.arange(size[0]) - start_x) / (gx1 - start_x), 0, 1)
        row = np.stack([np.interp(xs, [0, .6, 1], [c[i] for c in stops]) for i in range(3)], axis=-1)
        core = np.zeros((size[1], size[0], 4), np.float32)
        core[..., :3] = row
        core[..., 3] = cov * 255
        canvas = Image.alpha_composite(canvas, Image.fromarray(core.astype(np.uint8), "RGBA"))
    grow = K["HALO_RADIUS_EMPTY"] + (1 - K["HALO_RADIUS_EMPTY"]) * filled
    radius = K["HALO_RADIUS"] * unit * grow * (1 + K["HALO_BREATH"] * math.sin(t * 2))
    alpha = K["HALO_ALPHA_EMPTY"] + (K["HALO_ALPHA"] - K["HALO_ALPHA_EMPTY"]) * filled
    hy = wobble(head_x, y, unit, t)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    f = np.clip(np.hypot(xx - head_x, yy - hy) / radius, 0, 1)
    # RadialGradient stops: head colour at the centre, the orange tail at HALO_CORE, clear at the edge.
    tail = (*argb(int(K["GLOW_COLOR"]))[:3], alpha * K["HALO_TAIL"] * 255)
    pos = [0, K["HALO_CORE"], 1]
    cols = [(*head, alpha * 255), tail, argb(int(K["HALO_EDGE"]))]
    rgba = np.stack([np.interp(f, pos, [c[i] for c in cols]) for i in range(4)], axis=-1)
    rgba[..., 3] = np.where(f >= 1, 0, rgba[..., 3])
    return Image.alpha_composite(canvas, Image.fromarray(rgba.astype(np.uint8), "RGBA"))


def layout(width, height, art):
    scale = min(width / art.width, height / art.height)
    iw, ih = art.width * scale, art.height * scale
    left, top = (width - iw) / 2, (height - ih) / 2
    unit = max(1.0, iw / 800)
    cord_y = top + ih - 25 * unit - 31 * unit
    return left, top, iw, ih, unit, cord_y, left + 38 * unit, left + iw - 38 * unit


def background(width, height):
    """Art plus the translucent panel, without text or indicator."""
    art = to_565(Image.open(ART).convert("RGB"))
    canvas = Image.new("RGBA", (width, height), (14, 23, 31, 255))
    left, top, iw, ih, unit, cord_y, sx, ex = layout(width, height, art)
    canvas.paste(art.resize((round(iw), round(ih)), Image.Resampling.BILINEAR), (round(left), round(top)))
    bottom = top + ih
    panel = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    y0 = bottom - 150 * unit
    for y in range(max(0, int(y0)), min(height, int(bottom) + 1)):
        s = (y - y0) / (150 * unit)
        a = 0xbb * (s / .5) if s < .5 else 0xbb + (0xe6 - 0xbb) * ((s - .5) / .5)
        d.line([(left, y), (left + iw, y)], fill=(0x10, 0x17, 0x19, round(max(0, min(255, a)))))
    return Image.alpha_composite(canvas, panel), (unit, cord_y, sx, ex)


def render(width=1920, height=1080, progress=-1.0, filled=None, t=0.0, text=True):
    """progress < 0 is the unknown phase ("Loading…"); filled is progressState.filled()."""
    canvas, (unit, cord_y, sx, ex) = background(width, height)
    filled = max(0.0, progress) if filled is None else filled
    canvas = draw_lava(canvas, sx, ex, cord_y + 2.5 * unit, unit, filled, t)
    if text:
        d = ImageDraw.Draw(canvas)
        d.text((sx, cord_y - 35 * unit), TITLE, font=ImageFont.truetype(BOLD, round(21 * unit)), fill=CREAM, anchor="ls")
        label = "Loading…" if progress < 0 else f"Loading assets {round(progress * 100)}%"
        d.text((sx, cord_y - 13 * unit), label, font=ImageFont.truetype(REGULAR, round(15 * unit)), fill=CREAM, anchor="ls")
    return canvas.convert("RGB")


def luminance(rgb):
    c = rgb / 255.0
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722])


def title_contrast(progress, t, width=1920, height=1080):
    """Cream title against the background (halo included) inside the title's ink box."""
    bare = np.asarray(render(width, height, progress, t=t, text=False)).astype(float)
    art = Image.open(ART)
    _, _, _, _, unit, cord_y, sx, _ = layout(width, height, art)
    font = ImageFont.truetype(BOLD, round(21 * unit))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((sx, cord_y - 35 * unit), TITLE, font=font, anchor="ls")
    lum = luminance(bare[int(y0):int(y1), int(x0):int(x1)].reshape(-1, 3))
    cream = luminance(np.array(CREAM, float))
    ratio = (cream + .05) / (lum + .05)
    return float(np.median(ratio)), float(np.percentile(ratio, 5)), float(ratio.min())


FRAMES = {  # name: (progress, t)
    "p012": (.12, 1.2), "p050": (.5, 1.2), "p090": (.9, 1.2), "p100": (1.0, 1.2),
    "indeterminate": (-1.0, 1.2), "p050-cycle-t0": (.5, 0.0), "p050-cycle-t4": (.5, 4.0),
}
PANEL = ["p012", "p050", "p090"]


def main() -> None:
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return
    full = Path(args[args.index("--full") + 1]) if "--full" in args else None
    for name, (progress, t) in FRAMES.items():
        if full is None and name not in PANEL:
            continue
        frame = render(progress=progress, t=t)
        if full:
            full.mkdir(parents=True, exist_ok=True)
            frame.save(full / f"loading-lava-{name}.png", optimize=True)
        if name in PANEL:
            out = HERE / f"loading-lava-{name}-panel.png"
            frame.crop((0, 740, 1920, 1080)).resize((1152, 204), Image.Resampling.LANCZOS).save(out, optimize=True)
            print(out, out.stat().st_size, "bytes")
    if "--contrast" in args:
        for progress in (.12, .5):
            worst = min((title_contrast(progress, t) for t in (0.0, 0.785, 1.96, 4.0)), key=lambda r: r[1])
            print(f"title contrast p={progress}: median {worst[0]:.1f}:1, 5th percentile {worst[1]:.1f}:1, minimum {worst[2]:.1f}:1")


if __name__ == "__main__":
    main()
