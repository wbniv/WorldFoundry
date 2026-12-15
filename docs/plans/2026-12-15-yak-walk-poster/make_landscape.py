#!/usr/bin/env python3
"""Build the landscape mockup, landscape.html and its PNG: one whole step cycle in 24 frames.

Four columns, one per step; time runs down the page, so a planted hoof stays on one vertical line. The natural-history
painting is the hero; the frames carry the Himalayan-style body (art/body-thangka.png, painted without legs) over legs
posed by the level's walk.
    python3 make_landscape.py [-h]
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

ROWS, CYCLE = 6, 1.6                              # frames per step; seconds per cycle (the gait study's walk)
W, H, K = 1140, 852, 86                           # the grid's size, and pixels a metre
CW, TOP, RH = W / 4, 34, (852 - 34) / ROWS
# where the painted body sits: image pixels a metre, and the image point over the middle of the hips at ground level
BODY_K, BODY_X, BODY_GROUND = 535, 655, 905
HIDE, FAR = '#1d1d3d', '#50517f'


def sprite(width=440):
    """The painted body with its white background made transparent."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im = Image.open(ART / 'art/body-thangka.png').convert('RGB')
    flood = im.copy()
    for p in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 2, im.height - 1)]:
        ImageDraw.floodfill(flood, p, (255, 0, 255), thresh=60)
    r, g, b = flood.split()
    mask = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 * (v == 255)), b.point(lambda v: 255 * (v == 255))),
                               g.point(lambda v: 255 * (v == 0))).point(lambda v: 255 - v)
    im.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)))
    size = im.size
    im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)                 # full colour: a small palette loses the indigo and the green
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), size


def leg(x, gy, q, n, up, K=K):
    """One leg at cycle position q; `up` marks the swinging leg, the only one drawn in its colour. K: pixels a metre."""
    near, fore = n[1] == 'R', n[0] == 'F'
    r, lift = TL.leg_pose(q)
    h = TL.LIFT * lift * SHOW_LIFT
    hy, fx, fy = gy - HIP * math.sqrt(1 - r * r) * K, x + HIP * r * K, gy - h * K
    bend = h * K * (.75 if fore else -.6)
    kx, ky = (x + fx) / 2 + bend, (hy + fy) / 2
    c, w = (COL[n] if up else HIDE if near else FAR), (9 * K / 86 if near else 7 * K / 86)
    return (ln(x, hy, kx, ky, c, w * 1.25) + ln(kx, ky, fx, fy - 5, c, w * .8)
            + f'<path d="M{fx - w * .6:.1f},{fy - 7:.1f} L{fx + w * .55:.1f},{fy - 7:.1f} L{fx + w * 1.05:.1f},{fy:.1f} L{fx - w * .7:.1f},{fy:.1f} Z" fill="{COL[n]}" stroke="#f7f1e4" stroke-width=".8"/>')


def frames():
    href, (iw, ih) = sprite()
    s = K / BODY_K
    out = f'<defs><image id="body" href="{href}" width="{iw * s:.1f}" height="{ih * s:.1f}"/></defs>'
    for c, (n, b, g) in enumerate(ORDER):
        x0 = c * CW
        start = g + DUTY                                           # this step begins when its hoof lifts off
        mid = (start + (1 - DUTY) / 2) * STRIDE                    # the window stands still while the yak walks through it
        sx = lambda m: x0 + CW / 2 - 8 + (m - mid) * K
        if c % 2 == 0:
            out += f'<rect x="{x0:.1f}" y="0" width="{CW:.1f}" height="{H}" fill="#efe5d0"/>'
        out += t(x0 + CW / 2, 22, f'Step {c + 1}: {NAME[n]}', 17, COL[n], 'middle', 700)
        for m, mb, mg in ORDER:                                    # the standing hooves' spots, one straight line each
            if m != n:
                land = math.floor(start - mg + 1e-9) + mg
                fx = sx((land + DUTY / 2) * STRIDE - mb)
                out += ln(fx, TOP + RH * .62, fx, H - 4, COL[m], 1.6, 'stroke-dasharray="3 5" opacity=".75"')
        trail = []
        for i in range(ROWS):
            q, gy = DUTY + (1 - DUTY) * i / ROWS, TOP + (i + 1) * RH - 5
            phase = g + q
            bx = sx(phase * STRIDE)
            out += ln(x0 + 8, gy, x0 + CW - 8, gy, '#a8987c', 1.2)
            far = [o for o in ORDER if o[0][1] == 'L']
            near = [o for o in ORDER if o[0][1] == 'R']
            out += ''.join(leg(bx - lb * K, gy, (phase - lg) % 1, ln_, ln_ == n) for ln_, lb, lg in sorted(far + near, key=lambda o: (o[0] == n, o[0][1] == 'R')))
            out += f'<use href="#body" x="{bx - BODY_X * s:.1f}" y="{gy - BODY_GROUND * s:.1f}"/>'
            out += t(x0 + 10, gy - 8, str(c * ROWS + i + 1), 13, '#75685a', 'start', 700)
            r, lift = TL.leg_pose(q)
            trail.append((bx - b * K + HIP * r * K, gy))
    return M.svg(W, H, out)


def painted(x, gy, k, phase, ground=None, tilt=0.0):
    """A painted yak at `phase` for the small panels, on a level line or (ground, tilt in degrees) on a slope."""
    g, s = math.tan(math.radians(tilt)), k / BODY_K
    out = ''
    for n, b, lag in sorted(ORDER, key=lambda o: ((phase - o[2]) % 1 > DUTY + 1e-9, o[0][1] == 'R')):
        q, hx = (phase - lag) % 1, x - (b + HIP * g) * k
        fx = hx + HIP * TL.leg_pose(q)[0] * k
        out += leg(hx, ground(fx) if ground else gy, q, n, q > DUTY + 1e-9, k)
    return out + f'<g transform="rotate({-tilt} {x} {gy}) translate({x - BODY_X * s:.1f} {gy - BODY_GROUND * s:.1f}) scale({k / K:.4f})"><use href="#body"/></g>'


def stop():
    up = .5 + (1 - DUTY) * M.AIR
    return M.svg(330, 118, ln(6, 92, 324, 92, '#8b7c66', 1.5) + painted(86, 92, 56, up) + painted(246, 92, 56, .5)
                 + t(86, 109, 'anywhere: 3 down', 11, M.RULE, 'middle', 700) + t(246, 109, 'on a quarter: 4 down', 11, COL['RR'], 'middle', 700))


def uphill():
    cx, gy, a = 160, 98, 12
    ground = lambda x: gy - math.tan(math.radians(a)) * (x - cx)
    return M.svg(330, 134, ln(0, ground(0), 330, ground(330), '#8b7c66', 2) + painted(cx, gy, 56, .5 + (1 - DUTY) * M.AIR, ground, a)
                 + t(324, 126, 'body tilts, legs stay upright', 11, M.INK, 'end'))


def page():
    img, bg = M.hero('plate')
    P = [M.panel(1, 'One leg, one cycle', M.one_leg(), 'On the ground for ¾ of the cycle, in the air for ¼. While it is down, the leg angle is the <i>arcsine</i> of how far the hoof is from the hip.'),
         M.panel(2, 'Stopping without a shuffle', stop(), 'Every quarter cycle one hoof has just landed and the next has not yet lifted. End each walk there and the yak stands on four feet.'),
         M.panel(3, 'Uphill', uphill(), 'Tilt the body to the slope and its hips move with it. The legs stay upright, and each hoof takes the ground’s height at its own spot.'),
         M.panel(4, 'Same legs, other gaits', M.gaits(), 'Change when each leg starts, and how long it stays down, and the same rig can pace or trot. <sup>3</sup>'),
         M.panel(5, 'The Forth that moves a hoof', f'<pre>{html.escape(FORTH)}</pre>', '')]
    srcs = '<br>'.join(f'<sup>{i}</sup> <a href="{u}">{n}</a>' for i, (n, u) in enumerate(SRC, 1))
    fps = 4 * ROWS / CYCLE
    return f'''<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>How a yak walks: landscape mockup</title><style>
@page{{size:420mm 297mm;margin:0}}*{{box-sizing:border-box}}body{{margin:0;background:#6b635a;font-family:"DejaVu Sans",Verdana,sans-serif;color:{M.INK}}}
.sheet{{width:1680px;height:1188px;margin:0 auto;background:{M.PAPER};padding:26px 32px 18px;overflow:hidden}}.top{{display:flex;gap:26px;height:872px}}.left{{width:450px;display:flex;flex-direction:column}}
h1{{font:700 47px/1 "DejaVu Serif",Georgia,serif;margin:0;color:{M.RULE};white-space:nowrap}}.sub{{font-size:15.5px;margin:8px 0 10px;line-height:1.35}}
.hero{{background:{bg};border:1px solid #d9cdb5}}.hero img{{width:100%;display:block}}.fact{{display:flex;gap:12px;align-items:center;font-size:13.5px;line-height:1.36;margin:9px 0}}.fact b{{font:700 36px/1 "DejaVu Serif",Georgia,serif;color:{M.RULE};white-space:nowrap}}
.right p.how{{font-size:13.5px;margin:4px 0 0;text-align:center}}.grid{{display:grid;grid-template-columns:repeat(5,1fr);gap:18px;margin-top:10px}}section{{border-top:3px solid {M.RULE};padding-top:6px}}
h2{{font:700 16px/1.2 "DejaVu Serif",Georgia,serif;margin:0 0 5px}}h2 b{{color:{M.RULE}}}p{{font-size:12.6px;line-height:1.36;margin:4px 0 0}}svg{{display:block}}
pre{{background:#2b2320;color:#f3e6c8;font:9.9px/1.4 "DejaVu Sans Mono",monospace;padding:8px;margin:0;border-radius:4px}}sup{{font-size:9px}}
.end{{display:flex;gap:12px;align-items:center;font-size:11.5px;line-height:1.5;margin-top:auto}}.end img{{width:74px;display:block}}a{{color:#1d5c8a}}
</style><div class="sheet"><div class="top"><div class="left"><h1>How a yak walks</h1><div class="sub">Animating four-footed animals, from the monastery clock Cloudgate Gompa</div>
<div class="hero"><img alt="A painted yak walking to the right: the near foreleg is raised and the other three hooves are on the ground" src="{img}"></div>
<div class="fact"><b>46.6 %</b><span>of the walking animals checked in museums, textbooks and toy shops had their legs in the wrong place. <sup>1</sup> This one is right.</span></div>
<section><h2>A planted hoof stays put</h2><div style="width:78%;margin:0 auto">{M.slide()}</div><p>Swing the legs like pendulums and every hoof skates: ours slid 23.9 cm a step. Now each stays where it lands.</p></section>
<div class="end"><a href="{VIDEO}"><img alt="QR code: watch our yak walk" src="{M.qr(VIDEO)}"></a><div><a href="{VIDEO}">Watch it walk</a><br>{srcs}<br>We found no study of a walking yak; the timing is fitted to 17 dairy cows. <sup>2</sup></div></div></div>
<div class="right" style="width:{W}px">{frames()}</div></div>
<p style="text-align:right;font-size:13px;margin-top:2px"><b>Read down each column.</b> The dotted lines are hooves on the ground: they never move. {4 * ROWS} frames at {fps:.0f} a second are one cycle, {CYCLE} s and {STRIDE:.2f} m. Hooves are drawn lifted three times higher than in the level.</p>
<div class="grid">{''.join(P)}</div></div></html>'''


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    out = HERE / 'landscape.html'
    out.write_text(page())
    with tempfile.TemporaryDirectory(dir=Path.home() / 'tmp') as prof:
        subprocess.run([shutil.which('google-chrome') or 'chromium', '--headless=new', '--no-sandbox', '--disable-gpu', f'--user-data-dir={prof}', '--hide-scrollbars',
                        '--window-size=1680,1188', f'--screenshot={out.with_suffix(".png")}', out.as_uri()], check=True, capture_output=True, timeout=120)
    print(out.name, out.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
