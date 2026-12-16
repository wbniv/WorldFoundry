#!/usr/bin/env python3
"""Build both poster mockups, landscape.html and portrait.html, and their PNGs.

The Himalayan-style painting is the hero. The animation frames are a film strip in the manner of Muybridge: the
natural-history body (art/body-plate.png, painted without legs) over legs posed by the level's walk, in front of a
numbered grid that is fixed to the ground, so a standing hoof can be seen to stay on its line while the yak walks on.
    python3 make_posters.py [-h]
"""
import argparse
import base64
import html
import io
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import make_mockup as M
from make_mockup import ART, COL, DUTY, FORTH, HERE, HIP, NAME, ORDER, SHOW_LIFT, SRC, STRIDE, TL, VIDEO, ln, poly, t

CYCLE = 1.6                                       # seconds per cycle (the gait study's walk)
K0 = 100                                          # pixels a metre at which the painted body is stored
BODY_K, BODY_X, BODY_GROUND = 535, 655, 945       # in the painting: pixels a metre, and the point on the ground under mid-body
DARK, FAR, RED = '#3d2d25', '#8a7563', '#c4161c'
GRID = STRIDE / 2                                 # the backdrop's lines, metres apart
LANDS = -ORDER[0][1] + HIP * TL.REACH             # where the left hind lands at phase 0: the grid's red line
FIRST = 4                                         # that line's number


def defs(width=440):
    """The painted body, its white background made transparent, as an SVG image the drawings reuse."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im = Image.open(ART / 'art/body-plate.png').convert('RGB')
    flood = im.copy()
    for p in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 2, im.height - 1)]:
        ImageDraw.floodfill(flood, p, (255, 0, 255), thresh=60)
    r, g, b = flood.split()
    mask = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 * (v == 255)), b.point(lambda v: 255 * (v == 255))),
                               g.point(lambda v: 255 * (v == 0))).point(lambda v: 255 - v)
    im.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)))
    s, (iw, ih), buf = K0 / BODY_K, im.size, io.BytesIO()
    im.resize((width, round(width * ih / iw)), Image.LANCZOS).save(buf, 'PNG', optimize=True)
    return ('<svg width="0" height="0" style="position:absolute"><defs><image id="body" width="%.1f" height="%.1f" href="data:image/png;base64,%s"/></defs></svg>'
            % (iw * s, ih * s, base64.b64encode(buf.getvalue()).decode()))


def leg(x, gy, k, q, n, up):
    """One leg at cycle position q, k pixels a metre; `up` marks the leg to look at, the only one drawn in its colour."""
    near, fore = n[1] == 'R', n[0] == 'F'
    r, lift = TL.leg_pose(q)
    h = TL.LIFT * lift * SHOW_LIFT
    hy, fx, fy = gy - HIP * math.sqrt(1 - r * r) * k, x + HIP * r * k, gy - h * k
    bend = h * k * (.75 if fore else -.6)                          # a knee bends forwards, a hock backwards
    kx, ky = (x + fx) / 2 + bend, (hy + fy) / 2
    c, w = (COL[n] if up else DARK if near else FAR), (.1 if near else .085) * k
    return (ln(x, hy, kx, ky, c, w * 1.25) + ln(kx, ky, fx, fy - .05 * k, c, w * .8)
            + f'<path d="M{fx - w * .6:.1f},{fy - .08 * k:.1f} L{fx + w * .55:.1f},{fy - .08 * k:.1f} L{fx + w * 1.05:.1f},{fy:.1f} L{fx - w * .7:.1f},{fy:.1f} Z" fill="{COL[n]}"/>')


def yak(x, gy, k, phase, star=None, ground=None, tilt=0.0):
    """A painted yak with its middle at x. `star`: the leg to colour (default: the one in the air). ground, tilt: a slope."""
    g, s = math.tan(math.radians(tilt)), k / BODY_K
    q = {n: (phase - lag) % 1 for n, _, lag in ORDER}
    up = [n for n in q if q[n] > DUTY + 1e-9]
    star = star or (up[0] if up else None)
    out = ''
    for n, b, _ in sorted(ORDER, key=lambda o: (o[0] == star, o[0][1] == 'R')):
        hx = x - (b + HIP * g) * k
        out += leg(hx, ground(hx + HIP * TL.leg_pose(q[n])[0] * k) if ground else gy, k, q[n], n, n == star)
    return out + f'<g transform="rotate({-tilt} {x:.1f} {gy:.1f}) translate({x - BODY_X * s:.2f} {gy - BODY_GROUND * s:.2f}) scale({k / K0:.4f})"><use href="#body"/></g>'


def film(phases, width, k, labels):
    """A strip of film, one frame per phase. Each camera stands abreast of the yak, as Muybridge's did, so the grid moves past."""
    n, edge, gap = len(phases), 22, 5
    cw, ch = (width - gap) / n - gap, round(1.86 * k)
    h, gy = ch + 2 * edge, ch - .1 * k
    out = f'<rect width="{width}" height="{h}" rx="3" fill="#191512"/>'
    hole, pitch = 11, width / (n * 8)
    for i in range(n * 8):
        for y in (5.5, h - 16.5):
            out += f'<rect x="{i * pitch + (pitch - hole) / 2:.1f}" y="{y}" width="{hole}" height="11" rx="2.5" fill="{M.PAPER}"/>'
    for i, ph in enumerate(phases):
        x0, mid = gap + i * (cw + gap), cw / 2 - .2 * k
        c = f'<rect width="{cw:.1f}" height="{ch}" fill="#dcc79d"/>'
        c += ''.join(ln(0, gy - m * GRID * k, cw, gy - m * GRID * k, '#b79c6c', .8) for m in range(1, 5))
        for j in range(-FIRST - 2, 12):
            x = mid + (LANDS + j * GRID - ph * STRIDE) * k
            if 4 < x < cw - 4:
                c += ln(x, 0, x, gy, RED if j == 0 else '#b79c6c', 2.2 if j == 0 else .8)
                if x < cw - 18:
                    c += t(x + 2.5, 11, str(j + FIRST), 10.5, RED if j == 0 else '#7d6640', 'start', 700)
        c += f'<rect y="{gy:.1f}" width="{cw:.1f}" height="{ch - gy:.1f}" fill="#a98d5f"/>'
        star, word = labels(ph)
        c += yak(mid, gy, k, ph, star)
        x = mid + (LANDS - ph * STRIDE) * k                        # the red line runs on over the ground, below the hoof
        c += ln(x, gy + 1, x, ch, RED, 2.2)
        c += f'<rect width="{cw:.1f}" height="{ch}" fill="url(#vig)"/>'
        out += f'<svg x="{x0:.1f}" y="{edge}" width="{cw:.1f}" height="{ch}">{c}</svg>' + t(x0 + cw / 2, h + 18, word, 13.5, COL[star], 'middle', 700)
    vig = '<defs><radialGradient id="vig" r=".75"><stop offset=".6" stop-color="#4a2f10" stop-opacity="0"/><stop offset="1" stop-color="#4a2f10" stop-opacity=".3"/></radialGradient></defs>'
    return M.svg(width, h + 24, vig + out)


def eighth(ph):
    q = {n: (ph - g) % 1 for n, _, g in ORDER}
    up = [n for n in q if q[n] > DUTY + 1e-9]
    n = up[0] if up else min(q, key=q.get)
    return n, f'{round(ph * 8)}/8  {NAME[n]}' + (' up' if up else ' lands')


def arrow(x1, x2, y, c, w=2.5):
    return ln(x1, y, x2 - 6, y, c, w) + f'<path d="M{x2:.1f},{y:.1f} l-8,-5 v10 Z" fill="{c}"/>'


def during(k=56, gap=92):
    """The right fore's step at lift-off, half way and landing, over one fixed ground, so what moved can be measured."""
    n, b, g = ORDER[3]
    x0, top, out = 116, 1.66 * k, ''
    last = top + 2 * gap
    for m, mb, mg in ORDER[:3]:
        q = (g + DUTY - mg + 1e-9) % 1
        hx = x0 + (-mb + HIP * TL.leg_pose(q)[0]) * k
        out += ln(hx, top - .3 * k, hx, last + 4, COL[m], 1.8, 'stroke-dasharray="3 4"')
    for i, (f, word) in enumerate(((0.0, 'lifts off'), (.5, 'swings past'), (1 - 1e-6, 'lands'))):
        gy, moved = top + i * gap, f * (1 - DUTY) * STRIDE
        out += ln(4, gy, 232, gy, '#a8987c', 1.4) + yak(x0 + moved * k, gy, k, g + DUTY + f * (1 - DUTY), n)
        out += t(240, gy - 24, word, 13, COL[n], 'start', 700) + t(240, gy - 8, f'body +{100 * moved:.1f} cm' if i else 'body 0 cm', 11.5)
    hoof = x0 + (-b - HIP * TL.REACH) * k
    return M.svg(330, last + 24, out + arrow(hoof, hoof + STRIDE * k, last + 14, COL[n]) + t(240, last + 18, f'hoof +{100 * STRIDE:.0f} cm', 11.5, COL[n], 'start', 700))


DURING = ('The body never stops: it rolls 17.5 cm forward over three standing hooves, which stay on their dotted lines. In the same time '
          'the fourth hoof covers 70 cm: slowly at first, fast past the middle, slowly again to land.')


def bend():
    """Seen from above, walking right: one stance of the right hind leg while the yak turns 50 degrees. Left, its leg is fixed to
    the body; right, its hoof is pinned to the ground."""
    k, turn, out = 56, 50, ''
    b = ORDER[2][1]
    R = DUTY * STRIDE / math.radians(turn)                         # the bend's radius: one stance walks 0.525 m round it

    def at(x0, f, ahead, side):
        """A point of the body (metres ahead and to the right of its middle) on the page, at fraction f of the stance."""
        h = math.radians(turn * (f - .5))                          # heading, clockwise
        return (x0 + (R * math.sin(h) + ahead * math.cos(h) - side * math.sin(h)) * k,
                58 + (R * (1 - math.cos(h)) + ahead * math.sin(h) + side * math.cos(h)) * k)

    for x0, word, c in ((80, 'fixed to the body: slides', M.RULE), (248, 'pinned: stays put', COL['RR'])):
        for f in (0, 1):
            x, y = at(x0, f, 0, 0)
            look = 'fill="none" stroke="#7a5238" stroke-width="1.6" stroke-dasharray="4 3"' if f == 0 else 'fill="#7a5238" fill-opacity=".38" stroke="#7a5238" stroke-width="1.6"'
            out += (f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn * (f - .5)}) scale({k / 100})"><path vector-effect="non-scaling-stroke" {look} '
                    'd="M-92,-18 Q-95,-30 -60,-32 L40,-34 Q70,-30 76,-15 L104,-12 Q116,0 104,12 L76,15 Q70,30 40,34 L-60,32 Q-95,30 -92,18 Z"/></g>')
        pin = at(x0, .5, -b, .3)
        hoofs = [at(x0, i / 20, -b + HIP * TL.leg_pose(min(DUTY * i / 20, DUTY - 1e-6))[0], .3) for i in range(21)] if c == M.RULE else [pin, pin]
        out += poly(hoofs, c, 4) if c == M.RULE else ''
        for f, q in ((0, hoofs[0]), (1, hoofs[-1])):
            hip = at(x0, f, -b, .3)
            out += ln(*hip, *q, M.INK, 2.2) + f'<circle cx="{hip[0]:.1f}" cy="{hip[1]:.1f}" r="2.6" fill="{M.INK}"/><circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="5" fill="{c}"/>'
        out += t(x0, 133, word, 11, c, 'middle', 700)
    return M.svg(330, 138, out)


def uphill():
    cx, gy, a = 160, 98, 12
    ground = lambda x: gy - math.tan(math.radians(a)) * (x - cx)
    return M.svg(330, 134, ln(0, ground(0), 330, ground(330), '#8b7c66', 2) + yak(cx, gy, 55, .5 + (1 - DUTY) * M.AIR, None, ground, a)
                 + t(324, 126, 'body tilts, legs stay upright', 11, M.INK, 'end'))


NOTE = (f'<p class="note"><b style="color:{RED}">Watch line {FIRST}.</b> It is painted on the ground. The left hind hoof %s, while the yak walks on past. '
        f'One cycle: {CYCLE} seconds, {STRIDE:.2f} m. Raised hooves are drawn three times higher than in the level.</p>')
CREDIT = ('We found no study of a walking yak; the timing is fitted to 17 dairy cows. <sup>2</sup> Diagrams and legs computed from the level’s own walk. '
          'Yaks painted by Codex; frames after Eadweard Muybridge. World Foundry, 2026.')


def panels():
    """Title, drawing and words of every panel, in reading order; each page numbers the ones it shows."""
    return {'beats': ('Four beats, always in this order', M.footfall(), 'Left hind, left fore, right hind, right fore, a quarter cycle apart. Almost every walking four-footed animal does this. <sup>1</sup>'),
            'slide': ('A planted hoof stays put', M.slide(), 'Swing the legs like pendulums and every hoof skates: ours slid 23.9 cm a step. Now each stays where it lands.'),
            'leg': ('One leg, one cycle', M.one_leg(), 'Down for ¾ of the cycle, up for ¼. While it is down, the leg angle is the <i>arcsine</i> of how far the hoof is from the hip.'),
            'distance': ('Distance, not time', M.distance(), 'Count metres walked, never seconds, and a hoof on the ground, the thick lines, stays put at any pace. Never count down: on the way home, our yaks’ legs ran backwards.'),
            'bend': ('Round a bend', bend(), 'Seen from above. When the body turns, its hooves must not turn with it: ours swept up to 60 cm. Pin each hoof to the ground and tilt the leg to reach it.'),
            'uphill': ('Uphill', uphill(), 'Tilt the body and its hips move with it. The legs stay upright; each hoof takes the ground’s height at its own spot.'),
            'gaits': ('Same legs, other gaits', M.gaits(), 'Change when each leg starts, and how long it stays down, and the same rig can pace or trot. <sup>3</sup>'),
            'forth': ('The Forth that moves a hoof', f'<pre>{html.escape(FORTH)}</pre>', 'Level script, shortened, names for numbers.')}


def page(wide, full=False):
    img, bg = M.hero('thangka', full)
    P = panels()
    P['during'] = ('During each step', during() if wide else during(42, 70), DURING)
    show = lambda n, key: M.panel(n, *P[key])
    hero = f'<div class="hero"><img alt="A painted yak walking to the right: the near foreleg is raised and the other three hooves are on the ground" src="{img}">'
    fact = '<b>46.6 %</b>of the walking animals checked in museums, textbooks and toy shops had their legs in the wrong place. <sup>1</sup>'
    sub = '<div class="sub">Animating four-footed animals, from the monastery clock Cloudgate Gompa</div>'
    srcs = ' &nbsp; '.join(f'<sup>{i}</sup> <a href="{u}">{n}</a>' for i, (n, u) in enumerate(SRC, 1))
    if wide:
        strip = film([i / 8 for i in range(8)], 1616, 71, eighth) + NOTE % 'lands on it at 0/8 and stays there until 6/8'
        body = (f'<div class="top"><div class="left"><div><h1>How a yak walks</h1>{sub}</div><div class="fact">{fact} This one is right.</div>{show(1, "beats")}</div>{hero}</div>'
                f'<div class="left right">{show(2, "during")}{show(3, "slide")}</div></div><div class="strip">{strip}</div>'
                f'<div class="grid">{"".join(show(4 + i, k) for i, k in enumerate(("leg", "distance", "bend", "uphill", "gaits", "forth")))}</div>')
        css = ('.sheet{width:1680px;height:1188px;padding:22px 32px 12px}.top{display:grid;grid-template-columns:318px 1fr 372px;gap:22px;grid-template-rows:628px;height:628px}.right section:last-child svg{width:76%;margin:0 auto}h1{font-size:62px}.sub{font-size:15px;margin:8px 0 0}'
               '.left{display:flex;flex-direction:column;justify-content:space-between}.hero{display:flex;align-items:center}.hero img{width:100%}.fact b{font-size:40px;display:block}'
               '.grid{grid-template-columns:repeat(5,1fr) 1.28fr;gap:16px}pre{font-size:9.9px}p{font-size:12.4px}')
    else:
        strip = film([g + DUTY + (1 - DUTY) * M.AIR - 1 for _, _, g in ORDER], 1112, 88, lambda ph: next(
            (n, f'{i}  {NAME[n]} in the air') for i, (n, _, g) in enumerate(ORDER, 1) if (ph - g) % 1 > DUTY + 1e-9))
        strip += NOTE % 'comes down on it after step 1 and stays there through steps 2, 3 and 4'
        body = (f'<h1>How a yak walks</h1>{sub}{hero}<div class="fact" style="position:absolute;left:16px;top:14px;width:190px">{fact}</div>'
                f'<div class="fact" style="position:absolute;right:16px;bottom:12px;width:180px;text-align:right">This one is right: three hooves down, right fore in the air.</div></div><div class="strip">{strip}</div>'
                f'<div class="grid">{"".join(show(1 + i, k) for i, k in enumerate(("beats", "during", "slide", "leg", "distance", "bend", "uphill", "gaits", "forth")))}</div>')
        css = ('.sheet{width:1188px;height:1680px;padding:28px 38px 14px}h1{font-size:64px}.sub{font-size:19px;margin:6px 0 10px}.hero{position:relative;height:366px}.hero img{height:100%;margin:0 auto}'
               '.fact b{font-size:38px;display:block}.grid{grid-template-columns:repeat(3,1fr);gap:8px 18px}pre{font-size:10.8px}p{font-size:12.6px}')
    return f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>How a yak walks: {"landscape" if wide else "portrait"} mockup</title><style>
@page{{size:{"420mm 297mm" if wide else "297mm 420mm"};margin:0}}*{{box-sizing:border-box}}body{{margin:0;background:#6b635a;font-family:"DejaVu Sans",Verdana,sans-serif;color:{M.INK}}}
.sheet{{margin:0 auto;background:{M.PAPER};overflow:hidden;display:flex;flex-direction:column}}h1{{font-family:"DejaVu Serif",Georgia,serif;font-weight:700;line-height:.98;margin:0;color:{M.RULE}}}.sub{{line-height:1.4}}
.hero{{background:{bg};border:1px solid #d9cdb5;overflow:hidden}}.hero img{{display:block}}.fact{{font-size:14.5px;line-height:1.38}}.fact b{{font-family:"DejaVu Serif",Georgia,serif;line-height:1.15;color:{M.RULE}}}
.strip{{margin:10px 0 0}}.grid{{display:grid}}section{{border-top:3px solid {M.RULE};padding-top:5px}}h2{{font:700 16px/1.2 "DejaVu Serif",Georgia,serif;margin:0 0 4px}}h2 b{{color:{M.RULE}}}p{{line-height:1.34;margin:3px 0 0}}svg{{display:block}}
pre{{background:#2b2320;color:#f3e6c8;font-family:"DejaVu Sans Mono",monospace;line-height:1.36;padding:7px 8px;margin:0;border-radius:4px}}sup{{font-size:9px}}
footer{{display:flex;gap:14px;align-items:center;font-size:11.5px;line-height:1.45;margin-top:auto}}footer img{{width:56px;display:block}}a{{color:#1d5c8a}}{css}.note{{font-size:12.4px;text-align:center;margin:2px 0 9px}}
</style>{defs()}<div class="sheet">{body}<footer><a href="{VIDEO}"><img alt="QR code: watch our yak walk" src="{M.qr(VIDEO)}"></a><div><a href="{VIDEO}">Watch it walk</a> &nbsp; {srcs}<br>{CREDIT}</div></footer></div></html>'''


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    for name, size in (('landscape', '1680,1188'), ('portrait', '1188,1680')):
        out = HERE / f'{name}.html'
        out.write_text(page(name == 'landscape'))
        with tempfile.TemporaryDirectory(dir=Path.home() / 'tmp') as prof:
            subprocess.run([shutil.which('google-chrome') or 'chromium', '--headless=new', '--no-sandbox', '--disable-gpu', f'--user-data-dir={prof}', '--hide-scrollbars',
                            f'--window-size={size}', f'--screenshot={out.with_suffix(".png")}', out.as_uri()], check=True, capture_output=True, timeout=120)
        print(out.name, out.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
