"""Yule Lads' Cove plan drawings, from layout_data.py: overhead plan, front elevation, Houses order at three counts, and the
Level Settings form replica. Self-contained 1440 x 900 pages (docs/howto/cuckoo-clock-village.md, "Plan mockups").

    python3 layout_data.py && python3 build_mockups.py && ../../howto/cuckoo-clock-village/render_pngs.sh .
"""
import math
from pathlib import Path

import layout_data as D

OUT = Path(__file__).resolve().parent
W, H = 1440, 900
INK, PAPER = '#25303a', '#f1f0ea'
GRASS, TURF, ROCK, SAND, SEA, FOAM, RED, GOLD = '#a9c48a', '#7fa268', '#6c6f78', '#3a3a40', '#8fb7cc', '#e9f1f4', '#b8453a', '#d9a63a'
KIND_FILL = {'farm': '#6f9a5c', 'hut': '#86ad70', 'shed': '#8b7355', 'church': '#2b2b31'}


def page(title, svg):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>*{{box-sizing:border-box}}'
            f'body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{PAPER};font:16px/1.4 system-ui,sans-serif}}svg{{display:block}}'
            f'</style></head><body>{svg}</body></html>')


S, OX, OY = 19.0, 640, 480


def P(x, y, ox=OX, oy=OY, s=S):
    return ox + x * s, oy - y * s


def house_svg(i, hs, ox=OX, oy=OY, s=S, numbers=True, dim=False):
    cx, cy, w, d, h, rot, kind = hs
    x, y = P(cx, cy, ox, oy, s)
    op = 0.25 if dim else 1
    g = f'<g transform="translate({x:.1f} {y:.1f}) rotate({-rot})" opacity="{op}">'
    g += f'<rect x="{-w * s / 2:.1f}" y="{-d * s / 2:.1f}" width="{w * s:.1f}" height="{d * s:.1f}" fill="{KIND_FILL[kind]}" stroke="{INK}" stroke-width="1.2"/>'
    if kind == 'farm':      # three gables facing the lane
        for k in (-1, 0, 1):
            g += f'<rect x="{(k * w / 3 - w / 8) * s:.1f}" y="{d * s / 2 - 5:.1f}" width="{w / 4 * s:.1f}" height="5" fill="#4a3a2a"/>'
    elif kind == 'church':
        g += f'<path d="M0 {-d * s / 2:.1f}V{-d * s / 2 - 8:.1f}" stroke="{RED}" stroke-width="3"/>'
    g += '</g>'
    if numbers:
        g += f'<text x="{x:.1f}" y="{y + 4:.1f}" font-size="{max(9, 12 * s / S):.0f}" text-anchor="middle" fill="#fff" font-weight="700" stroke="{INK}" stroke-width="0.4">{i}</text>'
    return g


def terrain(ox=OX, oy=OY, s=S, detail=True):
    fx0, fy0, fx1, fy1 = D.FOOTPRINT
    t = ''
    def R(x0, y0, x1, y1, fill, stroke=INK, sw=1.2):
        a, b = P(x0, y1, ox, oy, s)
        return f'<rect x="{a:.1f}" y="{b:.1f}" width="{(x1 - x0) * s:.1f}" height="{(y1 - y0) * s:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    t += R(fx0, fy0, fx1, fy1, GRASS)
    t += R(*D.SEA, SEA, stroke='none') + R(*D.BEACH, SAND, stroke='none')
    t += R(fx0, D.RIDGE_Y, fx1, fy1, '#8d949c', stroke='none')                      # the ridge
    hx0, hy0, hx1, hy1 = D.HEADLAND
    t += R(hx0, hy0, hx1, hy1, TURF, stroke='none')
    pts = ' '.join(f'{P(x, y, ox, oy, s)[0]:.1f},{P(x, y, ox, oy, s)[1]:.1f}' for x, y in D.STREAM)
    t += f'<polyline points="{pts}" fill="none" stroke="{SEA}" stroke-width="{max(2, 1.0 * s):.1f}" stroke-linecap="round"/>'
    a, b = P(D.JETTY['x'] - D.JETTY['w'] / 2, D.JETTY['y1'], ox, oy, s)
    t += f'<rect x="{a:.1f}" y="{b:.1f}" width="{D.JETTY["w"] * s:.1f}" height="{(D.JETTY["y1"] - D.JETTY["y0"]) * s:.1f}" fill="#8b7355" stroke="{INK}"/>'
    bx, by = P(*D.BOAT, ox, oy, s)
    t += f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{1.4 * s:.1f}" ry="{0.6 * s:.1f}" fill="#b8453a" stroke="{INK}"/>'
    # the bank, with the 13 bays
    pts = ' '.join(f'{P(b["x"], b["y"] + 1.3, ox, oy, s)[0]:.1f},{P(b["x"], b["y"] + 1.3, ox, oy, s)[1]:.1f}' for b in D.BAYS)
    t += f'<polyline points="{pts}" fill="none" stroke="#5d7a4a" stroke-width="{1.6 * s:.1f}" stroke-linecap="round" opacity="0.7"/>'
    for b in D.BAYS:
        a, c = P(b['x'] - b['w'] / 2, b['y'], ox, oy, s)
        t += f'<rect x="{a:.1f}" y="{c:.1f}" width="{b["w"] * s:.1f}" height="{1.0 * s:.1f}" fill="#4a3a2a" stroke="{INK}"/>'
        if detail:
            t += f'<text x="{P(b["x"], b["y"] - 0.9, ox, oy, s)[0]:.1f}" y="{P(b["x"], b["y"] - 0.9, ox, oy, s)[1]:.1f}" font-size="11" text-anchor="middle" fill="{INK}" font-weight="600">{b["n"]}</text>'
    c = D.CLOCK
    a, b_ = P(c['x'] - c['w'] / 2, c['face_y'] + c['d'], ox, oy, s)
    t += f'<rect x="{a:.1f}" y="{b_:.1f}" width="{c["w"] * s:.1f}" height="{c["d"] * s:.1f}" fill="#d8c9a8" stroke="{INK}" stroke-width="2.2"/>'
    dx, dy = P(c['x'], c['face_y'], ox, oy, s)
    t += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{c["dial_r"] * s * 0.7:.1f}" fill="#fffaf0" stroke="{GOLD}" stroke-width="3"/>'
    px, py = P(D.BURROW['x'], c['face_y'] - 0.3, ox, oy, s)
    t += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{max(3, 0.5 * s):.1f}" fill="#23232a"/>'
    return t


def plan():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="40" y="46" font-size="26" font-weight="600" fill="{INK}">Yule Lads’ Cove: overhead plan (48 × 36 m), default 13 houses</text>'
    s += f'<text x="40" y="72" font-size="15" fill="#5a6168">Front camera at the bottom. Thirteen numbered bays in the bank; the central farmhouse holds the dial; 24 house sites, the first {D.DEFAULT_HOUSES} drawn solid.</text>'
    s += terrain()
    for k, hs in enumerate(D.HOUSES, 1):
        s += house_svg(k, hs, dim=k > D.DEFAULT_HOUSES)
    for (x, y) in D.MARKS:
        a, b = P(x, y)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="none" stroke="{RED}" stroke-width="2.2"/>'
    a, b = P(*D.MARKS[0]); c, d = P(*D.MARKS[-1])
    s += f'<text x="{(a + c) / 2:.1f}" y="{b + 30:.1f}" font-size="13" text-anchor="middle" fill="{RED}" font-weight="600">procession lane: 13 fixed marks, one in front of each bay</text>'
    lx, ly = P(*D.LEDGE)
    s += f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="12" text-anchor="middle" fill="{INK}">puffin ledge</text>'
    fx, fy = P(D.FALL['x'], D.FALL['y'])
    s += f'<text x="{fx - 14:.1f}" y="{fy - 8:.1f}" font-size="12" text-anchor="end" fill="#2d5b73" font-weight="600">waterfall and stream</text>'
    s += f'<text x="{P(7.5, -15.2)[0]:.1f}" y="{P(7.5, -15.2)[1]:.1f}" font-size="12" text-anchor="middle" fill="{INK}">jetty and boat</text>'
    s += f'<text x="{P(-14, -14)[0]:.1f}" y="{P(-14, -14)[1]:.1f}" font-size="13" fill="#2d5b73">Atlantic cove</text>'
    s += f'<text x="{P(0, 18.4)[0]:.1f}" y="{P(0, 18.4)[1]:.1f}" font-size="13" text-anchor="middle" fill="#fff">volcanic ridge and cliff (9 m)</text>'
    route = [p for _, p in D.JOURNEY] + [D.JOURNEY[0][1]]
    pts = ' '.join(f'{P(x, y)[0]:.1f},{P(x, y)[1]:.1f}' for x, y, _ in route)
    s += f'<polyline points="{pts}" fill="none" stroke="#c0392b" stroke-width="2" opacity="0.55"/>'
    for name, (x, y, z) in D.JOURNEY:
        a, b = P(x, y)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="#c0392b"/><text x="{a + 8:.1f}" y="{b - 6:.1f}" font-size="12" fill="#c0392b">{"" if name == "front" else name + " · z " + format(z, "g")}</text>'
    ex, ey, _ = D.FRONT_EYE
    a, b = P(ex, ey)
    for sg in (-1, 1):
        reach = 32.0
        c_, d_ = P(sg * min(reach * math.tan(math.radians(45.75)), 24), ey + min(reach, 24 / math.tan(math.radians(45.75))))
        s += f'<path d="M{a:.1f} {b:.1f}L{c_:.1f} {d_:.1f}" stroke="#c0392b" stroke-width="1.2" stroke-dasharray="4 4"/>'
    s += f'<text x="{a + 12:.1f}" y="{b + 4:.1f}" font-size="13" fill="#c0392b">front camera (Still; held before every show)</text>'
    lx, ly = 1130, 120
    s += f'<g font-size="13" fill="{INK}"><rect x="{lx}" y="{ly}" width="290" height="182" fill="#fffdf7" stroke="{INK}"/>'
    for k, (col, txt) in enumerate([(KIND_FILL['farm'], 'turf farm (three gables)'), (KIND_FILL['hut'], 'turf hut'), (KIND_FILL['shed'], 'fish-drying shed'),
                                    (KIND_FILL['church'], 'timber church'), ('#4a3a2a', 'Yule Lad bay (1 to 13)'), (RED, 'procession mark')]):
        s += f'<rect x="{lx + 14}" y="{ly + 14 + k * 26}" width="16" height="14" fill="{col}"/><text x="{lx + 40}" y="{ly + 26 + k * 26}">{txt}</text>'
    s += f'<text x="{lx + 14}" y="{ly + 172}" font-size="12" fill="#5a6168">faded houses appear as the slider rises</text></g></svg>'
    return s


def houses_panel():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="40" y="46" font-size="26" font-weight="600" fill="{INK}">The Houses slider: 6, 13 and 24, same fixed order</text>'
    s += f'<text x="40" y="72" font-size="15" fill="#5a6168">Raising the count adds the next numbered site and never moves a house already there. The bays and the cast do not depend on it.</text>'
    sc = 9.1
    for k, n in enumerate((6, 13, 24)):
        ox, oy = 240 + k * 480, 540
        s += f'<svg x="{ox - 24 * sc - 4:.0f}" y="{oy - 20 * sc - 4:.0f}" width="{48 * sc + 8:.0f}" height="{36 * sc + 8:.0f}" viewBox="{ox - 24 * sc - 4:.0f} {oy - 20 * sc - 4:.0f} {48 * sc + 8:.0f} {36 * sc + 8:.0f}">'
        s += terrain(ox, oy, sc, detail=False)
        for i, hs in enumerate(D.HOUSES[:n], 1):
            s += house_svg(i, hs, ox, oy, sc)
        s += '</svg>'
        s += f'<text x="{ox:.0f}" y="{oy + 16 * sc + 50:.0f}" font-size="24" text-anchor="middle" fill="{INK}" font-weight="600">Houses: {n}</text>'
    s += f'<text x="40" y="860" font-size="14" fill="#5a6168">Scattered on terraces at several heights, each turned to its own lane; no row of houses, none in front of the dial. Drawings from layout_data.py (checked: layout holds together).</text></svg>'
    return s


ES, EOX, EOY = 26.0, 720, 700


def E(x, z):
    return EOX + x * ES, EOY - z * ES


def elevation():
    c = D.CLOCK
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#cfe0ea"/>'
    s += f'<text x="40" y="46" font-size="26" font-weight="600" fill="{INK}">Yule Lads’ Cove: front elevation, looking north</text>'
    s += f'<text x="40" y="72" font-size="15" fill="#3f4a53">The 13 bays in the turf bank, the clock gable behind the middle bay, the burrow below and right of the dial. 1 m = {ES:g} px.</text>'
    a, b = E(-24, 0); c2, d = E(24, D.RIDGE_H)
    s += f'<path d="M{E(-24, 3)[0]} {E(0, 3)[1]}L{E(-14, 6)[0]} {E(0, 6)[1]}L{E(-6, 9)[0]} {E(0, 9)[1]}L{E(6, 8.2)[0]} {E(0, 8.2)[1]}L{E(15, 9)[0]} {E(0, 9)[1]}L{E(24, 5)[0]} {E(0, 5)[1]}V{EOY}H{E(-24, 0)[0]}z" fill="#8d949c"/>'
    s += f'<rect x="{E(-24, 0)[0]}" y="{E(0, 2.2)[1]}" width="{48 * ES}" height="{2.2 * ES}" fill="{TURF}"/>'
    s += f'<path d="M{E(-24, 2.2)[0]} {E(0, 2.2)[1]}L{E(-24, 3.6)[0]} {E(0, 3.6)[1]}L{E(24, 3.6)[0]} {E(0, 3.6)[1]}L{E(24, 2.2)[0]} {E(0, 2.2)[1]}z" fill="#8fb07a"/>'
    for hs in D.HOUSES[:D.DEFAULT_HOUSES]:
        cx, cy, w, d_, h, rot, kind = hs
        if cy < 4:
            continue
        zb = 2.2 + 0.1 * (cy - 5)
        x, z = E(cx - w / 2, zb + h)
        s += f'<rect x="{x:.1f}" y="{z:.1f}" width="{w * ES:.1f}" height="{h * ES:.1f}" fill="{KIND_FILL[kind]}" stroke="{INK}" opacity="0.8"/>'
    x0, z0 = E(c['x'] - c['w'] / 2, c['h'])
    s += f'<rect x="{x0}" y="{z0}" width="{c["w"] * ES}" height="{c["h"] * ES}" fill="#c9b78f" stroke="{INK}" stroke-width="2.4"/>'
    p = [E(c['x'] - c['w'] / 2 - 0.5, c['h']), E(0, c['h'] + 3.0), E(c['x'] + c['w'] / 2 + 0.5, c['h'])]
    s += f'<path d="M{p[0][0]} {p[0][1]}L{p[1][0]} {p[1][1]}L{p[2][0]} {p[2][1]}z" fill="{TURF}" stroke="{INK}" stroke-width="2"/>'
    dx, dz = E(0, c['dial_z'])
    s += f'<circle cx="{dx}" cy="{dz}" r="{c["dial_r"] * ES}" fill="#fffaf0" stroke="{GOLD}" stroke-width="4"/>'
    for k in range(12):
        ang = math.radians(k * 30)
        s += f'<circle cx="{dx + math.sin(ang) * c["dial_r"] * ES * 0.8:.1f}" cy="{dz - math.cos(ang) * c["dial_r"] * ES * 0.8:.1f}" r="2.5" fill="{INK}"/>'
    s += f'<path d="M{dx} {dz}l{-0.5 * ES:.1f} {-0.55 * ES:.1f}M{dx} {dz}l{0.25 * ES:.1f} {-0.95 * ES:.1f}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    bx, bz = E(D.BURROW['x'], D.BURROW['z'])
    s += f'<ellipse cx="{bx}" cy="{bz}" rx="{0.7 * ES}" ry="{0.55 * ES}" fill="#23232a"/><text x="{bx - 24}" y="{bz + 26}" font-size="13" text-anchor="end" fill="{INK}" font-weight="600">puffin burrow</text>'
    s += f'<rect x="{E(-24, 0)[0]}" y="{E(0, 0)[1]}" width="{48 * ES}" height="{1.8 * ES}" fill="{SAND}"/>'
    for b_ in D.BAYS:
        x, z = E(b_['x'] - b_['w'] / 2, b_['h'])
        s += f'<rect x="{x:.1f}" y="{z:.1f}" width="{b_["w"] * ES:.1f}" height="{b_["h"] * ES:.1f}" fill="#4a3a2a" stroke="{INK}" stroke-width="1.6"/>'
        s += f'<rect x="{x + 5:.1f}" y="{z + 12:.1f}" width="{b_["w"] * ES - 10:.1f}" height="{b_["h"] * ES - 12:.1f}" fill="{RED}" opacity="0.75"/>'
        s += f'<text x="{x + b_["w"] * ES / 2:.1f}" y="{E(0, -0.6)[1]:.1f}" font-size="13" text-anchor="middle" fill="#fff" font-weight="700">{b_["n"]}</text>'
    ax, az = E(-5.4, c['dial_z'] + c['dial_r'])
    _, az2 = E(0, c['dial_z'] - c['dial_r'])
    s += f'<path d="M{ax} {az}V{az2}" stroke="#c0392b" stroke-width="2"/><text x="{ax - 8}" y="{(az + az2) / 2}" font-size="14" text-anchor="end" fill="#c0392b">dial 3.0 m = {D.dial_fraction() * 100:.1f} % of frame height</text>'
    s += '</svg>'
    return s


def form(focus='Houses'):
    rows = [(name, val, name == focus) for name, val in (('Window lights', 'On'), ('Camera motion', 'Journey'), ('Houses', '13'),
                                                         ('Seasonal events', 'On'), ('Numerals', 'Runes'))]
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#202a31"/>'
    s += f'<rect x="120" y="60" width="1200" height="780" fill="#152d27"/><text x="160" y="120" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += '<rect x="150" y="165" width="270" height="52" fill="#203b33"/><text x="170" y="200" font-size="24" fill="#efeee4">Yule Lads’ Cove</text><text x="170" y="265" font-size="24" fill="#efeee4">Display</text><text x="170" y="340" font-size="24" fill="#6f7d74">↺  Defaults</text>'
    for i, (name, val, focused) in enumerate(rows):
        y = 165 + i * 72
        if focused:
            s += f'<rect x="450" y="{y}" width="840" height="58" fill="#4a7f52"/>'
        if name == 'Houses':
            s += f'<text x="475" y="{y + 38}" font-size="26" fill="#efeee4">Houses: ◀ {val} ▶</text>'
            s += f'<rect x="900" y="{y + 20}" width="360" height="10" fill="#2b4a3f"/><rect x="900" y="{y + 20}" width="{360 * 13 / 24:.0f}" height="10" fill="#d9e9d0"/>'
        elif name == 'Numerals':                         # radio buttons: Runes (default) | Roman | Arabic
            s += f'<text x="475" y="{y + 38}" font-size="26" fill="#efeee4">Numerals:</text>'
            for j, opt in enumerate(('Runes ᛟ ᚠ ᚢ', 'Roman XXIV I II', 'Arabic 00 01 02')):
                x = 640 + j * 215
                s += f'<circle cx="{x}" cy="{y + 29}" r="10" fill="none" stroke="#efeee4" stroke-width="2"/>'
                if j == 0:
                    s += f'<circle cx="{x}" cy="{y + 29}" r="5" fill="#efeee4"/>'
                s += f'<text x="{x + 18}" y="{y + 38}" font-size="22" fill="#efeee4">{opt}</text>'
        else:
            s += f'<text x="475" y="{y + 38}" font-size="26" fill="#efeee4">{name}: {val}</text>'
    help_ = {'Houses': ['Houses (0 to 24): the turf houses on the hillside, shown live.',
                        'The thirteen Yule Lad bays, the clock and the puffin never change.'],
             'Numerals': ['Numerals: the hour labels on the dial, shown live.',
                          'Runes: the 24 runes of the old futhark in order; Roman and Arabic: 24-hour numerals.']}[focus]
    for k, line in enumerate(help_ + ['Sound appears only once the level has sound.', 'Show framerate is on the global sheet.']):
        s += f'<text x="475" y="{560 + k * 32}" font-size="20" fill="#a9b3aa">{line}</text>'
    s += '<text x="160" y="800" font-size="16" fill="#8aa097">Replica of the level’s own Level Settings form; the TV (hold OK for one second) and the phone open the same form. Mockup, not an engine capture.</text></svg>'
    return s


PAGES = [('layout', 'Yule Lads’ Cove: overhead plan', plan()), ('elevation', 'Yule Lads’ Cove: front elevation', elevation()),
         ('houses', 'Yule Lads’ Cove: Houses slider', houses_panel()), ('settings', 'Yule Lads’ Cove: Level Settings', form()),
         ('settings-numerals', 'Yule Lads’ Cove: Level Settings, Numerals', form('Numerals'))]

if __name__ == '__main__':
    for name, title, svg in PAGES:
        (OUT / f'{name}.html').write_text(page(title, svg))
        print(name)
