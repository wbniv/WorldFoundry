#!/usr/bin/env python3
"""Build the mockups of docs/plans/2026-12-16-mesh-mattes.md: each .html (1440x900, self-contained) and a same-name .png
from headless Chrome. The level colours come from each level's generate.py, so the colour page is read, not typed."""
import re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if '-h' in sys.argv or '--help' in sys.argv:
    print(__doc__); sys.exit(0)

CSS = """*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:#f6f8fa;color:#1f2328;
font:15px/1.45 ui-sans-serif,system-ui,'Segoe UI',sans-serif}h1{font-size:22px;margin:0 0 4px}p.sub{margin:0 0 18px;color:#656d76}
.wrap{padding:28px 36px}"""

def page(name, title, sub, body, css=''):
    html = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Mockup — {title}</title><style>{CSS}{css}</style>"
            f"</head><body><div class='wrap'><h1>{title}</h1><p class='sub'>{sub}</p>{body}</div></body></html>")
    (HERE / f'{name}.html').write_text(html)

# 1. The matte's property sheet in Blender (WF Object panel), three states.
PANEL_CSS = """.row3{display:flex;gap:22px}.bl{flex:1;background:#303030;color:#ddd;border-radius:8px;padding:12px 14px;font:13px/1.3 system-ui;
min-height:690px}.bl h2{font-size:13px;margin:0 0 10px;color:#fff;font-weight:600;display:flex;justify-content:space-between}
.bl h2 span{color:#9ab;font-weight:400}.f{display:flex;align-items:center;margin:6px 0}.f label{width:150px;text-align:right;padding-right:10px;color:#bbb}
.v{flex:1;background:#545454;border-radius:4px;padding:3px 8px;color:#eee}.v.dim{background:#3a3a3a;color:#888}
.radio{display:flex;flex:1;border-radius:4px;overflow:hidden}.radio div{flex:1;text-align:center;background:#545454;padding:3px 0;border-right:1px solid #303030}
.radio div.on{background:#4772b3;color:#fff}.grp{margin:14px 0 4px;color:#9ab;font-size:12px;text-transform:uppercase;letter-spacing:.04em}
.new{outline:2px solid #e8b04b;outline-offset:2px;border-radius:4px}.sw{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin-right:6px}
.note{margin-top:16px;color:#ccc;font-size:12.5px;background:#262626;border-radius:6px;padding:8px 10px}
.key{margin-top:14px;font-size:13px;color:#57606a}.key b{outline:2px solid #e8b04b;border-radius:3px;padding:0 4px}"""

def radio(on):
    return "<div class='radio new'>" + ''.join(f"<div class='{'on' if o == on else ''}'>{o}</div>" for o in ('None', 'Color', 'Image', 'Mesh')) + "</div>"

def common(name, model):
    return (f"<div class='f'><label>Name</label><div class='v'>{name}</div></div>"
            "<div class='f'><label>Class</label><div class='v'>matte</div></div>"
            f"<div class='f'><label>Model Type</label><div class='v'>{model}</div></div>")

color = (common('Sky', 'None (as the levels set it)') + "<div class='f'><label>Visibility Mailbox</label><div class='v'>1</div></div>"
         "<div class='grp'>Matte</div><div class='f'><label>Matte Type</label>" + radio('Color') + "</div>"
         "<div class='grp'>Matte Color</div><div class='f'><label>Background Color</label><div class='v'><span class='sw' style='background:#9cc2ea'></span>#9CC2EA</div></div>"
         "<div class='note'>Now honoured: every frame clears to this colour, on GL and Metal. Today it is ignored and every level clears to black.</div>")
mesh = (common('GompaSkyDay', 'Matte') + "<div class='f'><label>Visibility Mailbox</label><div class='v'>285</div></div>"
        "<div class='grp'>Matte</div><div class='f'><label>Matte Type</label>" + radio('Mesh') + "</div>"
        "<div class='grp'>Matte Mesh</div>"
        "<div class='f'><label>Mesh Name</label><div class='v new'>gompaskyday.iff</div></div>"
        "<div class='f'><label>Layer</label><div class='v new'>2 &nbsp;<span style='color:#aaa'>(drawn after 1, before 3)</span></div></div>"
        "<div class='f'><label>Follow Camera</label><div class='v new'>☐ off</div></div>"
        "<div class='grp'>Mailboxes the sky already uses</div>"
        "<div class='f'><label>Material Opacity (3051)</label><div class='v dim'>written by the level script</div></div>"
        "<div class='note'>Drawn before every room, in Layer order, never depth-sorted and never written to depth. "
        "Kept on the GPU; opacity applied at draw time, so a fade costs nothing extra.</div>")
image = (common('Clouds', 'Matte') + "<div class='f'><label>Visibility Mailbox</label><div class='v'>1</div></div>"
         "<div class='grp'>Matte</div><div class='f'><label>Matte Type</label>" + radio('Image') + "</div>"
         "<div class='grp'>Matte Image Specification</div>"
         "<div class='f'><label>Distance</label><div class='v'>8000</div></div><div class='f'><label>Tiles</label><div class='v'>clouds.bmp</div></div>"
         "<div class='f'><label>Map</label><div class='v'>clouds.map</div></div><div class='f'><label>X Rotation Scale</label><div class='v'>1</div></div>"
         "<div class='f'><label>Y Rotation Scale</label><div class='v'>1</div></div>"
         "<div class='note'>Unchanged: the PlayStation-era 16-pixel tile scroller. No level uses it; whether it still draws on today's renderers is unchecked (out of scope).</div>")
page('matte-property-sheet', 'A matte actor in Blender: Color, Mesh and Image',
     'The WF Object panel for the matte class. Outlined = new in this plan. A sky layer becomes a Mesh matte instead of a platform with a backdrop material flag.',
     f"<div class='row3'><div class='bl'><h2>WF Object <span>Color matte</span></h2>{color}</div>"
     f"<div class='bl'><h2>WF Object <span>Mesh matte (new)</span></h2>{mesh}</div>"
     f"<div class='bl'><h2>WF Object <span>Image matte</span></h2>{image}</div></div>"
     "<div class='key'><b>outlined</b> new or changed field · grey = set by the level script, not by hand</div>", PANEL_CSS)

# 2. What each level clears to, before and after the colour-matte fix (read from each generate.py).
rows = []
for gen in sorted((ROOT / 'wflevels').glob('*/generate.py')):
    for m in re.finditer(r"actor\(\s*'(\w+)'\s*,\s*'matte'[^\n]*?Background Color'\s*:\s*(0x[0-9a-fA-F]{6})", gen.read_text()):
        rows.append((gen.parent.name, m.group(1), m.group(2)))
SKY = {'monastery_village', 'iceland_cuckoo_village', 'dutch_cuckoo_village', 'lantern_bridge'}
cells = []
for lvl, actor, col in rows:
    hexc = '#' + col[2:].lower()
    tag = '<span class="t">behind a sky dome</span>' if lvl in SKY else ''
    cells.append(f"<div class='c'><div class='sw'><div style='background:#000'></div><div style='background:{hexc}'></div></div>"
                 f"<div class='n'>{lvl.replace('_', ' ')}<br><small>{actor} · {hexc}</small>{tag}</div></div>")
COL_CSS = """.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px 18px}.c{display:flex;gap:10px;align-items:center;background:#fff;
border:1px solid #d1d9e0;border-radius:8px;padding:8px}.sw{display:flex;width:96px;height:44px;border-radius:5px;overflow:hidden;flex:none}
.sw div{flex:1}.n{font-size:13.5px;text-transform:capitalize}.n small{color:#656d76;text-transform:none}
.t{display:block;font-size:11.5px;color:#1a7f37;text-transform:none}.legend{margin:0 0 14px;color:#57606a}.legend b{display:inline-block;width:22px;height:12px;vertical-align:-1px}"""
page('background-colours', f'What each level clears to: today (black) and after the fix ({len(rows)} levels)',
     'Left half of each swatch: today, every frame clears to black. Right half: the Background Color its matte has always declared. '
     'The colour only shows where nothing else covers the screen; captures from each level are a verification step.',
     "<p class='legend'><b style='background:#000'></b> today &nbsp; <b style='background:#9cc2ea'></b> after</p><div class='grid'>" + ''.join(cells) + "</div>", COL_CSS)

# 3. How a Gompa frame is drawn, before and after.
LAY_CSS = """.cols{display:flex;gap:40px}.col{flex:1}.col h2{font-size:16px;margin:0 0 10px}.L{border-radius:6px;padding:9px 12px;margin:0 0 8px;
color:#fff;font-size:14px;display:flex;justify-content:space-between}.L small{opacity:.85}.bad{outline:3px solid #cf222e}.good{outline:3px solid #1a7f37}
.foot{margin-top:14px;font-size:14px;color:#57606a}"""
def L(text, right, bg, cls=''):
    return f"<div class='L {cls}' style='background:{bg}'><span>{text}</span><small>{right}</small></div>"
before = (L('clear to black', 'colour matte ignored', '#000', 'bad')
          + L('room pass: opaque world, night dome among it', 'night dome = platform, static mesh', '#57606a')
          + L('translucent queue: day + warm domes + world glass, smoke…', 'one sort; domes first via backdrop flag', '#8a5a2b', 'bad')
          + L('', '1.93 MB streamed a frame · 20 fps', '#cf222e'))
after = (L('clear to the matte colour', '#9CC2EA', '#5b86b0', 'good') + L('matte pass: night, day, warm domes, by Layer', 'kept on the GPU · no depth writes', '#1a7f37', 'good')
         + L('room pass: opaque world', 'houses, rock, yaks…', '#57606a')
         + L('translucent queue: world glass, smoke…', 'sorted as today', '#8a5a2b')
         + L('', 'expected ≈ 0.6 MB a frame · ≈ 27 fps (solid-dome measurement)', '#1a7f37'))
page('frame-layers', 'One Gompa frame at dusk, drawn in order: today and after',
     'Top to bottom is drawing order. Red: today\'s costs; green: what this plan changes.',
     f"<div class='cols'><div class='col'><h2>Today (commit 2e2678950)</h2>{before}</div><div class='col'><h2>After this plan</h2>{after}</div></div>"
     "<p class='foot'>The 27 fps is the measured upper bound (the same domes drawn solid, J‑44b8be1f77d1, 27.65 fps; Day 29.18). The see-through layers still blend, which that measurement shows costs little.</p>", LAY_CSS)

chrome = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:
    sys.exit('no Chrome or Chromium on PATH for the PNGs')
for html in sorted(HERE.glob('*.html')):
    subprocess.run([chrome, '--headless', '--disable-gpu', '--hide-scrollbars', '--window-size=1440,900',
                    f'--screenshot={html.with_suffix(".png")}', html.as_uri()], check=True, capture_output=True)
    print('built', html.name, html.with_suffix('.png').name)
print(len(rows), 'matte colours')
