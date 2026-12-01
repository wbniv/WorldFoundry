"""Top-down layout of the Moon colony. World units: tower at (0,0), front faces -Y."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = 50                                   # pixels per world unit
CX, CY = 600, 450


def p(x, y):
    return CX + x*S, CY - y*S            # +Y is up the page, away from the performance camera


def circle(x, y, r, fill, stroke='none', extra=''):
    u, v = p(x, y)
    return f'<circle cx="{u:.0f}" cy="{v:.0f}" r="{r*S:.0f}" fill="{fill}" stroke="{stroke}" {extra}/>'


def text(x, y, t, size=14, fill='#e8ecf4', anchor='middle'):
    u, v = p(x, y)
    return f'<text x="{u:.0f}" y="{v:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{t}</text>'


def path(pts, **kw):
    d = 'M' + ' L'.join(f'{p(x, y)[0]:.0f} {p(x, y)[1]:.0f}' for x, y in pts)
    attrs = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<path d="{d}" {attrs}/>'


DOMES = [(-5.2, 3.2, .95), (-3.0, 4.8, .7), (3.2, 4.6, .8), (5.4, 2.8, 1.0),
         (-5.8, -.4, .8), (5.9, -.9, .85), (-3.4, 1.6, .65), (3.2, 1.4, .7)]
EXTRA = [(-.9, 5.6, .55), (1.2, 5.8, .55), (-7.0, 1.7, .55), (7.2, 1.2, .55)]   # Domes slider, 9 to 12

s = '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="900" viewBox="0 0 1440 900" font-family="system-ui,sans-serif"><rect width="1440" height="900" fill="#05070d"/>'
u, v = p(0, 0)
s += f'<ellipse cx="{u}" cy="{v}" rx="{8.2*S}" ry="{6.7*S}" fill="#6f737d" stroke="#9a9ea8" stroke-width="3"/>'
for x, y, r in ((-2.2, -2.9, .45), (4.4, -3.6, .6), (-6.3, -2.6, .5), (1.9, 3.0, .35), (-1.8, 3.1, .3), (6.4, .9, .3)):
    s += circle(x, y, r, '#555963', '#8b8f99')
# tracks
for pts in ([(-5.8, -.4), (-3.4, -.6), (-1.6, -1.6), (0, -2.0), (1.8, -1.6), (3.6, -.9), (5.9, -.9)],
            [(-3.4, -.6), (-3.4, 1.6), (-5.2, 3.2), (-3.0, 4.8), (0, 4.2), (3.2, 4.6), (5.4, 2.8), (3.2, 1.4), (3.6, -.9)],
            [(0, -2.0), (0, -4.2)]):
    s += path(pts, stroke='#b9bcc4', stroke_width=14, fill='none', stroke_linecap='round', stroke_linejoin='round', opacity=.65)
for i, (x, y, r) in enumerate(DOMES, 1):
    s += circle(x, y, r, '#c9ced8', '#8d93a0', 'stroke-width="3"') + text(x, y-.08, f'D{i}', 14, '#151922')
for x, y, r in EXTRA:
    s += circle(x, y, r, 'none', '#c9ced8', 'stroke-dasharray="5 5"')
# districts
def rect(x, y, w, h, fill, stroke='none'):
    u, v = p(x-w/2, y+h/2)
    return f'<rect x="{u:.0f}" y="{v:.0f}" width="{w*S:.0f}" height="{h*S:.0f}" rx="12" fill="{fill}" stroke="{stroke}"/>'
s += rect(-4.4, -3.1, 2.2, 1.2, '#4f8a55', '#dbe8ff') + text(-4.4, -3.2, 'Greenhouse')
for k in range(4):
    s += rect(2.0 + k*.6, -4.4, .45, 1.2, '#2c4a7c', '#9fc3e8')
s += text(2.9, -5.35, 'Solar array')
s += circle(4.9, -2.7, 1.0, '#3d4049', '#d4903a', 'stroke-width="4"') + circle(4.9, -2.7, .3, '#e9ecf2') + text(4.9, -3.95, 'Landing pad')
s += circle(-2.0, 5.4, .35, 'none', '#e9ecf2', 'stroke-width="4"') + text(-2.0, 4.8-.05, '', 12)
s += text(-4.0, 5.75, 'Radio dish') + rect(-.0, 3.0, 1.5, .9, '#8d7a4a') + text(0, 2.9, 'Rover garage')
# tower, balcony loop, bays
s += rect(0, .25, 1.9, 1.5, '#e9ecf2', '#d4903a') + text(0, .3, 'Tower', 17, '#151922')
u, v = p(0, -.75)
s += f'<ellipse cx="{u}" cy="{v:.0f}" rx="{1.15*S}" ry="{.3*S:.0f}" fill="none" stroke="#ffd27a" stroke-width="4"/>'
s += text(0, -1.45, 'Balcony parade loop', 13, '#ffd27a')
# camera journey and performance view
route = 'M{} {}'.format(*p(0, -7.6)) + ' C{} {} {} {} {} {}'.format(*p(-5.5, -7.4), *p(-9.2, -3.5), *p(-8.6, 1)) \
    + ' S{} {} {} {}'.format(*p(-5, 7.8), *p(0, 7.6)) + ' S{} {} {} {}'.format(*p(9.2, 4.5), *p(8.8, -.5)) \
    + ' S{} {} {} {} Z'.format(*p(5.5, -7.4), *p(0, -7.6))
s += f'<path d="{route}" fill="none" stroke="#6fd0ff" stroke-width="3" stroke-dasharray="12 9"/>'
s += path([(0, -6.5), (-2.2, 0), (2.2, 0), (0, -6.5)], fill='#ffd27a', opacity=.14)
s += circle(0, -6.5, .22, '#ffd27a') + text(.4, -6.65, 'Performance view and Still', 14, '#ffd27a', 'start')
for n, x, y in ((1, 0, -7.6), (2, -8.2, -2.4), (3, -6.3, 5.4), (4, 0, 7.6), (5, 7.6, 4.3), (6, 7.4, -4.1)):
    s += circle(x, y, .28, '#6fd0ff') + text(x, y-.1, str(n), 15, '#05070d')
# legend
lines = ['<tspan font-weight="700" font-size="20">Moon colony: layout</tspan>', 'Top of page is away from the viewer.',
         'Slab about 16.4 × 13.4 units.', '', 'Journey, about 4 minutes:', '1  Landing track, tower ahead',
         '2  Greenhouse, low and close', '3  Radio dish, behind the domes', '4  Rover garage, Earth overhead',
         '5  East domes', '6  Landing pad and solar array', '', 'Dashed rings: domes 9 to 12', '(Domes slider).', '',
         'Skydome surrounds everything.', 'Earth sits beyond the tower, up', 'and to the right of the dial in', 'the performance view.']
for i, t in enumerate(lines):
    s += f'<text x="1085" y="{70+i*30}" font-size="17" fill="#c7cede">{t}</text>'
(HERE/'layout.svg').write_text(s + '</svg>')
