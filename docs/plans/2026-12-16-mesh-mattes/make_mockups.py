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
        "<div class='f'><label>Distance</label><div class='v new'>900 &nbsp;<span style='color:#aaa'>(night 1000, warm 800: farthest draws first)</span></div></div>"
        "<div class='grp'>Mailboxes the sky already uses</div>"
        "<div class='f'><label>Material Opacity (3051)</label><div class='v dim'>written by the level script</div></div>"
        "<div class='note'>Drawn before every room, farthest first (after the night dome, before the warm one), never depth-sorted and never written to depth. "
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
after = (L('clear to the matte colour', '#9CC2EA', '#5b86b0', 'good') + L('matte pass: night, day, warm domes, farthest first', 'kept on the GPU · no depth writes', '#1a7f37', 'good')
         + L('room pass: opaque world', 'houses, rock, yaks…', '#57606a')
         + L('translucent queue: world glass, smoke…', 'sorted as today', '#8a5a2b')
         + L('', 'expected ≈ 0.6 MB a frame · ≈ 27 fps (solid-dome measurement)', '#1a7f37'))
page('frame-layers', 'One Gompa frame at dusk, drawn in order: today and after',
     'Top to bottom is drawing order. Red: today\'s costs; green: what this plan changes.',
     f"<div class='cols'><div class='col'><h2>Today (commit 2e2678950)</h2>{before}</div><div class='col'><h2>After this plan</h2>{after}</div></div>"
     "<p class='foot'>The 27 fps is the measured upper bound (the same domes drawn solid, J‑44b8be1f77d1, 27.65 fps; Day 29.18). The see-through layers still blend, which that measurement shows costs little.</p>", LAY_CSS)

# --- Where the sky is: fixed in the world, or centred on the camera (decision D2) ---------------------------------
import math
R, ROOMB = 88.0, (-70, -70, 80, 70)             # Gompa's dome radius (generate.py sky_dome.build) and room bounds (x0,y0,x1,y1)
CAMS = {'A': (7.0, -34.0, 'wide shot (layout.py FRONT)'), 'B': (55.0, 45.0, 'a Still or follow camera near the edge')}
PEAK, PEAKW = 90.0, 10.0                         # a peak painted on the dome due north (+y), 10° wide as seen from the centre

def bearing(dx, dy):
    return math.degrees(math.atan2(dy, dx)) % 360

def peak_seen(cam, centred):
    if centred:
        return PEAK, PEAKW, R
    px, py = R*math.cos(math.radians(PEAK)), R*math.sin(math.radians(PEAK))
    dx, dy = px-cam[0], py-cam[1]; d = math.hypot(dx, dy)
    return bearing(dx, dy), math.degrees(R*math.radians(PEAKW)/d), d

def east_wall(cam, centred):                     # metres from the camera to the sky, looking east (+x)
    return R if centred else math.sqrt(R*R-cam[1]**2)-cam[0]

def plan_svg(centred):
    S, OX, OY = 1.9, 190, 300                    # px per metre, where the village centre sits (fits both panels)
    X = lambda x: OX+x*S; Y = lambda y: OY-y*S
    g = [f"<svg width='540' height='540' viewBox='0 0 540 540'><rect width='540' height='540' fill='#fff'/>"]
    x0, y0, x1, y1 = ROOMB
    g.append(f"<rect x='{X(x0)}' y='{Y(y1)}' width='{(x1-x0)*S}' height='{(y1-y0)*S}' fill='#eef3e8' stroke='#9bb08a' stroke-dasharray='4 3'/>")
    g.append(f"<text x='{X(x0)+6}' y='{Y(y1)+16}' font-size='12' fill='#5a7048'>the village (room bounds)</text>")
    cols = {'A': '#1f6feb', 'B': '#cf222e'}
    domes = [(0, 0, '#8250df')] if not centred else [(c[0], c[1], cols[k]) for k, c in CAMS.items()]
    for cx, cy, col in domes:
        g.append(f"<circle cx='{X(cx)}' cy='{Y(cy)}' r='{R*S}' fill='none' stroke='{col}' stroke-width='2.5' stroke-opacity='.8'/>")
        px, py = cx+R*math.cos(math.radians(PEAK)), cy+R*math.sin(math.radians(PEAK))
        g.append(f"<path d='M{X(px)-9},{Y(py)+4} L{X(px)},{Y(py)-12} L{X(px)+9},{Y(py)+4} Z' fill='{col}'/>")
    for k, c in CAMS.items():
        col = cols[k]
        e = east_wall(c, centred)
        g.append(f"<line x1='{X(c[0])}' y1='{Y(c[1])}' x2='{X(c[0]+e)}' y2='{Y(c[1])}' stroke='{col}' stroke-width='1.5' stroke-dasharray='5 3'/>")
        g.append(f"<text x='{X(c[0]+e/2)}' y='{Y(c[1])-6}' font-size='12' text-anchor='middle' fill='{col}'>{e:.0f} m</text>")
        b, w, d = peak_seen(c, centred); dc = (c[0] if not centred else c[0], c[1])
        tx, ty = (0+R*math.cos(math.radians(PEAK)), R*math.sin(math.radians(PEAK))) if not centred else (c[0], c[1]+R)
        g.append(f"<line x1='{X(c[0])}' y1='{Y(c[1])}' x2='{X(tx)}' y2='{Y(ty)}' stroke='{col}' stroke-width='1' stroke-opacity='.5'/>")
        g.append(f"<circle cx='{X(c[0])}' cy='{Y(c[1])}' r='7' fill='{col}'/><text x='{X(c[0])+10}' y='{Y(c[1])+18}' font-size='14' font-weight='700' fill='{col}'>{k}</text>")
    g.append(f"<text x='530' y='532' font-size='11' text-anchor='end' fill='#656d76'>N ↑ · dome radius {R:.0f} m · ▲ = a peak painted due north</text></svg>")
    return ''.join(g)

def strip_svg(centred):
    W, H = 540, 104
    g = [f"<svg width='{W}' height='{H}' viewBox='0 0 {W} {H}'><rect width='{W}' height='{H}' fill='#fff'/>"]
    for i, (k, c) in enumerate(CAMS.items()):
        col = '#1f6feb' if k == 'A' else '#cf222e'; y = 14+i*40
        g.append(f"<rect x='30' y='{y}' width='{W-40}' height='30' fill='#dbe8f5'/><text x='8' y='{y+20}' font-size='14' font-weight='700' fill='{col}'>{k}</text>")
        b, w, d = peak_seen(c, centred)
        comp = (90-b) % 360                    # compass bearing, clockwise from north
        cx = 30+(W-40)*(((comp+180) % 360)/360)  # strip runs south → west → north (middle) → east → south
        hw = (W-40)*w/360/2
        g.append(f"<path d='M{cx-hw},{y+30} L{cx},{y+4} L{cx+hw},{y+30} Z' fill='{col}'/>")
        side = 'start' if cx < W/2+60 else 'end'; tx = cx+hw+6 if side == 'start' else cx-hw-6
        g.append(f"<text x='{tx}' y='{y+20}' font-size='12' text-anchor='{side}' fill='#1f2328'>at {comp:.0f}° (north = 0°), {w:.0f}° wide</text>")
    for lab, f in (('S', 0), ('W', .25), ('N', .5), ('E', .75)):
        g.append(f"<text x='{30+(W-40)*f+3}' y='{H-2}' font-size='10' fill='#656d76'>{lab}</text>")
    g.append("</svg>")
    return ''.join(g)

placement = ("<div class='cols'>" + ''.join(
    f"<div class='col'><h2>{t}</h2><p class='what'>{w}</p>{plan_svg(c)}<div class='lbl'>what each camera sees of the peak, all the way round</div>{strip_svg(c)}</div>"
    for t, w, c in (
        ('Fixed in the world', 'The dome is a mesh at the village centre; the camera moves inside it. How the sky looks depends on where the camera stands.', False),
        ('Centred on the camera — decided', 'The dome moves with the camera, so only its turn and tilt matter. Every camera sees the same sky, as with any distant sky. The circles cross the village, but that does not matter: a matte is drawn first and behind everything.', True))) + "</div>")
page('matte-placement', 'Where is the sky? Two pictures of a Mesh matte (decision D2)',
     "Gompa from above, to scale. Two cameras: A, the wide shot, and B, a camera near the village's edge. Left: what today's domes do. Right: a matte as the background at infinity.",
     placement, ".cols{display:flex;gap:28px}.col{flex:1;background:#fff;border:1px solid #d0d7de;border-radius:8px;padding:14px 18px}"
     "h2{font-size:17px;margin:0 0 4px}.what{margin:0 0 8px;color:#57606a;font-size:13px}.lbl{font-size:12px;color:#656d76;margin:6px 0 2px}")

# 6. The Baseline sky (step 8): the Level Settings form's Time of day, and the sky each choice shows, from three 1x4 textures.
import json as _json
SKY_LAYERS = {   # horizon first, zenith last: one column of four texels, stretched round the dome by bilinear filtering
    'Night': ['#1d2a44', '#141f38', '#0c152b', '#060b1c'],
    'Day':   ['#dfeaf2', '#b5d3ea', '#7fb0dc', '#4a86c5'],
    'Warm':  ['#f6b26b', '#e9876b', '#9c6b9e', '#4b4f8a'],
}
def _sm(u):
    u = min(1.0, max(0.0, u)); return u*u*(3 - 2*u)
def _look(sod):          # the villages' recipe (docs/howto/cuckoo-clock-village/day-night-and-sky.md): Dutch table, warm 0.45 w
    d = _sm((sod - 19800)/3600) * (1 - _sm((sod - 63000)/3600)); w = 4*d*(1 - d)
    return {'day': round(d, 3), 'warm': round(.45*w, 3)}
LOOKS = {'Local': _look(12*3600), 'Dawn': _look(6*3600 + 15*60), 'Day': _look(12*3600), 'Dusk': _look(18*3600 + 6*60), 'Night': _look(23*3600)}
def _swatch(name, cols):
    cells = ''.join(f"<div style='background:{c}'></div>" for c in reversed(cols))
    return (f"<div class='tex'><div class='px'>{cells}</div><div><b>{name}</b><br>1 × 4 pixels<br>12 bytes of colour"
            f"<br>.tga 30 bytes<br><span class='tbd'>in the level, VRAM: measured when built</span></div></div>")
choices = ''.join(f"<span class='ch' data-c='{c}'><i></i>{c}</span>" for c in LOOKS)
baseline = (
    "<div class='grid'><div class='tv'><div class='tvh'>Level Settings</div><div class='tvl'><div class='pg on'>Sky</div>"
    "<div class='pg'>Field types</div><div class='pg'>Runtime settings</div><div class='pg dim'>↺ Defaults</div></div>"
    f"<div class='tvr'><div class='row sel'>Time of day: {choices}</div>"
    "<div class='hint'>Local follows this device's clock: day 06:30 to 17:30, dawn and dusk fade over an hour, night between. "
    "The others hold one moment: Dawn 06:15, Day 12:00, Dusk 18:06, Night 23:00. Only the sky and the light change; the level never moves.</div></div>"
    "<div class='cap'>Replica of the level's own Level Settings form (TV: hold OK; the phone opens the same form). Click a choice. Mockup, not an engine capture.</div></div>"
    "<div class='view'><div class='sky'><div id='night' class='l'></div><div id='day' class='l'></div><div id='warm' class='l'></div></div>"
    "<div class='floor'></div><div class='tag' id='tag'></div></div></div>"
    "<div class='texs'>" + ''.join(_swatch(n, c) for n, c in SKY_LAYERS.items()) +
    "<div class='why'><b>Three Mesh mattes</b> on the Baseline's sky dome, each one column of four texels from the horizon to the zenith, stretched "
    "round the dome by the GPU's bilinear filter. Night is opaque and farthest; Day and Warm fade in over it, as in the villages. "
    "1 × 4 is the target; the floor is whatever the texture tool and the VRAM atlas accept, measured by trying smaller.</div></div>"
    "<script>const L=" + _json.dumps(SKY_LAYERS) + ",K=" + _json.dumps(LOOKS) + ";"
    "const g=c=>'linear-gradient(to top,'+c.map((x,i)=>x+' '+(12.5+25*i)+'%').join(',')+')';"
    "for(const n of ['night','day','warm'])document.getElementById(n).style.background=g(L[n[0].toUpperCase()+n.slice(1)]);"
    "function pick(c){document.querySelectorAll('.ch').forEach(e=>e.classList.toggle('on',e.dataset.c==c));"
    "document.getElementById('day').style.opacity=K[c].day;document.getElementById('warm').style.opacity=K[c].warm;"
    "document.getElementById('tag').textContent=c+(c=='Local'?' (device clock 12:00)':'')+' · day '+K[c].day+' · warm '+K[c].warm;}"
    "document.querySelectorAll('.ch').forEach(e=>e.onclick=()=>pick(e.dataset.c));pick('Dusk');</script>")
page('baseline-sky', 'Baseline: a sky from three tiny textures, chosen by Time of day',
     "Step 8. The Baseline level gets the villages' day, dusk and night sky as three Mesh mattes, from the smallest textures that work. "
     "Left: the level's settings form; right: the sky it gives (shown: Dusk).",
     baseline,
     ".grid{display:flex;gap:24px}.tv{width:640px;height:520px;background:#152d27;color:#efeee4;padding:22px 24px;position:relative;font-size:19px}"
     ".tvh{font-size:26px;font-weight:600;margin-bottom:16px}.tvl{position:absolute;left:24px;top:76px;width:150px}.pg{padding:8px 10px;margin-bottom:6px}"
     ".pg.on{background:#203b33}.pg.dim{color:#6f7d74}.tvr{margin-left:170px}.row{padding:10px 12px;line-height:2.2}.row.sel{background:#4a7f52}"
     ".ch{cursor:pointer;margin-left:14px;white-space:nowrap}.ch i{display:inline-block;width:16px;height:16px;border:2px solid #efeee4;border-radius:50%;"
     "margin-right:6px;vertical-align:-2px}.ch.on i{background:radial-gradient(#efeee4 40%,transparent 45%)}.hint{color:#a9b3aa;font-size:15.5px;margin:18px 12px}"
     ".cap{position:absolute;bottom:14px;left:24px;right:24px;color:#8aa097;font-size:13px}.view{flex:1;height:520px;position:relative;overflow:hidden;"
     "border-radius:6px;border:1px solid #d0d7de}.sky{position:absolute;inset:0}.l{position:absolute;inset:0}.floor{position:absolute;left:0;right:0;bottom:0;"
     "height:38%;background:repeating-linear-gradient(90deg,#2b3138 0 2px,transparent 2px 60px),repeating-linear-gradient(0deg,#2b3138 0 2px,#3d454e 2px 40px)}"
     ".tag{position:absolute;left:12px;top:10px;background:rgba(0,0,0,.55);color:#fff;font-size:13px;padding:3px 8px;border-radius:4px}"
     ".texs{display:flex;gap:26px;margin-top:22px;align-items:flex-start}.tex{display:flex;gap:12px;font-size:13.5px}.px{display:flex;flex-direction:column;"
     "border:1px solid #888}.px div{width:44px;height:30px}.tbd{color:#9a6700}.why{flex:1;font-size:13.5px;color:#57606a}")

chrome = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:
    sys.exit('no Chrome or Chromium on PATH for the PNGs')
for html in sorted(HERE.glob('*.html')):
    subprocess.run([chrome, '--headless', '--disable-gpu', '--hide-scrollbars', '--window-size=1440,900',
                    f'--screenshot={html.with_suffix(".png")}', html.as_uri()], check=True, capture_output=True)
    print('built', html.name, html.with_suffix('.png').name)
print(len(rows), 'matte colours')
