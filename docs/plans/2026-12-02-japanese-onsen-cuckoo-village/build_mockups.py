"""Draw the onsen village layout (layout.svg) and Level Settings form (settings.html)."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
S, CX, CY = 15.0, 530, 450                      # pixels per world unit; +Y is up the page, away from the viewer


def p(x, y):
    return CX + x*S, CY - y*S


def shape(points, fill, stroke='none', width=2, close=True, extra=''):
    d = 'M' + ' L'.join('%.0f %.0f' % p(x, y) for x, y in points) + (' Z' if close else '')
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def box(x, y, w, h, fill, stroke='#2b2118'):
    return shape([(x-w/2, y-h/2), (x+w/2, y-h/2), (x+w/2, y+h/2), (x-w/2, y+h/2)], fill, stroke)


def dot(x, y, r, fill, stroke='none', extra=''):
    u, v = p(x, y)
    return f'<circle cx="{u:.0f}" cy="{v:.0f}" r="{r*S:.0f}" fill="{fill}" stroke="{stroke}" stroke-width="2" {extra}/>'


def text(x, y, t, size=14, fill='#16202c', anchor='middle', extra=''):
    u, v = p(x, y)
    return f'<text x="{u:.0f}" y="{v:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{t}</text>'


def layout():
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="900" viewBox="0 0 1440 900" font-family="system-ui,sans-serif"><rect width="1440" height="900" fill="#101722"/>'
    # valley floor 64 x 44 and the hills that rise into the skydome
    s += shape([(-32, -20), (-28, 20), (-12, 22), (12, 22), (30, 18), (32, -18), (14, -22), (-16, -22)], '#e6ecf2', '#9fb0c4', 4)
    for x, y, r in ((-27, 16, 5), (-20, 19, 4), (22, 17, 5.5), (28, 9, 4), (-29, -12, 4.5), (28, -13, 5)):
        s += dot(x, y, r, '#c3d0de')
    # river and bridges
    river = [(-30, 9), (-20, 6), (-14, -1), (-13, -9), (-17, -20)]
    s += shape(river, 'none', '#5b8fb0', 44, False, 'stroke-linecap="round" stroke-linejoin="round"')
    for x, y in ((-18, 4), (-13.2, -7)):
        s += box(x, y, 6, 1.6, '#b4433a')
    # streets
    for pts in ([(-26, -6), (-14, -7), (-4, -6), (6, -6), (20, -8)], [(-18, 4), (-8, 6), (8, 7), (20, 4)], [(8, 7), (13, 13), (17, 18)]):
        s += shape(pts, 'none', '#a99d8e', 18, False, 'stroke-linecap="round" stroke-linejoin="round"')
    # ryokan rows
    for x, y, w in ((-24, -11, 5), (-8.5, -11, 4.5), (-3, -11.5, 5), (14, -12, 5), (20, -12.5, 4.5),
                    (-24, 12, 4.5), (-10, 11.5, 5), (-4, 12, 4.5), (9, 14.5, 4), (-22, -1, 4), (22, -2, 4.5), (23, 9, 4)):
        s += box(x, y, w, 3.4, '#6b4a35') + box(x, y+.6, w*.9, 1.6, '#f4f7fa')
    s += text(-6, -15.2, 'Ryokan, 3 and 4 storeys', 14, '#16202c')
    # hot-water field and parade loop
    s += dot(2, 0, 4.2, '#7fb8a8', '#3d6d62')
    for k in range(-3, 4):
        s += shape([(2+k, -3.2+abs(k)*.4), (2+k, 3.2-abs(k)*.4)], 'none', '#8a6a48', 4, False)
    s += dot(2, 0, 6.0, 'none', '#e8a33d', 'stroke-dasharray="10 7"')
    s += text(2, -7.9, 'Parade loop round the hot-water field', 13, '#7a4a00')
    # bathhouse tower, open-air bath, troupe house, shrine
    s += box(2, 9.2, 6, 3.4, '#8a5a3a') + dot(2, 9.2, 1.1, '#f3efe2', '#16202c') + text(-1.2, 16.6, 'Bathhouse clock tower', 16) + shape([(-1, 16), (1.2, 10.8)], 'none', '#16202c', 2, False)
    s += dot(8.4, 8.8, 1.9, '#8fd0c8', '#6a6f78') + text(10.8, 8.4, 'Open-air bath', 13, anchor='start') + text(10.8, 7.3, '(hour animal)', 12, anchor='start')
    s += box(-5, 7.6, 3.6, 2.2, '#4e6b54') + text(-5, 9.6, 'Troupe house', 13)
    s += box(18, 19, 5, 3, '#a4372f') + shape([(15.4, 15.4), (18.4, 15.4)], 'none', '#c0392b', 7, False) + text(14.6, 18.6, 'Shrine, up the stone stair', 14, anchor='end')
    # camera journey, performance view
    u = lambda *a: '%.0f %.0f' % p(*a)
    s += (f'<path d="M{u(2,-19)} C{u(-12,-20)} {u(-24,-16)} {u(-24,-5)} S{u(-20,9)} {u(-9,4)} S{u(6,17)} {u(17,15)} '
          f'S{u(27,-4)} {u(18,-9)} S{u(10,-19)} {u(2,-19)} Z" fill="none" stroke="#2f9fe0" stroke-width="4" stroke-dasharray="13 9"/>')
    s += shape([(2, -16), (-5, 9), (9, 9)], '#ffd27a', extra='opacity=".18"') + dot(2, -16, .8, '#e8a33d')
    s += text(3.2, -16.4, 'Performance view and Still', 13, '#7a4a00', 'start')
    for n, x, y in ((1, 2, -19), (2, -24, -5), (3, -16, 6.5), (4, -3, 4), (5, 17, 15), (6, 22, -7)):
        s += dot(x, y, .95, '#2f9fe0') + text(x, y-.35, str(n), 15, '#fff')
    lines = ['Yukemuri Onsen: layout', 'About 64 × 44 units', '(German village: 38 × 24).', 'Top of page is away from the viewer.', '',
             'Journey, about 4 minutes:', '1  Valley mouth, tower ahead', '2  Along the river, lamps', '3  Over the red bridge',
             '4  Low past the hot-water field', '5  Up the stair to the shrine', '6  Down the ryokan street', '',
             'Snowy mountain skydome', 'surrounds the whole valley.']
    for i, t in enumerate(lines):
        s += f'<text x="1060" y="{80+i*32}" font-size="{22 if i == 0 else 17}" font-weight="{700 if i == 0 else 400}" fill="#dbe4f0">{t}</text>'
    return s + '</svg>'


def settings():
    s = '<svg width="1440" height="900" viewBox="0 0 1440 900" font-family="system-ui,sans-serif"><rect width="1440" height="900" fill="#070d14"/><rect x="120" y="70" width="1200" height="760" fill="#152d27"/>'
    s += '<text x="160" y="130" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += '<rect x="150" y="175" width="270" height="52" fill="#203b33"/><text x="170" y="210" font-size="24" fill="#efeee4">Onsen village</text><text x="170" y="275" font-size="24" fill="#efeee4">Display</text><text x="170" y="350" font-size="24" fill="#6f7d74">↺  Defaults</text>'
    for i, (name, value) in enumerate((('Sound', 'On'), ('Window lights', 'On'), ('Camera motion', 'Journey'), ('Snowfall', 'On'))):
        y = 175 + i*72
        if i == 0:
            s += f'<rect x="450" y="{y}" width="840" height="58" fill="#4a7f52"/>'
        s += f'<text x="475" y="{y+38}" font-size="26" fill="#efeee4">{name}: {value}</text>'
    s += '<text x="475" y="720" font-size="20" fill="#a9b3aa">The monkey calls on the hour. It still bobs when Sound is off.</text></svg>'
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Onsen village: Level Settings</title>'
            '<style>body{margin:0;width:1440px;height:900px;overflow:hidden}svg{display:block}</style></head><body>' + s + '</body></html>')


(HERE/'layout.svg').write_text(layout())
(HERE/'settings.html').write_text(settings())
