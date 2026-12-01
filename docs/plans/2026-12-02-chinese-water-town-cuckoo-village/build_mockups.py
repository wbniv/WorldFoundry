"""Write the Lantern Bridge plan mockups: self-contained 1440 x 900 pages, each drawing the live 3D town (town3d.js,
inlined with layout.json) through the engine's 60-degree view. Run:  python3 layout_data.py && python3 build_mockups.py
&& ./render_pngs.sh
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
JS = (OUT / 'town3d.js').read_text()
LAYOUT = (OUT / 'layout.json').read_text()


def page(title, body):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>*{{box-sizing:border-box}}body{{margin:0;width:1440px;height:900px;overflow:hidden;background:#141417;color:#ece8de;font:16px/1.4 system-ui,sans-serif}}
canvas{{display:block}}.cap{{position:absolute;left:0;top:810px;width:1440px;height:90px;display:flex;align-items:center;gap:22px;padding:0 36px;background:#141417;border-top:1px solid #2c2c33}}
.tag{{flex-shrink:0;white-space:nowrap;font:600 12px/1 system-ui;letter-spacing:.12em;color:#141417;background:#d9a63a;padding:6px 9px;border-radius:3px}}
.cap b{{font-size:20px;flex-shrink:0;white-space:nowrap}}.cap span{{color:#aaa49a;font-size:16px}}</style></head>
<body><script>window.LAYOUT = {LAYOUT};</script><script>{JS}</script>{body}</body></html>'''


def canvas(cid, cfg, w=1440, h=810, style=''):
    return (f'<canvas id="{cid}" width="{w}" height="{h}" style="{style}"></canvas>'
            f'<script>townRender(document.getElementById("{cid}"), {json.dumps(cfg)});</script>')


def caption(title, note):
    return f'<div class="cap"><span class="tag">MOCKUP — NOT SHIPPED</span><b>{title}</b><span>{note}</span></div>'


def storyboard():
    shots = [('0–1 s', 'bays and hatch open; all at rest', 0.5), ('3 s', 'units step out to their marks', 3.0),
             ('8.4 s', 'the pearl leads the S; carp leap 6 of 12', 8.4), ('13 s', 'the dragon ripples head to tail', 13.0),
             ('19 s', 'everyone heads home', 19.0), ('24 s', 'settled; the hatch closes', 24.0)]
    body = '<div style="position:absolute;left:40px;top:20px;font:600 26px system-ui">The 12:00 show: 24 seconds (each panel is the live 3D square at that moment)</div>'
    for k, (t, d, s) in enumerate(shots):
        x, y = 40 + (k % 3) * 460, 74 + (k // 3) * 364
        body += f'<div style="position:absolute;left:{x}px;top:{y}px">{canvas(f"c{k}", dict(show="hour", t0=s, clock="12:00", animate=False), 440, 248, "border:2px solid #3a3a44")}'
        body += f'<div style="font:600 20px system-ui;color:#d9a63a;margin-top:10px">{t}</div><div style="font-size:17px;color:#aaa49a">{d}</div></div>'
    return body + caption('Hour show storyboard', 'Pure function of the local clock: entry mid-show, resume or a clock jump shows the right pose at once.')


def form():
    rows = [('Sound', 'On', False), ('Window and lantern lights', 'On', True), ('Camera motion', 'Journey', False)]
    s = '<div style="position:absolute;left:0;top:0;opacity:.35">' + canvas('c', dict(show='hold', clock='10:08', animate=False)) + '</div>'
    s += '<svg style="position:absolute;left:0;top:0" width="1440" height="810"><rect x="120" y="60" width="1200" height="690" fill="#152d27"/>'
    s += '<text x="160" y="120" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += '<rect x="150" y="165" width="270" height="52" fill="#203b33"/><text x="170" y="200" font-size="24" fill="#efeee4">Lantern Bridge</text><text x="170" y="265" font-size="24" fill="#efeee4">Display</text><text x="170" y="340" font-size="24" fill="#6f7d74">↺  Defaults</text>'
    for i, (name, val, focus) in enumerate(rows):
        y = 165 + i * 72
        if focus:
            s += f'<rect x="450" y="{y}" width="840" height="58" fill="#4a7f52"/>'
        s += f'<text x="475" y="{y + 38}" font-size="26" fill="#efeee4">{name}: {val}</text>'
    s += '<text x="475" y="640" font-size="20" fill="#a9b3aa">Windows and lanterns light at dusk in a fixed stagger. The dial, the bays and the carp stay readable with them off.</text></svg>'
    return s + caption('Level Settings form', 'Opened by holding OK for one second; Sound appears only once there is sound.')


PAGES = [
    ('front-day', 'Lantern Bridge: day', canvas('c', dict(show='hold', clock='10:08', t0=2)) +
     caption('Day, 10:08, front view', 'Canal, bridge at left, willow landing at right; the five units in their bays; dial 13.7 % of picture height.')),
    ('front-night', 'Lantern Bridge: night', canvas('c', dict(show='hold', clock='21:40', night=True, t0=2)) +
     caption('Night, 21:40', 'Windows and lanterns lit, painted reflections in the canal; dial, bays and carp pool still readable.')),
    ('hour-show', 'Lantern Bridge: the hour', canvas('c', dict(show='hour', clock='12:00', t0=8.4)) +
     caption('12:00: the hour show (live, 30 s loop)', 'Pearl leads the dragon in an S, lions on their marks, drummer plays, the carp counts twelve leaps.')),
    ('show-storyboard', 'Lantern Bridge: show storyboard', storyboard()),
    ('journey', 'Lantern Bridge: Journey', canvas('c', dict(show='hold', clock='10:08', cam='journey', speed=6, t0=6.7)) +
     caption('Journey (live, 6× speed)', 'Front, the bridge, a lane, over the roofs, the willow, low along the canal, and back. The dial is hidden on the far legs.')),
    ('settings', 'Lantern Bridge: Level Settings', form()),
]

if __name__ == '__main__':
    for name, title, body in PAGES:
        (OUT / f'{name}.html').write_text(page(title, body))
        print(name)
