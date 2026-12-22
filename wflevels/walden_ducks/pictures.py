#!/usr/bin/env python3
"""Draw the level's loading picture and About picture, and cut its menu preview.

    python3 wflevels/walden_ducks/pictures.py

Runs on the host with Chrome, like the poster and wflevels/walden_duck_assets/textures.py. The drawing is the poster's
own (docs/reference/duck-poster/art.py): the black duck hen and seven ducklings in single file, at their real sizes and
spacing. Writes
    art/loading.png                                               1280 x 720, the title screen (never an engine capture)
    art/about.png                                                 the same drawing with what the level is and its sources
    android/screensaver/src/clocks/assets/previews/walden_ducks.webp    960 x 540, from review/brood-crossing.png
The lowest third of the drawing is open water: the title panel covers it on the loading screen, the text on the About one.
"""

import io
import shutil
import sys
from pathlib import Path
from random import Random

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs/reference/duck-poster"))
import art  # noqa: E402

W, H = 1280, 720
PX = 6.8                         # px in a centimetre of life
SHORE, FLOAT = 168, 400          # y of the far shore, and of the line the brood floats on
HEN_X, LEAD, SPACING = 985, 35, 15          # the file's lead and spacing in cm, from the study
HEN = 53 * PX / art.SPAN         # a 53 cm hen
DUCKLING = 12 * PX / 85.5        # 12 cm, over the drawing's bill tip to tail tip
PREVIEW = ROOT / "android/screensaver/src/clocks/assets/previews/walden_ducks.webp"

TITLE = "Walden Ducks"
TEXT = (
    "A study of the cast for the Walden Pond clock, which is set in Concord in 1845–47.",
    "This level has no dial of its own.",
    "The ducks are the ones Thoreau names in Walden (1854) and in his journal notes on birds.",
    "Brood sizes and dates: Mass Audubon, Breeding Bird Atlas 1.",
    "Ducklings in single file: Yuan and others, Journal of Fluid Mechanics, 2021.",
)


def shore(rnd):
    """The wooded far bank and its reflection."""
    s = ""
    for colour, low, high, step in (("#9fb8a6", 60, 104, 26), ("#6f9382", 34, 74, 34)):
        d, x = f"M-20 {SHORE}", -20
        while x < W + 40:
            top = SHORE - rnd.uniform(low, high)
            d += f"L{x} {SHORE - low * 0.5:.0f}L{x + step / 2} {top:.0f}"
            x += step
        d += f"L{W + 40} {SHORE}Z"
        s += art.path(d, colour)
        s += f'<g transform="translate(0 {2 * SHORE}) scale(1 -1)" opacity=".22">{art.path(d, colour)}</g>'
    return s + f'<rect y="{SHORE - 3}" width="{W}" height="5" fill="#d9c79a"/>'


def water(rnd):
    s = f'<rect y="{SHORE}" width="{W}" height="{H - SHORE}" fill="url(#lake)"/>'
    for _ in range(70):
        y = SHORE + 14 + (H - SHORE - 14) * rnd.random() ** 1.5
        half = 8 + 34 * (y - SHORE) / (H - SHORE)
        x = rnd.uniform(0, W)
        s += art.path(f"M{x - half:.0f} {y:.0f}q{half:.0f} -3 {2 * half:.0f} 0", stroke="#fffaf0", width=1.4, extra='opacity=".45"')
    return s


def rushes(rnd):
    s = ""
    for _ in range(46):
        x = W - 175 * rnd.random() ** 1.4
        top, lean = SHORE + rnd.uniform(-95, 0), rnd.uniform(-14, 10)
        s += art.path(f"M{x:.0f} {SHORE + 44}Q{x:.0f} {top + 50:.0f} {x + lean:.0f} {top:.0f}",
                      stroke=rnd.choice(("#5d7f3c", "#7a9a4a", "#46662f")), width=2.6)
    return s


def bird(drawing, x, scale):
    """The bird and its faint reflection."""
    mirror = f'<g transform="translate({x} {FLOAT + 8}) scale({scale} {-scale * 0.8})" opacity=".16">{drawing(False)}</g>'
    return mirror + art.group(drawing(True), x, FLOAT, scale)


def scene():
    rnd = Random(1845)
    s = art.defs() + (
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#dcebe8"/>'
        '<stop offset="1" stop-color="#fdf1d6"/></linearGradient><linearGradient id="lake" x1="0" y1="0" x2="0" y2="1">'
        f'<stop stop-color="{art.WATER}"/><stop offset=".45" stop-color="{art.DEEP}"/><stop offset="1" stop-color="#3f7a7c"/>'
        "</linearGradient></defs>"
    )
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + water(rnd) + shore(rnd) + rushes(rnd)
    for i in reversed(range(7)):
        x = HEN_X - (LEAD + SPACING * i) * PX
        s += bird(lambda wet, i=i: art.duckling(seed=i + 1, water=wet), x, DUCKLING)
    return s + bird(lambda wet: art.duck("black", water=wet), HEN_X, HEN)


def about():
    top = 474
    s = f'<rect y="{top}" width="{W}" height="{H - top}" fill="{art.PAPER}"/>'
    s += f'<rect y="{top}" width="{W}" height="4" fill="{art.SEA}"/>'
    s += f'<text x="56" y="{top + 52}" font-size="38" font-weight="700" fill="{art.INK}">{TITLE}</text>'
    for i, line in enumerate(TEXT):
        s += f'<text x="56" y="{top + 92 + i * 31}" font-size="24" fill="{art.INK}">{line}</text>'
    return f'<g font-family="DejaVu Sans">{s}</g>'


def main():
    (HERE / "art").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
        tab = browser.new_page(viewport={"width": W, "height": H})
        for name, extra in (("loading", ""), ("about", about())):
            tab.set_content(
                f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'stroke-linejoin="round" stroke-linecap="round">{scene()}{extra}</svg></body>'
            )
            wide = tab.evaluate("Math.max(0, ...[...document.querySelectorAll('text')].map(t => t.getBBox().x + t.getBBox().width))")
            assert wide <= W - 40, f"{name}: text reaches {wide:.0f} px"
            Image.open(io.BytesIO(tab.screenshot())).convert("RGB").save(HERE / "art" / f"{name}.png", optimize=True)
        browser.close()
    with Image.open(HERE / "review/brood-crossing.png") as image:
        image.convert("RGB").resize((960, 540), Image.Resampling.LANCZOS).save(PREVIEW, quality=85, method=6)


if __name__ == "__main__":
    if sys.argv[1:]:
        print(__doc__)
        sys.exit(0 if sys.argv[1] in ("-h", "--help") else 2)
    main()
