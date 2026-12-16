#!/usr/bin/env python3
"""Build the printed yak poster: the landscape layout Will chose (2026-12-16) as one A3 page, 420 x 297 mm.

The layout is the reviewed mockup's (docs/plans/2026-12-15-yak-walk-poster/make_posters.py), with the painting at full
resolution and the sheet scaled from its 1680-pixel design width to 420 mm. Headless Chrome prints it; the checks fail
if the PDF is not exactly one A3 landscape page or ink comes within 6 mm of the bottom edge.
Writes poster.html, yak-walk-a3-landscape.pdf, poster.png and layout-review.json beside this file.
    python3 make_poster.py [-h]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOCKUP = HERE.parents[1] / 'plans/2026-12-15-yak-walk-poster'
PDF, PNG = HERE / 'yak-walk-a3-landscape.pdf', HERE / 'poster'
DESIGN_WIDTH = 1680                                   # the mockup sheet's width in CSS pixels
ZOOM = 420 / 25.4 * 96 / DESIGN_WIDTH * 0.9999        # to 420 mm; a hair under, so rounding cannot spill a second page


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    sys.path.insert(0, str(MOCKUP))
    import make_mockup as M
    import make_posters
    page = make_posters.page(True, full=True).replace('</style>', f'@media print{{body{{background:{M.PAPER}}}.sheet{{zoom:{ZOOM:.6f};padding-bottom:26px}}}}</style>', 1)
    page = page.replace('landscape mockup</title>', 'A3 landscape</title>', 1)
    (HERE / 'poster.html').write_text(page)
    chrome = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
    if not chrome:
        sys.exit('no Chrome or Chromium on PATH')
    with tempfile.TemporaryDirectory(dir=Path.home() / 'tmp') as profile:      # inside $HOME: snap browsers cannot read /tmp
        subprocess.run([chrome, '--headless=new', '--no-sandbox', '--disable-gpu', f'--user-data-dir={profile}', '--no-pdf-header-footer',
                        f'--print-to-pdf={PDF}', (HERE / 'poster.html').as_uri()], check=True, capture_output=True, timeout=180)
    info = run('pdfinfo', str(PDF))
    pages = int(re.search(r'^Pages:\s+(\d+)', info, re.M).group(1))
    mm = [round(float(v) / 72 * 25.4, 1) for v in re.search(r'^Page size:\s+([\d.]+) x ([\d.]+) pts', info, re.M).groups()]
    review = {'pages': pages, 'page_mm': mm}
    assert pages == 1, f'the poster runs onto {pages} pages: {review}'
    assert abs(mm[0] - 420) < 1.5 and abs(mm[1] - 297) < 1.5, review
    run('pdftoppm', '-png', '-r', '90', '-singlefile', str(PDF), str(PNG))
    from PIL import Image
    im = Image.open(f'{PNG}.png').convert('RGB')
    w, h = im.size
    paper = im.getpixel((2, 2))
    inked = lambda p: all(max(abs(a - b) for a, b in zip(p, ref)) > 14 for ref in (paper, (255, 255, 255)))
    last = max(y for y in range(h) if any(inked(im.getpixel((x, y))) for x in range(0, w, 3)))
    review['bottom_margin_mm'] = round((h - last) / h * 297, 1)
    review['links'] = len(re.findall(r'/URI', PDF.read_bytes().decode('latin-1')))
    (HERE / 'layout-review.json').write_text(json.dumps(review, indent=2) + '\n')
    assert review['bottom_margin_mm'] >= 6, f'content too close to the bottom edge: {review}'
    print(review)


if __name__ == '__main__':
    main()
