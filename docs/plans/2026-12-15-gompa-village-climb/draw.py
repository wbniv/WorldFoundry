"""Draws the plan's measured drawings from layout.json: plan-wireframe.svg, section.svg, arrival.svg."""
import json
import math
from pathlib import Path

import contourpy
import numpy as np

H = Path(__file__).resolve().parent
D = json.loads((H / 'layout.json').read_text())
INK, LINE, LANE, HOUSE, WHEEL, NEW, OLD = '#22303a', '#8aa0a8', '#0b7a75', '#b4531a', '#a3195b', '#0b7a75', '#9a9a9a'
CSS = ('text{font:13px system-ui,sans-serif;fill:#22303a}.b{font-weight:700}.s{font-size:11px;fill:#4d5f69}'
       '.h{font-size:19px;font-weight:700}.halo{paint-order:stroke;stroke:#fbfaf6;stroke-width:4px;stroke-linejoin:round}')


def svg(name, w, h, body, label):
    (H / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
                          f'aria-label="{label}"><style>{CSS}</style><rect width="{w}" height="{h}" fill="#fbfaf6"/>{body}</svg>')


def rect_poly(h, pad=0):
    a = math.radians(h['yaw'])
    c, s = math.cos(a), math.sin(a)
    w, d = h['w'] / 2 + pad, h['d'] / 2 + pad
    return [(h['x'] + u * c - v * s, h['y'] + u * s + v * c) for u, v in ((-w, -d), (w, -d), (w, d), (-w, d))]


def poly(pts, **k):
    at = ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items())
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" {at}/>'


def line(pts, **k):
    at = ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items())
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" {at}/>'


def text(x, y, t, c='', anchor='start'):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{c}" text-anchor="{anchor}">{t}</text>'


def plan():
    S, ox, oy = 17.5, 905, 480
    P = lambda p: (ox + p[0] * S, oy - p[1] * S)  # noqa: E731
    R = lambda b: [P(q) for q in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3]))]  # noqa: E731
    o = []
    g = D['grid']
    z = np.array([np.nan if v is None else v for v in g['z']]).reshape(g['ny'], g['nx'])
    xs, ys = g['x0'] + g['d'] * np.arange(g['nx']), g['y0'] + g['d'] * np.arange(g['ny'])
    o.append(poly([P(p) for p in D['outline']], fill='#efe9da', stroke=INK, stroke_width=1.6))
    cg = contourpy.contour_generator(xs, ys, np.ma.masked_invalid(z))
    for lv in range(1, 19):
        for ln in cg.lines(lv):
            o.append(line([P(p) for p in ln], stroke='#b5a98c', stroke_width=1.3 if lv % 5 == 0 else .6))
    for b in D['pillar']:
        if b[5] > 0 and b[0] < 25:
            o.append(poly(R(b), fill='#dfe3e2' if b[5] == 18 else '#e9ecea', stroke=LINE, stroke_width=1))
    for b, n in ((D['court'], ''), (D['hall'], 'HALL'), (D['tower'], ''), (D['stable'], 'STABLE'), (D['gatehouse'], '')):
        o.append(poly(R(b), fill='#ffffff' if n else 'none', stroke=INK, stroke_width=1.6))
    o.append(line([P((27, .5)), P((31, .5))], stroke=INK, stroke_width=20, opacity=.15))
    o.append(line([P((p[0], p[1])) for p in D['oldStair']], stroke=OLD, stroke_width=2, stroke_dasharray='3 5'))
    o.append(poly([P(p) for p in D['paved']], fill='#bfe3dd', stroke=LANE, stroke_width=2))
    o.append(line([P(p) for p in D['walk']], stroke=LANE, stroke_width=1.2, stroke_dasharray='7 5'))
    o.append(line([P(p) for p in D['courtWay']], stroke=LANE, stroke_width=1.8, stroke_dasharray='7 5'))
    for h in D['houses'] + [D['byre']]:
        by = h['name'] == 'Byre'
        o.append(line([P(h['door']), P(h['join'])], stroke=HOUSE, stroke_width=1, stroke_dasharray='2 2'))
        o.append(poly([P(p) for p in rect_poly(h)], fill='#e3cfae' if by else '#fff6ea', stroke=HOUSE, stroke_width=2))
        x, y = P(h['door'])
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{HOUSE}"/>')
        x, y = P((h['x'], h['y']))
        o.append(text(x, y + 4, 'byre' if by else h['name'][1:], 'b', 'middle'))
    for w in D['wheels'] + D['courtWheels']:
        x, y = P(w)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{WHEEL}"/>')
    G = D['gate']
    for y0 in (G['y'] - G['clear'] / 2 - G['wall'], G['y'] + G['clear'] / 2):
        o.append(poly(R((G['x0'], y0, G['x1'], y0 + G['wall'])), fill=INK))
    o.append(poly(R((G['x0'] - .4, 5 - 2.3, G['x1'] + .3, 7.3)), fill='#c9962b', fill_opacity=.3, stroke='#8a6412', stroke_width=2))
    for x, y, a in ((7.2, 5, 0),):
        px, py = P((x, y))
        o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{3.6 * S:.1f}" fill="none" stroke="{LINE}" stroke-dasharray="4 4"/>' + text(px, py - 4, 'dance', 's', 'middle') + text(px, py + 10, 'floor', 's', 'middle'))
    for i, dx, dy, an in ((0, -6, 34, 'middle'), (4, 4, 40, 'middle'), (7, 34, 2, 'start'), (11, 20, 40, 'middle'), (15, 12, 5, 'start'), (20, 0, -32, 'middle')):
        x, y = P(D['lane'][i])
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#fff" stroke="{LANE}" stroke-width="2.5"/>' + text(x + dx, y + dy, f'{D["lane"][i][2]:g} m', 'b halo', an))
    o.append(text(*P((7.2, 14.4)), 'HALL &amp; CLOCK', 'b', 'middle') + text(*P((18.8, 5.2)), 'STABLE', 'b', 'middle'))
    x, y = P((-10.2, 11.9))
    o.append(line([(x + 60, y + 6), P((-3.6, 7.5))], stroke='#8a6412', stroke_width=1.5) + text(x - 150, y, 'KANI GATE: one side, roofed', 'b halo'))
    x, y = P((-44, -19.5))
    o.append(text(x - 2, y - 62, 'START', 'b halo', 'middle'))
    x, y = P((-6.2, -6.1))
    o.append(text(x - 4, y + 22, 'old stair, gone', 's halo', 'middle'))
    o.append(text(*P((28.5, 1.9)), 'bridge', 's'))
    o.append(text(*P((11, 3 - 6.2)), 'cliff, waterfall and bridge: unchanged', 's', 'middle'))
    x, y = 1080, 800
    for k, (c, t) in enumerate(((LANE, 'lane, 2.8 m wide, no steps (dashes: the line walked)'), (HOUSE, 'house (number = order the Houses setting adds it); dot = door'), (WHEEL, 'prayer wheel'), ('#b5a98c', 'ground contour, every 1 m'))):
        o.append(f'<rect x="{x - 40}" y="{y + k * 24 - 11}" width="16" height="13" fill="{c}"/>' + text(x - 16, y + k * 24, t))
    o.append(line([(x - 40, 925), (x - 40 + 10 * S, 925)], stroke=INK, stroke_width=3) + text(x - 40 + 10 * S + 10, 930, '10 m') + text(x + 250, 930, 'north is up', 's'))
    svg('plan-wireframe.svg', 1480, 1110, '<g transform="translate(0,20)">' + ''.join(o) + '</g>', 'Measured plan of the inclined village lane')


def section():
    L, W = D['climb'], 1400
    X = lambda s: 60 + s / L * 1290  # noqa: E731
    Z = lambda z: 330 - z * 1290 / L * 1.0  # noqa: E731  same scale both ways
    d, o = [0], []
    w = D['walk']
    for a, b in zip(w, w[1:]):
        d.append(d[-1] + math.dist(a[:2], b[:2]))
    prof = [(X(s), Z(p[2])) for s, p in zip(d, w) if s <= L + .01]
    o.append(poly(prof + [(X(L), 350), (X(0), 350)], fill='#efe9da'))
    k = 1290 / L
    for h in sorted(D['houses'] + [D['byre']], key=lambda h: h['side'], reverse=True):
        x, z = X(h['s']), Z(h['z'])
        left = h['side'] > 0
        o.append(f'<rect x="{x - h["w"] * k / 2:.1f}" y="{z - h["h"] * k:.1f}" width="{h["w"] * k:.1f}" height="{h["h"] * k:.1f}" fill="{"#fff6ea" if left else "#e6b98a"}" fill-opacity=".9" stroke="{HOUSE}" stroke-width="1.5"/>')
        n = 'byre' if h['name'] == 'Byre' else h['name'][1:]
        o.append(text(x, z - h['h'] * k - 4 if left else z + 17, n, 's', 'middle'))
    for q in D['wheels']:
        x, z = X(q[5]), Z(q[2])
        o.append(f'<rect x="{x - 1.6:.1f}" y="{z - 1.3 * k:.1f}" width="3.2" height="{.8 * k:.1f}" fill="{WHEEL}"/>')
    o.append(line(prof, stroke=LANE, stroke_width=3.5))
    for a, b in ((0, 4), (4, 7), (7, 11), (11, 15), (15, 20), (20, 23)):
        sa, sb = (min(range(len(w)), key=lambda i: math.dist(w[i], D['lane'][j])) for j in (a, b))
        g = (w[sb][2] - w[sa][2]) / (d[sb] - d[sa])
        o.append(line([(X(d[sa]), 362), (X(d[sa]), 372), (X(d[sb]), 372), (X(d[sb]), 362)], stroke=INK, stroke_width=1) + text((X(d[sa]) + X(d[sb])) / 2, 390, f'{g:.0%}', 'b', 'middle'))
    o.append(f'<rect x="{X(L) - 1:.1f}" y="{Z(21.4):.1f}" width="{2.6 * k:.1f}" height="{3.4 * k:.1f}" fill="#c9962b" fill-opacity=".45" stroke="#8a6412" stroke-width="2"/>' + text(X(L) + 12, Z(22.4), 'gate', 'b', 'middle'))
    o.append(text(60, 42, f'Lane pulled out straight: {L:.0f} m long, 17.5 m up, no steps', 'h'))
    o.append(text(60, 64, 'Same scale in both directions. Pale houses (number above) are on the climber’s left, dark ones (number below) on the right. Purple marks are prayer wheels. Percentages are the average slope of each stretch.', 's'))
    svg('section.svg', W, 410, ''.join(o), 'The lane unrolled: one continuous slope')


def arrival():
    o = []
    for k, (title, new) in enumerate((('Today: squeezes in round the corner, open below', 0), ('Proposed: straight in on the west side, roofed', 1))):
        S, ox, oy = 34, 345 + k * 700, 520
        P = lambda p: (ox + p[0] * S, oy - p[1] * S)  # noqa: B023,E731
        R = lambda b: [P(q) for q in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3]))]  # noqa: B023,E731
        c = f'<clipPath id="c{k}"><rect x="{20 + k * 700}" y="60" width="660" height="560"/></clipPath><g clip-path="url(#c{k})">'
        o.append(c + f'<rect x="{20 + k * 700}" y="60" width="660" height="560" fill="{"#efe9da" if new else "#f3efe6"}"/>')
        if new:
            o.append(poly(R((-2, -8, 20, -.6)), fill='#d8dfe2'))
        o.append(poly(R((-2, -.6, 24, 22)), fill='#ffffff', stroke=INK, stroke_width=2.5))
        o.append(poly(R((-.3, 11, 15, 19)), fill='#dfe3e2', stroke=INK, stroke_width=2) + text(*P((3.2, 12)), 'HALL', 'b'))
        o.append(line([P((.05, 11)), P((1.15, 11))], stroke=HOUSE, stroke_width=7))
        x, y = P((1.5, 11.25))
        if not new:
            o.append(poly(R((-8, 1, -2, 16)), fill='#e2dac6', stroke=LINE) + text(*P((-7.2, 7.4)), 'rock, 1.5 m below the court', 's'))
            st = D['oldStair']
            for a, b in zip(st[20:], st[21:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                n = math.hypot(dx, dy)
                o.append(line([P((a[0] + dy / n * 1.25, a[1] - dx / n * 1.25)), P((a[0] - dy / n * .9, a[1] + dx / n * .9))], stroke='#777', stroke_width=1.5))
            o.append(line([P(p) for p in st[20:]] + [P(p) for p in ((-1.2, .2), (-1, 1.6), (.6, 2.2), (.6, 12.4))], stroke=HOUSE, stroke_width=3, stroke_dasharray='8 5'))
            x, y = P((-2, -.4))
            o.append(f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="#c22" stroke-width="3"/>' + text(x + 52, y + 34, 'enters at the corner, two kinks', 'b halo') + text(x + 52, y + 52, 'to get round it, no roof, hollow', 'b halo') + text(x + 52, y + 70, 'under the treads', 'b halo'))
            ws = [(-.55, 3.05 + .5 * i) for i in range(15)]
        else:
            o.append(poly([P(p) for p in D['paved']], fill='#bfe3dd', stroke=LANE, stroke_width=2))
            o.append(line([P(p) for p in D['walk']], stroke=LANE, stroke_width=2, stroke_dasharray='8 5'))
            o.append(line([P(p) for p in D['courtWay']], stroke=LANE, stroke_width=3, stroke_dasharray='8 5'))
            G = D['gate']
            o.append(poly(R((G['x0'] - .4, 2.7, G['x1'] + .3, 7.3)), fill='#c9962b', fill_opacity=.28, stroke='#8a6412', stroke_width=2))
            for y0 in (5 - 1.4 - .55, 6.4):
                o.append(poly(R((G['x0'], y0, G['x1'], y0 + .55)), fill=INK))
            for (px, py, a) in ((-7.4, 5, 0), (-3.1, 5, 0), (.6, 8.6, 90)):
                h = dict(x=px, y=py, yaw=a, w=2.07, d=1.17)
                o.append(poly([P(p) for p in rect_poly(h)], fill='#5a4632', fill_opacity=.75, stroke='#2d2116'))
            o.append(text(*P((-8.6, 6.65)), 'loaded yak, to scale', 's halo') + text(*P((-5.5, 8.0)), 'solid walls and roof', 'b halo') + text(*P((1.4, 5.9)), 'one turn, on open court,', 'b halo') + text(*P((1.4, 5.35)), 'then straight in at the door', 'b halo'))
            for h in D['houses']:
                o.append(poly([P(p) for p in rect_poly(h)], fill='#fff6ea', stroke=HOUSE, stroke_width=2))
            ws = D['courtWheels'] + D['wheels']
        for w in ws:
            x, y = P(w)
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{WHEEL}"/>')
        o.append('</g>' + text(20 + k * 700, 44, title, 'h'))
    svg('arrival.svg', 1400, 640, ''.join(o), 'Arrival at the courtyard, today and proposed')


plan()
section()
arrival()
