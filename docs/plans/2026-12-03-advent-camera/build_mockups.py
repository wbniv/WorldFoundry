"""Build planned-camera.html (1440x900, self-contained) for docs/plans/2026-12-03-advent-camera.md:

    python3 build_mockups.py
    google-chrome --headless=new --screenshot=$PWD/planned-camera.png --window-size=1440,900 file://$PWD/planned-camera.html

A top view of the set with today's camera and the planned paths, the remote's controls, and the Level Settings row.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'wflevels/advent_24_buildings'))
import layout as L  # noqa: E402

CSS = """
:root{--bg:#14171f;--card:#1d222e;--ink:#e8ebf2;--dim:#9aa3b5;--acc:#f2b45a;--a:#7ec8ff;--b:#9be58d;--c:#ff9aa8;--line:#2c3446}
@media (prefers-color-scheme: light){:root{--bg:#f3f1ec;--card:#fff;--ink:#1d2330;--dim:#5c6678;--acc:#a8620d;--a:#0b6aa8;--b:#2a7d1e;--c:#b3261e;--line:#d8d3c8}}
*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:var(--bg);color:var(--ink);font:14px/1.4 system-ui,sans-serif;padding:18px 24px}
h1{font-size:20px;margin:0 0 4px}p.sub{margin:0 0 10px;color:var(--dim)}
.grid{display:grid;grid-template-columns:780px 1fr;gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px}
.card h2{font-size:15px;margin:0 0 6px;color:var(--acc)}
svg{display:block}
.key{display:inline-block;min-width:34px;text-align:center;border:1px solid var(--line);border-radius:5px;padding:1px 6px;font:12px ui-monospace,monospace;margin-right:4px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}
.row{display:flex;align-items:center;gap:10px;padding:6px 4px;border-bottom:1px solid var(--line)}.row b{width:150px}.opt{border:1px solid var(--line);border-radius:12px;padding:1px 10px;color:var(--dim)}.opt.on{border-color:var(--acc);color:var(--acc)}
.leg span{display:inline-block;margin-right:14px}.dot{display:inline-block;width:18px;height:3px;vertical-align:middle;margin-right:5px}
"""


def svg():
    # top view: world x -70..70, y -55..85 -> 760 x 520
    sx, sy, ox, oy = 5.2, 3.7, 380, 20
    X = lambda x: ox + x * sx
    Y = lambda y: oy + (85 - y) * sy
    out = [f'<svg viewBox="0 0 760 520" width="760" height="520" role="img" aria-label="top view of the set and the camera paths">']
    # terraces
    for r, (yy, zz) in enumerate(L.ROWS):
        out.append(f'<rect x="{X(-60)}" y="{Y(yy + 4.5)}" width="{120 * sx}" height="{9 * sy}" fill="none" stroke="currentColor" stroke-opacity=".35"/>')
    for n in range(1, 25):
        x, y, z = L.building_origin(n)
        w, d, h, _ = L.BODY[n]
        out.append(f'<rect x="{X(x - w / 2)}" y="{Y(y + d / 2)}" width="{w * sx}" height="{d * sy}" fill="currentColor" fill-opacity=".22" stroke="currentColor" stroke-opacity=".6"/>')
    out.append(f'<rect x="{X(-80)}" y="{Y(-9 + 4.5)}" width="{160 * sx}" height="{9 * sy}" fill="#4a6fa5" fill-opacity=".25"/>')
    # today's drift: x +-4 m
    ex, ey = L.WIDE_EYE[0], L.WIDE_EYE[1]
    out.append(f'<line x1="{X(ex - L.DRIFT_X)}" y1="{Y(ey)}" x2="{X(ex + L.DRIFT_X)}" y2="{Y(ey)}" stroke="var(--dim)" stroke-width="5"/>')
    # orbit arc about the middle of the village
    px, py, rad = L.WIDE_LOOK[0], L.WIDE_LOOK[1], math.hypot(ey - L.WIDE_LOOK[1], 0)
    pts = []
    for k in range(0, 61):
        a = math.radians(-30 + k)
        pts.append(f'{X(px + rad * math.sin(a)):.1f},{Y(py - rad * math.cos(a)):.1f}')
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--a)" stroke-width="3"/>')
    # terrace dolly pass, low and close
    out.append(f'<line x1="{X(-52)}" y1="{Y(-17)}" x2="{X(52)}" y2="{Y(-17)}" stroke="var(--b)" stroke-width="3" stroke-dasharray="7 5"/>')
    # a door close-up with its arc (door 12)
    cx, cy, cz = L.plaque_centre(12)
    ux, uy = cx + L.CLOSE_OFFSET[0], cy + L.CLOSE_OFFSET[1]
    cp = []
    for k in range(-12, 13):
        a = math.radians(k)
        dx, dy = L.CLOSE_OFFSET[0], L.CLOSE_OFFSET[1]
        cp.append(f'{X(cx + dx * math.cos(a) - dy * math.sin(a)):.1f},{Y(cy + dx * math.sin(a) + dy * math.cos(a)):.1f}')
    out.append(f'<polyline points="{" ".join(cp)}" fill="none" stroke="var(--c)" stroke-width="3"/>')
    out.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="4" fill="var(--c)"/>')
    out.append(f'<circle cx="{X(ex)}" cy="{Y(ey)}" r="6" fill="var(--acc)"/><text x="{X(ex) + 12}" y="{Y(ey) + 20}" fill="currentColor" font-size="12">today\'s wide eye (46 m back, 30 m up)</text>')
    for label, yy in (('back shelf', 26), ('middle shelf', 13), ('front shelf', 0)):
        out.append(f'<text x="{X(-68)}" y="{Y(yy + 4.5) - 4}" fill="currentColor" font-size="12">{label}</text>')
    out.append(f'<text x="{X(-78)}" y="{Y(-9) + 4}" fill="currentColor" font-size="12">river</text>')
    out.append('</svg>')
    return ''.join(out)


def html():
    return f"""<!doctype html><meta charset="utf-8"><title>Advent camera: planned paths and controls</title><style>{CSS}</style>
<h1>Planned camera: motion that shows the buildings are solid, and a way to steer it</h1>
<p class="sub">Top view of the set (schematic). Drawn from today's layout numbers.</p>
<div class="grid"><div class="card"><h2>Camera paths, from above</h2>{svg()}
<div class="leg"><span><i class="dot" style="background:var(--dim)"></i>today: drift, 8 m across</span><span><i class="dot" style="background:var(--a)"></i>Orbit: ±30° about the village</span><span><i class="dot" style="background:var(--b)"></i>Tour: low pass along the front shelf</span><span><i class="dot" style="background:var(--c)"></i>close-up: arcs ±12° over the hold</span></div></div>
<div><div class="card"><h2>With the remote (hold, do not tap)</h2><table>
<tr><td><span class="key">◀</span><span class="key">▶</span> tap</td><td>move to the next door (as today)</td></tr>
<tr><td><span class="key">◀</span><span class="key">▶</span> hold</td><td>orbit left or right (up to ±40° from where the camera is)</td></tr>
<tr><td><span class="key">▲</span><span class="key">▼</span> tap</td><td>move to the door above or below (as today)</td></tr>
<tr><td><span class="key">▲</span><span class="key">▼</span> hold</td><td>dolly in or out and tilt a little</td></tr>
<tr><td><span class="key">OK</span> tap</td><td>open the door (as today)</td></tr>
<tr><td><span class="key">OK</span> hold 1 s</td><td>Level Settings (as today)</td></tr>
<tr><td>let go</td><td>after 4 s the camera glides back to its path</td></tr></table>
<p class="sub" style="margin-top:8px">A hold starts after 0.5 s, so a tap still moves the door focus. On the phone and tablet a drag orbits and a pinch dollies (Q5).</p></div>
<div class="card" style="margin-top:12px"><h2>Level Settings: Advent Calendar (new rows)</h2>
<div class="row"><b>Camera motion</b><span class="opt">Still</span><span class="opt">Drift</span><span class="opt on">Orbit</span><span class="opt">Tour</span></div>
<div class="row"><b>Camera control</b><span class="opt on">✓</span><span style="color:var(--dim)">hold the D-pad to steer</span></div>
<div class="row"><b>Depth haze</b><span class="opt on">✓</span><span style="color:var(--dim)">a faint haze in the distance</span></div></div></div></div>"""


(HERE / 'planned-camera.html').write_text(html())
print((HERE / 'planned-camera.html').stat().st_size)
