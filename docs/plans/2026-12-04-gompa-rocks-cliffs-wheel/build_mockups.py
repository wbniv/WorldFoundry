#!/usr/bin/env python3
"""Build the mockups for docs/plans/2026-12-04-gompa-rocks-cliffs-wheel.md: wheel.html, rocks.html, cliffs.html
(self-contained 1440 x 900 pages: the concept painting's crops, today's engine frames, and the proposal drawn as
inline SVG) and a same-basename PNG of each (headless Chromium via Playwright).

    python3 build_mockups.py [--frames DIR]     # DIR: engine frames 10-04-45.png and 10-02-45-still.png
    python3 build_mockups.py -h

The engine frames are the Release wf_game under Xvfb (wflevels/monastery_village/capture.py 10:04:45 and
10:02:45 --still, gompa16 level 9a374f55c); their crops are kept beside this file as src-*.png so the mockups rebuild
without the engine.
"""
import argparse
import base64
import io
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CONCEPT = HERE.parent / '2026-12-02-himalayan-monastery-cuckoo-village' / 'village-day.png'

CLIFF_PALETTE = [(66, 63, 67), (96, 75, 67), (107, 90, 85), (138, 112, 99), (171, 138, 118), (200, 176, 161)]
ROCK_PALETTE = [(70, 49, 45), (94, 81, 76), (147, 131, 128), (200, 175, 157), (237, 218, 201)]
SHRUB_PALETTE = [(143, 77, 56), (192, 140, 92), (62, 110, 60), (96, 140, 70)]


def crops(frames):
    """(name, source image, box, width): every picture the mockups embed."""
    c = Image.open(CONCEPT).convert('RGB')
    out = {
        'concept-cliff': c.crop((470, 290, 910, 650)),
        'concept-rocks': c.crop((0, 440, 470, 675)),
    }
    if frames:
        j = Image.open(frames / '10-04-45.png').convert('RGB')
        s = Image.open(frames / '10-02-45-still.png').convert('RGB')
        out['today-cliff'] = j.crop((380, 180, 1010, 720))
        out['today-wheel'] = j.crop((690, 330, 900, 540))
        out['today-rocks'] = s.crop((0, 380, 560, 720))
        for k in ('today-cliff', 'today-wheel', 'today-rocks'):
            out[k].save(HERE / f'src-{k}.png', optimize=True)
    else:
        for k in ('today-cliff', 'today-wheel', 'today-rocks'):
            out[k] = Image.open(HERE / f'src-{k}.png').convert('RGB')
    return out


def data_uri(im, width):
    im = im.copy()
    im.thumbnail((width, width * 2))
    buf = io.BytesIO()
    im.quantize(colors=200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def chips(pal):
    return ''.join(f'<span class="chip" style="background:rgb{c}"></span>' for c in pal)


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Mockup — {title}</title>
<style>
:root {{ --bg:#fff; --fg:#1f2328; --muted:#656d76; --line:#d1d9e0; --panel:#f6f8fa; --accent:#0969da; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#0d1117; --fg:#e6edf3; --muted:#9198a1; --line:#30363d; --panel:#161b22; --accent:#4493f8; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; width:1440px; height:900px; overflow:hidden; background:var(--bg); color:var(--fg);
       font:15px/1.45 ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
header {{ display:flex; align-items:center; gap:12px; padding:14px 24px; border-bottom:1px solid var(--line); background:var(--panel); }}
header h1 {{ margin:0; font-size:17px; font-weight:600; }}
header .tag {{ margin-left:auto; font:600 11px ui-monospace, monospace; color:var(--muted); border:1px solid var(--line); border-radius:10px; padding:2px 8px; }}
main {{ display:grid; grid-template-columns:repeat(3, 1fr); gap:18px; padding:20px 24px; height:calc(900px - 56px); }}
.col {{ display:flex; flex-direction:column; gap:10px; min-width:0; }}
.col h2 {{ margin:0; font-size:15px; }}
.col h2 small {{ color:var(--muted); font-weight:400; }}
.frame {{ border:1px solid var(--line); border-radius:8px; overflow:hidden; background:#000; }}
.frame img, .frame svg {{ display:block; width:100%; height:auto; }}
.svgframe {{ background:linear-gradient(#bcd5ee, #e9f1f8); }}
p, li {{ margin:0; font-size:14px; }}
ul {{ margin:0; padding-left:18px; display:flex; flex-direction:column; gap:4px; }}
.chip {{ display:inline-block; width:26px; height:18px; border-radius:3px; margin-right:4px; border:1px solid rgba(0,0,0,.2); }}
.note {{ color:var(--muted); font-size:13px; }}
</style></head><body>
<header><h1>{title}</h1><span class="tag">2026‑12‑04 · proposal</span></header>
<main>{body}</main>
</body></html>
"""


def wheel_svg():
    """Front view of the proposed overshot wheel: a timber flume leads water from the fall onto the wheel's top,
    buckets round the rim, eight box spokes, a bearing block on a trestle; the rest of the fall goes past on the right."""
    import math
    cx, cy, r = 210, 250, 120
    parts = ['<svg viewBox="0 0 440 420" xmlns="http://www.w3.org/2000/svg">',
             '<rect x="300" y="0" width="140" height="420" fill="#8b847e"/>',            # the crag
             '<rect x="330" y="0" width="70" height="420" fill="#a9d2eb" opacity=".85"/>',  # the fall
             '<path d="M 330 40 L 240 112 L 252 124 L 342 56 Z" fill="#6a4a30"/>',          # the flume
             '<path d="M 335 46 L 246 116" stroke="#a9d2eb" stroke-width="7"/>',
             '<path d="M 244 118 Q 236 130 232 140" stroke="#a9d2eb" stroke-width="8" fill="none"/>']
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#5a3c26" stroke-width="16"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r - 22}" fill="none" stroke="#6a4a30" stroke-width="7"/>')
    for k in range(16):
        a = 2 * math.pi * k / 16
        x0, y0 = cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a)
        x1, y1 = cx + (r + 18) * math.cos(a + .12), cy + (r + 18) * math.sin(a + .12)
        parts.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#7a5534" stroke-width="9"/>')
    for k in range(8):
        a = 2 * math.pi * k / 8 + .2
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + (r - 8) * math.cos(a):.1f}" y2="{cy + (r - 8) * math.sin(a):.1f}" '
                     'stroke="#6a4a30" stroke-width="10"/>')
    parts += [f'<circle cx="{cx}" cy="{cy}" r="20" fill="#c99b3a"/>',
              f'<rect x="{cx - 14}" y="{cy}" width="28" height="160" fill="#4a3322"/>',      # trestle
              f'<rect x="{cx - 60}" y="{cy + 150}" width="120" height="14" fill="#4a3322"/>',
              f'<path d="M {cx + 90} {cy - 70} A 110 110 0 0 1 {cx + 112} {cy + 10}" stroke="#a9d2eb" stroke-width="8" fill="none" opacity=".9"/>',
              '<text x="12" y="24" font-size="15" fill="#1f2328">overshot: water onto the top, falling side down</text>',
              '<text x="250" y="96" font-size="13" fill="#1f2328">flume</text>',
              f'<text x="{cx - 40}" y="{cy + 196}" font-size="13" fill="#1f2328">trestle on the crag foot</text>',
              '</svg>']
    return ''.join(parts)


def rocks_svg():
    """A faceted boulder (irregular low-poly, lit from the upper left) and two shrubs (clusters of lumpy domes), in the
    concept's palette, at a few sizes: what replaces the grey boxes and green hexagons."""
    def boulder(x, y, s, base):
        pts = [(0, 40), (18, 8), (52, 0), (84, 14), (96, 46), (70, 62), (22, 62)]
        P = ' '.join(f'{x + px * s:.1f},{y + py * s:.1f}' for px, py in pts)
        ridge = f'{x + 18 * s:.1f},{y + 8 * s:.1f} {x + 46 * s:.1f},{y + 30 * s:.1f} {x + 84 * s:.1f},{y + 14 * s:.1f}'
        lit = f'{x + 18 * s:.1f},{y + 8 * s:.1f} {x + 52 * s:.1f},{y:.1f} {x + 84 * s:.1f},{y + 14 * s:.1f} {x + 46 * s:.1f},{y + 30 * s:.1f}'
        dark = f'{x + 46 * s:.1f},{y + 30 * s:.1f} {x + 84 * s:.1f},{y + 14 * s:.1f} {x + 96 * s:.1f},{y + 46 * s:.1f} {x + 70 * s:.1f},{y + 62 * s:.1f}'
        return (f'<polygon points="{P}" fill="rgb{base[1]}"/>'
                f'<polygon points="{lit}" fill="rgb{base[3]}"/>'
                f'<polygon points="{dark}" fill="rgb{base[0]}"/>'
                f'<polyline points="{ridge}" fill="none" stroke="rgb{base[2]}" stroke-width="1.5"/>')

    def shrub(x, y, s, cols):
        out = ''
        for dx, dy, rr, c in ((0, 10, 22, 0), (24, 0, 26, 1), (48, 12, 20, 0), (22, 18, 20, 2)):
            out += f'<ellipse cx="{x + dx * s:.1f}" cy="{y + dy * s:.1f}" rx="{rr * s:.1f}" ry="{rr * .8 * s:.1f}" fill="rgb{cols[c]}"/>'
        return out
    return ('<svg viewBox="0 0 440 330" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="0" y="230" width="440" height="100" fill="#a58c64"/>'
            + boulder(20, 180, 1.0, ROCK_PALETTE) + boulder(150, 150, 1.6, ROCK_PALETTE) + boulder(320, 206, .6, ROCK_PALETTE)
            + shrub(70, 240, 1.0, (SHRUB_PALETTE[0], SHRUB_PALETTE[1], (110, 60, 44)))
            + shrub(300, 250, 1.1, (SHRUB_PALETTE[2], SHRUB_PALETTE[3], (48, 88, 50)))
            + '<text x="12" y="24" font-size="15" fill="#1f2328">boulders: 30–60 triangles · shrubs: 4–5 domes, ~80 triangles</text>'
            '</svg>')


def cliffs_svg():
    """A cliff block cut into angular vertical facets with fracture lines and ledges, the concept's warm granite: what the
    pillar and terrace faces become (more polygons, a tiling texture from Codex on top)."""
    import random
    rng = random.Random(4)
    out = ['<svg viewBox="0 0 440 420" xmlns="http://www.w3.org/2000/svg">']
    x = 20
    while x < 420:
        w = rng.uniform(34, 70)
        top = rng.uniform(40, 120)
        c = CLIFF_PALETTE[rng.randrange(1, 6)]
        sh = CLIFF_PALETTE[0]
        mid = x + w * rng.uniform(.4, .7)
        out.append(f'<polygon points="{x:.0f},420 {x:.0f},{top + 20:.0f} {mid:.0f},{top:.0f} {x + w:.0f},{top + 14:.0f} {x + w:.0f},420" fill="rgb{c}"/>')
        out.append(f'<polygon points="{mid:.0f},{top:.0f} {x + w:.0f},{top + 14:.0f} {x + w:.0f},420 {mid + 6:.0f},420" fill="rgb{sh}" opacity=".35"/>')
        for k in range(3):
            yy = rng.uniform(top + 40, 400)
            out.append(f'<line x1="{x + 3:.0f}" y1="{yy:.0f}" x2="{x + w - 3:.0f}" y2="{yy + rng.uniform(-8, 8):.0f}" stroke="rgb{sh}" stroke-width="1.2" opacity=".6"/>')
        if rng.random() < .5:
            out.append(f'<ellipse cx="{x + w / 2:.0f}" cy="{top + 18:.0f}" rx="{w / 3:.0f}" ry="4" fill="#f4f6fa"/>')
        x += w
    out.append('<text x="12" y="24" font-size="15" fill="#1f2328">faceted faces, ledges, snow, granite texture</text></svg>')
    return ''.join(out)


def col(title, sub, inner, bullets, svg=False):
    frame = f'<div class="frame{" svgframe" if svg else ""}">{inner}</div>'
    items = ''.join(f'<li>{b}</li>' for b in bullets)
    return f'<div class="col"><h2>{title} <small>{sub}</small></h2>{frame}<ul>{items}</ul></div>'


def build(frames):
    im = crops(frames)
    pages = {
        'wheel': ('Water wheel — today and proposed', [
            col('Today', 'engine, 10:04:45', f'<img src="{data_uri(im["today-wheel"], 440)}">',
                ['12-sided rim 0.2 m deep and four flat spokes: it reads as a wire outline',
                 'stands beside the fall, water pours through its east paddles',
                 'no frame: it hangs on an axle into the crag']),
            col('Proposed', 'overshot wheel with a flume', wheel_svg(),
                ['a timber flume takes part of the fall onto the wheel\'s top; the falling side turns down',
                 'solid rim 0.35 m, 16 buckets, 8 box spokes, bearing on a trestle',
                 'about 300 triangles (today 78); textured wood from the material atlas'], svg=True),
            col('Choices', 'for Will', '<div style="padding:14px;background:var(--panel);height:100%">'
                '<p><b>A. Overshot + flume</b> (drawn): the classic mill look, reads at Still-view distance.</p><br>'
                '<p><b>B. Undershot at the foot</b>: wheel in the plunge pool, turned by the outflow; less visible.</p><br>'
                '<p><b>C. Just make it solid</b>: today\'s place, thicker rim, buckets, frame; no flume.</p></div>',
                ['the prayer drum on its axle stays (it turns with the wheel)',
                 'the turn already carries the falling side down (checked on two frames)'], svg=True),
        ]),
        'rocks': ('Boulders and shrubs — today and proposed', [
            col('Concept', 'village-day.png, lower left', f'<img src="{data_uri(im["concept-rocks"], 440)}">',
                ['rounded, cracked granite boulders, warm grey', 'red/orange rhododendron and green juniper bushes',
                 'grass tufts at the terrace edges']),
            col('Today', 'engine, Still view', f'<img src="{data_uri(im["today-rocks"], 440)}">',
                ['18 grey boxes ("boulders") and 23 green hexagons ("shrubs")',
                 'flat atlas colours, no shape', 'positions from layout.DECOR (seeded, on the ground)']),
            col('Proposed', 'modelled + textured', rocks_svg(),
                [f'boulder palette {chips(ROCK_PALETTE)}', f'shrub palette {chips(SHRUB_PALETTE)}',
                 '3 boulder meshes and 2 shrub meshes, shared, placed with heading and scale',
                 'Codex paints a 256 px rock and a 256 px foliage texture'], svg=True),
        ]),
        'cliffs': ('Cliff walls — today and proposed', [
            col('Concept', 'village-day.png, the pillar', f'<img src="{data_uri(im["concept-cliff"], 440)}">',
                ['tall vertical granite slabs, sharp fracture edges', 'warm grey-ochre, cool shadows',
                 'snow and grass on ledges']),
            col('Today', 'engine, 10:04:45', f'<img src="{data_uri(im["today-cliff"], 440)}">',
                ['axis-aligned boxes (PILLAR, VILLAGE_ROCK, FAR) and extruded terrace prisms',
                 'one flat 64 px rock tile, stretched per face', 'reads as stacked blocks']),
            col('Proposed', 'faceted + Codex texture', cliffs_svg(),
                [f'palette from the concept {chips(CLIFF_PALETTE)}',
                 'each rock face split into 1–2 m facets, edges jittered (seeded), tops chamfered',
                 'Codex paints a tiling 512 px granite texture, UVs in metres (world-scaled, no stretch)'], svg=True),
        ]),
    }
    for name, (title, cols) in pages.items():
        html = PAGE.format(title=title, body=''.join(cols))
        (HERE / f'{name}.html').write_text(html)
        print(f'{name}.html: {len(html) / 1024:.0f} KB')
    return list(pages)


def shoot(names):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={'width': 1440, 'height': 900})
        for n in names:
            page.goto((HERE / f'{n}.html').as_uri())
            page.wait_for_load_state('load')
            page.screenshot(path=str(HERE / f'{n}.png'))
            img = Image.open(HERE / f'{n}.png').convert('RGB')
            img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(HERE / f'{n}.png', optimize=True)
            print(f'{n}.png: {(HERE / f"{n}.png").stat().st_size / 1024:.0f} KB')
        b.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--frames', type=Path, help='engine frames directory (else the kept src-*.png crops)')
    a = ap.parse_args()
    shoot(build(a.frames))
    sys.exit(0)
