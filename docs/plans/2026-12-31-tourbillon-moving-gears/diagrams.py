"""Draws this plan's diagrams from the clock's own measurements (wflevels/triple_axis_tourbillon/joints.py).

    python3 docs/plans/2026-12-31-tourbillon-moving-gears/diagrams.py
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'wflevels/clock_common'), str(ROOT / 'wflevels/triple_axis_tourbillon')]
import joints  # noqa: E402

INK, BRASS, STEEL, RUBY, PAPER, NOTE = '#2b2a28', '#c8923c', '#8d98a5', '#b3263a', '#fbf8f1', '#5d594f'
METAL = {'geara': BRASS, 'gearb': STEEL, 'gearc': BRASS, 'geard': STEEL}
STYLE = f'font-family="system-ui,sans-serif" fill="{INK}"'


def svg(name, w, h, body):
    (HERE / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
                             f'<rect width="{w}" height="{h}" rx="10" fill="{PAPER}"/>\n' + '\n'.join(body) + '\n</svg>\n')


def text(x, y, s, size=16, anchor='start', colour=INK, weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" {STYLE.replace(INK, colour)}>{s}</text>'


def box(x0, y0, x1, y1, fill, extra=''):
    return f'<rect x="{min(x0, x1):.1f}" y="{min(y0, y1):.1f}" width="{abs(x1 - x0):.1f}" height="{abs(y1 - y0):.1f}" fill="{fill}" {extra}/>'


def side(ox, title, train_y, plate_y, note):
    """The stack edge-on, seen along the bar: the axle runs left to right, to scale."""
    k, cy = 330, 290
    X = lambda y: ox + 60 + (y + .12) * k
    Z = lambda z: cy - z * 190
    out = [text(ox + 230, 36, title, 20, 'middle', weight=700)]
    out.append(box(X(-.12), Z(.035), X(.86), Z(-.035), '#b9c0c8'))                              # the axle
    r = joints.R_BALANCE
    out.append(box(X(-.03), Z(r), X(.03), Z(-r), BRASS))                                          # the balance wheel
    out.append(f'<ellipse cx="{X(0):.1f}" cy="{cy}" rx="{.09 * k:.1f}" ry="{.09 * 190:.1f}" fill="{RUBY}"/>')
    train = joints.train()
    top, bottom = train[2], train[5]
    for x, z, rad, colour in ((0, 0, train[0][2], '#d9a94f'), (0, top[1], top[2], BRASS), (0, bottom[1], bottom[2], BRASS)):
        out.append(box(X(train_y - .025), Z(z + rad * .97), X(train_y + .025), Z(z - rad * .97), colour, f'stroke="{INK}" stroke-width="1"'))
    for z in (top[1], bottom[1]):
        out.append(box(X(train_y + .025), Z(z + .03), X(plate_y), Z(z - .03), STEEL))
    out.append(box(X(plate_y - .02), Z(top[1] + .04), X(plate_y + .02), Z(bottom[1] - .04), STEEL))
    out.append(box(X(plate_y - .03), Z(.09), X(plate_y + .03), Z(-.09), '#9a6a22'))
    y, a, b = Z(-1.1), X(.03), X(train_y - .025)
    out += [f'<path d="M{a:.1f} {y - 8:.1f}V{y + 8:.1f}M{b:.1f} {y - 8:.1f}V{y + 8:.1f}M{a:.1f} {y:.1f}H{b:.1f}" stroke="{RUBY}" stroke-width="2.5" fill="none"/>',
            text((a + b) / 2, y + 30, f'gap {train_y - .055:.2f}', 17, 'middle', RUBY, 700)]
    out += [text(X(0), Z(r) - 10, 'balance wheel', 14, 'middle', NOTE),
            text(X(train_y) + (12 if train_y < .3 else 0), Z(top[1] + top[2]) - 26 + (0 if train_y < .3 else 16), 'gears', 14, 'start' if train_y < .3 else 'middle', NOTE),
            text(X(plate_y) + 14, Z(.62), 'bar and arms', 14, 'start', NOTE), text(ox + 230, 575, note, 15, 'middle', NOTE)]
    return out


svg('gap.svg', 960, 600, [*side(0, 'Before', .46, .68, 'the bar holds the middle gear; the balance wheel does not'),
                          f'<path d="M480 60V560" stroke="#d8d1c0" stroke-width="1.5"/>',
                          *side(480, 'Now', joints.TRAIN_Y, joints.PLATE_Y, 'the middle gear is fixed to the balance wheel')])


def gear(cx, cy, r, teeth, phase, colour):
    pts = []
    for n in range(teeth):
        for f, rad in ((-.27, joints.ROOT), (-.15, joints.TIP), (.15, joints.TIP), (.27, joints.ROOT)):
            a = phase + math.tau * (n + f) / teeth
            pts.append(f'{cx + r * rad * math.cos(a):.1f},{cy - r * rad * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{colour}" stroke="{INK}" stroke-width="1.2"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{INK}"/>'


def arrow(cx, cy, r, a0, a1, colour):
    """An arc with a head, from angle a0 to a1 in degrees, anticlockwise when a1 > a0."""
    p = lambda a, rad=r: (cx + rad * math.cos(math.radians(a)), cy - rad * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    way = 1 if a1 > a0 else -1
    tip, inner, outer = p(a1 + way * 520 / r), p(a1, r - 7), p(a1, r + 7)
    return (f'<path d="M{x0:.1f} {y0:.1f}A{r} {r} 0 {int(abs(a1 - a0) > 180)} {int(way < 0)} {x1:.1f} {y1:.1f}" fill="none" stroke="{colour}" stroke-width="4"/>'
            f'<polygon points="{tip[0]:.1f},{tip[1]:.1f} {inner[0]:.1f},{inner[1]:.1f} {outer[0]:.1f},{outer[1]:.1f}" fill="{colour}"/>')


k, cx, cy, body = 235, 300, 300, []
body.append(f'<circle cx="{cx}" cy="{cy}" r="{joints.R_BALANCE * k * 1.02:.1f}" fill="none" stroke="#e3c58c" stroke-width="11"/>')
for n, (x, z, r, turn, key) in enumerate(joints.train()):
    # The picture's teeth: the middle wheel has a gap at every sixth of a turn, and the others a tooth pointing back at it.
    phase = math.pi / joints.TEETH[key] if n == 0 else math.atan2(z, x) + math.pi
    body.append(gear(cx + x * k, cy - z * k, r * k, joints.TEETH[key], phase, METAL[key]))
    body.append(arrow(cx + x * k, cy - z * k, 52 if n == 0 else 33, *((50, 130) if n == 0 else (130, 50)), RUBY if n == 0 else '#1f5f8b'))
    body.append(text(cx + x * k, cy - z * k + (26 if n else 30), str(joints.TEETH[key]), 16, 'middle', weight=700))
swing = 360 * joints.SWING
body += [text(610, 90, 'One swing, tooth for tooth', 20, weight=700),
         text(610, 122, 'The number on each gear is its teeth.', 15, colour=NOTE),
         f'<rect x="610" y="150" width="16" height="16" fill="{RUBY}"/>', text(636, 164, f'Balance wheel and middle gear: {swing:.0f}°'),
         f'<rect x="610" y="184" width="16" height="16" fill="#1f5f8b"/>', text(636, 198, 'The six round it, the other way:')]
for i, key in enumerate(('gearb', 'gearc', 'geard')):
    body.append(text(636, 230 + 28 * i, f'{joints.TEETH[key]} teeth: {swing * -joints.RATIO[key]:.0f}°   (24 ÷ {joints.TEETH[key]} × {swing:.0f}°)'))
body += [text(610, 340, 'There and back takes 2 seconds.', 15, colour=NOTE),
         text(610, 364, 'The outer gears never touch each other,', 15, colour=NOTE), text(610, 386, 'so the train cannot jam.', 15, colour=NOTE)]
svg('train.svg', 960, 600, body)

w, h, left, base = 960, 330, 80, 250
X = lambda hour: left + hour / 24 * (w - left - 40)
Y = lambda v: base - v * 180
lit = lambda hour: min(1, 2 * max(0, min(1, hour - 5.5) - max(0, min(1, hour - 17.5))))
curve = lambda least: ' '.join(f'{X(n / 20):.1f},{Y(least + (1 - least) * lit(n / 20)):.1f}' for n in range(481))
body = [text(left, 36, 'How strong the lamps are through the day (Time of day on Local)', 18, weight=700)]
for v in (0, .45, 1):
    body += [f'<path d="M{left} {Y(v):.1f}H{w - 40}" stroke="#d8d1c0" stroke-width="1"/>', text(left - 10, Y(v) + 5, f'{v * 100:.0f}%', 14, 'end', NOTE)]
for hour in range(0, 25, 3):
    body.append(text(X(hour), base + 24, f'{hour % 24:02d}:00', 14, 'middle', NOTE))
body += [f'<polyline points="{curve(1)}" fill="none" stroke="{STEEL}" stroke-width="3" stroke-dasharray="7 6"/>',
         f'<polyline points="{curve(.45)}" fill="none" stroke="{RUBY}" stroke-width="4"/>',
         text(X(12), Y(1) - 10, 'before: the same day and night (dashed)', 14, 'middle', NOTE), text(X(12), Y(.45) - 10, 'now: Night lamps at 45%', 15, 'middle', RUBY, 700),
         text(left, h - 18, 'It fades over the first half hour of dawn, from 05:30, and the last half hour of dusk, to 18:30.', 14, colour=NOTE)]
svg('night.svg', w, h, body)
