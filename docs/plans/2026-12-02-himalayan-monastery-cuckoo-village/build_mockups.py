"""Draw the monastery village drawings: elevation, layout, hourly timeline and settings form."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="900" viewBox="0 0 1440 900" font-family="system-ui,sans-serif">'


def T(x, y, t, size=17, fill='#e9eef6', anchor='start', weight=400):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{t}</text>'


def P(d, fill='none', stroke='none', width=2, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def R(x, y, w, h, fill, stroke='#241812', rx=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'


def C(x, y, r, fill, stroke='none'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


FLAGS = ('#2f6fd0', '#f2f2ee', '#c23b32', '#3f8f4e', '#e3b52c')      # blue, white, red, green, yellow


def flags(x0, y0, x1, y1, sag, n=25):
    s = P(f'M{x0} {y0}Q{(x0+x1)/2} {(y0+y1)/2+sag*2} {x1} {y1}', stroke='#4a4038', width=1.5)
    for i in range(1, n):
        t = i/n
        x = (1-t)**2*x0 + 2*t*(1-t)*(x0+x1)/2 + t*t*x1
        y = (1-t)**2*y0 + 2*t*(1-t)*((y0+y1)/2+sag*2) + t*t*y1
        s += f'<rect x="{x-5:.0f}" y="{y:.0f}" width="9" height="13" fill="{FLAGS[(i-1) % 5]}"/>'
    return s


def elevation():
    s = HEAD + '<rect width="1440" height="900" fill="#3d5f93"/>'
    s += P('M0 430L150 210L260 340L420 130L560 360L700 250L860 380L1010 170L1180 360L1300 270L1440 400V900H0Z', '#8fa3c4')
    s += P('M420 130L465 195L440 190L405 215ZM1010 170L1060 235L1030 228L990 245Z', '#f4f7fb')
    # cliff and valley
    s += P('M470 900V640L520 560L540 470L620 400V330L980 330L1000 420L1060 470L1040 620L1110 700V900Z', '#7a6a5c', '#4b4038', 3)
    s += P('M0 900V700L90 690L100 650L250 640L262 600L390 590L405 560L470 560V900Z', '#8b7a55', '#5a4d34', 3)
    # village houses on the terraces
    for x, y in ((40, 660), (140, 612), (200, 612), (290, 565), (330, 565), (120, 700)):
        s += R(x, y-22, 44, 38, '#e9e2d3') + R(x-4, y-30, 52, 9, '#7a3b2e') + R(x+8, y-10, 9, 11, '#f0b64a') + R(x+27, y-10, 9, 11, '#f0b64a')
    # monastery
    s += R(660, 210, 280, 120, '#f1ece0') + R(660, 210, 280, 26, '#8c2f2a') + R(646, 196, 308, 16, '#d8a52e')
    for i in range(7):
        s += R(678+i*38, 250, 16, 24, '#3a241c') + R(678+i*38, 294, 16, 24, '#f0b64a')
    # gate tower with dial
    s += R(752, 96, 96, 116, '#a8332c') + R(736, 82, 128, 16, '#d8a52e') + P('M730 82L800 44L870 82Z', '#d8a52e', '#8a6a16')
    s += C(800, 150, 36, '#f6f1e2', '#241812') + P('M800 150L780 136M800 150L826 130', stroke='#241812', width=5)
    # roof horns
    s += P('M690 196L545 232', stroke='#d8a52e', width=7) + C(545, 232, 11, '#d8a52e') + P('M910 196L1055 232', stroke='#d8a52e', width=7) + C(1055, 232, 11, '#d8a52e')
    # courtyard with dancers, yak arch
    s += R(640, 330, 340, 14, '#b9ad9a')
    for i, c in enumerate(('#c23b32', '#e3b52c', '#2f6fd0', '#3f8f4e', '#c23b32')):
        x = 690+i*52
        s += P(f'M{x} 296L{x-17} 330H{x+17}Z', c, '#241812') + C(x, 291, 8, '#e9dcc2', '#241812')
    s += R(990, 360, 66, 52, '#2b1d16', rx=20) + R(1004, 386, 44, 22, '#3a2c22', rx=8) + C(1050, 390, 9, '#3a2c22') + C(1028, 412, 5, '#d8a52e')
    # stairs, bridge, caravan, flags, clouds
    s += P('M405 560H440V535H470V505H500V470H530V440H565V405H600V370H640V335', stroke='#d9d2c4', width=6)
    s += P('M1110 700Q1250 760 1440 660', stroke='#5a4a36', width=7) + flags(1110, 640, 1430, 610, 20, 18)
    for x in (1170, 1225, 1280):
        s += R(x, 704 + (x-1170)//9, 34, 18, '#3a2c22', rx=7) + C(x+34, 708 + (x-1170)//9, 7, '#3a2c22')
    s += flags(250, 600, 660, 214, 26, 34) + flags(940, 214, 1260, 400, 20, 26)
    for cx, cy, w in ((150, 830, 260), (520, 860, 300), (900, 835, 320), (1280, 850, 260)):
        s += f'<ellipse cx="{cx}" cy="{cy}" rx="{w}" ry="52" fill="#eef2f8" opacity=".88"/>'
    s += T(28, 40, 'Cloudgate Gompa: side elevation', 24, weight=700) + T(28, 68, 'About 26 units from cloud sea to roof (the German village rises about 4).', 16)
    for x, y, label, lx, ly in ((800, 60, 'Gate tower and dial', 900, 52), (560, 228, 'Long horns slide out on the hour', 250, 170),
                                (690, 320, 'Courtyard: masked dancers', 360, 270), (1030, 395, 'Yak stable: the hour animal', 1090, 330),
                                (505, 480, 'Switchback stair', 250, 470), (200, 610, 'Terraced village', 40, 540),
                                (1250, 730, 'Gorge bridge and yak caravan', 1130, 790), (700, 845, 'Sea of cloud below', 640, 892)):
        s += P(f'M{lx+60} {ly}L{x} {y}', stroke='#fff', width=1, extra='opacity=".7"')
        s += f'<rect x="{lx-6}" y="{ly-17}" width="{len(label)*8.6+12:.0f}" height="24" rx="5" fill="#101a2b" opacity=".88"/>' + T(lx, ly, label, 16)
    return s + '</svg>'


def layout():
    s = HEAD + '<rect width="1440" height="900" fill="#c9d4e6"/>'
    s += P('M90 820L60 470L220 330L420 300L520 120L860 90L980 260L1020 520L900 720L560 830Z', '#a8987c', '#6a5b44', 3)
    s += P('M470 130L860 100L930 300L520 320Z', '#8a7866', '#4b4038', 3)
    s += R(600, 140, 220, 90, '#a8332c') + R(682, 214, 56, 40, '#d8a52e') + C(710, 234, 15, '#f6f1e2', '#241812')
    s += R(590, 258, 240, 78, '#d8cdb8') + C(710, 297, 33, 'none', '#c23b32') + R(850, 262, 54, 44, '#3a2c22')
    for x, y in ((150, 700), (230, 660), (310, 720), (180, 560), (270, 520), (360, 590), (330, 440), (440, 520), (430, 660), (520, 600)):
        s += R(x, y, 52, 40, '#efe8da') + R(x+4, y+4, 44, 12, '#7a3b2e')
    s += P('M470 640L560 520L500 460L600 400L560 360L690 340', stroke='#f3eee2', width=10)
    s += P('M940 540Q1060 560 1170 470', stroke='#5a4a36', width=14) + P('M1150 380L1260 390L1250 560L1140 540Z', '#a8987c', '#6a5b44', 3)
    s += flags(300, 470, 600, 160, 18, 22) + flags(830, 160, 1150, 400, 16, 22)
    # camera route with heights
    s += P('M690 860C300 880 40 700 90 480S330 230 520 70S1000 60 1080 300S1230 620 960 740S830 850 690 860Z', stroke='#0f7fd0', width=4, extra='stroke-dasharray="13 9"')
    stops = ((1, 690, 860, 'low, looking up at the tower'), (2, 100, 560, 'along the village terraces'), (3, 360, 250, 'climbing beside the stair'),
             (4, 800, 66, 'high behind the roofs, peaks ahead'), (5, 1120, 350, 'down past the far cliff'), (6, 1060, 640, 'under and along the bridge'))
    for n, x, y, _ in stops:
        s += C(x, y, 17, '#0f7fd0') + T(x, y+6, str(n), 17, '#fff', 'middle', 700)
    for x, y, t in ((620, 128, 'Monastery'), (590, 356, 'Courtyard'), (906, 290, 'Yak stable'), (150, 780, 'Village'), (990, 600, 'Bridge')):
        s += T(x, y, t, 16, '#16202c', weight=600)
    s += R(1180, 580, 250, 300, '#101a2b', '#101a2b', 10) + T(1196, 612, 'Cloudgate Gompa', 19, weight=700) + T(1196, 638, 'Footprint about 52 × 40', 15)
    for i, (n, _, _, label) in enumerate(stops):
        s += T(1196, 674+i*28, f'{n}  {label}', 12)
    s += T(1196, 850, 'Stop 1 is also the Still view.', 13) + T(30, 40, 'Layout and camera route (seen from above)', 22, '#16202c', weight=700)
    return s + '</svg>'


def timeline():
    s = HEAD + '<rect width="1440" height="900" fill="#101a2b"/>' + T(60, 60, 'The hourly performance, 24 seconds', 26, weight=700)
    x = lambda sec: 300 + sec*44
    for sec in range(0, 25, 2):
        s += P(f'M{x(sec)} 110V800', stroke='#2a3a55', width=1) + T(x(sec), 104, f'{sec} s', 14, '#9fb0cc', 'middle')
    rows = (('Camera', [(0, 24, 'front view, held', '#41608f')]),
            ('Long horns', [(0, 3, 'slide out', '#a8832c'), (3, 20, 'raised, bells lift on each blast', '#d8a52e'), (20, 24, 'in', '#a8832c')]),
            ('Temple doors', [(1, 3, 'open', '#7a3b2e'), (21, 23, 'shut', '#7a3b2e')]),
            ('Dancers (6)', [(2, 5, 'enter', '#8c2f2a'), (5, 18, 'whirl round the courtyard', '#c23b32'), (18, 22, 'leave', '#8c2f2a')]),
            ('Drum, cymbals', [(3, 20, 'strike every 2 s', '#2f6fd0')]),
            ('Prayer flags', [(4, 18, 'gust: wider, faster', '#3f8f4e')]),
            ('Yak (12:00)', [(0, 1, '', '#5a4636'), (1, 17.4, '12 calls, one each 1.4 s', '#8a6a4a'), (17.4, 20, 'back', '#5a4636')]),
            ('Settled', [(22, 24, 'all home', '#566078')]))
    for i, (name, bars) in enumerate(rows):
        y = 140 + i*82
        s += T(60, y+32, name, 18)
        for a, b, label, colour in bars:
            s += R(x(a), y+6, (b-a)*44-3, 44, colour, colour, 8)
            if label:
                s += T(x(a)+8, y+34, label, 14, '#fff')
    s += T(60, 850, 'At one o’clock the yak calls once; everything else is the same. Muted, it still lifts its head on each call.', 17, '#c7d2e6')
    return s + '</svg>'


def settings():
    s = HEAD + '<rect width="1440" height="900" fill="#070d14"/><rect x="120" y="70" width="1200" height="760" fill="#152d27"/>'
    s += T(160, 130, 'Level Settings', 34, '#efeee4', weight=600) + R(150, 175, 270, 52, '#203b33', '#203b33') + T(170, 210, 'Monastery', 24) + T(170, 275, 'Display', 24) + T(170, 350, '↺  Defaults', 24, '#6f7d74')
    for i, row in enumerate(('Sound: On', 'Window lights: On', 'Camera motion: Journey')):
        if i == 0:
            s += R(450, 175, 840, 58, '#4a7f52', '#4a7f52')
        s += T(475, 213+i*72, row, 26)
    return s + T(475, 720, 'The yak calls the hour. It still lifts its head when Sound is off.', 20, '#a9b3aa') + '</svg>'


for name, draw in (('elevation', elevation), ('layout', layout), ('timeline', timeline)):
    (HERE/f'{name}.svg').write_text(draw())
(HERE/'settings.html').write_text('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Monastery: Level Settings</title>'
                                  '<style>body{margin:0;width:1440px;height:900px;overflow:hidden}svg{display:block}</style></head><body>' + settings() + '</body></html>')
