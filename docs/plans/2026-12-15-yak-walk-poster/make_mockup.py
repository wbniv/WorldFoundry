#!/usr/bin/env python3
"""The diagrams and shared numbers of the yak poster, drawn from the level's walk; make_posters.py lays them out."""
import argparse
import base64
import html
import io
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'reference/yak-walk-poster'
sys.path.insert(0, str(ART))
from pose_guide import L, PHASE, TL  # noqa: E402

INK, PAPER, RULE = '#2b2320', '#f7f1e4', '#9a3b26'
COL = {'RL': '#2a6fdb', 'FL': '#d4511e', 'RR': '#0b8f74', 'FR': '#b87a00'}
NAME = {'RL': 'left hind', 'FL': 'left fore', 'RR': 'right hind', 'FR': 'right fore'}
ORDER = [(t, back, lag) for t, _, back, lag in TL.YAK_LEGS]
HIP, REACH, DUTY, STRIDE = L.YAK_HIP, TL.REACH, TL.DUTY, TL.STRIDE
DEG = math.degrees(math.asin(REACH))


def svg(w, h, body):
    return f'<svg viewBox="0 0 {w} {h}" width="100%" role="img">{body}</svg>'


def t(x, y, s, size=12, fill=INK, anchor='start', weight=400, extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{html.escape(s)}</text>'


def ln(x1, y1, x2, y2, c=INK, w=1.5, extra=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>'


def poly(pts, c, w=2, extra=''):
    return f'<polyline fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" {extra}/>'


SHOW_LIFT = 3                # drawings lift a swinging hoof this many times higher than the level's 6 cm, and say so
AIR = .7                    # how far through its swing a raised leg is drawn: past the middle, so no other leg hides it


def leg(x, gy, k, q, c, w=6, fore=True):
    """One leg at cycle position q: hip over x, ground at gy, k pixels a metre. A raised leg bends, its hoof lifted SHOW_LIFT times."""
    r, lift = TL.leg_pose(q)
    up = TL.LIFT * lift * SHOW_LIFT
    hy, fx, fy = gy - HIP * math.sqrt(1 - r * r) * k, x + HIP * r * k, gy - up * k
    bend = up * k * (.75 if fore else -.6)                         # a knee bends forwards, a hock backwards
    out = poly([(x, hy), ((x + fx) / 2 + bend, (hy + fy) / 2), (fx, fy - w * .6)], c, w, 'stroke-linecap="round"')
    return out + f'<rect x="{fx - w * .9:.1f}" y="{fy - w * .85:.1f}" width="{w * 2:.1f}" height="{w * .85:.1f}" rx="1.5" fill="{c}"/>'


def yak(x, gy, k, phase, hi=None):
    """A plain outline yak walking right, its legs where the level puts them at `phase`."""
    def one(n, b, g):
        near = n[1] == 'R'
        c = COL[n] if hi in (None, n) else ('#b3a58f' if near else '#cfc3ae')      # with `hi`, only that leg keeps its colour
        return leg(x - b * k, gy, k, phase - g, c, max(6, k * .095) if near else max(4, k * .07), n[0] == 'F')
    legs = ''.join(one(*o) for o in sorted(ORDER, key=lambda o: (o[0] == hi, o[0][1] == 'R')))
    P = lambda a, b: f'{x + a * k:.1f},{gy - b * k:.1f}'
    body = (f'<path fill="#4a3a32" d="M{P(-.98, .95)} C{P(-.95, 1.35)} {P(-.4, 1.3)} {P(.1, 1.36)} C{P(.35, 1.62)} {P(.7, 1.5)} {P(.82, 1.2)} '
            f'C{P(1.0, 1.2)} {P(1.25, .98)} {P(1.3, .82)} C{P(1.28, .68)} {P(1.12, .7)} {P(1.0, .8)} C{P(.9, .62)} {P(.8, .64)} {P(.7, .58)} L{P(-.85, .58)} Z"/>'
            f'<path fill="none" stroke="#b9a888" stroke-width="{.05 * k:.1f}" stroke-linecap="round" d="M{P(.97, 1.15)} C{P(1.2, 1.2)} {P(1.22, 1.35)} {P(1.1, 1.48)}"/>'
            f'<path fill="none" stroke="#4a3a32" stroke-width="{.09 * k:.1f}" stroke-linecap="round" d="M{P(-.95, 1.05)} Q{P(-1.12, .8)} {P(-1.05, .5)}"/>')
    return legs + body


def strip():
    """The four steps of a cycle, one hoof in the air in each."""
    gy, k, out = 156, 98, ln(0, 156, 1110, 156, '#8b7c66', 1.5)
    for i, (n, b, g) in enumerate(ORDER):
        x, q = 128 + i * 280, DUTY + (1 - DUTY) * AIR
        out += yak(x, gy, k, g + q, n)
        r, lift = TL.leg_pose(q)
        fx, fy = x - b * k + HIP * r * k, gy - TL.LIFT * lift * SHOW_LIFT * k
        out += f'<ellipse cx="{fx + 2:.1f}" cy="{fy - 4:.1f}" rx="19" ry="15" fill="none" stroke="{COL[n]}" stroke-width="2" stroke-dasharray="4 3"/>'
        out += t(x, gy + 19, f'{i + 1}  {NAME[n]} in the air', 15, COL[n], 'middle', 700)
    return svg(1110, 198, out + t(555, 194, 'Between one step and the next, all four hooves are down. Hooves are drawn lifted three times higher than in the level.', 11.5, '#75685a', 'middle'))


def bars(rows, w=330, rh=22, x0=78, title=None, duty=None):
    out, W = '', w - x0 - 6
    for i, (n, lag, d) in enumerate(rows):
        y = 8 + i * rh
        out += t(x0 - 8, y + 12, NAME[n], 12, COL[n], 'end', 700) + f'<rect x="{x0}" y="{y}" width="{W}" height="{rh - 7}" fill="#e6dcc8"/>'
        for s in (lag - 1, lag):
            a, b = max(0, s), min(1, s + d)
            if b > a:
                out += f'<rect x="{x0 + a * W:.1f}" y="{y}" width="{(b - a) * W:.1f}" height="{rh - 7}" fill="{COL[n]}"/>'
    return out, 8 + len(rows) * rh


def footfall():
    b, y = bars([(n, g, DUTY) for n, _, g in ORDER])
    for i, q in enumerate((0, .25, .5, .75, 1)):
        x = 78 + q * 246
        b += ln(x, 6, x, y, '#fff', 1, 'stroke-dasharray="2 3"') + t(x, y + 12, ('0', '¼', '½', '¾', '1')[i], 11, INK, 'middle')
    b += t(201, y + 27, 'one cycle: 0.70 m walked', 11, INK, 'middle')
    return svg(330, y + 32, b)


def old_slide(q):                      # metres the planted hoof had moved at fraction q (0 to .5) of the old cycle
    amp = math.tau * .07
    return 1.5 * q + HIP * (math.sin(amp * math.cos(math.tau * q)) - math.sin(amp))


def slide():
    X, Y = (lambda q: 40 + q * 280), (lambda cm: 118 - cm * 4.1)
    out = ''.join(ln(40, Y(c), 320, Y(c), '#d9cdb5', 1) + t(34, Y(c) + 4, str(c), 11, INK, 'end') for c in (0, 10, 20))
    out += poly([(X(i / 80), Y(100 * old_slide(i / 160))) for i in range(81)], RULE, 3.5) + ln(X(0), Y(0), X(1), Y(0), COL['RR'], 5)
    out += t(X(.97), Y(23.9) - 5, f'before: {100 * old_slide(.5):.1f} cm', 14, RULE, 'end', 700) + t(X(.5), Y(0) - 8, 'now: 0.0 cm', 14, COL['RR'], 'middle', 700)
    out += t(40, 12, 'cm slid since landing', 11) + t(180, 136, 'landing  →  lift-off', 11, INK, 'middle')
    return svg(330, 142, out)


def one_leg():
    k, gy, hx = 150, 116, 165
    out = ln(10, gy, 320, gy, '#8b7c66', 1.5)
    path = [(hx + HIP * TL.leg_pose(DUTY + i / 40 * .2499)[0] * k, gy - TL.LIFT * TL.leg_pose(DUTY + i / 40 * .2499)[1] * k) for i in range(41)]
    for i in range(7):
        q = DUTY * i / 6
        r, _ = TL.leg_pose(min(q, DUTY - 1e-6))
        out += ln(hx, gy - HIP * math.sqrt(1 - r * r) * k, hx + HIP * r * k, gy, COL['RR'], 5 if i in (0, 6) else 2.5, f'opacity="{1 if i in (0, 6) else .45}"')
    out += poly(path, COL['FR'], 3, 'stroke-dasharray="5 4"') + f'<circle cx="{hx}" cy="{gy - HIP * k:.1f}" r="5" fill="{INK}"/>'
    out += t(hx, 18, 'hip', 12, INK, 'middle', 700) + t(hx + 52, 60, f'{DEG:.0f}° ahead', 12, COL['RR'], 'start', 700) + t(hx - 52, 60, f'{DEG:.0f}° behind', 12, COL['RR'], 'end', 700)
    out += t(hx + 34, gy + 15, 'lands', 12, COL['RR'], 'start', 700) + t(hx - 34, gy + 15, 'lifts off', 12, COL['RR'], 'end', 700)
    out += t(hx, gy + 30, 'then swings forward, 6 cm off the ground', 11, COL['FR'], 'middle', 700)
    return svg(330, 150, out)


def distance():
    """The same walk at a changing speed: phase follows the distance, so each landing spot is fixed."""
    out, T = '', 12.0
    dist = lambda s: 2.1 * (s / T - .55 * math.sin(math.tau * s / T) / math.tau * 1.6)
    X, Y = (lambda s: 40 + s / T * 280), (lambda m: 100 - (m + .35) * 27)
    for n, b, g in ORDER:
        if n not in ('RR', 'FR'):
            continue
        pts, run, planted = [], [], None
        for i in range(601):
            s = T * i / 600
            d = dist(s)
            q = (d / STRIDE - g) % 1
            m = d - b + HIP * TL.leg_pose(q)[0]
            if planted is not None and (q < DUTY) != planted:
                out += poly(run, COL[n], 4 if planted else 1.3)
                run = run[-1:]
            planted = q < DUTY
            run.append((X(s), Y(m)))
        out += poly(run, COL[n], 4 if planted else 1.3)
    out += t(40, 12, 'metres along the path', 11) + t(180, 136, 'slow   →   fast   →   slow', 11, INK, 'middle')
    return svg(330, 142, out)


def stop():
    return svg(330, 118, ln(6, 92, 324, 92, '#8b7c66', 1.5) + yak(88, 92, 52, .5 + (1 - DUTY) * AIR) + yak(245, 92, 52, .5)
               + t(88, 108, 'anywhere: 3 down', 11, RULE, 'middle', 700) + t(245, 108, 'on a quarter: 4 down', 11, COL['RR'], 'middle', 700))


def uphill():
    """As timeline.yak_legs does it: the body pitches with the slope, the legs keep to the vertical, each hoof at its own height."""
    k, g, cx, gy, ph, out = 52, math.tan(math.radians(12)), 165, 98, .5 + (1 - DUTY) * AIR, ''
    ground = lambda x: gy - g * (x - cx)
    for n, b, lag in sorted(ORDER, key=lambda o: o[0][1] == 'R'):
        hx = cx - (b + HIP * g) * k
        fx = hx + HIP * TL.leg_pose(ph - lag)[0] * k
        out += leg(hx, ground(fx), k, ph - lag, COL[n], 6 if n[1] == 'R' else 4, n[0] == 'F')
    body = yak(cx, gy, k, ph)
    body = body[body.index('<path'):]
    return svg(330, 134, ln(0, ground(0), 330, ground(330), '#8b7c66', 2) + out + f'<g transform="rotate(-12 {cx} {gy})">{body}</g>'
               + t(324, 126, 'body tilts, legs stay upright', 11, INK, 'end'))


def gaits():
    out = ''
    rows = [('Walk', {n: g for n, _, g in ORDER}, DUTY), ('Pace', {'RL': 0, 'FL': 0, 'RR': .5, 'FR': .5}, .5), ('Trot', {'RL': 0, 'FR': 0, 'RR': .5, 'FL': .5}, .5)]
    for i, (name, lag, d) in enumerate(rows):
        y = 6 + i * 43
        out += t(0, y + 20, name, 14, INK, 'start', 700)
        for j, n in enumerate(('RL', 'FL', 'RR', 'FR')):
            for s in (lag[n] - 1, lag[n]):
                a, b = max(0, s), min(1, s + d)
                if b > a:
                    out += f'<rect x="{46 + a * 130:.1f}" y="{y + j * 8.5:.1f}" width="{(b - a) * 130:.1f}" height="6.5" fill="{COL[n]}"/>'
        out += t(186, y + 14, ('each leg ¼ later', 'same side together', 'diagonals together')[i], 12) + t(186, y + 29, ('four beats', 'two beats', 'two beats')[i], 11, '#75685a')
    return svg(330, 134, out)


# The level's shared `leg` word, read out of the shipped .lev, with names in place of its numbers. The cells are scratch
# mailboxes the word sets (timeline.leg_routine: rlwalked, rlstride, rllag, rlp, rln, rlu, rlf); the actor is the first
# leg the word leans, a caravan yak's left hind.
LEV = HERE.parents[2] / 'wflevels/monastery_village/monastery_village.lev'
CELLS = {'rlwalked': 'walked', 'rlstride': 'stride', 'rllag': 'lag', 'rlp': 'steps', 'rln': 'step', 'rlu': 'spot', 'rlf': 'back'}
LEGS = {'FL': 'left-fore-leg', 'FR': 'right-fore-leg', 'RL': 'left-hind-leg', 'RR': 'right-hind-leg'}


def level_script():
    """The director's Forth and the actors' runtime numbers (generate.py: scene order, counted from 1), from the .lev."""
    import re
    s = LEV.read_text()
    i = s.index('"\\\\ Cloudgate Gompa director')
    raw = s[i + 1:s.index('" }', i)]
    script = re.sub(r'\\(.)', lambda m: '\n' if m.group(1) == 'n' else m.group(1), raw)
    actors = {n: k for k, n in enumerate(re.findall(r"^\t\{ 'OBJ' \n\t\t\{ 'NAME' \"([^\"]+)\"", s, re.M), 1)}
    return script, actors


def cell_names():
    """Mailbox number -> poster name, for the leg word's cells."""
    P = TL.PROGRAM
    return {P.cell0 + P.names.index(k): v for k, v in CELLS.items()}


def forth():
    """Four lines of the shipped leg word, verbatim but for names, under the poster's comments."""
    import re
    script, actors = level_script()
    cell = cell_names()
    num = {v: k for k, v in cell.items()}
    word = script[script.index(': mg-rleg-0'):]
    lines = [x.strip() for x in word[:word.index('\n ;')].split('\n')[1:]]
    sets = lambda name: next(x for x in lines if x.endswith(f' {num[name]} mg!'))        # the line that sets that cell
    m = re.search(rf'^  ({num["back"]} mg@ asin-rev (\d+) mg-wa)$', script, re.M)      # the first leg the word leans
    leg = next(n for n, k in actors.items() if k == int(m.group(2)))
    name = lambda line: re.sub(r'\b(\d+)(?= mg[@!])', lambda g: cell.get(int(g.group(1)), g.group(1)), line)
    lean = name(m.group(1)).replace(f' {m.group(2)} mg-wa', f' {LEGS[leg[-2:]]} mg-wa')
    return ('\\ which step is this leg on?\n' + name(sets('steps')) + '\n' + name(sets('step')) + '\n\n'
            '\\ its hoof\'s one spot on the path for that step\n' + name(sets('spot')) + '\n\n'
            '\\ ( ... in the air: glide on to the next spot ... )\n\n'
            '\\ lean the leg from its hip to the hoof\n' + lean)


FORTH = forth()


def qr(url):
    import qrcode
    import qrcode.image.svg
    b = io.BytesIO()
    qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, border=1).save(b)
    return 'data:image/svg+xml;base64,' + base64.b64encode(b.getvalue()).decode()


def hero(style, full=False):
    """The painting on a flat paper colour: small and quantized for the mockups, full size for print."""
    from PIL import Image
    im = Image.open(ART / f'art/hero-{style}.png').convert('RGB')
    if not full:
        im.thumbnail((860, 574))
    paper = im.getpixel((6, 6))
    px = [paper if max(abs(a - b) for a, b in zip(p, paper)) < 26 else p for p in zip(*[iter(im.tobytes())] * 3)]
    im.frombytes(bytes(v for p in px for v in p))                # a flat background: a small palette would speckle the paper
    b = io.BytesIO()
    (im if full else im.quantize(112, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.FLOYDSTEINBERG)).save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), '#%02x%02x%02x' % paper


def panel(n, title, art, text):
    return f'<section><h2><b>{n}</b> {title}</h2>{art}<p>{text}</p></section>'


SRC = [('Horváth et al. 2009, Current Biology', 'https://arago.elte.hu/sites/default/files/QuadrupedGaitErrors_CB.pdf'),
       ('Tijssen et al. 2021, PLoS ONE', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8294546/'),
       ('University of Minnesota, Gaits: pace and trot', 'https://vanat.ahc.umn.edu/gaits/pace.html')]
VIDEO = ('https://github.com/wbniv/WorldFoundry/blob/2026-new-level/docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/'
         'yaks/gait-study.mp4')
