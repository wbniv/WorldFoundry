#!/usr/bin/env python3
"""Build the yak head and fur plan's comparison images and its before/after mockup page from the captures.

    python3 docs/plans/2026-12-03-yak-head-and-fur/build_mockups.py BUILD_DOCKER_DIR

BUILD_DOCKER_DIR holds yakcap/{before,after2}/HH-MM-SS.png (engine frames: wflevels/monastery_village/capture.py in the
Linux container) and gompa-yaks/{before,after}-<shot>.png (Cycles stills: yak_preview.sh). Writes PNGs beside this script
and before-after.html (self-contained: JPEG data URIs, under 512 KB) plus its same-named PNG.
"""
import base64
import io
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[3] / 'build-docker'
CAP, STILL = SRC / 'yakcap', SRC / 'gompa-yaks'
FONT = ImageFont.load_default(size=22)


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 12 + 12 * len(text), 34), fill=(20, 20, 24))
    d.text((8, 5), text, fill=(240, 240, 240), font=FONT)
    return im


def pair(a, b, la='Before', lb='After', vertical=False):
    a, b = label(a.convert('RGB'), la), label(b.convert('RGB'), lb)
    w, h = a.size
    out = Image.new('RGB', (w, 2 * h + 8) if vertical else (2 * w + 8, h), (250, 250, 250))
    out.paste(a, (0, 0))
    out.paste(b, (0, h + 8) if vertical else (w + 8, 0))
    return out


def grid(rows, cell):
    w, h = cell
    out = Image.new('RGB', (len(rows[0]) * (w + 8) - 8, len(rows) * (h + 8) - 8), (250, 250, 250))
    for r, row in enumerate(rows):
        for c, (im, text) in enumerate(row):
            out.paste(label(im.convert('RGB').resize(cell, Image.LANCZOS), text), (c * (w + 8), r * (h + 8)))
    return out


def crop(path, box, scale=2):
    im = Image.open(path).crop(box)
    return im.resize((im.width * scale, im.height * scale), Image.LANCZOS)


outputs = {}
# engine: the hour call with the head lifted (12:00:07), the close shot (12:00:09), the caravan far off
outputs['engine-hour-call.png'] = pair(Image.open(CAP / 'before/12-00-07.png').resize((960, 540), Image.LANCZOS),
                                       Image.open(CAP / 'after2/12-00-07.png').resize((960, 540), Image.LANCZOS),
                                       'Before, 12:00:07 (calling)', 'After, 12:00:07 (calling)')
outputs['engine-close-zoom.png'] = pair(crop(CAP / 'before/12-00-09.png', (520, 200, 800, 480)),
                                        crop(CAP / 'after2/12-00-09.png', (520, 200, 800, 480)), 'Before, 12:00:09', 'After')
outputs['engine-caravan-far.png'] = pair(crop(CAP / 'before/10-18-30.png', (440, 300, 760, 470)),
                                         crop(CAP / 'after2/10-18-30.png', (440, 300, 760, 470)), 'Before, 10:18:30', 'After')
# Cycles: the head portraits and the yaks, before and after
shots = ('headside', 'head34', 'headfront')
outputs['blender-head-portraits.png'] = grid([[(Image.open(STILL / f'{v}-{s}.png'), f'{v} {s[4:]}') for s in shots]
                                              for v in ('before', 'after')], (640, 360))
outputs['blender-yaks.png'] = grid([[(Image.open(STILL / f'{v}-{s}.png'), f'{v} {s}') for s in ('line', 'close')]
                                    for v in ('before', 'after')], (800, 450))
# the model against the photographs: head-on and profile
refs = HERE / 'refs'
front = Image.open(refs / 'front-view-hausyak.jpg').crop((100, 120, 860, 760)).resize((540, 455), Image.LANCZOS)
side = Image.open(refs / 'bull-head-bretten.jpg').crop((280, 120, 860, 660)).resize((540, 502), Image.LANCZOS)
mf = Image.open(STILL / 'after-headfront.png').crop((240, 0, 1040, 674)).resize((540, 455), Image.LANCZOS)
ms = Image.open(STILL / 'after-headside.png').crop((380, 60, 960, 600)).resize((540, 502), Image.LANCZOS)
outputs['reference-vs-model.png'] = grid([[(front, 'photo, head-on'), (mf, 'model, head-on')],
                                          [(side, 'photo, profile'), (ms, 'model, profile')]], (540, 470))
CAP = {'blender-yaks.png': 1100, 'reference-vs-model.png': 840, 'blender-head-portraits.png': 1440, 'engine-hour-call.png': 1280}   # the bundle stays under 8 MB
for name, im in outputs.items():
    width = min(im.width, CAP.get(name, 1440))
    if width < im.width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(HERE / name, optimize=True)
    print(HERE / name, im.size)


def data_uri(im, width, quality=72):
    im = im.convert('RGB')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=quality, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yak head before after</title>
<style>
:root {{ --bg:#f4f1ea; --ink:#22201c; --muted:#6b655b; --card:#fffdf8; --line:#ddd6c8; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#1b1a17; --ink:#ece7dc; --muted:#a39c8f; --card:#25231f; --line:#3a3731; }} }}
:root[data-theme="dark"] {{ --bg:#1b1a17; --ink:#ece7dc; --muted:#a39c8f; --card:#25231f; --line:#3a3731; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.4 system-ui, sans-serif; }}
main {{ max-width:1440px; margin:0 auto; padding:20px 16px; box-sizing:border-box; }}
h1 {{ font-size:22px; margin:0 0 4px; }} p {{ margin:0 0 14px; color:var(--muted); }}
.row {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:14px; margin-bottom:14px; }}
figure {{ margin:0; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px; }}
figure img {{ width:100%; height:auto; display:block; border-radius:4px; }}
figcaption {{ font-size:13px; color:var(--muted); margin-top:6px; }}
</style></head><body><main>
<h1>Cloudgate Gompa: the yak's head and fur, before and after</h1>
<p>Engine frames (the ones that count) and Cycles portraits. The head now hangs nose-down from measured proportions; the locks end in ragged alpha-cut tips.</p>
<div class="row">
<figure><img alt="Engine, the hour call at 12:00:07: before, the long cone points at the sky; after, the head is level while it calls" src="{data_uri(outputs['engine-hour-call.png'], 1300, 70)}"><figcaption>Engine, 12:00:07, the yak calling: before (left) and after (right)</figcaption></figure>
</div>
<div class="row">
<figure><img alt="Engine close-up of the head at 12:00:09, before and after" src="{data_uri(outputs['engine-close-zoom.png'], 680)}"><figcaption>Engine, 12:00:09, the close shot (2× crop)</figcaption></figure>
<figure><img alt="Model against photographs, head-on and in profile" src="{data_uri(outputs['reference-vs-model.png'], 560)}"><figcaption>Photographs (CC BY-SA, refs/) against the new head</figcaption></figure>
</div>
<div class="row">
<figure><img alt="Cycles portraits of the head before and after, side, three-quarter and front" src="{data_uri(outputs['blender-head-portraits.png'], 1300, 66)}"><figcaption>Cycles portraits, before (top) and after (bottom)</figcaption></figure>
</div>
</main></body></html>
'''
html = HERE / 'before-after.html'
html.write_text(page)
print(html, len(page.encode()), 'bytes')
