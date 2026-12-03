"""Build the two mockups of docs/plans/2026-12-03-advent-building-detail.md (1440x900 each, self-contained):

    python3 build_mockups.py           writes current-state.html and planned-geometry.html
    then: google-chrome --headless --screenshot=NAME.png --window-size=1440,900 file://$PWD/NAME.html

current-state.html uses crops of the real engine capture (docs/diagnostics/advent-texture-settings-2026-12-03/looks-1-wide.png)
and the painted source art (wflevels/advent_24_buildings/textures/src).
"""
import base64
import io
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAP = ROOT / 'docs/diagnostics/advent-texture-settings-2026-12-03/looks-1-wide.png'
SRC = ROOT / 'wflevels/advent_24_buildings/textures/src'
CSS = """
:root{--bg:#14171f;--card:#1d222e;--ink:#e8ebf2;--dim:#9aa3b5;--acc:#f2b45a;--bad:#ff7b72;--ok:#7ee0a1;--line:#2c3446}
@media (prefers-color-scheme: light){:root{--bg:#f3f1ec;--card:#fff;--ink:#1d2330;--dim:#5c6678;--acc:#a8620d;--bad:#b3261e;--ok:#17703c;--line:#d8d3c8}}
*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:var(--bg);color:var(--ink);font:14px/1.4 system-ui,sans-serif;padding:18px 24px}
h1{font-size:20px;margin:0 0 4px}p.sub{margin:0 0 12px;color:var(--dim)}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px;min-height:370px}
.card h2{font-size:15px;margin:0 0 6px;color:var(--acc)}
.pair{display:flex;gap:8px;align-items:flex-start}.pair figure{margin:0}.pair img{display:block;border-radius:4px;max-height:210px;max-width:100%}
figcaption{font-size:11px;color:var(--dim);margin-top:2px}
ul{margin:8px 0 0;padding-left:18px}li{margin:2px 0}.bad{color:var(--bad)}.ok{color:var(--ok)}
table{border-collapse:collapse;width:100%;font-size:12.5px}td,th{border-bottom:1px solid var(--line);padding:3px 6px;text-align:right}th:first-child,td:first-child{text-align:left}
code{font:12px ui-monospace,monospace;color:var(--acc)}
"""


def data(im, colours=64):
    buf = io.BytesIO()
    im.quantize(colors=colours, method=Image.Quantize.MEDIANCUT).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def current_state():
    cap = Image.open(CAP).convert('RGB')
    cards = [
        (3, 'dutch-unlit-concept.png', (650, 225, 800, 400), 5.4, 9.0,
         ['Box is 5.4 × 9.0 m; the square art is stretched <b class="bad">1.7×</b> upward.',
          'The art already paints the stepped gable (seen part-way up the wall); three plain red stepped boxes are stacked above it, so the gable is drawn twice and the roof is the wrong shape.']),
        (7, 'tudor-unlit-concept.png', (1195, 255, 1345, 405), 6.6, 6.0,
         ['The art is a gable-end house with a slate roof and two dormers; the model is a flat wall with a ridge running the other way.',
          'Half-timbering, door hood and dormers are paint on a flat plane.']),
        (10, 'patisserie-unlit-concept.png', (440, 375, 625, 545), 7.0, 6.0,
         ['The striped awning is painted flat; a gold bar is the only geometry at the shop line.',
          'Shutters, window boxes and the door surround are paint too.']),
        (14, 'pagoda-unlit-concept.png', (1085, 405, 1230, 545), 6.0, 3.4,
         ['The art is three red tiers with curved, upturned eaves; the model is three stacked boxes and flat roof slabs.',
          'Box is 6.0 × 3.4 m: the art is squashed to <b class="bad">0.57</b> of its height. Nothing curves.']),
        (24, 'lodge-unlit-concept.png', (1425, 570, 1700, 745), 9.0, 4.8,
         ['The box itself reads fine. The art paints a gable edge with <b class="bad">snow in the top corners</b>; on a flat wall under a differently shaped modelled roof, that snow looks disconnected in 3D.',
          'Fix: the front becomes a gable end whose outline is the painted one, so the painted snow sits on a real roof edge.']),
    ]
    html = [f'<!doctype html><meta charset="utf-8"><title>Advent building detail: current state</title><style>{CSS}</style>',
            '<h1>Current state: what the painted fronts expect and what the model gives</h1>',
            '<p class="sub">Left: the engine on the desktop (cropped from the 12 December capture, every texture on). Right: the painted front it carries, a 1254 × 1254 square. 2026‑12‑03.</p><div class="grid">']
    for n, art, box, w, h, notes in cards:
        c = cap.crop(box)
        c = c.resize((int(c.width * 1.4), int(c.height * 1.4)), Image.LANCZOS)
        a = Image.open(SRC / art).convert('RGB').resize((200, 200), Image.LANCZOS)
        html.append(f'<div class="card"><h2>Day {n}</h2><div class="pair"><figure><img src="{data(c, 80)}" alt="day {n} in the engine"><figcaption>model, {w} × {h} m</figcaption></figure>'
                    f'<figure><img src="{data(a, 48)}" alt="day {n} painted front"><figcaption>painted front, 1 : 1</figcaption></figure></div><ul>'
                    + ''.join(f'<li>{t}</li>' for t in notes) + '</ul></div>')
    rows = [(3, 5.4, 9.0), (7, 6.6, 6.0), (8, 8.0, 4.6), (10, 7.0, 6.0), (14, 6.0, 3.4), (17, 9.0, 4.0)]
    html.append('<div class="card"><h2>Every front is square art on a box</h2><table><tr><th>Day</th><th>box w × h (m)</th><th>box w : h</th><th>art</th><th>art drawn at</th></tr>')
    for n, w, h in rows:
        f = h / w
        cls = 'bad' if abs(f - 1) > .3 else ''
        html.append(f'<tr><td>{n}</td><td>{w} × {h}</td><td>{w / h:.2f}</td><td>1.00</td><td class="{cls}">{f:.2f} of its height</td></tr>')
    html.append('</table><ul><li>All 24 painted fronts are square; the grey-box dimensions were chosen before the art.</li>'
                '<li>13 000 triangles of a 60 000 budget; cast1 runs 47.3 fps.</li><li>Every body is an axis-aligned box: no bevel, plinth, overhang or lean.</li></ul></div></div>')
    (HERE / 'current-state.html').write_text('\n'.join(html))


def planned():
    svg_style = 'fill="none" stroke="currentColor" stroke-width="2"'
    dutch = ('<svg viewBox="0 0 200 170" width="100%"><g @S@>'
             '<path d="M30 160 V70 H55 V58 H72 V44 H86 V30 H100 V20 H114 V30 H128 V44 H142 V58 H160 V70 H170 V160 Z"/>'
             '<path d="M30 160 H170" stroke-dasharray="3 3"/><rect x="92" y="62" width="16" height="22"/><rect x="48" y="90" width="18" height="26"/>'
             '<rect x="134" y="90" width="18" height="26"/><rect x="86" y="126" width="28" height="34"/></g>'
             '<text x="100" y="12" text-anchor="middle" fill="currentColor" font-size="10">outline traced from the art</text></svg>').replace("@S@", svg_style)
    tudor = ('<svg viewBox="0 0 200 170" width="100%"><g @S@>'
             '<path d="M20 160 V90 L100 22 L180 90 V160 Z"/><path d="M45 74 L45 54 L62 40 L79 54 L79 70"/><path d="M121 70 V54 L138 40 L155 54 V74"/>'
             '<path d="M20 112 H180 M60 112 V160 M140 112 V160"/><path d="M84 160 V132 Q100 118 116 132 V160"/><path d="M80 130 L100 114 L120 130"/></g>'
             '<text x="100" y="12" text-anchor="middle" fill="currentColor" font-size="10">gable end, dormers, hood, beams</text></svg>').replace("@S@", svg_style)
    pagoda = ('<svg viewBox="0 0 200 170" width="100%"><g @S@>'
              '<path d="M8 66 Q50 64 70 52 Q85 40 100 22 Q115 40 130 52 Q150 64 192 66"/>'
              '<path d="M24 110 Q60 108 80 96 Q92 86 100 76 Q108 86 120 96 Q140 108 176 110"/>'
              '<path d="M40 154 H160 M44 154 V112 M156 154 V112 M60 110 V66 M140 110 V66"/><path d="M14 66 Q8 58 4 50 M186 66 Q192 58 196 50"/>'
              '<path d="M30 110 Q24 104 20 98 M170 110 Q176 104 180 98"/></g>'
              '<text x="100" y="12" text-anchor="middle" fill="currentColor" font-size="10">curved hips, upturned tips</text></svg>').replace("@S@", svg_style)
    awning = ('<svg viewBox="0 0 200 170" width="100%"><g @S@>'
              '<path d="M30 40 H170 V150 H30 Z"/><path d="M26 64 H174 L184 92 H16 Z"/>'
              + ''.join(f'<path d="M{16 + i * 24} 92 q12 16 24 0"/>' for i in range(7)) +
              '<path d="M34 96 H166 V150 H34 Z" stroke-dasharray="2 4"/></g>'
              '<text x="100" y="12" text-anchor="middle" fill="currentColor" font-size="10">sloped, striped, scalloped</text></svg>').replace("@S@", svg_style)
    frame = ('<svg viewBox="0 0 200 170" width="100%"><g @S@>'
             '<path d="M40 130 V54 L52 42 H148 L160 54 V130 L148 142 H52 Z"/>'
             '<path d="M28 152 V132 H172 V152 Z" stroke-dasharray="3 3"/></g>'
             '<text x="100" y="22" text-anchor="middle" fill="currentColor" font-size="10">top view: 0.10 m bevels, 0.12 m plinth</text>'
             '<text x="100" y="166" text-anchor="middle" fill="currentColor" font-size="10">lean 1 %, yaw at most 0.8°</text></svg>').replace("@S@", svg_style)
    window = ('<svg viewBox="0 0 200 170" width="100%"><g @S@>'
              '<path d="M20 40 H70 V70 H90 V100 H70 V130 H20"/><path d="M90 70 V100 M90 70 H130 V100 H90"/>'
              '<path d="M130 70 H180 M130 100 H180"/><path d="M70 100 H130" stroke-dasharray="2 3"/></g>'
              '<text x="100" y="22" text-anchor="middle" fill="currentColor" font-size="10">section: wall, 0.10 m reveal, glass, 0.12 m sill</text></svg>').replace("@S@", svg_style)
    shapes = [('Day 3 fitted outline', dutch), ('Day 7 gable front', tudor), ('Day 14 curved roofs', pagoda),
              ('Day 10 awning', awning), ('Frames not square', frame), ('Window relief', window)]
    rows = [('Fitted building shapes', 'bodies take the art’s proportions; gables and roofs follow the painted outline', 'on'),
            ('Window and door relief', 'reveals, sills, lintels, shutters', 'on'),
            ('Awnings, hoods and dormers', 'day 10 awning, day 7 hood and dormers, eaves', 'on'),
            ('Pagoda roofs', 'day 14 curved tiers', 'on'),
            ('Soft corners and lean', 'bevelled corners, plinth, slight lean', 'on')]
    html = [f'<!doctype html><meta charset="utf-8"><title>Advent building detail: planned geometry</title><style>{CSS}'
            '.shapes{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.shapes .card{min-height:0;padding:8px}.shapes svg{height:170px;color:var(--ink)}'
            '.form{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px;margin-top:10px}'
            '.row{display:flex;align-items:center;gap:10px;padding:5px 4px;border-bottom:1px solid var(--line)}.row b{width:240px}.row span{color:var(--dim);flex:1}'
            '.box{font-style:normal;flex:none;width:16px;height:16px;border:2px solid var(--ink);border-radius:3px;display:inline-block;text-align:center;line-height:12px;font-size:13px}</style>',
            '<h1>Planned geometry, and the Level Settings rows that switch it</h1>'
            '<p class="sub">Schematic elevations (not renders). Every new modelled detail has a plain twin and a live checkbox in the Advent Calendar sheet, so each can be tried on the TV and measured.</p>'
            '<div class="shapes">']
    for title, svg in shapes:
        html.append(f'<div class="card"><h2>{title}</h2>{svg}</div>')
    html.append('</div><div class="form"><h2 style="margin:0 0 4px;color:var(--acc);font-size:15px">Level Settings: Advent Calendar (new rows after the texture rows)</h2>')
    for name, what, default in rows:
        html.append(f'<div class="row"><i class="box">{"✓" if default == "on" else ""}</i><b>{name}</b><span>{what}</span></div>')
    html.append('</div>')
    (HERE / 'planned-geometry.html').write_text('\n'.join(html))


# ---- the sweep of all 24 buildings (2026-12-03): verdict tags F fit, R roofline, T type, D flat detail
SWEEP = {
    1: ('F R D', 'Gable roof sits over art that shows carved barge-boards; the front is flat. Squashed to 0.77.'),
    2: ('F D', 'Flat box, squashed to 0.71; the painted balustrade, cornice and window frames are flat.'),
    3: ('F R', 'Box 1.7x too tall; three plain stepped boxes above the painted gable.'),
    4: ('R D', 'The art paints a mansard with dormers; a slate gable roof is modelled over it, so the roof is drawn twice.'),
    5: ('D', 'Cylinder with a flat parapet; art is plain stone. Arrow slits and machicolations would be relief.'),
    6: ('F R', 'The art paints five domes; one lone gold cone stands on a slab. Squashed to 0.66.'),
    7: ('F R D', 'The art is a gable-end house with dormers; the model has the ridge the other way. Timber, hood and dormers are paint.'),
    8: ('F R D', 'The art paints a pediment and columns; the top is a flat slab. Squashed to 0.57.'),
    9: ('T R', 'The art is a square gatehouse with two corner towers and an arch; it is modelled as one round tower.'),
    10: ('R D', 'Awning, shutters and window boxes are paint; a slate gable roof sits over a flat-topped art.'),
    11: ('R D', 'Ivy house: a heavy slate gable over art with a flat cornice.'),
    12: ('F R', 'The art has an arched train-shed top; a box and gable sit on top. Squashed to 0.40.'),
    13: ('R D', 'The art paints a gothic gable; crenellated blocks are modelled instead.'),
    14: ('F R D', 'Three flat slabs for three curved tiers. Squashed to 0.57.'),
    15: ('R', 'The art has an arched top; a cone stands on a slab.'),
    16: ('D', 'Mill: timber frame is paint on a slate-roofed box; otherwise close.'),
    17: ('F R', 'Conservatory under a heavy slate roof, and squashed to 0.44.'),
    18: ('D', 'Timber frame and door surround are paint; the fit is acceptable.'),
    19: ('F D', 'Flat box, squashed to 0.60; carved frontage is paint.'),
    20: ('D', 'Cylinder with a cone roof and sails; close. Windows and the door surround are paint.'),
    21: ('F D', 'Proscenium front under a flat band; 0.76; gilt trim is paint.'),
    22: ('F R', 'A gold cone on a slab over flat-topped art; squashed to 0.66.'),
    23: ('D', 'Cylinder tower with red bands; the lantern room and gallery are missing.'),
    24: ('R', 'The box reads fine; the snow painted in the art\'s top corners sits on the flat wall under a differently shaped roof and looks disconnected.'),
}
TAG = {'F': 'fit', 'R': 'roofline', 'T': 'type', 'D': 'flat detail'}


def boxes():
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import layout as L
    eye, look = L.WIDE_EYE, L.WIDE_LOOK
    sub = lambda a, b: [x - y for x, y in zip(a, b)]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    norm = lambda v: [x / math.sqrt(dot(v, v)) for x in v]
    f = norm(sub(look, eye)); r = norm(cross(f, [0, 0, 1])); u = cross(r, f)
    W, H, t = 1920, 1080, math.tan(math.radians(30))

    def proj(p):
        q = sub(p, eye); z = dot(q, f)
        return (W / 2 + dot(q, r) / z / (t * W / H) * W / 2, H / 2 - dot(q, u) / z / t * H / 2)
    out = {}
    for n in range(1, 25):
        x, y, z = L.building_origin(n); w, d, h, _ = L.BODY[n]
        ps = [proj((x + sx * w / 2, y + sy * d / 2, z + sz)) for sx in (-1, 1) for sy in (-1, 1) for sz in (0, h + 4.5)]
        x0, x1 = min(p[0] for p in ps), max(p[0] for p in ps); y0, y1 = min(p[1] for p in ps), max(p[1] for p in ps)
        px, py = (x1 - x0) * .08, (y1 - y0) * .08
        out[n] = tuple(int(v) for v in (x0 - px, y0 - py, x1 + px, y1 + py))
    return out, L


def sweep(part, lo, hi):
    import re
    bx, L = boxes()
    cap = Image.open(CAP).convert('RGB')
    text = (ROOT / 'wflevels/advent_24_buildings/blender_create_advent_24_buildings.py').read_text()
    art = {int(n): u for n, u, _ in re.findall(r"^\s+(\d+): \('([^']+)', '([^']+)'\)", text, re.M)}
    html = [f'<!doctype html><meta charset="utf-8"><title>Advent building detail: sweep {lo} to {hi - 1}</title><style>{CSS}'
            '.s{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.s .card{min-height:0;padding:6px 8px}.s h2{margin:0 0 3px;font-size:13px}'
            '.s img{max-height:150px;border-radius:3px}.s .pair{gap:4px}.s p{margin:4px 0 0;font-size:11.5px;line-height:1.3}'
            '.tag{display:inline-block;font-size:10px;padding:0 5px;border-radius:8px;border:1px solid var(--line);margin-left:3px;color:var(--acc)}</style>',
            f'<h1>Sweep of all 24 buildings, {lo} to {hi - 1}</h1><p class="sub">Model from the 12 December engine capture (every texture on) beside its painted front. '
            'Tags: fit (art squashed or stretched), roofline (modelled roof disagrees with the painted one), type (wrong kind of building), flat detail (painted, not modelled).</p><div class="s">']
    for n in range(lo, hi):
        c = cap.crop(bx[n]); c = c.resize((int(c.width * 150 / c.height), 150), Image.LANCZOS)
        a = Image.open(SRC / art[n]).convert('RGB').resize((110, 110), Image.LANCZOS)
        w, d, h, _ = L.BODY[n]
        tags, note = SWEEP[n]
        html.append(f'<div class="card"><h2>Day {n} <small style="color:var(--dim)">{w} x {h} m</small>'
                    + ''.join(f'<span class="tag">{TAG[t]}</span>' for t in tags.split()) + '</h2>'
                    f'<div class="pair"><img src="{data(c, 40)}" alt="model {n}"><img src="{data(a, 32)}" alt="art {n}"></div><p>{note}</p></div>')
    html.append('</div>')
    (HERE / f'sweep-{part}.html').write_text('\n'.join(html))


sweep(1, 1, 13)
sweep(2, 13, 25)


current_state()
planned()
for name in ('current-state.html', 'planned-geometry.html', 'sweep-1.html', 'sweep-2.html'):
    print(name, (HERE / name).stat().st_size)
