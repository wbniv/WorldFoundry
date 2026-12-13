"""Marigold Plaza plan drawings, from layout_data.py: overhead plan, front elevation by day and by night, the Houses order at
three counts, and two states of the Level Settings form replica. Self-contained 1440 x 900 pages
(docs/howto/cuckoo-clock-village.md, "Plan mockups"). concept.html is the concept page, copied, not built here.

    python3 layout_data.py && python3 build_mockups.py && ../../howto/cuckoo-clock-village/render_pngs.sh . \
        && python3 build_mockups.py --shrink

--shrink re-encodes any PNG over 512 KB (the concept page's screenshot) as a 224-colour PNG, to keep each file under the
mockup limit; the painting itself, concept-painting.png, was made the same way from the page's embedded JPEG.
"""
import sys
import math
from pathlib import Path

import layout_data as D

OUT = Path(__file__).resolve().parent
W, H = 1440, 900
INK, PAPER, MUTED = '#2b2530', '#f6f1e7', '#6a6070'
EARTH, HILL, PAVE, LAKE, TERRA, PLASTER, GOLD, MARIGOLD, MAGENTA, RED = (
    '#e3cf9f', '#b9a777', '#d9c7b0', '#7fb2c8', '#b5523b', '#efe2c8', '#d9a63a', '#f29a1d', '#c2337a', '#c0392b')
KIND_FILL = {'casa': '#e98a5f', 'casona': '#5fa9b8', 'tienda': '#d9b44a', 'patio': '#9a6fb0'}
KIND_NAME = {'casa': 'casa: one-storey plaster house', 'casona': 'casona: two storeys, balcony',
             'tienda': 'tienda: shop with its own portal', 'patio': 'patio house: courtyard'}
HALO = 'paint-order="stroke" stroke="#fffdf7" stroke-width="3.5" stroke-linejoin="round"'
ROMAN = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def page(title, svg):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>*{{box-sizing:border-box}}'
            f'body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{PAPER};font:16px/1.4 system-ui,sans-serif}}svg{{display:block}}'
            f'</style></head><body>{svg}</body></html>')


# ---------------------------------------------------------------- overhead plan
S, OX, OY = 18.0, 590, 492


def P(x, y, ox=OX, oy=OY, s=S):
    return ox + x * s, oy - y * s


def rect(x0, y0, x1, y1, fill, ox=OX, oy=OY, s=S, stroke='none', sw=1.0, extra=''):
    a, b = P(x0, y1, ox, oy, s)
    return (f'<rect x="{a:.1f}" y="{b:.1f}" width="{(x1 - x0) * s:.1f}" height="{(y1 - y0) * s:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def house_svg(i, hs, ox=OX, oy=OY, s=S, numbers=True, dim=False):
    cx, cy, w, d, h, rot, kind = hs
    x, y = P(cx, cy, ox, oy, s)
    g = f'<g transform="translate({x:.1f} {y:.1f}) rotate({-rot})" opacity="{0.28 if dim else 1}">'
    g += f'<rect x="{-w * s / 2:.1f}" y="{-d * s / 2:.1f}" width="{w * s:.1f}" height="{d * s:.1f}" fill="{KIND_FILL[kind]}" stroke="{INK}" stroke-width="1.1"/>'
    g += f'<rect x="{-w * s / 2:.1f}" y="{-d * s / 2:.1f}" width="{w * s:.1f}" height="{d * s * 0.42:.1f}" fill="{TERRA}" opacity="0.55"/>'  # tile roof, ridge to the back
    if kind == 'patio':
        g += f'<rect x="{-w * s / 5:.1f}" y="{-d * s / 6:.1f}" width="{w * s / 2.5:.1f}" height="{d * s / 2.6:.1f}" fill="#a7c58a" stroke="{INK}" stroke-width="0.6"/>'
    elif kind == 'tienda':
        g += f'<rect x="{-w * s / 2:.1f}" y="{d * s / 2 - 4:.1f}" width="{w * s:.1f}" height="4" fill="{INK}" opacity="0.6"/>'
    g += '</g>'
    if numbers:
        g += (f'<text x="{x:.1f}" y="{y + 4:.1f}" font-size="{max(9, 12 * s / S):.0f}" text-anchor="middle" fill="#fff" '
              f'font-weight="700" stroke="{INK}" stroke-width="0.5">{i}</text>')
    return g


def terrain(ox=OX, oy=OY, s=S, detail=True):
    fx0, fy0, fx1, fy1 = D.FOOTPRINT
    t = rect(fx0, fy0, fx1, fy1, EARTH, ox, oy, s, stroke=INK, sw=1.2)
    for k in range(int(fx1 - D.HILL_X0)):                              # the east hillside, darker as it climbs
        x0 = D.HILL_X0 + k
        t += rect(x0, fy0, min(x0 + 1, fx1), fy1, HILL, ox, oy, s, extra=f'opacity="{0.15 + 0.09 * k:.2f}"')
        if detail and k % 2 == 1:
            a, b = P(x0, fy0, ox, oy, s)
            t += f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{a:.1f}" y2="{P(0, fy1, ox, oy, s)[1]:.1f}" stroke="#8a7a52" stroke-width="0.6" stroke-dasharray="3 3"/>'
    t += rect(*D.LAKE, LAKE, ox, oy, s)
    a, b = P(D.DOCK['x'] - D.DOCK['w'] / 2, D.DOCK['y1'], ox, oy, s)
    t += f'<rect x="{a:.1f}" y="{b:.1f}" width="{D.DOCK["w"] * s:.1f}" height="{(D.DOCK["y1"] - D.DOCK["y0"]) * s:.1f}" fill="#8b6a48" stroke="{INK}" stroke-width="0.8"/>'
    t += rect(*D.PLAZA, PAVE, ox, oy, s, stroke='#9d8b72', sw=1.0)
    for q in D.PORTALS:                                                # the square's portales: a roof strip and piers every 2 m
        back = -2.2 if q['side'] == 'west' else 2.2
        t += rect(min(q['x'], q['x'] + back), q['y0'], max(q['x'], q['x'] + back), q['y1'], '#c9b8a0', ox, oy, s, extra='opacity="0.75"')
        y = q['y0'] + 0.4
        while y < q['y1']:
            t += rect(q['x'] - 0.25, y - 0.25, q['x'] + 0.25, y + 0.25, '#7d6a55', ox, oy, s)
            y += 2.0
    pts = ' '.join('%.1f,%.1f' % P(x, y, ox, oy, s) for x, y in D.STAIR)
    t += f'<polyline points="{pts}" fill="none" stroke="#a08f78" stroke-width="{1.6 * s:.1f}" stroke-linejoin="round" stroke-linecap="round"/>'
    if detail:
        for (x0, y0), (x1, y1) in zip(D.STAIR, D.STAIR[1:]):           # candles along the stair
            for f in (0.25, 0.75):
                for side in (-1, 1):
                    cx, cy = P(x0 + (x1 - x0) * f + side * 0.95, y0 + (y1 - y0) * f, ox, oy, s)
                    t += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.2" fill="{GOLD}"/>'
    mx, my = P(D.MIRADOR['x'], D.MIRADOR['y'], ox, oy, s)
    t += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{D.MIRADOR["r"] * s:.1f}" fill="#efe2c8" stroke="{INK}" stroke-width="1.2"/>'
    c = D.CLOCK
    x0, y0, x1, y1 = D.clock_rect()
    t += rect(x0, c['face_y'], x1, y1, TERRA, ox, oy, s, stroke=INK, sw=2.0)
    t += rect(x0 + 0.3, c['portal_y0'], x1 - 0.3, c['face_y'], PLASTER, ox, oy, s, stroke=INK, sw=1.2)   # the portal
    for b in D.BAYS:
        t += rect(b['x'] - b['w'] / 2, b['y'] - 0.5, b['x'] + b['w'] / 2, b['y'] + 0.7, '#5a3b2e', ox, oy, s, stroke=INK, sw=0.8)
        if detail:
            bx, by = P(b['x'], b['y'] - 0.05, ox, oy, s)
            t += f'<text x="{bx:.1f}" y="{by + 4:.1f}" font-size="11" text-anchor="middle" fill="#fff" font-weight="700">{b["n"]}</text>'
    t += rect(-0.8, c['portal_y0'], 0.8, c['face_y'], '#7a5a3a', ox, oy, s)                                # the door
    dx, dy = P(0, c['face_y'], ox, oy, s)
    t += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{max(4, c["dial_r"] * s * 0.55):.1f}" fill="#fffaf0" stroke="{GOLD}" stroke-width="2.5"/>'
    fx, fy = P(D.FOUNTAIN['x'], D.FOUNTAIN['y'], ox, oy, s)
    t += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{D.FOUNTAIN["r"] * s:.1f}" fill="{LAKE}" stroke="{INK}" stroke-width="1.4"/>'
    t += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{0.45 * s:.1f}" fill="#d8e9f0" stroke="{INK}" stroke-width="0.8"/>'
    for (x, y) in D.OFRENDAS:
        t += rect(x - 1.1, y - 0.6, x + 1.1, y + 0.6, MARIGOLD, ox, oy, s, stroke=INK, sw=0.8, extra='stroke-dasharray="3 2" opacity="0.85"')
    t += island_svg(ox, oy, s, detail)
    return t


def canoe_svg(bx, by, hd, ox=OX, oy=OY, s=S):
    x, y = P(bx, by, ox, oy, s)
    L_, W_ = D.CANOE['l'] * s, D.CANOE['w'] * s
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({-hd})"><path d="M{-L_ / 2:.1f} 0Q{-L_ / 4:.1f} {-W_ / 2:.1f} 0 {-W_ / 2:.1f}'
            f'Q{L_ / 4:.1f} {-W_ / 2:.1f} {L_ / 2:.1f} 0Q{L_ / 4:.1f} {W_ / 2:.1f} 0 {W_ / 2:.1f}Q{-L_ / 4:.1f} {W_ / 2:.1f} {-L_ / 2:.1f} 0z" '
            f'fill="#8b6a48" stroke="{INK}" stroke-width="0.7"/></g>')


def island_svg(ox=OX, oy=OY, s=S, detail=True):
    """Version A's island landmark in the lake (layout_data.ISLAND): the mound, its three houses, its landing, candles, canoes."""
    I = D.ISLAND
    x, y = P(I['x'], I['y'], ox, oy, s)
    t = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{I["r"] * s:.1f}" fill="{EARTH}" stroke="#22566e" stroke-width="1.2"/>'
    t += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{I["r"] * 0.72 * s:.1f}" fill="#d6c08c" stroke="#9d8b72" stroke-width="0.6" stroke-dasharray="2 2"/>'
    ja = math.radians(I['jetty']['angle'])
    a_, b_ = P(I['x'] + I['r'] * 0.9 * math.cos(ja), I['y'] + I['r'] * 0.9 * math.sin(ja), ox, oy, s)
    c_, d_ = P(I['x'] + (I['r'] + I['jetty']['len']) * math.cos(ja), I['y'] + (I['r'] + I['jetty']['len']) * math.sin(ja), ox, oy, s)
    t += f'<path d="M{a_:.1f} {b_:.1f}L{c_:.1f} {d_:.1f}" stroke="#8b6a48" stroke-width="{I["jetty"]["w"] * s:.1f}"/>'
    for k, hs in enumerate(D.ISLAND_HOUSES, 1):
        t += house_svg(f'I{k}' if detail else '', hs, ox, oy, s, numbers=detail)
    for bx, by, hd in D.BOATS:
        t += canoe_svg(bx, by, hd, ox, oy, s)
    if detail:
        for cx, cy in D.ISLAND_CANDLES:
            a_, b_ = P(cx, cy, ox, oy, s)
            t += f'<circle cx="{a_:.1f}" cy="{b_:.1f}" r="1.8" fill="{GOLD}"/>'
    return t


KF_LABEL = {'back lane': (-6, 40, 'end'), 'behind the clock': (0, -10, 'middle'), 'clock house east': (8, -8, 'start'),
            'portal corner': (-8, 16, 'end'), 'market street': (-8, -8, 'end'), 'east lane': (8, 4, 'start'),
            'square east': (-8, -8, 'end'), 'portal end': (-6, 18, 'end'), 'hill lane': (-8, -8, 'end'),
            'hill turn': (-8, 4, 'end'), 'lookout': (10, 4, 'start'), 'fountain corner': (8, 16, 'start')}


def plan():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="36" y="44" font-size="26" font-weight="600" fill="{INK}">Marigold Plaza (version A): overhead plan (50 × 40 m), default {D.DEFAULT_HOUSES} houses</text>'
    s += (f'<text x="36" y="70" font-size="15" fill="{MUTED}">Front camera at the bottom. Four numbered bays in the clock house’s portal; '
          f'the promenade loop; {len(D.HOUSES)} house sites, the first {D.DEFAULT_HOUSES} solid; the island landmark (I1 to I3) in the lake. From layout_data.py, not an engine capture.</text>')
    s += terrain()
    for k, hs in enumerate(D.HOUSES, 1):
        s += house_svg(k, hs, dim=k > D.DEFAULT_HOUSES)
    pts = ' '.join('%.1f,%.1f' % P(x, y) for x, y in D.LOOP + [D.LOOP[0]])
    s += f'<polyline points="{pts}" fill="none" stroke="{MAGENTA}" stroke-width="2" stroke-dasharray="6 4"/>'
    for (x, y) in D.MARKS:
        a, b = P(x, y)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5.5" fill="#fff" stroke="{RED}" stroke-width="2.4"/>'
    a, b = P(0, D.LOOP_C[1] - D.LOOP_RY - 0.9)
    s += f'<text x="{a:.1f}" y="{b + 6:.1f}" font-size="13" text-anchor="middle" fill="{MAGENTA}" font-weight="600">promenade loop: one lap on the hour</text>'
    a, b = P(*D.MARKS[-1])
    s += f'<text x="{a + 10:.1f}" y="{b + 4:.1f}" font-size="12" text-anchor="start" fill="{RED}" font-weight="600">4 marks</text>'
    labels = [((-19.3, -6.6), 'lake', '#22566e', 'middle'), ((-15.6, -15.6), 'dock', INK, 'middle'),
              ((-20.7, -16.6), 'island landmark: 3 houses, 20 candles', '#22566e', 'middle'),
              ((10.4, -5.6), 'fountain', '#22566e', 'middle'), ((-10.7, -6.6), 'ofrendas (seasonal)', '#9a5a00', 'middle'),
              ((-13.4, 7.3), 'west portal', INK, 'middle'), ((13.4, 5.7), 'east portal', INK, 'middle'), ((23.2, -9.5), 'lookout', INK, 'middle'),
              ((19.2, -13.0), 'candle stair', '#8a5a00', 'middle'), ((0.0, 9.0), 'clock house', '#fff', 'middle'),
              ((24.6, 20.6), 'east hillside: 1.2 m rise per m from x = 18', '#5a4a22', 'end')]
    for (x, y), txt, col, anchor in labels:
        a, b = P(x, y)
        halo = HALO if col != '#fff' else ''
        s += f'<text x="{a:.1f}" y="{b:.1f}" font-size="12.5" text-anchor="{anchor}" fill="{col}" font-weight="600"{halo}>{txt}</text>'
    route = [p for _, p in D.JOURNEY] + [D.JOURNEY[0][1]]
    pts = ' '.join('%.1f,%.1f' % P(x, y) for x, y, _ in route)
    s += f'<polyline points="{pts}" fill="none" stroke="#1f6f8b" stroke-width="2.2" opacity="0.7"/>'
    for name, (x, y, z) in D.JOURNEY:
        a, b = P(x, y)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="#1f6f8b"/>'
        dx, dy, anc = KF_LABEL.get(name, (8, -7, 'start'))
        if name != 'front':
            s += f'<text x="{a + dx:.1f}" y="{b + dy:.1f}" font-size="12" text-anchor="{anc}" fill="#1f6f8b" font-weight="600" {HALO}>{name} · z {z:g}</text>'
    ex, ey, _ = D.FRONT_EYE
    a, b = P(ex, ey)
    for sg in (-1, 1):
        c_, d_ = P(sg * 2.8, D.CLOCK['face_y'])
        s += f'<path d="M{a:.1f} {b:.1f}L{c_:.1f} {d_:.1f}" stroke="{RED}" stroke-width="1" stroke-dasharray="3 3"/>'
    s += f'<text x="{a + 12:.1f}" y="{b + 18:.1f}" font-size="13" fill="{RED}" font-weight="600">front camera: Still, and held before every show (dial {D.dial_fraction() * 100:.1f} % of frame height)</text>'
    lx, ly = 1086, 104
    items = [(KIND_FILL[k], KIND_NAME[k]) for k in ('casa', 'casona', 'tienda', 'patio')] + [
        ('#5a3b2e', 'resting bay 1–4 in the portal'), ('#fff', 'performer mark'), (MAGENTA, 'promenade loop'),
        (MARIGOLD, 'ofrenda table (Seasonal events)'), (GOLD, 'candle'), ('#1f6f8b', 'Journey keyframe and route')]
    s += f'<g font-size="13" fill="{INK}"><rect x="{lx}" y="{ly}" width="328" height="{len(items) * 26 + 64}" fill="#fffdf7" stroke="{INK}"/>'
    for k, (col, txt) in enumerate(items):
        s += f'<rect x="{lx + 14}" y="{ly + 14 + k * 26}" width="16" height="14" fill="{col}" stroke="{INK}" stroke-width="0.6"/><text x="{lx + 40}" y="{ly + 26 + k * 26}">{txt}</text>'
    s += (f'<text x="{lx + 14}" y="{ly + len(items) * 26 + 30}" font-size="12" fill="{MUTED}">Faded houses appear as the Houses slider rises.</text>'
          f'<text x="{lx + 14}" y="{ly + len(items) * 26 + 48}" font-size="12" fill="{MUTED}">Roof shading marks each house’s back.</text></g>')
    perf = [f'{b["n"]} {b["who"]}' for b in D.BAYS]
    s += f'<g font-size="13" fill="{INK}"><text x="{lx}" y="{ly + len(items) * 26 + 104}" font-weight="600">Bays (left to right)</text>'
    for k, t in enumerate(perf):
        s += f'<text x="{lx}" y="{ly + len(items) * 26 + 126 + k * 20}">{t}</text>'
    s += f'<text x="{lx}" y="{ly + len(items) * 26 + 216}" fill="{MUTED}" font-size="12">The central door is not a bay.</text></g></svg>'
    return s


def houses_panel():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="36" y="44" font-size="26" font-weight="600" fill="{INK}">The Houses slider: 12, {D.DEFAULT_HOUSES} and {len(D.HOUSES)} (the maximum), same fixed order</text>'
    s += (f'<text x="36" y="70" font-size="15" fill="{MUTED}">Raising the count adds the next numbered site and never moves a house already there. '
          f'The clock house, the four bays, the fountain and the show do not depend on it.</text>')
    sc = 8.6
    for k, n in enumerate((12, D.DEFAULT_HOUSES, len(D.HOUSES))):
        ox, oy = 250 + k * 470, 470
        vx, vy = ox - 25 * sc - 4, oy - 22 * sc - 4
        s += f'<svg x="{vx:.0f}" y="{vy:.0f}" width="{50 * sc + 8:.0f}" height="{40 * sc + 8:.0f}" viewBox="{vx:.0f} {vy:.0f} {50 * sc + 8:.0f} {40 * sc + 8:.0f}">'
        s += terrain(ox, oy, sc, detail=False)
        for i, hs in enumerate(D.HOUSES[:n], 1):
            s += house_svg(i, hs, ox, oy, sc)
        s += '</svg>'
        s += f'<text x="{ox:.0f}" y="{oy + 18 * sc + 54:.0f}" font-size="24" text-anchor="middle" fill="{INK}" font-weight="600">Houses: {n}{" (default)" if n == D.DEFAULT_HOUSES else " (maximum)" if n == len(D.HOUSES) else ""}</text>'
    s += (f'<text x="36" y="842" font-size="14" fill="{MUTED}">The first twelve frame the square in the front view (the two portal frontages are rows by design); later sites climb the hillside, fill the back streets and reach the corners.</text>'
          f'<text x="36" y="864" font-size="14" fill="{MUTED}">Everything but the frontages is scattered on terraces, each house turned to its own lane; none in front of the dial. Drawings from layout_data.py (checked: layout holds together).</text></svg>')
    return s


# ---------------------------------------------------------------- front elevation
ES, EOX, EOY = 33.0, 720, 812


def E(x, z):
    return EOX + x * ES, EOY - z * ES


def performer(b, night):
    """A simple silhouette for each performer, standing in its bay, about 2.6 m tall (the 1.5x figure scale the
    Icelandic village settled on, a proposal here)."""
    x, z = E(b['x'], 0)
    u = ES
    bone, suit = ('#fbf6ea', '#1d1a22')
    g = f'<g transform="translate({x:.1f} {z:.1f})">'
    if b['who'] == 'catrina dancer':
        g += f'<path d="M{-0.9 * u:.1f} 0L{0.9 * u:.1f} 0L{0.25 * u:.1f} {-1.4 * u:.1f}L{-0.25 * u:.1f} {-1.4 * u:.1f}z" fill="{MAGENTA}"/>'
        g += f'<rect x="{-0.22 * u:.1f}" y="{-2.0 * u:.1f}" width="{0.44 * u:.1f}" height="{0.62 * u:.1f}" fill="#7b2f8f"/>'
        g += f'<circle cx="0" cy="{-2.25 * u:.1f}" r="{0.24 * u:.1f}" fill="{bone}"/>'
        g += f'<ellipse cx="0" cy="{-2.5 * u:.1f}" rx="{0.62 * u:.1f}" ry="{0.13 * u:.1f}" fill="#7b2f8f"/>'
        for k in (-1, 0, 1):
            g += f'<circle cx="{k * 0.3 * u:.1f}" cy="{-2.6 * u:.1f}" r="{0.1 * u:.1f}" fill="{MARIGOLD}"/>'
        g += f'<path d="M{0.2 * u:.1f} {-1.8 * u:.1f}L{0.75 * u:.1f} {-2.3 * u:.1f}" stroke="{bone}" stroke-width="3" stroke-linecap="round"/>'
    else:
        g += f'<rect x="{-0.26 * u:.1f}" y="{-1.0 * u:.1f}" width="{0.2 * u:.1f}" height="{1.0 * u:.1f}" fill="{suit}"/>'
        g += f'<rect x="{0.06 * u:.1f}" y="{-1.0 * u:.1f}" width="{0.2 * u:.1f}" height="{1.0 * u:.1f}" fill="{suit}"/>'
        g += f'<rect x="{-0.3 * u:.1f}" y="{-1.95 * u:.1f}" width="{0.6 * u:.1f}" height="{0.98 * u:.1f}" fill="{suit}"/>'
        for k in range(4):
            g += f'<circle cx="{-0.27 * u:.1f}" cy="{(-0.2 - k * 0.22) * u:.1f}" r="1.3" fill="#c9c9d1"/><circle cx="{0.27 * u:.1f}" cy="{(-0.2 - k * 0.22) * u:.1f}" r="1.3" fill="#c9c9d1"/>'
        g += f'<circle cx="0" cy="{-2.2 * u:.1f}" r="{0.24 * u:.1f}" fill="{bone}"/>'
        g += f'<ellipse cx="0" cy="{-2.38 * u:.1f}" rx="{0.62 * u:.1f}" ry="{0.11 * u:.1f}" fill="{suit}"/><ellipse cx="0" cy="{-2.5 * u:.1f}" rx="{0.22 * u:.1f}" ry="{0.17 * u:.1f}" fill="{suit}"/>'
        if b['who'] == 'guitarist':
            g += f'<ellipse cx="{-0.05 * u:.1f}" cy="{-1.35 * u:.1f}" rx="{0.36 * u:.1f}" ry="{0.28 * u:.1f}" fill="#c58a3c" stroke="{INK}"/>'
            g += f'<path d="M{0.25 * u:.1f} {-1.5 * u:.1f}L{0.85 * u:.1f} {-1.95 * u:.1f}" stroke="#7a4a1c" stroke-width="4"/>'
        elif b['who'] == 'violinist':
            g += f'<ellipse cx="{0.3 * u:.1f}" cy="{-1.85 * u:.1f}" rx="{0.2 * u:.1f}" ry="{0.12 * u:.1f}" fill="#9a4b1e" stroke="{INK}"/>'
            g += f'<path d="M{-0.5 * u:.1f} {-1.5 * u:.1f}L{0.7 * u:.1f} {-2.05 * u:.1f}" stroke="#e8dcc0" stroke-width="2"/>'
        else:                                                                # trumpeter
            g += f'<path d="M{0.1 * u:.1f} {-2.1 * u:.1f}L{0.75 * u:.1f} {-2.0 * u:.1f}" stroke="{GOLD}" stroke-width="4"/>'
            g += f'<path d="M{0.75 * u:.1f} {-2.0 * u:.1f}l{0.18 * u:.1f} {-0.14 * u:.1f}v{0.28 * u:.1f}z" fill="{GOLD}"/>'
    g += '</g>'
    return g


def dial(night, hh=10, mm=8):
    c = D.CLOCK
    dx, dz = E(0, c['dial_z'])
    r = c['dial_r'] * ES
    face = '#fff1c4' if night else '#fffaf0'
    s = ''
    if night:
        s += f'<circle cx="{dx}" cy="{dz}" r="{r * 1.5:.1f}" fill="#ffd27a" opacity="0.28"/>'
    s += f'<circle cx="{dx}" cy="{dz}" r="{r + 7:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
    s += f'<circle cx="{dx}" cy="{dz}" r="{r:.1f}" fill="{face}" stroke="{INK}" stroke-width="1.5"/>'
    for k, n in enumerate(ROMAN):
        a = math.radians(k * 30)
        s += (f'<text x="{dx + math.sin(a) * r * 0.79:.1f}" y="{dz - math.cos(a) * r * 0.79 + 5 * ES / 33:.1f}" font-size="{14 * ES / 33:.3g}" font-family="Georgia,serif" '
              f'font-weight="700" text-anchor="middle" letter-spacing="-1" fill="{INK}">{n}</text>')
    ax, az = E(D.DAYNIGHT['x'], D.DAYNIGHT['z'])
    ar = D.DAYNIGHT['r'] * ES
    s += f'<circle cx="{ax:.1f}" cy="{az:.1f}" r="{ar:.1f}" fill="{"#1c2350" if night else "#8fc3e8"}" stroke="{INK}" stroke-width="1.2"/>'
    if night:
        s += f'<circle cx="{ax - 1:.1f}" cy="{az:.1f}" r="{ar * 0.55:.1f}" fill="#f4f0d6"/><circle cx="{ax + 2.5:.1f}" cy="{az - 1.5:.1f}" r="{ar * 0.5:.1f}" fill="#1c2350"/>'
    else:
        s += f'<circle cx="{ax - ar * 0.35:.1f}" cy="{az + 1:.1f}" r="{ar * 0.45:.1f}" fill="#ffcf3a"/>'
    ha = math.radians((hh % 12 + mm / 60) * 30)
    ma = math.radians(mm * 6)
    s += f'<path d="M{dx} {dz}L{dx + math.sin(ha) * r * 0.5:.1f} {dz - math.cos(ha) * r * 0.5:.1f}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    s += f'<path d="M{dx} {dz}L{dx + math.sin(ma) * r * 0.74:.1f} {dz - math.cos(ma) * r * 0.74:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<circle cx="{dx}" cy="{dz}" r="4" fill="{INK}"/>'
    return s


def elevation(night=False, animal='xolo', V=None):
    """The front elevation. V: None for version A, or version B's module (layout_data_island), which draws the island,
    the lake and the quay behind and below the same clock house, portal, performers, strings and fountain, at a smaller
    scale so the island's summit fits."""
    global ES, EOY
    keep = ES, EOY
    if V is not None:
        ES, EOY = 23.0, 796
    try:
        return _elevation(night, animal, V)
    finally:
        ES, EOY = keep


def _elevation(night, animal, V):
    c = D.CLOCK
    name = 'Marigold Plaza' if V is None else f'{B_NAME} (version B)'
    sky0, sky1 = ('#141a3c', '#3b2d63') if night else ('#8ec5e6', '#f3d9b0')
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky0}"/><stop offset="1" stop-color="{sky1}"/></linearGradient></defs>'
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    tcol = '#f2ead8' if night else INK
    when = 'at night (21:40)' if night else 'by day, at the hour (10:00:05)' + (', bird alternative' if animal == 'hummingbird' else '')
    s += f'<text x="36" y="44" font-size="26" font-weight="600" fill="{tcol}">{name}: front elevation {when}, looking north</text>'
    sub = ('Candle glow and window lights on; the dial face lit; the moon in the day-night aperture. Hatch closed between shows.' if night else
           ('The alternative hour bird: a hummingbird out of the same hatch' if animal == 'hummingbird' else 'The Xoloitzcuintli out of its hatch calling the hour') + '; the four performers in their bays; Roman numerals, sun in the aperture.')
    s += f'<text x="36" y="70" font-size="15" fill="{"#c9c1d8" if night else "#3f4a53"}">{sub} 1 m = {ES:g} px. Plan drawing, not an engine capture.</text>'
    if night:
        for k in range(40):
            sx, sy = (k * 263) % W, 90 + (k * 97) % 260
            s += f'<circle cx="{sx}" cy="{sy}" r="1.2" fill="#fff" opacity="0.7"/>'
    if V is not None:
        s += island_backdrop(V, night, tcol)
    # distant mountains, a low far ridge behind the village (the backdrop the hillside gave; Phase 1 tunes it) and the
    # east hillside rising at the right
    if V is None:
        s += f'<path d="M0 {E(0, 9)[1]}L{E(-22, 12)[0]} {E(0, 13.5)[1]}L{E(-12, 11)[0]} {E(0, 11)[1]}L{E(-2, 14.5)[0]} {E(0, 14.5)[1]}L{E(10, 12)[0]} {E(0, 12)[1]}L{E(20, 15)[0]} {E(0, 15)[1]}L{W} {E(0, 11)[1]}V{EOY}H0z" fill="{"#2b2c52" if night else "#8b93b0"}"/>'
    if V is None:
        s += f'<path d="M0 {E(0, 4.2)[1]}C{E(-14, 5.2)[0]} {E(0, 5.2)[1]} {E(4, 3.8)[0]} {E(0, 3.8)[1]} {E(25, 4.6)[0]} {E(0, 4.6)[1]}L{W} {E(0, 4.6)[1]}V{EOY}H0z" fill="{"#323d33" if night else "#b3bd8e"}" opacity="0.9"/>'
    if V is None:
        s += f'<path d="M{E(D.HILL_X0, 0)[0]:.1f} {E(0, 0)[1]:.1f}L{E(25, 0)[0]:.1f} {E(0, (25 - D.HILL_X0) * D.HILL_SLOPE)[1]:.1f}L{W} {E(0, (25 - D.HILL_X0) * D.HILL_SLOPE)[1]:.1f}V{EOY}H{E(D.HILL_X0, 0)[0]:.1f}z" fill="{"#3d4a3a" if night else "#9fae74"}"/>'
    # the candle stair and the lookout on the hillside (version B draws its own in island_backdrop)
    stair = [(x, D.ground_z(x, y)) for x, y in D.STAIR] if V is None else []
    s += '<polyline points="' + ' '.join('%.1f,%.1f' % E(x, z) for x, z in stair) + f'" fill="none" stroke="#c9b48e" stroke-width="7"/>'
    for x, z in stair:
        for dxs in (-0.9, 0.9):
            cx, cz = E(x + dxs, z + 0.4)
            s += f'<circle cx="{cx:.1f}" cy="{cz:.1f}" r="{3.4 if night else 2.2}" fill="{GOLD}" opacity="{1 if night else 0.8}"/>'
    if V is None:
        s += lookout_elev(D.MIRADOR['x'], D.ground_z(D.MIRADOR['x'], D.MIRADOR['y']), 'lookout', tcol)
    # houses of the default count, far ones first
    G = D if V is None else V
    for hs in sorted(G.HOUSES[:D.DEFAULT_HOUSES], key=lambda h: -h[1]):
        cx, cy, w, d_, h, rot, kind = hs
        if cy < D.CLOCK['portal_y0'] and abs(cx) < 14:
            continue
        zb = G.ground_z(cx, cy) - (0.6 if cy < 4 else 0)
        if V is not None:
            low = min(V.ground_z(x, y) for x, y in V.corners(hs))
            px0, pz0 = E(cx - w / 2, zb)
            s += f'<rect x="{px0:.1f}" y="{pz0:.1f}" width="{w * ES:.1f}" height="{(zb - low) * ES:.1f}" fill="#bfae94" stroke="{INK}" opacity="0.9"/>'
        x0, z0 = E(cx - w / 2, zb + h)
        fill = KIND_FILL[kind]
        s += f'<rect x="{x0:.1f}" y="{z0:.1f}" width="{w * ES:.1f}" height="{h * ES:.1f}" fill="{fill}" stroke="{INK}" opacity="{0.8 if night else 0.95}"/>'
        s += f'<path d="M{x0 - 4:.1f} {z0:.1f}h{w * ES + 8:.1f}l-10 -14h{-(w * ES - 12):.1f}z" fill="{TERRA}" stroke="{INK}"/>'
        for k in range(int(w // 1.4)):
            wx = x0 + 10 + k * 1.4 * ES
            if wx + 12 < x0 + w * ES:
                s += f'<rect x="{wx:.1f}" y="{z0 + 12:.1f}" width="12" height="18" fill="{"#ffd56b" if night else "#3c3a48"}"/>'
    # the clock house
    x0 = -c['w'] / 2
    bx, bz = E(x0, c['h'])
    s += f'<rect x="{bx:.1f}" y="{bz:.1f}" width="{c["w"] * ES:.1f}" height="{c["h"] * ES:.1f}" fill="{TERRA}" stroke="{INK}" stroke-width="2.4"/>'
    p = [E(x0 - 0.6, c['h']), E(0, c['h'] + 2.4), E(-x0 + 0.6, c['h'])]
    s += f'<path d="M{p[0][0]:.1f} {p[0][1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}L{p[2][0]:.1f} {p[2][1]:.1f}z" fill="#9a3f2c" stroke="{INK}" stroke-width="2"/>'
    for sx in (-5.4, 5.4):                                                   # lantern cupolas (no crosses)
        lx, lz = E(sx - 0.9, c['h'] + 2.2)
        s += f'<rect x="{lx:.1f}" y="{lz:.1f}" width="{1.8 * ES:.1f}" height="{2.2 * ES:.1f}" fill="{PLASTER}" stroke="{INK}" stroke-width="1.6"/>'
        ax, az = E(sx, c['h'] + 1.6)
        s += f'<path d="M{ax - 12:.1f} {E(0, c["h"] + 0.3)[1]:.1f}V{az:.1f}a12 12 0 0 1 24 0V{E(0, c["h"] + 0.3)[1]:.1f}z" fill="{"#ffd56b" if night else "#4a3a40"}"/>'
        dx_, dz_ = E(sx, c['h'] + 2.2)
        s += f'<path d="M{dx_ - 1.1 * ES:.1f} {dz_:.1f}Q{dx_:.1f} {dz_ - 1.6 * ES:.1f} {dx_ + 1.1 * ES:.1f} {dz_:.1f}z" fill="#9a3f2c" stroke="{INK}" stroke-width="1.6"/>'
        s += f'<circle cx="{dx_:.1f}" cy="{dz_ - 1.0 * ES:.1f}" r="5" fill="{GOLD}" stroke="{INK}"/>'
    # decorative painted bands (original motifs, not copied from the painting)
    for sx in (-4.2, 4.2):
        fx_, fz_ = E(sx, c['dial_z'])
        for k in range(5):
            a = math.radians(k * 72)
            s += f'<circle cx="{fx_ + math.sin(a) * 16:.1f}" cy="{fz_ + math.cos(a) * 16:.1f}" r="9" fill="{MAGENTA if k % 2 else MARIGOLD}" stroke="{INK}" stroke-width="0.8"/>'
        s += f'<circle cx="{fx_:.1f}" cy="{fz_:.1f}" r="7" fill="{GOLD}" stroke="{INK}"/>'
    # hatch
    hx, hz = E(D.HATCH['x'] - D.HATCH['w'] / 2, D.HATCH['z'] + D.HATCH['h'] / 2)
    hw, hh = D.HATCH['w'] * ES, D.HATCH['h'] * ES
    s += f'<rect x="{hx:.1f}" y="{hz:.1f}" width="{hw:.1f}" height="{hh:.1f}" rx="{hw / 2:.1f}" fill="#20161c" stroke="{INK}" stroke-width="2"/>'
    if night:
        s += f'<rect x="{hx:.1f}" y="{hz:.1f}" width="{hw / 2:.1f}" height="{hh:.1f}" fill="#d9a35a" stroke="{INK}"/><rect x="{hx + hw / 2:.1f}" y="{hz:.1f}" width="{hw / 2:.1f}" height="{hh:.1f}" fill="#d9a35a" stroke="{INK}"/>'
    else:
        s += f'<rect x="{hx - hw / 2 + 2:.1f}" y="{hz:.1f}" width="{hw / 2 - 2:.1f}" height="{hh:.1f}" fill="#d9a35a" stroke="{INK}"/><rect x="{hx + hw:.1f}" y="{hz:.1f}" width="{hw / 2 - 2:.1f}" height="{hh:.1f}" fill="#d9a35a" stroke="{INK}"/>'
        cx_, cz_ = E(0, D.HATCH['z'] - 0.1)
        if animal == 'hummingbird':
            s += (f'<g stroke="{INK}" stroke-width="1.2"><ellipse cx="{cx_ - 2:.1f}" cy="{cz_:.1f}" rx="13" ry="8" fill="#2f8a5a"/>'
                  f'<circle cx="{cx_ + 10:.1f}" cy="{cz_ - 5:.1f}" r="7" fill="#2f8a5a"/><path d="M{cx_ + 16:.1f} {cz_ - 6:.1f}l26 -3" stroke-width="2.5"/>'
                  f'<path d="M{cx_ + 6:.1f} {cz_ - 1:.1f}q4 6 9 2" fill="{MAGENTA}" stroke="none"/>'
                  f'<path d="M{cx_ - 6:.1f} {cz_ - 6:.1f}l-14 -26l20 18z" fill="#9fc7b0"/><path d="M{cx_ + 2:.1f} {cz_ - 6:.1f}l6 -28l4 24z" fill="#9fc7b0"/>'
                  f'<path d="M{cx_ - 14:.1f} {cz_ + 2:.1f}l-12 8l14 -2z" fill="#2f8a5a"/></g><circle cx="{cx_ + 12:.1f}" cy="{cz_ - 7:.1f}" r="1.6" fill="#fff"/>')
        else:
            s += (f'<g fill="#5e5868" stroke="{INK}" stroke-width="1.2"><ellipse cx="{cx_:.1f}" cy="{cz_:.1f}" rx="16" ry="11"/>'
              f'<path d="M{cx_ - 9:.1f} {cz_ - 6:.1f}l-6 -20l12 12z"/><path d="M{cx_ + 9:.1f} {cz_ - 6:.1f}l6 -20l-12 12z"/>'
              f'<path d="M{cx_ + 10:.1f} {cz_:.1f}l18 4l-16 6z"/></g><circle cx="{cx_ + 4:.1f}" cy="{cz_ - 3:.1f}" r="2" fill="#fff"/>'
                  f'<path d="M{cx_ - 14:.1f} {cz_ + 8:.1f}q14 10 28 0" stroke="{MARIGOLD}" stroke-width="5" fill="none"/>')
        halo = ' ' + HALO if V is not None else ''
        s += f'<text x="{E(-6.9, 0)[0]:.1f}" y="{hz + 8:.1f}" font-size="14" text-anchor="end" fill="{INK}" font-weight="600"{halo}>{"Hummingbird darts out and hovers" if animal == "hummingbird" else "Xolo calls"} 10 times, bobbing on each</text><text x="{E(-6.9, 0)[0]:.1f}" y="{hz + 26:.1f}" font-size="14" text-anchor="end" fill="{INK}"{halo}>(first at :01, then every 1.4 s)</text>'
    s += dial(night, *((21, 40) if night else (10, 0)))
    # the portal: five arches, four bays and the door
    pz = c['portal_h']
    px0, pz0 = E(-6.3, pz)
    s += f'<rect x="{px0:.1f}" y="{pz0 - 10:.1f}" width="{12.6 * ES:.1f}" height="10" fill="#9a3f2c" stroke="{INK}"/>'
    s += f'<rect x="{px0:.1f}" y="{pz0:.1f}" width="{12.6 * ES:.1f}" height="{pz * ES:.1f}" fill="{PLASTER}" stroke="{INK}" stroke-width="2"/>'
    for b in D.BAYS + [{'x': D.DOOR_X, 'w': D.BAY_W, 'h': D.BAY_H, 'n': 0, 'who': 'door'}]:
        ax, az = E(b['x'] - b['w'] / 2, b['h'] - b['w'] / 2)
        aw = b['w'] * ES
        fill = '#3a2a2e' if b['n'] else '#6e4a2c'
        glow = '#5b3f2e' if not night else '#7a4d2a'
        s += f'<path d="M{ax:.1f} {EOY}V{az:.1f}a{aw / 2:.1f} {aw / 2:.1f} 0 0 1 {aw:.1f} 0V{EOY}z" fill="{glow if b["n"] else fill}" stroke="{INK}" stroke-width="1.6"/>'
        if b['n']:
            s += performer(b, night)
            s += f'<text x="{E(b["x"], 0)[0]:.1f}" y="{EOY + 22}" font-size="13" text-anchor="middle" fill="{tcol}" font-weight="700">{b["n"]} {b["who"]}</text>'
        else:
            s += f'<text x="{E(0, 0)[0]:.1f}" y="{EOY + 22}" font-size="13" text-anchor="middle" fill="{tcol}">door</text>'
    # papel picado: the strings along the square's sides run toward the viewer, so they show end-on as stacks of sheets;
    # the portal string hangs across the façade under the dial (layout_data.PAPEL_PICADO)
    for sx, zs in ((-8.0, 5.0), (8.0, 5.0), (-11.0, 5.4), (11.0, 5.4)):
        x_, z_ = E(sx, zs)
        for j in range(4):
            col = [MAGENTA, MARIGOLD, '#3aa0c8', '#8a4fc8'][(j + int(sx)) % 4]
            s += f'<rect x="{x_ - 6 + j * 1.5:.1f}" y="{z_ + 2 + j * 3:.1f}" width="12" height="{0.45 * ES:.1f}" fill="{col}" opacity="0.85"/>'
    for k, (x0s, x1s, zs) in enumerate([(-6.3, 6.3, 4.9)]):
        a, b_ = E(x0s, zs)
        e, f = E(x1s, zs)
        s += f'<path d="M{a:.1f} {b_:.1f}Q{(a + e) / 2:.1f} {b_ + 16:.1f} {e:.1f} {f:.1f}" stroke="{INK}" stroke-width="1" fill="none"/>'
        n = int((e - a) / 22)
        for j in range(n):
            t = (j + 0.5) / n
            qx = (1 - t) ** 2 * a + 2 * (1 - t) * t * (a + e) / 2 + t * t * e
            qy = (1 - t) ** 2 * b_ + 2 * (1 - t) * t * (b_ + 16) + t * t * f
            col = [MAGENTA, MARIGOLD, '#3aa0c8', '#8a4fc8', '#4fb36a'][(j + k) % 5]
            s += f'<path d="M{qx - 8:.1f} {qy:.1f}h16v14l-4 -3l-4 3l-4 -3l-4 3z" fill="{col}"/>'
    # ground, the square, the fountain, marigold planters (version B: the quay's wall and the lake below the square)
    if V is None:
        s += f'<rect x="0" y="{EOY}" width="{W}" height="{H - EOY}" fill="{"#4a4038" if night else "#cdb994"}"/>'
    else:
        q0, _ = E(V.QUAY[0], 0)
        q1, _ = E(V.QUAY[2], 0)
        _, wz = E(0, V.WATER_Z)
        s += f'<rect x="0" y="{wz:.1f}" width="{W}" height="{H - wz:.1f}" fill="{"#1d2a4a" if night else LAKE}"/>'
        s += f'<rect x="{q0:.1f}" y="{EOY}" width="{q1 - q0:.1f}" height="{wz - EOY:.1f}" fill="{"#4a4038" if night else "#cdb994"}" stroke="{INK}"/>'
        for k in range(1, int((q1 - q0) / 26)):
            s += f'<path d="M{q0 + k * 26:.1f} {EOY}v{wz - EOY:.1f}" stroke="{INK}" stroke-width="0.4" opacity="0.5"/>'
        s += f'<text x="{q1 + 8:.1f}" y="{wz - 4:.1f}" font-size="12" fill="{tcol}">quay, 1.2 m over the lake</text>'
    fx_, _ = E(D.FOUNTAIN['x'], 0)
    s += f'<path d="M{fx_ - 34} {EOY}v-18h68v18z" fill="#bfae94" stroke="{INK}"/><rect x="{fx_ - 5}" y="{EOY - 46}" width="10" height="28" fill="#bfae94" stroke="{INK}"/><path d="M{fx_ - 22} {EOY - 46}h44l-6 -8h-32z" fill="#bfae94" stroke="{INK}"/>'
    s += f'<path d="M{fx_} {EOY - 54}q-18 -16 -30 10M{fx_} {EOY - 54}q18 -16 30 10" stroke="#8fd0ea" stroke-width="3" fill="none"/>'
    s += f'<text x="{fx_}" y="{EOY + 22}" font-size="13" text-anchor="middle" fill="{tcol}">fountain</text>'
    for mx_ in (-11.6, -9.0, 8.4, 13.0):
        px_, _ = E(mx_, 0)
        s += f'<ellipse cx="{px_:.1f}" cy="{EOY - 8}" rx="22" ry="12" fill="{MARIGOLD}" stroke="#a85c00"/>'
        if night:
            for j in (-12, 0, 12):
                s += f'<circle cx="{px_ + j:.1f}" cy="{EOY - 24}" r="3.5" fill="#ffe08a"/><rect x="{px_ + j - 2:.1f}" y="{EOY - 22}" width="4" height="8" fill="#f7f0dc"/>'
    # dial size marker
    ax, az = E(-7.2, c['dial_z'] + c['dial_r'])
    _, az2 = E(0, c['dial_z'] - c['dial_r'])
    s += f'<path d="M{ax} {az}V{az2}" stroke="{RED}" stroke-width="2"/><text x="{ax - 8}" y="{(az + az2) / 2 + 5}" font-size="14" text-anchor="end" fill="{"#ffb4a8" if night else RED}" font-weight="600"{" " + HALO if V is not None else ""}>dial {2 * c["dial_r"]:.1f} m = {D.dial_fraction() * 100:.1f} % of frame height</text>'
    lab = 'day-night aperture: moon (18:00 to 06:00)' if night else 'day-night aperture: sun (06:00 to 18:00)'
    dx_, dz_ = E(D.DAYNIGHT['x'] + D.DAYNIGHT['r'], D.DAYNIGHT['z'])
    s += f'<path d="M{dx_ + 2:.1f} {dz_:.1f}L{E(7.4, 0)[0]:.1f} {E(0, 6.6)[1]:.1f}" stroke="{tcol}" stroke-width="1"/><text x="{E(7.5, 0)[0]:.1f}" y="{E(0, 6.6)[1] + 5:.1f}" font-size="14" fill="{tcol}" font-weight="600">{lab}</text>'
    s += '</svg>'
    return s


def lookout_elev(x, z, label, tcol):
    mx, mz = E(x, z)
    return (f'<path d="M{mx - 30} {mz}h60v-22h-60z" fill="#efe2c8" stroke="{INK}"/><path d="M{mx - 36} {mz - 22}L{mx} {mz - 44}L{mx + 36} {mz - 22}z" fill="{TERRA}" stroke="{INK}"/>'
            f'<text x="{mx + 44}" y="{mz - 20}" font-size="13" fill="{tcol}" font-weight="600">{label}</text>')


def island_backdrop(V, night, tcol):
    """Version B behind the clock house: the far shore of the lake (the same distant hills as A's sky panorama), the
    island's silhouette (the highest ground at each x), its two stairs with their candles and its two lookouts."""
    s = f'<path d="M0 {E(0, 5)[1]}L{E(-26, 8)[0]} {E(0, 8.5)[1]}L{E(-14, 6.5)[0]} {E(0, 6.5)[1]}L{E(-3, 9.5)[0]} {E(0, 9.5)[1]}L{E(12, 7)[0]} {E(0, 7)[1]}L{E(24, 10)[0]} {E(0, 10)[1]}L{W} {E(0, 6)[1]}V{E(0, V.WATER_Z)[1]}H0z" fill="{"#2b2c52" if night else "#8b93b0"}" opacity="0.8"/>'
    s += f'<rect x="0" y="{E(0, 1.0)[1]:.1f}" width="{W}" height="{(2.2) * ES:.1f}" fill="{"#1d2a4a" if night else "#9cc3d6"}"/>'   # the far lake, seen to its far shore
    xs = [k * 0.25 for k in range(-160, 161)]
    prof = []
    for x in xs:
        zs = [V.ground_z(x, y * 0.5) for y in range(-24, 84)]
        prof.append(max(zs))
    pts = ' '.join('%.1f,%.1f' % E(x, max(z, V.WATER_Z)) for x, z in zip(xs, prof))
    s += f'<polyline points="{E(xs[0], V.WATER_Z)[0]:.1f},{E(0, V.WATER_Z)[1]:.1f} {pts} {E(xs[-1], V.WATER_Z)[0]:.1f},{E(0, V.WATER_Z)[1]:.1f}" fill="{"#3d4a3a" if night else "#9fae74"}" stroke="{INK}" stroke-width="1"/>'
    for name, pts_ in V.STAIRS:
        st = [(x, V.ground_z(x, y)) for x, y in pts_]
        s += '<polyline points="' + ' '.join('%.1f,%.1f' % E(x, z) for x, z in st) + f'" fill="none" stroke="#c9b48e" stroke-width="6"/>'
        for x, z in st:
            for dxs in (-0.9, 0.9):
                cx, cz = E(x + dxs, z + 0.4)
                s += f'<circle cx="{cx:.1f}" cy="{cz:.1f}" r="{3.0 if night else 2.0}" fill="{GOLD}" opacity="{1 if night else 0.8}"/>'
    for m in V.MIRADORS:
        s += lookout_elev(m['x'], V.ground_z(m['x'], m['y']), m['name'].replace('the ', ''), tcol)
    return s


# ---------------------------------------------------------------- version B: overhead plan and Houses drawing
import base64
import io
import layout_data_island as B

B_NAME = 'Marigold Island'     # a working name for version B: a proposal, Will decides (plan, open question 19)
B_ID = 'mexican_island_cuckoo_village'


def terrain_uri(x0, y0, x1, y1, ppm, numbers=True):
    """Version B's ground as a picture: the lake, the quay and square, earth, the hill shaded from the north-west with a
    contour every 2 m. Drawn from layout_data_island.ground_z, embedded in the page (no loose file)."""
    import numpy as np
    from PIL import Image
    nx, ny = int((x1 - x0) * ppm), int((y1 - y0) * ppm)
    xs = x0 + (np.arange(nx) + 0.5) / ppm
    ys = y1 - (np.arange(ny) + 0.5) / ppm
    z = np.array([[B.ground_z(x, y) for x in xs] for y in ys])
    gy, gx = np.gradient(z, 1 / ppm)
    shade = np.clip(0.82 + 0.22 * (-gx * 0.6 + gy * 0.6) / np.sqrt(1 + gx ** 2 + gy ** 2), 0.55, 1.1)
    earth, hill, water = np.array([227, 207, 159]), np.array([168, 150, 104]), np.array([127, 178, 200])
    t = np.clip(z / 22.0, 0, 1)[..., None]
    rgb = (earth * (1 - t) + hill * t) * shade[..., None]
    band = (np.floor(np.maximum(z, 0) / 2.0) % 2 == 1)[..., None]
    rgb = np.where(band, rgb * 0.95, rgb)
    edge = np.zeros_like(z, dtype=bool)
    k = np.floor(np.maximum(z, 0) / 2.0)
    edge[:-1, :] |= k[:-1, :] != k[1:, :]
    edge[:, :-1] |= k[:, :-1] != k[:, 1:]
    rgb = np.where(edge[..., None] & (z > 0.3)[..., None], rgb * 0.8, rgb)
    shore = (z < 0) & (z > B.WATER_Z)
    rgb = np.where(shore[..., None], np.array([206, 194, 160]), rgb)
    rgb = np.where((z <= B.WATER_Z)[..., None], water, rgb)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).quantize(colors=96)
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


BX0, BY0, BX1, BY1 = -36.0, -19.0, 36.0, 42.0      # the region version B's plans draw


def island_terrain(ox, oy, s, detail=True):
    """Version B's plan underlay: ground picture, quay, square, portales, clock house, bays, fountain, ofrendas, lanes,
    stairs, lookouts, docks and canoes."""
    a, b = P(BX0, BY1, ox, oy, s)
    t = f'<image x="{a:.1f}" y="{b:.1f}" width="{(BX1 - BX0) * s:.1f}" height="{(BY1 - BY0) * s:.1f}" href="{terrain_uri(BX0, BY0, BX1, BY1, max(2, s / 4))}" preserveAspectRatio="none"/>'
    t += rect(*B.QUAY, '#cbbfae', ox, oy, s, stroke='#7d6a55', sw=1.0)
    for name, pts in B.LANES:
        t += '<polyline points="' + ' '.join('%.1f,%.1f' % P(x, y, ox, oy, s) for x, y in pts) + f'" fill="none" stroke="#a7835c" stroke-width="{1.6 * s:.1f}" stroke-linejoin="round" stroke-linecap="round" opacity="0.85"/>'
    for name, pts in B.STAIRS:
        t += '<polyline points="' + ' '.join('%.1f,%.1f' % P(x, y, ox, oy, s) for x, y in pts) + f'" fill="none" stroke="#a08f78" stroke-width="{2.0 * s:.1f}" stroke-linejoin="round" stroke-linecap="round"/>'
        if detail:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                L_ = math.hypot(x1 - x0, y1 - y0)
                for f in (0.25, 0.75):
                    for side in (-1, 1):
                        cx, cy = P(x0 + (x1 - x0) * f - side * 0.95 * (y1 - y0) / L_, y0 + (y1 - y0) * f + side * 0.95 * (x1 - x0) / L_, ox, oy, s)
                        t += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{max(1.2, s / 8):.1f}" fill="{GOLD}"/>'
    for name, x0, y0, x1, y1 in B.DOCKS:
        t += rect(x0, y0, x1, y1, '#8b6a48', ox, oy, s, stroke=INK, sw=0.8)
    for bx, by, hd in B.BOATS:
        t += canoe_svg(bx, by, hd, ox, oy, s)
    t += rect(*D.PLAZA, PAVE, ox, oy, s, stroke='#9d8b72', sw=1.0)
    for q in D.PORTALS:
        back = -2.2 if q['side'] == 'west' else 2.2
        t += rect(min(q['x'], q['x'] + back), q['y0'], max(q['x'], q['x'] + back), q['y1'], '#c9b8a0', ox, oy, s, extra='opacity="0.75"')
    for m in B.MIRADORS:
        mx, my = P(m['x'], m['y'], ox, oy, s)
        t += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{m["r"] * s:.1f}" fill="#efe2c8" stroke="{INK}" stroke-width="1.2"/>'
    c = D.CLOCK
    x0, y0, x1, y1 = D.clock_rect()
    t += rect(x0, c['face_y'], x1, y1, TERRA, ox, oy, s, stroke=INK, sw=2.0)
    t += rect(x0 + 0.3, c['portal_y0'], x1 - 0.3, c['face_y'], PLASTER, ox, oy, s, stroke=INK, sw=1.2)
    for b_ in D.BAYS:
        t += rect(b_['x'] - b_['w'] / 2, b_['y'] - 0.5, b_['x'] + b_['w'] / 2, b_['y'] + 0.7, '#5a3b2e', ox, oy, s, stroke=INK, sw=0.8)
    fx, fy = P(D.FOUNTAIN['x'], D.FOUNTAIN['y'], ox, oy, s)
    t += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{D.FOUNTAIN["r"] * s:.1f}" fill="{LAKE}" stroke="{INK}" stroke-width="1.4"/>'
    if detail:
        dx, dy = P(0, c['face_y'], ox, oy, s)
        t += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{max(4, c["dial_r"] * s * 0.55):.1f}" fill="#fffaf0" stroke="{GOLD}" stroke-width="2.5"/>'
        for (x, y) in D.OFRENDAS:
            t += rect(x - 1.1, y - 0.6, x + 1.1, y + 0.6, MARIGOLD, ox, oy, s, stroke=INK, sw=0.8, extra='stroke-dasharray="3 2" opacity="0.85"')
    return t


BKF_LABEL = {'landing': (-8, 18, 'end'), 'harbour': (-8, 16, 'end'), 'west lane': (-8, -6, 'end'), 'west corner': (-8, -8, 'end'),
             'back lane': (0, -9, 'middle'), 'summit stair': (8, 4, 'start'), 'summit': (-8, -8, 'end'),
             'upper terrace east': (8, -6, 'start'), 'east lane': (8, -6, 'start'), 'east lookout': (10, 4, 'start'),
             'east stair': (10, 10, 'start'), 'quay east': (8, 18, 'start')}


def plan_island():
    sc = 12.4
    ox, oy = 36 - BX0 * sc, 94 + BY1 * sc
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
    fx0, fy0, fx1, fy1 = B.FOOTPRINT
    s += f'<text x="36" y="44" font-size="26" font-weight="600" fill="{INK}">{B_NAME} (version B): overhead plan, island {fx1 - fx0:.0f} × {fy1 - fy0:.0f} m, default {D.DEFAULT_HOUSES} houses</text>'
    s += (f'<text x="36" y="70" font-size="15" fill="{MUTED}">The village on an island in the lake: version A’s clock house, square, portales and sites 1 to 8 unchanged; '
          f'the hill behind, {len(B.HOUSES)} sites, two lookouts, two stairs, docks. From layout_data_island.py, not an engine capture.</text>')
    vx, vy = P(BX0, BY1, ox, oy, sc)
    s += f'<svg x="{vx:.0f}" y="{vy:.0f}" width="{(BX1 - BX0) * sc:.0f}" height="{(BY1 - BY0) * sc:.0f}" viewBox="{vx:.0f} {vy:.0f} {(BX1 - BX0) * sc:.0f} {(BY1 - BY0) * sc:.0f}">'
    s += island_terrain(ox, oy, sc)
    for k, hs in enumerate(B.HOUSES, 1):
        s += house_svg(k, hs, ox, oy, sc, dim=k > D.DEFAULT_HOUSES)
    pts = ' '.join('%.1f,%.1f' % P(x, y, ox, oy, sc) for x, y in D.LOOP + [D.LOOP[0]])
    s += f'<polyline points="{pts}" fill="none" stroke="{MAGENTA}" stroke-width="2" stroke-dasharray="6 4"/>'
    for (x, y) in D.MARKS:
        a, b = P(x, y, ox, oy, sc)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="#fff" stroke="{RED}" stroke-width="2"/>'
    route = [p for _, p in B.JOURNEY] + [B.JOURNEY[0][1]]
    s += '<polyline points="' + ' '.join('%.1f,%.1f' % P(x, y, ox, oy, sc) for x, y, _ in route) + '" fill="none" stroke="#1f6f8b" stroke-width="2.2" opacity="0.75"/>'
    for name, (x, y, z) in B.JOURNEY:
        a, b = P(x, y, ox, oy, sc)
        s += f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="#1f6f8b"/>'
        dx, dy, anc = BKF_LABEL.get(name, (8, -7, 'start'))
        if name != 'front':
            s += f'<text x="{a + dx:.1f}" y="{b + dy:.1f}" font-size="11.5" text-anchor="{anc}" fill="#1f6f8b" font-weight="600" {HALO}>{name} · z {z:g}</text>'
    ex, ey, _ = D.FRONT_EYE
    a, b = P(ex, ey, ox, oy, sc)
    for sg in (-1, 1):
        c_, d_ = P(sg * 2.8, D.CLOCK['face_y'], ox, oy, sc)
        s += f'<path d="M{a:.1f} {b:.1f}L{c_:.1f} {d_:.1f}" stroke="{RED}" stroke-width="1" stroke-dasharray="3 3"/>'
    s += f'<text x="{a + 10:.1f}" y="{b + 16:.1f}" font-size="12" fill="{RED}" font-weight="600" {HALO}>front camera over the water (dial {D.dial_fraction() * 100:.1f} %)</text>'
    labels = [((0.0, 9.0), 'clock house', '#fff'), ((-8.0, -18.2), 'landing', INK), ((-24.0, -10.6), 'harbour dock', INK),
              ((0.0, -9.6), 'quay (malecón), 1.2 m over the lake', INK), ((B.SUMMIT['x'], B.SUMMIT['y'] + 2.6), f'summit lookout · ground {B.ground_z(B.SUMMIT["x"], B.SUMMIT["y"]):.0f} m', INK),
              ((B.MIRADOR_E['x'] + 3.6, B.MIRADOR_E['y'] + 1.8), f'east lookout · ground {B.ground_z(B.MIRADOR_E["x"], B.MIRADOR_E["y"]):.1f} m', INK), ((-13.0, 23.4), 'summit stair', '#5a4a22'),
              ((25.4, -7.6), 'east stair', '#5a4a22'), ((-32.0, 30.0), 'lake', '#22566e'), ((-1.0, 31.4), 'north lane', '#6a4a2a'),
              ((-24.0, -1.4), 'west lane', '#6a4a2a')]
    for (x, y), txt, col in labels:
        a, b = P(x, y, ox, oy, sc)
        s += f'<text x="{a:.1f}" y="{b:.1f}" font-size="12" text-anchor="middle" fill="{col}" font-weight="600" {HALO if col != "#fff" else ""}>{txt}</text>'
    s += '</svg>'
    lx, ly = 1010, 104
    items = [(KIND_FILL[k], KIND_NAME[k]) for k in ('casa', 'casona', 'tienda', 'patio')] + [
        ('#5a3b2e', 'resting bay 1–4 (as version A)'), (MAGENTA, 'promenade loop (as version A)'), ('#a7835c', 'lane'),
        ('#a08f78', 'stair, candle-lined'), ('#8b6a48', 'dock, canoe'), ('#1f6f8b', 'Journey keyframe and route')]
    s += f'<g font-size="13" fill="{INK}"><rect x="{lx}" y="{ly}" width="404" height="{len(items) * 25 + 156}" fill="#fffdf7" stroke="{INK}"/>'
    for k, (col, txt) in enumerate(items):
        s += f'<rect x="{lx + 14}" y="{ly + 14 + k * 25}" width="16" height="14" fill="{col}" stroke="{INK}" stroke-width="0.6"/><text x="{lx + 40}" y="{ly + 26 + k * 25}">{txt}</text>'
    yy = ly + len(items) * 25 + 30
    for k, line in enumerate([f'Ground shaded by height; a contour every 2 m; summit {B.SUMMIT["h"]:.0f} m.',
                              'Sites 1 to 8 are version A’s (casonas and tiendas);',
                              f'9 to {len(B.HOUSES)} step up the hill, along the harbour and the east',
                              'hillside. Faded sites appear as the Houses slider rises.',
                              f'Journey {B.length():.0f} m (version A: 118 m). Footprint {fx1 - fx0:.0f} × {fy1 - fy0:.0f} m (A: 50 × 40).']):
        s += f'<text x="{lx + 14}" y="{yy + k * 20}" font-size="12" fill="{MUTED}">{line}</text>'
    s += '</g></svg>'
    return s


def houses_island():
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{PAPER}"/>'
    s += f'<text x="36" y="44" font-size="26" font-weight="600" fill="{INK}">{B_NAME}: the Houses slider at 12, {D.DEFAULT_HOUSES} and {len(B.HOUSES)} (the maximum), same fixed order</text>'
    s += (f'<text x="36" y="70" font-size="15" fill="{MUTED}">The same setting and range as version A (0 to 35, default 18). Raising the count adds the next numbered site '
          f'and never moves a house already there; sites 1 to 8 are version A’s.</text>')
    sc = 6.2
    for k, n in enumerate((12, D.DEFAULT_HOUSES, len(B.HOUSES))):
        ox, oy = 250 + k * 470, 560
        vx, vy = P(BX0, BY1, ox, oy, sc)
        s += f'<svg x="{vx:.0f}" y="{vy:.0f}" width="{(BX1 - BX0) * sc:.0f}" height="{(BY1 - BY0) * sc:.0f}" viewBox="{vx:.0f} {vy:.0f} {(BX1 - BX0) * sc:.0f} {(BY1 - BY0) * sc:.0f}">'
        s += island_terrain(ox, oy, sc, detail=False)
        for i, hs in enumerate(B.HOUSES[:n], 1):
            s += house_svg(i, hs, ox, oy, sc)
        s += '</svg>'
        s += f'<text x="{ox:.0f}" y="{oy - BY0 * sc + 40:.0f}" font-size="24" text-anchor="middle" fill="{INK}" font-weight="600">Houses: {n}{" (default)" if n == D.DEFAULT_HOUSES else " (maximum)" if n == len(B.HOUSES) else ""}</text>'
    s += (f'<text x="36" y="852" font-size="14" fill="{MUTED}">The first twelve frame the square and climb either side of the clock house, the hill the held view sees behind it; then the harbour, the east hillside, the upper terraces and the north slope.</text>'
          f'<text x="36" y="874" font-size="14" fill="{MUTED}">Houses turned along the hill’s contours; none in front of the dial. Drawings from layout_data_island.py (checked: layout holds together).</text></svg>')
    return s


# ---------------------------------------------------------------- live 3D grey-box and wireframe (scene3d.js)
import json
JS = (OUT / 'scene3d.js').read_text()
LAYOUT = (OUT / 'layout.json').read_text()
LAYOUT_B = (OUT / 'layout_island.json').read_text()


def page3d(title, cfg, layout=LAYOUT):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>body{{margin:0;width:{W}px;height:{H}px;'
            f'overflow:hidden;background:#dfe4ea}}canvas{{display:block}}</style></head><body><canvas id="c" width="{W}" height="{H}"></canvas>'
            f'<script>const LAYOUT = {layout};</script><script>{JS}</script>'
            f'<script>mxRender(document.getElementById("c"), LAYOUT, {json.dumps(cfg, ensure_ascii=False)});</script></body></html>')


MAXED = f'maximum settings: Houses {len(D.HOUSES)}, marigolds full, candles, papel picado, fountain, the Día de Muertos ofrendas'
VIEWS3D = []
for key, v in D.REVIEW_VIEWS.items():
    for mode in (('grey', 'wire') if v['wire'] else ('grey',)):
        name = f'{"greybox" if mode == "grey" else "wireframe"}-{key}'
        cfg = {'eye': v['eye'], 'look': v['look'], 'mode': mode, 'dialCheck': key == 'performance', 'time': [10, 8],
               'title': f'Marigold Plaza {"grey-box" if mode == "grey" else "wireframe"}: {v["title"]}',
               'notes': [v['check'], MAXED + '. Flat blocks from layout.json, not an engine capture.']}
        VIEWS3D.append((name, f'Marigold Plaza: {mode} {key}', page3d(f'Marigold Plaza: {v["title"]}', cfg)))
_v = D.ISLAND_VIEWS['lakeshore']                     # version A's island landmark, from the lakeshore stop
VIEWS3D.append(('greybox-island', 'Marigold Plaza: grey-box island', page3d('Marigold Plaza: the island landmark', {
    'eye': _v['eye'], 'look': _v['look'], 'mode': 'grey', 'dialCheck': False, 'time': [10, 8],
    'title': f'Marigold Plaza grey-box (version A): {_v["title"]}',
    'notes': [_v['check'], MAXED + ', the island’s 20 candles. Flat blocks from layout.json, not an engine capture.']})))
MAXED_B = f'maximum settings: Houses {len(B.HOUSES)}, marigolds full, candles, papel picado, fountain, the Día de Muertos ofrendas'
for key, v in B.REVIEW_VIEWS.items():
    for mode in (('grey', 'wire') if v['wire'] else ('grey',)):
        name = f'island-{"greybox" if mode == "grey" else "wireframe"}-{key}'
        cfg = {'eye': v['eye'], 'look': v['look'], 'mode': mode, 'dialCheck': key == 'performance', 'time': [10, 8],
               'title': f'{B_NAME} {"grey-box" if mode == "grey" else "wireframe"} (version B): {v["title"]}',
               'notes': [v['check'], MAXED_B + '. Flat blocks from layout_island.json, not an engine capture.']}
        VIEWS3D.append((name, f'{B_NAME}: {mode} {key}', page3d(f'{B_NAME}: {v["title"]}', cfg, LAYOUT_B)))


# ---------------------------------------------------------------- the Level Settings form replica
FIELDS = [('Camera motion', 'Journey'), ('Time of day', 'Local clock'), ('Parade', 'On'), ('Marigold density', 'Full'),
          ('Candle glow', 'On'), ('Window lights', 'On'), ('Fountain', 'On'), ('Papel picado', 'On'),
          ('Houses', str(D.DEFAULT_HOUSES)), ('Seasonal events', 'On'), ('Numerals', 'Roman')]
HELP = {
    'Houses': [f'Houses (0 to {len(D.HOUSES)}): the plaster houses round the square and up the hill; shown live.',
               'The clock house, the four bays, the fountain and the show never change.'],
    'Numerals': ['Numerals: Roman (default) or Arabic, the 24-hour rings 00 to 23; shown live.'],
    'Seasonal events': ['Seasonal events: On lets the local date decide; Off shows the plain village.',
                        'Candidates (unverified): Día de Muertos 31 Oct to 2 Nov; Independence 15 and 16 Sep;',
                        'December lanterns and piñatas 16 to 24 Dec. See the plan for sources.'],
}


VERSION = '1.0.0'   # the About sheet's Version row: the level generator's VERSION constant, 1.0.0 to start


def about_thumb_uri():
    """The About sheet's artwork: cut from the concept painting by scripts/about_art.py, the function the exporter uses."""
    import base64, io, sys
    sys.path.insert(0, str(OUT.parents[2] / 'scripts'))
    import about_art
    im = about_art.thumbnail_image(OUT / 'concept-painting.png')
    buf = io.BytesIO(); im.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def about_form():
    """Level Settings with the About sheet focused on the rail: Name, Version, Artwork; plain read-only rows (the Gompa's card has no padlock)."""
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#202a31"/>'
    s += f'<rect x="120" y="40" width="1200" height="820" fill="#152d27"/><text x="160" y="98" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += ('<text x="170" y="165" font-size="24" fill="#9fb3a8">Marigold Plaza</text><text x="170" y="230" font-size="24" fill="#9fb3a8">Display</text>'
          '<rect x="150" y="262" width="270" height="52" fill="#4a7f52"/><text x="170" y="297" font-size="24" fill="#efeee4">About</text>'
          '<text x="170" y="370" font-size="24" fill="#6f7d74">↺  Defaults</text>')
    for i, (k, v) in enumerate((('Name', 'Marigold Plaza'), ('Version', VERSION))):
        y = 130 + i * 72
        s += f'<rect x="450" y="{y}" width="840" height="58" fill="#233e31"/><text x="475" y="{y + 38}" font-size="26" fill="#efeee4">{k}: {v}</text>'
    s += '<rect x="450" y="274" width="840" height="230" fill="#233e31"/><text x="475" y="308" font-size="26" fill="#efeee4">Artwork</text>'
    s += (f'<image x="860" y="284" width="320" height="180" href="{about_thumb_uri()}"/>'
          '<rect x="860" y="284" width="320" height="180" fill="none" stroke="#5d7d66" stroke-width="2"/>')
    s += '<text x="475" y="495" font-size="20" fill="#a9b3aa">The plaza at dusk, concept art (256 × 144, stored in the level).</text>'
    for k, line in enumerate(['Marigold Plaza, a World Foundry 3D clock.',
                              'Name, version and artwork are stored in the level itself and cannot be changed here.']):
        s += f'<text x="450" y="{560 + k * 32}" font-size="20" fill="#a9b3aa">{line}</text>'
    s += '<text x="160" y="802" font-size="16" fill="#8aa097">Replica of the level’s own Level Settings form, About sheet last (after Display). Mockup, not an engine capture.</text>'
    s += '<text x="160" y="824" font-size="16" fill="#8aa097">The thumbnail is cut from concept-painting.png by scripts/about_art.py, the exporter’s function.</text></svg>'
    return s


def form(focus='Houses'):
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#202a31"/>'
    s += f'<rect x="120" y="40" width="1200" height="820" fill="#152d27"/><text x="160" y="98" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += ('<rect x="150" y="130" width="270" height="52" fill="#203b33"/><text x="170" y="165" font-size="24" fill="#efeee4">Marigold Plaza</text>'
          '<text x="170" y="230" font-size="24" fill="#efeee4">Display</text><text x="170" y="295" font-size="24" fill="#efeee4">About</text><text x="170" y="370" font-size="24" fill="#6f7d74">↺  Defaults</text>')
    pitch = 50
    for i, (name, val) in enumerate(FIELDS):
        y = 130 + i * pitch
        focused = name == focus
        if focused:
            s += f'<rect x="450" y="{y}" width="840" height="{pitch - 6}" fill="#4a7f52"/>'
        txt = f'{name}: ◀ {val} ▶' if focused else f'{name}: {val}'
        s += f'<text x="475" y="{y + 33}" font-size="24" fill="#efeee4">{txt}</text>'
        if name == 'Houses':
            s += f'<rect x="900" y="{y + 20}" width="360" height="10" fill="#2b4a3f"/><rect x="900" y="{y + 20}" width="{360 * D.DEFAULT_HOUSES / len(D.HOUSES):.0f}" height="10" fill="#d9e9d0"/>'
    hy = 130 + len(FIELDS) * pitch + 22
    for k, line in enumerate(HELP[focus] + ['Sound appears only once the level has original or licensed sound.', 'Show framerate is on the global Display sheet.']):
        s += f'<text x="475" y="{hy + k * 28}" font-size="19" fill="#a9b3aa">{line}</text>'
    s += '<text x="160" y="802" font-size="16" fill="#8aa097">Replica of the level’s own Level Settings form; the TV (hold OK for one second) and the phone open the same form. Mockup, not an engine capture.</text>'
    s += '<text x="160" y="824" font-size="16" fill="#8aa097">Every field, value and default is a proposal for review.</text></svg>'
    return s


PAGES = [('layout', 'Marigold Plaza: overhead plan', plan()),
         ('elevation', 'Marigold Plaza: front elevation by day', elevation()),
         ('elevation-night', 'Marigold Plaza: front elevation at night', elevation(night=True)),
         ('houses', 'Marigold Plaza: Houses slider', houses_panel()),
         ('elevation-hummingbird', 'Marigold Plaza: front elevation, bird alternative', elevation(animal='hummingbird')),
         ('settings', 'Marigold Plaza: Level Settings, Houses', form('Houses')),
         ('settings-seasonal', 'Marigold Plaza: Level Settings, Seasonal events', form('Seasonal events')),
         ('settings-about', 'Marigold Plaza: Level Settings, About sheet', about_form()),
         ('island-layout', f'{B_NAME}: overhead plan', plan_island()),
         ('island-elevation', f'{B_NAME}: front elevation by day', elevation(V=B)),
         ('island-houses', f'{B_NAME}: Houses slider', houses_island())]

def shrink(limit=512 * 1024, mockup_limit=120 * 1024):
    """Keep the bundle under its limits (512 KB a file, 8 MB in all): a mockup's screenshot (a PNG beside its .html)
    over `mockup_limit` becomes a 256-colour PNG without dithering, which flat-shaded drawings and grey-box views lose
    nothing visible to and which cuts them to about a third; any other PNG over `limit` (the concept page) a 224-colour
    dithered PNG, as before."""
    from PIL import Image
    for f in sorted(OUT.glob('*.png')):
        if f.with_suffix('.html').exists() and f.stat().st_size > mockup_limit and Image.open(f).mode != 'P':
            Image.open(f).convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                                                  dither=Image.Dither.NONE).save(f, optimize=True)
            print(f'{f.name}: {f.stat().st_size} bytes')
        elif f.stat().st_size > limit:
            Image.open(f).convert('RGB').quantize(colors=224, method=Image.Quantize.MEDIANCUT,
                                                  dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)
            print(f'{f.name}: {f.stat().st_size} bytes')


if __name__ == '__main__' and '--shrink' in sys.argv:
    shrink()
elif __name__ == '__main__':
    for name, title, svg in PAGES:
        (OUT / f'{name}.html').write_text(page(title, svg))
        print(name)
    for name, title, html in VIEWS3D:
        (OUT / f'{name}.html').write_text(html)
        print(name)
