"""Draw the Moon colony plan mockups (self-contained HTML + SVG, 1440x900)."""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)


def page(title, body):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>*{{box-sizing:border-box}}body{{margin:0;width:1440px;height:900px;overflow:hidden;background:#05070d;color:#e8ecf4;font:16px/1.4 system-ui,sans-serif}}
svg{{display:block;font-family:system-ui,sans-serif}}</style></head><body>{body}</body></html>'''


def stars(w, h, n=170, seed=4):
    r = random.Random(seed)
    return ''.join(f'<circle cx="{r.uniform(0,w):.0f}" cy="{r.uniform(0,h):.0f}" r="{r.choice([.7,.9,1.2,1.6])}" fill="#cdd6ee" opacity="{r.uniform(.3,.9):.2f}"/>' for _ in range(n))


def earth(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2f6fc4"/>'
            f'<path d="M{x-r*.6} {y-r*.3}q{r*.4} {-r*.4} {r*.7} {-r*.1}t{-r*.1} {r*.5}q{-r*.1} {r*.5} {-r*.3} {r*.3}t{-r*.3} {-r*.7}z" fill="#5a9a5a"/>'
            f'<path d="M{x} {y-r}A{r} {r} 0 0 1 {x} {y+r}A{r*.45} {r} 0 0 0 {x} {y-r}z" fill="#05070d" opacity=".6"/>')


def dome(x, y, r, lit):
    win = '#ffd27a' if lit else '#3a4a66'
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r*1.15}" ry="{r*.24}" fill="#4d5058"/>'
            f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}z" fill="#c9ced8"/>'
            f'<path d="M{x-r*.5} {y}Q{x-r*.45} {y-r*.85} {x} {y-r}M{x+r*.5} {y}Q{x+r*.45} {y-r*.85} {x} {y-r}" stroke="#8d93a0" fill="none" stroke-width="2"/>'
            + ''.join(f'<circle cx="{x+dx*r}" cy="{y-r*.28}" r="{r*.11}" fill="{win}"/>' for dx in (-.55, 0, .55)))


def dial(x, y, r, h=10, m=8):
    out = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f2efe4" stroke="#d4903a" stroke-width="{r*.09}"/>'
    for i in range(1, 13):
        a = math.radians(i*30)
        out += f'<text x="{x+math.sin(a)*r*.76:.1f}" y="{y-math.cos(a)*r*.76+r*.06:.1f}" font-size="{r*.17:.0f}" font-weight="700" text-anchor="middle" fill="#151922">{i}</text>'
    for deg, ln, w in ((30*(h % 12)+m*.5, .45, .09), (6*m, .68, .05)):
        a = math.radians(deg)
        out += f'<line x1="{x}" y1="{y}" x2="{x+math.sin(a)*r*ln:.1f}" y2="{y-math.cos(a)*r*ln:.1f}" stroke="#151922" stroke-width="{r*w}" stroke-linecap="round"/>'
    return out + f'<circle cx="{x}" cy="{y}" r="{r*.07}" fill="#c4432f"/>'


def astronaut(x, y, s, suit='#e9ecf2', stripe='#d4903a'):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-17" y="-42" width="34" height="34" rx="12" fill="#9aa0ad"/>'
            f'<rect x="-13" y="-40" width="26" height="34" rx="9" fill="{suit}"/><rect x="-13" y="-22" width="26" height="6" fill="{stripe}"/>'
            f'<rect x="-12" y="-9" width="9" height="15" rx="4" fill="{suit}"/><rect x="3" y="-9" width="9" height="15" rx="4" fill="{suit}"/>'
            f'<circle cx="0" cy="-54" r="17" fill="{suit}"/><ellipse cx="2" cy="-54" rx="12" ry="10" fill="#31456e"/><circle cx="-3" cy="-58" r="3" fill="#cfe0ff"/></g>')


def rover(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-44" y="-34" width="88" height="22" rx="6" fill="#d9b25c"/>'
            f'<rect x="-30" y="-52" width="34" height="20" rx="5" fill="#9fc3e8"/><line x1="26" y1="-34" x2="26" y2="-68" stroke="#c9ced8" stroke-width="3"/><circle cx="26" cy="-72" r="7" fill="#c9ced8"/>'
            + ''.join(f'<circle cx="{dx}" cy="-6" r="13" fill="#23262e" stroke="#8d93a0" stroke-width="4"/>' for dx in (-30, 0, 30)) + '</g>')


def robot(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-15" y="-40" width="30" height="32" rx="4" fill="#8fb3a8"/><rect x="-12" y="-64" width="24" height="20" rx="6" fill="#b9d3ca"/>'
            f'<circle cx="-5" cy="-54" r="3.5" fill="#ffd27a"/><circle cx="5" cy="-54" r="3.5" fill="#ffd27a"/><line x1="0" y1="-64" x2="0" y2="-76" stroke="#b9d3ca" stroke-width="3"/><circle cx="0" cy="-79" r="4" fill="#c4432f"/>'
            f'<rect x="-11" y="-8" width="7" height="14" fill="#66847b"/><rect x="4" y="-8" width="7" height="14" fill="#66847b"/></g>')


def dog(x, y, s, bark=False):
    mouth = '<path d="M-6 8q6 12 12 0z" fill="#5a2a22"/>' if bark else '<path d="M-5 9q5 4 10 0" stroke="#5a2a22" fill="none" stroke-width="2"/>'
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-18 24h36l6 18h-48z" fill="#e9ecf2"/>'
            f'<ellipse cx="-17" cy="-6" rx="7" ry="15" fill="#8a5a33" transform="rotate(25 -17 -6)"/><ellipse cx="17" cy="-6" rx="7" ry="15" fill="#8a5a33" transform="rotate(-25 17 -6)"/>'
            f'<circle cx="0" cy="0" r="19" fill="#c48a52"/><ellipse cx="0" cy="7" rx="11" ry="9" fill="#ecd3b0"/><circle cx="-7" cy="-5" r="2.8" fill="#151922"/><circle cx="7" cy="-5" r="2.8" fill="#151922"/>'
            f'<ellipse cx="0" cy="3" rx="4" ry="3" fill="#151922"/>{mouth}<circle cx="0" cy="2" r="30" fill="#9fc3e8" opacity=".18" stroke="#dbe8ff" stroke-width="2"/></g>')


def village(lit, label):
    ground = '#555a66' if lit else '#8b8e96'
    s = f'<svg width="1440" height="900" viewBox="0 0 1440 900"><rect width="1440" height="900" fill="#05070d"/>{stars(1440, 430)}{earth(1180, 150, 74)}'
    far, near = ('#262a35', '#363b48') if lit else ('#4b4f59', '#6a6e78')
    s += f'<path d="M0 450L130 372L250 420L390 340L540 425L700 385L860 440L1010 352L1150 415L1300 366L1440 420V900H0Z" fill="{far}"/>'
    s += f'<path d="M0 520Q150 430 300 500T640 485T980 505T1440 470V900H0Z" fill="{near}"/>'
    s += f'<path d="M90 560Q300 400 720 410T1350 560L1290 720Q720 840 150 720Z" fill="{ground}"/><path d="M150 720Q720 840 1290 720L1260 790Q720 905 180 790Z" fill="#33353d"/>'
    r = random.Random(9)
    for _ in range(38):
        x, y = r.uniform(190, 1250), r.uniform(470, 740)
        rx = r.uniform(8, 30)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{rx*.32:.0f}" fill="#2c2f37" opacity=".35"/>'
    s += '<path d="M300 650Q460 540 720 640T1130 610" stroke="#b9bcc4" stroke-width="22" fill="none" stroke-linecap="round" opacity=".55"/>'
    for x, y, rr in ((330, 540, 62), (470, 480, 46), (1000, 475, 52), (1130, 545, 70), (300, 680, 50), (1085, 700, 58), (880, 440, 34), (580, 445, 36)):
        s += dome(x, y, rr, lit)
    # greenhouse and landing pad
    s += f'<path d="M400 740v-34a55 34 0 0 1 110 0v34z" fill="#5a9a5a" opacity=".8" stroke="#dbe8ff" stroke-width="3"/><ellipse cx="880" cy="730" rx="95" ry="26" fill="#3d4049" stroke="#d4903a" stroke-width="3"/>'
    s += '<path d="M880 640q30 25 24 80h-48q-6-55 24-80z" fill="#e9ecf2"/><path d="M856 720l-16 18h24zm48 0l16 18h-24z" fill="#c4432f"/>'
    # clock tower: a lander mast
    s += '<path d="M650 640l30-380h80l30 380z" fill="#aab0bd"/><path d="M660 640l100-130M780 640L680 510M668 500l92-100M772 500l-92-100" stroke="#666c79" stroke-width="5"/>'
    s += '<rect x="640" y="250" width="160" height="170" rx="22" fill="#e9ecf2"/>' + dial(720, 335, 70)
    s += '<path d="M650 250a70 62 0 0 1 140 0z" fill="#d4903a"/><circle cx="720" cy="219" r="21" fill="#23262e"/>'
    s += '<rect x="625" y="420" width="190" height="62" rx="8" fill="#23262e"/><rect x="615" y="478" width="210" height="10" fill="#d4903a"/>'
    s += astronaut(648, 477, .6) + astronaut(692, 477, .6, stripe='#2f6fc4') + rover(745, 477, .5) + robot(792, 477, .6)
    s += rover(560, 668, .75) + robot(980, 640, .7) + astronaut(420, 628, .6)
    s += f'<text x="40" y="50" font-size="24" font-weight="700" fill="#e8ecf4">{label}</text><text x="40" y="80" font-size="15" fill="#93a0bd">Concept layout, not an engine capture. The dial shows 10:08.</text></svg>'
    return s


def parade():
    s = f'<svg width="1440" height="900" viewBox="0 0 1440 900"><rect width="1440" height="900" fill="#05070d"/>{stars(1440, 600, 90, 12)}'
    s += '<rect x="330" y="30" width="780" height="840" rx="90" fill="#c3c8d3"/>' + dial(720, 215, 150, 12, 0)
    s += '<circle cx="720" cy="465" r="78" fill="#23262e"/>' + dog(720, 458, 1.55, bark=True)
    s += '<text x="830" y="430" font-size="34" font-weight="800" fill="#ffd27a">WOOF · 5 of 12</text>'
    s += '<rect x="270" y="570" width="900" height="190" rx="20" fill="#1a1e27"/><ellipse cx="720" cy="755" rx="500" ry="55" fill="#8b8e96"/>'
    s += '<ellipse cx="720" cy="752" rx="400" ry="36" fill="none" stroke="#d4903a" stroke-width="4" stroke-dasharray="14 10"/>'
    s += astronaut(420, 700, 1.7) + rover(600, 765, 1.35) + robot(840, 770, 1.7) + astronaut(1010, 690, 1.7, stripe='#2f6fc4')
    s += '<path d="M360 735q60-130 130-45" stroke="#ffd27a" fill="none" stroke-width="3" stroke-dasharray="6 8"/>'
    s += '<rect x="270" y="805" width="900" height="46" rx="10" fill="#05070d"/>'
    s += '<g font-size="20" fill="#e8ecf4" text-anchor="middle"><text x="420" y="835">1 · Commander (:15)</text><text x="625" y="835">2 · Rover (:30)</text><text x="840" y="835">3 · Robot (:45)</text><text x="1050" y="835">4 · Cadet (:00)</text></g>'
    s += '<text x="40" y="50" font-size="24" font-weight="700" fill="#e8ecf4">Hourly performance, 12:00</text><text x="40" y="82" font-size="15" fill="#93a0bd">Low-gravity bounds, 24 s</text></svg>'
    return s


def form():
    rows = [('Sound', 'On', True), ('Window lights', 'On', False), ('Camera motion', 'Journey', False), ('Sky', 'Staged', False), ('Domes', None, False)]
    s = '<svg width="1440" height="900" viewBox="0 0 1440 900"><rect width="1440" height="900" fill="#070d14"/><rect x="120" y="70" width="1200" height="760" fill="#152d27"/>'
    s += '<text x="160" y="130" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += '<rect x="150" y="175" width="270" height="52" fill="#203b33"/><text x="170" y="210" font-size="24" fill="#efeee4">Moon colony</text><text x="170" y="275" font-size="24" fill="#efeee4">Display</text><text x="170" y="350" font-size="24" fill="#6f7d74">↺  Defaults</text>'
    for i, (name, val, focus) in enumerate(rows):
        y = 175 + i*72
        if focus:
            s += f'<rect x="450" y="{y}" width="840" height="58" fill="#4a7f52"/>'
        text = f'{name}: {val}' if val else name
        s += f'<text x="475" y="{y+38}" font-size="26" fill="#efeee4">{text}</text>'
    y = 175 + 4*72
    s += f'<rect x="700" y="{y+25}" width="450" height="8" rx="4" fill="#203b33"/><rect x="700" y="{y+25}" width="300" height="8" rx="4" fill="#f1d48a"/><circle cx="1000" cy="{y+29}" r="14" fill="#efeee4"/><text x="1185" y="{y+38}" font-size="26" fill="#efeee4">8</text>'
    s += '<text x="475" y="720" font-size="20" fill="#a9b3aa">Cuckoo-style barks on the hour. The dog still bobs when muted.</text></svg>'
    return s


for name, title, body in (('village-day', 'Moon colony: lunar day', village(False, 'Moon colony: lunar day')),
                          ('village-night', 'Moon colony: night', village(True, 'Moon colony: night')),
                          ('parade', 'Moon colony: hourly parade', parade()),
                          ('settings', 'Moon colony: Level Settings', form())):
    (OUT / f'{name}.html').write_text(page(title, body))
    print(name)
