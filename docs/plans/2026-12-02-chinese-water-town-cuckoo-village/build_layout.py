"""Draw the Lantern Bridge layout drawings from layout_data.py: the overhead plan (layout.html) and the front elevation
(elevation.html), self-contained 1440 x 900 pages; render_pngs.sh makes the PNGs.

    python3 build_layout.py && ./render_pngs.sh
"""
import math
from pathlib import Path

import layout_data as D

OUT = Path(__file__).resolve().parent
W, H = 1440, 900
INK, PAPER, WATER, STONE, ROOF, WALL = '#2b2a33', '#f4f0e6', '#9cc3d6', '#d9d2c3', '#3b3f4a', '#fbfaf6'
RED, GOLD, JADE = '#b8322a', '#d9a63a', '#3f7a64'


def page(title, svg):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>'
            f'*{{box-sizing:border-box}}body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{PAPER};'
            f'font:16px/1.4 system-ui,sans-serif}}svg{{display:block}}</style></head><body>{svg}</body></html>')


# ---------------------------------------------------------------- overhead plan
S = 19.0                       # px per metre
OX, OY = 640, 490              # world (0, 0) on the page; +Y (away from the front camera) goes up the page


def P(x, y):
    return OX + x * S, OY - y * S


def rect(x0, y0, x1, y1, fill, stroke=INK, sw=1.5, extra=''):
    a, b = P(x0, y1)
    return f'<rect x="{a:.1f}" y="{b:.1f}" width="{(x1 - x0) * S:.1f}" height="{(y1 - y0) * S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def label(x, y, text, size=13, anchor='middle', fill=INK, weight=400):
    a, b = P(x, y)
    return f'<text x="{a:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}">{text}</text>'


def plan():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    s += f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="40" y="46" font-size="26" font-weight="600" fill="{INK}">Lantern Bridge: overhead plan (48 × 34 m)</text>'
    s += f'<text x="40" y="72" font-size="15" fill="#6a6670">Front camera at the bottom; north is away from it. Grid 2 m. Grey-box tunes every number.</text>'
    fx0, fy0, fx1, fy1 = D.FOOTPRINT
    s += rect(fx0, fy0, fx1, fy1, '#ece6d6')
    for gx in range(int(fx0), int(fx1) + 1, 2):
        a, b = P(gx, fy0); c, d = P(gx, fy1)
        s += f'<path d="M{a:.1f} {b:.1f}V{d:.1f}" stroke="#ddd5c2" stroke-width="0.7"/>'
    for gy in range(int(fy0), int(fy1) + 1, 2):
        a, b = P(fx0, gy); c, d = P(fx1, gy)
        s += f'<path d="M{a:.1f} {b:.1f}H{c:.1f}" stroke="#ddd5c2" stroke-width="0.7"/>'
    # water
    s += rect(fx0, D.CANAL['y0'], fx1, D.CANAL['y1'], WATER)
    s += rect(*D.BASIN, WATER, stroke='none')
    s += rect(*D.BASIN, 'none')
    s += label(-4, -9.4, 'canal and boat route', 15, fill='#2d5b73')
    s += rect(*D.NEAR_BANK, STONE)
    s += label(0, -14.5, 'near bank walk', 13, fill='#6a6670')
    # square
    s += rect(*D.SQUARE, '#e6dcc6', sw=2)
    s += label(0, -5.0, 'waterfront performance square', 14, weight=600)
    # houses
    for (cx, cy, w, d, h) in D.HOUSES:
        s += rect(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, WALL)
        a, b = P(cx - w / 2, cy); c, _ = P(cx + w / 2, cy)
        s += f'<path d="M{a:.1f} {b:.1f}H{c:.1f}" stroke="{ROOF}" stroke-width="3"/>'
    # clock gable and bays
    c = D.CLOCK
    s += rect(c['x'] - c['w'] / 2, c['y'] - c['d'] / 2, c['x'] + c['w'] / 2, c['y'] + c['d'] / 2, '#f7f1e2', sw=2.5)
    a, b = P(c['x'], c['y'])
    s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{c["dial_r"] * S:.1f}" fill="#fffaf0" stroke="{GOLD}" stroke-width="3"/>'
    s += label(c['x'], c['y'] + 3.1, 'clock gable (dial faces the square)', 13, weight=600)
    colours = {'lion_left': RED, 'lion_right': RED, 'pearl': GOLD, 'dragon': JADE, 'drummer': '#5b4a8a'}
    for bay in D.BAYS:
        x0, x1 = bay['x'] - bay['w'] / 2, bay['x'] + bay['w'] / 2
        s += rect(x0, D.BAY_Y - 1.0, x1, D.BAY_Y, colours[bay['unit']], extra='opacity="0.85"')
        s += label(bay['x'], D.BAY_Y - 1.9, bay['label'], 12)
    # carp hatch
    h = D.CARP_HATCH
    s += rect(h['x'] - h['w'] / 2, h['y'] - h['d'] / 2, h['x'] + h['w'] / 2, h['y'] + h['d'] / 2, '#6fa9c4', sw=2.5)
    s += label(h['x'] + 2.6, h['y'] - 0.2, 'carp hatch', 13, anchor='start', fill='#9a5b10', weight=600)
    # show marks
    pts = ' '.join(f'{P(x, y)[0]:.1f},{P(x, y)[1]:.1f}' for x, y in D.DRAGON_PATH)
    s += f'<polyline points="{pts}" fill="none" stroke="{JADE}" stroke-width="3" stroke-dasharray="8 5"/>'
    s += label(-2.5, 3.5, 'dragon S-path, led by the pearl', 12, fill=JADE)
    for (x, y) in D.LION_MARKS:
        a, b = P(x, y)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="9" fill="none" stroke="{RED}" stroke-width="3"/>'
    a, b = P(*D.DRUMMER_MARK)
    s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="7" fill="none" stroke="#5b4a8a" stroke-width="3"/>'
    # bridge, willow, landing
    br = D.BRIDGE
    s += rect(br['x'] - br['w'] / 2, br['y0'], br['x'] + br['w'] / 2, br['y1'], '#c9c0ad', sw=2)
    s += label(br['x'], br['y0'] - 1.0, 'arched stone bridge', 13, weight=600)
    a, b = P(*D.WILLOW)
    s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{2.4 * S:.1f}" fill="#9cc58a" stroke="{INK}" stroke-width="1" opacity="0.85"/>'
    s += label(D.WILLOW[0], D.WILLOW[1] - 0.3, 'willow', 12)
    s += rect(D.LANDING[0] - 1.5, D.LANDING[1] - 1, D.LANDING[0] + 1.5, D.LANDING[1] + 1, '#a68a64')
    s += label(D.LANDING[0], D.LANDING[1] - 2.0, 'boat landing', 12)
    # camera: Journey route and the front view cone
    route = [p for _, p in D.JOURNEY] + [D.JOURNEY[0][1]]
    pts = ' '.join(f'{P(x, y)[0]:.1f},{P(x, y)[1]:.1f}' for x, y, _ in route)
    s += f'<polyline points="{pts}" fill="none" stroke="#c0392b" stroke-width="2" opacity="0.55"/>'
    for name, (x, y, z) in D.JOURNEY:
        a, b = P(x, y)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="#c0392b"/><text x="{a + 8:.1f}" y="{b - 6:.1f}" font-size="12" fill="#c0392b">{name} · z {z:g}</text>'
    ex, ey, _ = D.FRONT_EYE
    half = math.radians(91.5 / 2)
    a, b = P(ex, ey)
    for sgn in (-1, 1):
        reach = D.FOOTPRINT[3] - ey
        c_, d_ = P(ex + sgn * min(reach * math.tan(half), 24.0), ey + min(reach, 24.0 / math.tan(half)))
        s += f'<path d="M{a:.1f} {b:.1f}L{c_:.1f} {d_:.1f}" stroke="#c0392b" stroke-width="1.2" stroke-dasharray="4 4"/>'
    s += f'<text x="{a + 12:.1f}" y="{b + 40:.1f}" font-size="13" fill="#c0392b">front camera (Still; held before every show): 91.5° across</text>'
    # legend
    lx, ly = 1120, 120
    s += f'<g font-size="13" fill="{INK}"><rect x="{lx}" y="{ly}" width="300" height="160" fill="#fffdf7" stroke="{INK}"/>'
    rows = [(RED, 'lions (two-person costumes)'), (GOLD, 'pearl bearer'), (JADE, 'dragon team (head + 4 poles)'),
            ('#5b4a8a', 'drummer'), ('#6fa9c4', 'carp hatch (hour animal)'), ('#c0392b', 'camera Journey keyframes')]
    for k, (col, txt) in enumerate(rows):
        s += f'<rect x="{lx + 14}" y="{ly + 14 + k * 23}" width="16" height="14" fill="{col}"/><text x="{lx + 40}" y="{ly + 26 + k * 23}">{txt}</text>'
    s += '</g></svg>'
    return s


# ---------------------------------------------------------------- front elevation
ES = 34.0
EOX, EOY = 720, 760


def E(x, z):
    return EOX + x * ES, EOY - z * ES


def elevation():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    s += f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="40" y="46" font-size="26" font-weight="600" fill="{INK}">Lantern Bridge: front elevation of the square (looking north)</text>'
    s += f'<text x="40" y="72" font-size="15" fill="#6a6670">Bays between shows, the dragon below the dial, the carp hatch in front right. 1 m = {ES:g} px.</text>'
    a, b = E(-12, 0); c, d = E(12, 0)
    s += f'<path d="M{a} {b}H{c}" stroke="{INK}" stroke-width="2"/>'
    c_ = D.CLOCK
    x0, x1 = c_['x'] - c_['w'] / 2, c_['x'] + c_['w'] / 2
    a, b = E(x0, c_['h'])
    s += f'<rect x="{a}" y="{b}" width="{c_["w"] * ES}" height="{c_["h"] * ES}" fill="#f7f1e2" stroke="{INK}" stroke-width="2"/>'
    # roof with upturned eaves
    p0, p1, p2, p3 = E(x0 - 1.2, c_['h'] + 0.4), E(0, c_['h'] + 2.4), E(x1 + 1.2, c_['h'] + 0.4), E(0, c_['h'])
    s += (f'<path d="M{p0[0]} {p0[1]}Q{E(x0 - 0.2, c_["h"] + 0.1)[0]} {E(x0, c_["h"] + 0.2)[1]} {E(x0 + 1, c_["h"] + 0.9)[0]} {E(0, c_["h"] + 0.9)[1]}'
          f'L{p1[0]} {p1[1]}L{E(x1 - 1, c_["h"] + 0.9)[0]} {E(0, c_["h"] + 0.9)[1]}Q{E(x1 + 0.2, c_["h"] + 0.1)[0]} {E(0, c_["h"] + 0.2)[1]} {p2[0]} {p2[1]}z" fill="{ROOF}"/>')
    a, b = E(0, c_['dial_z'])
    s += f'<circle cx="{a}" cy="{b}" r="{c_["dial_r"] * ES}" fill="#fffaf0" stroke="{GOLD}" stroke-width="4"/>'
    for k in range(12):
        ang = math.radians(k * 30)
        s += f'<circle cx="{a + math.sin(ang) * c_["dial_r"] * ES * 0.8:.1f}" cy="{b - math.cos(ang) * c_["dial_r"] * ES * 0.8:.1f}" r="3" fill="{INK}"/>'
    s += f'<path d="M{a} {b}l{-0.5 * ES:.1f} {-0.55 * ES:.1f}M{a} {b}l{0.25 * ES:.1f} {-0.95 * ES:.1f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    # side walls of the square's back
    for sx in (-1, 1):
        a, b = E(sx * 4 if sx > 0 else -11, 4.2)
        s += f'<rect x="{a}" y="{b}" width="{7 * ES}" height="{4.2 * ES}" fill="{WALL}" stroke="{INK}" stroke-width="1.5"/>'
    colours = {'lion_left': RED, 'lion_right': RED, 'pearl': GOLD, 'dragon': JADE, 'drummer': '#5b4a8a'}
    for bay in D.BAYS:
        a, b = E(bay['x'] - bay['w'] / 2, bay['h'])
        s += f'<rect x="{a}" y="{b}" width="{bay["w"] * ES}" height="{bay["h"] * ES}" fill="#5a4a3e" stroke="{INK}" stroke-width="1.5"/>'
        s += f'<rect x="{a + 6}" y="{b + 6}" width="{bay["w"] * ES - 12}" height="{bay["h"] * ES - 6}" fill="{colours[bay["unit"]]}" opacity="0.8"/>'
        lx, ly = E(bay['x'], -0.7)
        s += f'<text x="{lx}" y="{ly}" font-size="14" text-anchor="middle" fill="{INK}">{bay["label"]}</text>'
    # carp hatch in front
    h = D.CARP_HATCH
    a, b = E(h['x'] - h['w'] / 2, 0.35)
    s += f'<rect x="{a}" y="{b}" width="{h["w"] * ES}" height="{0.35 * ES}" fill="#6fa9c4" stroke="{INK}" stroke-width="1.5"/>'
    s += f'<path d="M{E(h["x"] - 0.8, 0.4)[0]} {E(0, 0.4)[1]}Q{E(h["x"], 2.6)[0]} {E(0, 2.6)[1]} {E(h["x"] + 0.8, 0.4)[0]} {E(0, 0.4)[1]}" fill="none" stroke="{GOLD}" stroke-width="3" stroke-dasharray="6 4"/>'
    s += f'<text x="{E(h["x"], 3.6)[0]}" y="{E(0, 3.6)[1]}" font-size="14" text-anchor="middle" fill="#9a5b10" font-weight="600">carp leap: one per hour count, 1.4 s apart</text>'
    # dimension: dial >= 10 % of picture height
    a, b = E(-6.6, c_['dial_z'] + c_['dial_r'])
    _, d = E(0, c_['dial_z'] - c_['dial_r'])
    s += f'<path d="M{a} {b}V{d}" stroke="#c0392b" stroke-width="2"/><text x="{a - 10}" y="{(b + d) / 2}" font-size="14" text-anchor="end" fill="#c0392b">dial 2.8 m = 13.7 % of frame height</text>'
    a, b = E(-11.5, 2.5)
    s += f'<path d="M{E(-11.2, 0)[0]} {E(0, 0)[1]}V{E(0, 2.4)[1]}" stroke="{JADE}" stroke-width="2"/><text x="{a}" y="{b - 20}" font-size="13" fill="{JADE}">dragon poles top out at 2.4 m: below the dial and the bays\' lintels</text>'
    s += '</svg>'
    return s


if __name__ == '__main__':
    (OUT / 'layout.html').write_text(page('Lantern Bridge: overhead plan', plan()))
    (OUT / 'elevation.html').write_text(page('Lantern Bridge: front elevation', elevation()))
    print('layout.html elevation.html')
