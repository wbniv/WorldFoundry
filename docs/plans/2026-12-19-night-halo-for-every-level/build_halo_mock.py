#!/usr/bin/env python3
"""Mock the Night halo over other levels' loading art, and the screensaver rule, as one self-contained plan mockup.

Reuses docs/plans/2026-12-02-icelandic-cuckoo-village/build_loading_mock.py (it replays GompaLoadingView.onDraw and
reads the halo's constants from LoadingIndicator.java) with other levels' art and titles. Writes
night-halo-levels.html beside this script (inline CSS, three small palette PNGs, under 512 KB). Its same-named .png is a
headless-Chrome screenshot of the page, taken by hand:

    google-chrome --headless --screenshot=night-halo-levels.png --window-size=1440,900 file://$PWD/night-halo-levels.html

    build_halo_mock.py [-h]
"""
import base64
import importlib.util
import io
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOCK = ROOT / "docs/plans/2026-12-02-icelandic-cuckoo-village/build_loading_mock.py"
LEVELS = [  # title as the level picker names it, concept art as packaged under assets/loading/
    ("Minute Machine", "docs/plans/2026-12-17-aquarium-title-concept-art/art/minute_machine.png"),
    ("Betta", "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_betta.png"),
    ("Lighthouse", "docs/plans/2026-11-24-lighthouse/concept-mockup.png"),
]


def frame_png(mock, title, art):
    mock.ART, mock.TITLE = ROOT / art, title
    shot = mock.render(1920, 1080, progress=0.5, t=1.96).resize((560, 315), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    shot.quantize(96, dither=Image.Dither.NONE).save(out, "PNG", optimize=True)
    return base64.b64encode(out.getvalue()).decode()


def main():
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__)
        return
    spec = importlib.util.spec_from_file_location("build_loading_mock", MOCK)
    mock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mock)
    cards = "".join(
        f'<figure><img src="data:image/png;base64,{frame_png(mock, t, a)}" width="560" height="315" alt="{t} loading screen with the Night halo at 50 %">'
        f"<figcaption><b>{t}</b><br>the app, 50&nbsp;%</figcaption></figure>" for t, a in LEVELS)
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Mockup: the Night halo for every level, none in a screensaver</title>
<style>
 *{{box-sizing:border-box}} body{{margin:0;width:1440px;height:900px;overflow:hidden;background:#0e171f;color:#efe6d2;font:15px/1.45 ui-sans-serif,system-ui,sans-serif}}
 h1{{font-size:22px;margin:22px 40px 4px}} p.lead{{margin:0 40px 14px;color:#b9b2a2}}
 .row{{display:flex;gap:20px;padding:0 40px}} figure{{margin:0;width:440px}} figure img{{width:440px;height:auto;display:block;border:1px solid #33414c}}
 figcaption{{margin-top:6px;color:#b9b2a2}} h2{{font-size:17px;margin:20px 40px 8px;color:#e2cda4}}
 .flow{{display:flex;align-items:stretch;gap:14px;padding:0 40px}} .box{{flex:1;height:150px;border:1px solid #33414c;padding:12px 14px;border-radius:6px;background:#000}}
 .box.world{{background:linear-gradient(#10243a,#1d3b52 60%,#31503f)}} .arrow{{align-self:center;font-size:28px;color:#e2cda4}}
 .box small{{display:block;color:#9aa5ad;margin-top:6px}} .no{{color:#ff9a7a}} .note{{margin:14px 40px 0;color:#b9b2a2;font-size:14px}}
</style></head><body>
<h1>The Night halo is every level's loading indicator</h1>
<p class="lead">Variation 4.13, Will's pick for Yule Lads' Cove, now over any level's own art. Cloudgate Gompa keeps its prayer flags.</p>
<div class="row">{cards}</div>
<h2>In a screensaver there is no loading screen at all</h2>
<div class="flow">
 <div class="box">The display as it was<small>the previous level's last frame when rotating; black when the Dream just started</small></div>
 <div class="arrow">&rarr;</div>
 <div class="box"><span class="no">no artwork, no title, no halo, no 2&nbsp;s title hold</span><small>the level loads underneath; nothing is drawn over the display</small></div>
 <div class="arrow">&rarr;</div>
 <div class="box world">The level's first frame<small>the first picture the screensaver draws</small></div>
</div>
<p class="note">Mock-up: the app frames are the real loading-view drawing replayed at 560&times;315 from each level's concept art (DejaVu Sans stands in for Roboto); the screensaver row is a diagram, not a capture.</p>
</body></html>"""
    out = HERE / "night-halo-levels.html"
    out.write_text(html)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
