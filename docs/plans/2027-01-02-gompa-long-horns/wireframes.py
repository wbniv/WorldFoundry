#!/usr/bin/env python3
"""Draw this plan's wireframes from Cloudgate Gompa's own meshes and cameras, hidden lines removed.

    scripts/in-linux-container.sh python3 docs/plans/2027-01-02-gompa-long-horns/wireframes.py
Writes before-after.html, quarters.html, dial-and-side.html and pulse.html beside this file. The PNGs are Chrome
screenshots of them (1440 x 900).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, tl, town = level_modules.load('monastery_village', 'layout', 'timeline', 'town')
OLD = {'HornL': (3.0, 10.2, 26.3, -1), 'HornR': (11.0, 10.2, 26.3, 1)}
NEW = {'HornL': (.05, 11.7, 27.5, -1), 'HornR': (13.95, 11.7, 27.5, 1)}         # the pivot, on the stand
STAND, ROOF = .45, 25.6
W, H = 680, 382
KEEP = ('Monastery', 'Stable', 'Chorten', 'WheelRack', 'Mani', 'Dial', 'hour_hand', 'minute_hand', 'DoorL', 'DoorR', 'Rock', 'Walls')
MODELS = town.build().models
CSS = ('body{margin:0;background:#f6f3ec;color:#2b2b2b;font:15px/1.35 system-ui,sans-serif;width:1440px;height:900px;overflow:hidden}'
       'h1{font-size:21px;margin:12px 16px 2px}p{margin:0 16px 6px}.g{display:grid;grid-template-columns:680px 680px;gap:4px 30px;padding:0 14px}'
       'figure{margin:0}figcaption{font-size:14px;padding:2px}svg{background:#fff;border:1px solid #b9b2a3;display:block}'
       '.o{color:#c2410c;font-weight:600}.t{color:#0f766e;font-weight:600}')
STYLE = {'horn': ('#c2410c', 1.5), 'stand': ('#0f766e', 1.5), 'clock': ('#7f1d1d', .55), 'ground': ('#c9c3b5', .4), '': ('#57534e', .6)}


def horn_radius(u, pulse=None, size=.12):
    """The horn's radius at u (0 mouthpiece, 1 bell rim), with the travelling swell centred at pulse."""
    r = .13 + .07 * u / .92 if u <= .92 else .2 + .32 * (u - .92) / .08
    return r if pulse is None else r * (1 + size * math.exp(-((u - pulse) / .13) ** 2))


def horn_faces(at, out, lift, pulse=None, behind=0.0):
    x, y, z, way = at
    us = [0, .15, .3, .45, .6, .75, .85, .92, .96, 1]
    rows = []
    for u in us:
        r, a = horn_radius(u, pulse), (u * L.HORN_LEN - behind) * out
        rows.append([(x + way * a, y + r * math.cos(math.tau * i / 10), z + a * math.sin(math.tau * .06 * lift) + r * math.sin(math.tau * i / 10)) for i in range(10)])
    return [[p[i], p[(i + 1) % 10], q[(i + 1) % 10], q[i]] for p, q in zip(rows, rows[1:]) for i in range(10)] + [rows[0], rows[-1]]


def box(x0, y0, z0, x1, y1, z1):
    a, b = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], range(4)
    return [[(*p, z0) for p in a], [(*p, z1) for p in a]] + [[(*a[i], z0), (*a[(i + 1) % 4], z0), (*a[(i + 1) % 4], z1), (*a[i], z1)] for i in b]


def stand_faces(at):
    x, y, z, way = at
    s = x
    out = box(s - .22, y - .28, ROOF, s + .22, y + .28, ROOF + .14) + box(s - .1, y - .12, ROOF + .14, s + .1, y + .12, z - .28)
    out += box(s - .16, y - .3, z - .28, s + .16, y + .3, z - .15)
    for side in (-.28, .18):
        out += box(s - .1, y + side, z - .15, s + .1, y + side + .1, z + .08)
    return out


def scene(cells, writes, horns, out, stands, pulse):
    faces = []
    drop = [(x, y) for x, y, _, way in NEW.values()]
    for name, (mesh, at, cell) in MODELS.items():
        if not name.startswith(KEEP) or name == 'DialLit' or cell != 1 and not cells.get(cell, 1):
            continue
        kind = 'clock' if name.startswith(('WheelRack', 'Mani', 'Dial', 'hour', 'minute')) else 'ground' if name in ('Rock', 'Walls') else ''
        turn = writes.get((name, 'b'), 0) * math.tau if 'hand' in name else 0
        v = [(x * math.cos(turn) + z * math.sin(turn) + at[0], y + at[1], z * math.cos(turn) - x * math.sin(turn) + at[2]) for x, y, z in mesh.vertices]
        for f in mesh.faces:
            p = [v[i] for i in f]
            if name == 'Monastery' and any(all(abs(q[0] - a) < .3 and abs(q[1] - b) < .4 and q[2] > ROOF - .01 for q in p) for a, b in drop):
                continue                                         # the stands are drawn below, in their own colour
            faces.append((p, kind))
    for at in horns.values():
        faces += [(f, 'horn') for f in horn_faces(at, L.HORN_REST + (1 - L.HORN_REST) * out, out, pulse, STAND if stands else 0)]
        if stands:
            faces += [(f, 'stand') for f in stand_faces(at)]
    return faces


def draw(faces, cam, look):
    f = np.subtract(look, cam); f = f / np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r)
    M, k, S = np.array([r, np.cross(r, f), f]), H / 2 / math.tan(math.radians(30)), 2
    depth, polys = np.zeros((H * S, W * S)), []
    for p, kind in faces:
        q = (np.array(p, float) - cam) @ M.T
        c = []
        for a, b in zip(q, np.roll(q, -1, 0)):                   # clip at the near plane
            if a[2] > .5: c.append(a)
            if (a[2] > .5) != (b[2] > .5): c.append(a + (b - a) * (.5 - a[2]) / (b[2] - a[2]))
        if len(c) < 3: continue
        c = np.array(c)
        s = np.column_stack((W / 2 + k * c[:, 0] / c[:, 2], H / 2 - k * c[:, 1] / c[:, 2], 1 / c[:, 2]))
        if s[:, 0].max() < 0 or s[:, 0].min() > W or s[:, 1].max() < 0 or s[:, 1].min() > H: continue
        polys.append((s, kind))
        for i in range(1, len(s) - 1):
            a, b, d = s[0], s[i], s[i + 1]
            area = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
            if abs(area) < 1e-9: continue
            lo = np.maximum(np.floor(np.min((a, b, d), 0)[:2] * S), 0).astype(int)
            hi = np.minimum(np.ceil(np.max((a, b, d), 0)[:2] * S) + 1, (W * S, H * S)).astype(int)
            if (hi <= lo).any(): continue
            y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
            x, y = (x + .5) / S, (y + .5) / S
            u = ((x - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (y - a[1])) / area
            v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / area
            z = np.where((u >= 0) & (v >= 0) & (u + v <= 1), a[2] + u * (b[2] - a[2]) + v * (d[2] - a[2]), 0)
            t = depth[lo[1]:hi[1], lo[0]:hi[0]]
            np.maximum(t, z, out=t)
    lines, seen = {k: [] for k in STYLE}, set()
    for s, kind in polys:
        for a, b in zip(s, np.roll(s, -1, 0)):
            key = tuple(sorted((tuple(np.round(a[:2], 1)), tuple(np.round(b[:2], 1)))))
            if key in seen or key[0] == key[1]: continue
            seen.add(key)
            n = min(900, max(2, int(np.hypot(*(b - a)[:2]) / 2) + 1))
            pts = a + (b - a) * np.linspace(0, 1, n)[:, None]
            ix, iy = (pts[:, 0] * S).astype(int), (pts[:, 1] * S).astype(int)
            ok = (ix >= 1) & (iy >= 1) & (ix < W * S - 1) & (iy < H * S - 1)
            near = np.full(n, 9.)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    near[ok] = np.minimum(near[ok], depth[iy[ok] + dy, ix[ok] + dx])
            ok &= pts[:, 2] >= near * .996
            i = 0
            while i < n:
                if ok[i]:
                    j = i
                    while j + 1 < n and ok[j + 1]: j += 1
                    if j > i: lines[kind].append('M%.1f %.1fL%.1f %.1f' % (*pts[i][:2], *pts[j][:2]))
                    i = j
                i += 1
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + ''.join(
        f'<path d="{"".join(lines[k])}" fill="none" stroke="{STYLE[k][0]}" stroke-width="{STYLE[k][1]}"/>' for k in ('ground', '', 'clock', 'stand', 'horn')) + '</svg>'


def shot(when, face, horns, out, pulse=None, stands=True):
    w, c = tl.frame(*when, effects={'Clockface': face})
    cam, look = (np.array([w[n, a] for a in 'xyz']) for n in ('Camera', 'LookAt'))
    return draw(scene(c, w, horns, out, stands, pulse), cam, look)


def page(name, title, lead, body, script=''):
    (HERE / f'{name}.html').write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>{title}</title><style>{CSS}</style><h1>{title}</h1><p>{lead}</p>{body}{script}')


def grid(items):
    return '<div class="g">' + ''.join(f'<figure>{s}<figcaption>{c}</figcaption></figure>' for s, c in items) + '</div>'


def side():
    """Side elevation: height against depth, with the lowest sightline past the rack's lower rail."""
    k0 = 17
    Z = lambda z: 350 - (z - 17.2) * k0
    X = lambda y: 170 + y * k0
    o = []
    R = lambda a, b, c, d, fill, label='': o.append(f'<rect x="{X(a):.1f}" y="{Z(d):.1f}" width="{(c-a)*k0:.1f}" height="{(d-b)*k0:.1f}" fill="{fill}" stroke="#57534e"/>')
    R(-.4, 17.4, 19, 18, '#e7e2d6'); R(11, 18, 19, 21, '#fff'); R(10.95, 21, 19, 23, '#f3e3e0'); R(10.2, 23, 19.8, 23.7, '#faf0cf')
    R(11.2, 23.7, 18.8, 24.9, '#f3e3e0'); R(11.2, 24.9, 18.8, 25.6, '#faf0cf'); R(11.4, 25.6, 17, 34.4, '#f3e3e0')
    R(8.19, 26.36, 11.19, 31.64, '#fff'); R(8.13, 25.91, 11.44, 26.29 - .2, '#7f1d1d'); R(8.13, 31.91, 11.44, 32.29, '#7f1d1d')
    R(11.42, 25.6, 11.98, 27.35, '#99d5cd')
    cam = (-8.0, 21.5)
    k = (26.09 - cam[1]) / (8.09 - cam[0]); e = 13.2
    o.append(f'<path d="M{X(cam[0])} {Z(cam[1])}L{X(e)} {Z(cam[1]+k*(e-cam[0])):.1f}" stroke="#2563eb" stroke-dasharray="5 4" fill="none"/>')
    o.append(f'<circle cx="{X(cam[0])}" cy="{Z(cam[1])}" r="5" fill="#2563eb"/><text x="{X(cam[0])-20}" y="{Z(cam[1])+22}" font-size="13">:45 camera (the lowest)</text>')
    o.append(f'<circle cx="{X(10.2)}" cy="{Z(26.3)}" r="6" fill="none" stroke="#c2410c" stroke-dasharray="3 2" stroke-width="2"/>')
    o.append(f'<circle cx="{X(11.7)}" cy="{Z(27.5)}" r="6" fill="#c2410c"/>')
    for x, z, t in ((-4.5, 24.6, 'sightline past the rail'), (17.3, 30, 'tower'), (12.2, 22, 'hall'), (2.2, 32.6, 'wheel clock')):
        o.append(f'<text x="{X(x)}" y="{Z(z)}" font-size="13">{t}</text>')
    o.append(f'<path d="M{X(11.7)+6} {Z(27.5)}L{X(20.2)} {Z(28.4)}" stroke="#c2410c"/><text x="{X(20.3)}" y="{Z(28.3)}" font-size="13" fill="#c2410c">new horn: above the line</text>')
    o.append(f'<path d="M{X(10.2)-6} {Z(26.3)}L{X(3.2)} {Z(27.6)}" stroke="#c2410c" stroke-dasharray="3 2"/><text x="{X(-7.2)}" y="{Z(27.7)}" font-size="13" fill="#c2410c">old horn: behind the rail</text>')
    o.append(f'<text x="{X(20.3)}" y="{Z(26.3)}" font-size="13" fill="#0f766e">stand, on the hall roof</text>')
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + ''.join(o) + '</svg>'


Q15, Q30, Q45, HOUR = (10, 15, 4.0), (10, 30, 4.0), (10, 45, 4.0), (10, 0, 24.5)
H_, S_ = '<span class="o">horns</span>', '<span class="t">stands</span>'
page('before-after', 'The long horns beside the prayer wheels: before and after', f'Real meshes and cameras, performers left out. {H_}, {S_}.', grid([
    (shot(Q15, 1, OLD, 1, stands=False), 'Before, played out at :15. Only the ends clear the rack.'),
    (shot(Q15, 1, NEW, 1, .95), 'After, played out at :15. The whole horn shows.'),
    (shot((10, 30, 9.5), 1, OLD, 0, stands=False), 'Before, at rest. Hidden behind the rack.'),
    (shot((10, 30, 9.5), 1, NEW, 0), 'After, at rest on the stands.')]))
page('quarters', 'The horns sound every quarter', f'{H_} out and pulsing, in each show’s own camera. Performers left out.', grid([
    (shot(HOUR, 1, NEW, 1, .95), ':00, after the yak’s close-up, when the camera has pulled back (24 s)'),
    (shot(Q15, 1, NEW, 1, .6), ':15, the horns’ own scene'),
    (shot(Q30, 1, NEW, 1, .95), ':30, behind the drummer (new)'),
    (shot(Q45, 1, NEW, 1, .3), ':45, behind the solo dancer (new)')]))
page('dial-and-side', 'With the dial, and why the horns go up as well as out', f'{H_}, {S_}.', grid([
    (shot(Q15, 0, NEW, 1, .95), 'Clockface set to Dial, played out at :15'),
    (shot((10, 30, 9.5), 0, NEW, 0), 'Clockface set to Dial, at rest'),
    (side(), 'Side view. From below, the rack’s lower rail hides anything under the blue line.'),
    (shot((10, 30, 9.5), 1, NEW, 0), 'Same position with the prayer wheels')]))

pulse = '''<svg id="v" width="1408" height="300" viewBox="0 0 1408 300"></svg><p style="margin-top:8px">
<label>Swell <input id="a" type="range" min="0" max="30" value="12"> <b id="n"></b></label> &nbsp; <label><input id="p" type="checkbox" checked> play</label> &nbsp; Grey: the horn at rest.</p>
<svg id="s" width="1408" height="330" viewBox="0 0 1408 330"></svg>'''
script = '<script>const US=' + json.dumps([0, .1, .2, .3, .4, .5, .6, .7, .8, .88, .92, .96, 1]) + ''';
const R=u=>u<=.92?.13+.07*u/.92:.2+.32*(u-.92)/.08, A=()=>+a.value/100;
const rr=(u,p)=>R(u)*(1+(p==null?0:A()*Math.exp(-(((u-p)/.13)**2))));
function horn(x0,y0,k,p,col,w){let o='',N=10;const P=(u,i)=>{const t=Math.PI*2*i/N,r=rr(u,p);return [(x0+u*5.2*k+r*Math.cos(t)*k*.28).toFixed(1),(y0-r*Math.sin(t)*k).toFixed(1)]};
US.forEach((u,j)=>{o+='M';for(let i=0;i<=N;i++)o+=P(u,i)+(i<N?'L':'');if(j)for(let i=0;i<N;i++)o+='M'+P(US[j-1],i)+'L'+P(u,i)});return `<path d="${o}" fill="none" stroke="${col}" stroke-width="${w}"/>`}
let t0=performance.now(),ph=.95;function still(){n.textContent=a.value+' %';let o='';[['0.0 s: breath at the mouthpiece',0.05],['0.4 s: half way along',.4],['0.8 s: nearing the bell',.75],['1.1 s: the bell flares',1]].forEach(([c,p],i)=>{const x=30+i%2*700,y=85+(i>>1)*165;o+=horn(x,y,115,null,'#cfc9bb',.8)+horn(x,y,115,p,'#c2410c',1.1)+`<text x="${x}" y="${y+72}" font-size="14">${c}</text>`});s.innerHTML=o}
function big(){v.innerHTML=horn(60,150,235,null,'#cfc9bb',1)+horn(60,150,235,ph,'#c2410c',1.3)}
function tick(t){if(p.checked){ph=((t-t0)/1200%1)*1.35-.1;big()}requestAnimationFrame(tick)}
a.oninput=()=>{still();big()};still();big();requestAnimationFrame(tick)</script>'''
page('pulse', 'The horn’s swell while it sounds', 'A bulge runs from the mouthpiece to the bell every 1.2 s. Move the slider to choose its size; 12 % is proposed.', f'<div style="padding:0 14px">{pulse}</div>', script)
