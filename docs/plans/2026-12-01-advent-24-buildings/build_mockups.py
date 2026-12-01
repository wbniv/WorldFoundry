"""Write the Advent 24 Buildings plan mockups: self-contained HTML pages on a 1440x900 canvas.

Every view is the live 3D set drawn by scene3d.js (inlined into each page): three snowy terraces of eight
buildings, a frozen river and a bridge, seen through the level's camera. Run:  python3 build_mockups.py
(writes *.html beside itself); the PNGs come from headless Chrome (render_pngs.sh).
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

LIT = '#ffcf6e'
DARK = '#2b3550'
SNOW = '#f4f7fb'

# Shared surprise list from the Advent Calendar plan; the glyphs stand in for the 3D models.
SURPRISE = {1: '🕯️', 2: '🐦', 3: '🌿', 4: '🐴', 5: '🧤', 6: '🎅', 7: '🎁', 8: '🍬', 9: '🥁', 10: '🔔', 11: '⛄', 12: '⭐',
            13: '🚂', 14: '🎶', 15: '🐿️', 16: '🧦', 17: '🏠', 18: '🏮', 19: '⛸️', 20: '💚', 21: '💂', 22: '🛷', 23: '👼', 24: '🎄'}

def page(title, body, bg='#0a0d18'):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>*{{box-sizing:border-box}}body{{margin:0;width:1440px;height:900px;overflow:hidden;background:{bg};color:#e8ecf4;font:16px/1.4 system-ui,sans-serif}}
svg{{display:block;font-family:system-ui,sans-serif}}.cap{{position:absolute;left:0;top:810px;width:1440px;height:90px;display:flex;align-items:center;gap:22px;padding:0 36px;background:#0a0d18;border-top:1px solid #23293d}}
.tag{{flex-shrink:0;white-space:nowrap;font:600 12px/1 system-ui;letter-spacing:.12em;color:#0a0d18;background:#f1d48a;padding:6px 9px;border-radius:3px}}.cap b{{font-size:20px;flex-shrink:0;white-space:nowrap}}.cap span{{color:#a9b1c6;font-size:16px}}</style></head><body>{body}</body></html>'''


def caption(title, note):
    return f'<div class="cap"><span class="tag">MOCKUP — NOT SHIPPED</span><b>{title}</b><span>{note}</span></div>'


import json

JS = (OUT / 'scene3d.js').read_text()
SURPRISES = [SURPRISE[n] for n in range(1, 25)]


def canvas(cid, cfg, w=1440, h=810, style=''):
    cfg = dict(dict(day=1, focus=None, opened=[], surprises=SURPRISES, show='still', demoDoor=0, close=0, fov=52), **cfg)
    return (f'<canvas id="{cid}" width="{w}" height="{h}" style="display:block;{style}"></canvas>'
            f'<script>adventRender(document.getElementById("{cid}"), {json.dumps(cfg, ensure_ascii=False)});</script>')


def page3d(title, body, bg='#0a0d18'):
    return page(title, f'<script>{JS}</script>' + body, bg)


def overlay_card():
    return ('<div style="position:absolute;left:490px;top:265px;width:460px;height:240px;border-radius:18px;background:#141a2c;border:3px solid #c9a24a;'
            'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
            '<div style="width:68px;height:64px;border-radius:8px;background:#f5efe0;overflow:hidden;text-align:center"><div style="height:18px;background:#b3302a"></div>'
            '<div style="font:700 30px/44px DejaVu Serif,serif;color:#1c1712">1</div></div>'
            '<div style="font-size:30px;color:#efe9d8">Available in December</div><div style="font-size:26px">🔒</div></div>')


def storyboard3d():
    shots = [('A · 0–6 s', 'wide shot, camera drifting', dict(day=9, opened=list(range(1, 9)), show='loop', demoDoor=9, t0=3)),
             ('B · 7 s', 'fly-in arcs round to the right', dict(day=9, opened=list(range(1, 9)), show='loop', demoDoor=9, t0=7.4)),
             ('C · 9.5 s', 'plaque swings on its hinge', dict(day=9, opened=list(range(1, 9)), show='loop', demoDoor=9, t0=9.3)),
             ('D · 12 s', 'hold: three-quarter view, slow orbit', dict(day=9, opened=list(range(1, 9)), show='loop', demoDoor=9, t0=13)),
             ('E · 17 s', 'fly-out swings back the other way', dict(day=9, opened=list(range(1, 9)), show='loop', demoDoor=9, t0=17.2)),
             ('F · 19 s +', 'drift with door 9 open; next slot', dict(day=9, opened=list(range(1, 10)), show='still', t0=21))]
    body = '<div style="position:absolute;left:40px;top:22px;font:600 26px system-ui;color:#efe9d8">Dream: one reveal slot on 9 December (live in each panel)</div>'
    for k, (t, d, cfg) in enumerate(shots):
        x, y = 40 + (k % 3) * 460, 78 + (k // 3) * 362
        body += f'<div style="position:absolute;left:{x}px;top:{y}px">{canvas(f"c{k}", cfg, 440, 248, "border:2px solid #3a4260")}'
        body += f'<div style="font:600 20px system-ui;color:#f1d48a;margin-top:10px">{t}</div><div style="font-size:17px;color:#a9b1c6">{d}</div></div>'
    return body + caption('Dream storyboard', 'Each panel is the live 3D set at that moment of the slot. Pure function of the local clock.')


def form3d():
    rows = [('Ambient motion', 'On', True), ('Camera drift', 'On', False), ('Snowfall', 'On', False), ('Window lights', 'On', False), ('Reveal pace', None, False)]
    s = '<div style="position:absolute;left:0;top:0;opacity:.35">' + canvas('c', dict(day=1, show='still', t0=2)) + '</div>'
    s += '<svg style="position:absolute;left:0;top:0" width="1440" height="810"><rect x="120" y="60" width="1200" height="690" fill="#152d27"/>'
    s += '<text x="160" y="120" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += '<rect x="150" y="165" width="270" height="52" fill="#203b33"/><text x="170" y="200" font-size="24" fill="#efeee4">Advent: 24 Buildings</text><text x="170" y="265" font-size="24" fill="#efeee4">Display</text><text x="170" y="340" font-size="24" fill="#6f7d74">↺  Defaults</text>'
    for i, (name, val, focus) in enumerate(rows):
        y = 165 + i * 72
        if focus:
            s += f'<rect x="450" y="{y}" width="840" height="58" fill="#4a7f52"/>'
        s += f'<text x="475" y="{y + 38}" font-size="26" fill="#efeee4">{name + ": " + val if val else name}</text>'
    y = 165 + 4 * 72
    s += f'<rect x="760" y="{y + 25}" width="390" height="8" rx="4" fill="#203b33"/><rect x="760" y="{y + 25}" width="195" height="8" rx="4" fill="#f1d48a"/><circle cx="955" cy="{y + 29}" r="14" fill="#efeee4"/><text x="1175" y="{y + 38}" font-size="26" fill="#efeee4">20 s</text>'
    s += '<text x="475" y="680" font-size="20" fill="#a9b1c6">Chimney smoke, the windmill, the waterwheel, the train and the lighthouse beam. Still freezes them.</text></svg>'
    return s + caption('Level Settings form', 'The standard form; the settings holder is pre-approved. Opened doors are not a setting.')


HINT = ' Live: arrows move focus, Enter opens.'
PAGES = [
    ('wide-dec01', 'Advent: 1 December', page3d('Advent: 1 December', canvas('c', dict(day=1, focus=1, show='still', t0=0)) +
        caption('1 December, launch', 'Three-quarter view from above, slow drift: roofs, side walls and terrace depth all read.' + HINT))),
    ('camera-demo', 'Advent: camera and door', page3d('Advent: camera and door', canvas('c', dict(day=12, focus=12, opened=list(range(1, 12)), show='loop', demoDoor=12, t0=1)) +
        caption('12 December: drift, fly-in, swing, hold, fly-out (25 s loop)', 'The camera arcs round to a three-quarter close-up.' + HINT))),
    ('focus-locked', 'Advent: future door', page3d('Advent: future door', canvas('c', dict(day=1, focus=7, show='still', t0=4)) +
        caption('1 December, focus on 7 (future)', 'Dimmed plaque and padlock; Select gives a small shake and nothing opens. No text.'))),
    ('reveal-closeup', 'Advent: door 12 close-up', page3d('Advent: door 12 close-up', canvas('c', dict(day=12, opened=list(range(1, 13)), close=12, show='still', t0=0)) +
        caption('12 December, door 12 close-up', 'Plaque swung open on its left hinge; the star turns in the lit niche; the station’s glass roof and depth show.'))),
    ('finale-dec24', 'Advent: 24 December finale', page3d('Advent: 24 December finale', canvas('c', dict(day=24, opened=list(range(1, 25)), finale=True, allLit=True, show='still', t0=5)) +
        caption('24 December finale', 'All 24 open, every window lit, the tree glows by the river. Holds through 31 December.'))),
    ('dream-storyboard', 'Advent: Dream storyboard', page3d('Advent: Dream storyboard', storyboard3d())),
    ('outside-december', 'Advent: outside December', page3d('Advent: outside December', canvas('c', dict(day=0, closed=True, show='still', t0=0)) + overlay_card() +
        caption('Outside December (15 November)', 'Every plaque shut, scene dimmed, one card. The app exits on Back; the Dream finishes itself (Advent package).'))),
    ('settings', 'Advent: Level Settings', page3d('Advent: Level Settings', form3d())),
]

if __name__ == '__main__':
    for name, title, body in PAGES:
        (OUT / f'{name}.html').write_text(page(title, body))
        print(name)
