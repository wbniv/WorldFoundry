"""Draw the current stair and prayer-wheel prototype from level coordinates.

Use --layout to inspect an in-progress checkout; the default is this repo.
"""
import argparse
from collections import Counter
from html import escape
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[3]
p = argparse.ArgumentParser()
p.add_argument('--layout', type=Path, default=root / 'wflevels/monastery_village/layout.py')
args = p.parse_args()
spec = spec_from_file_location('gompa_layout_for_map', args.layout)
L = module_from_spec(spec)
spec.loader.exec_module(L)
scale = 15
X = lambda x: 340 + x * scale
Y = lambda y: 420 - y * scale
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1450" height="900" viewBox="0 0 1450 900"><rect width="1450" height="900" fill="#f6f2e9"/><text x="40" y="48" font-family="sans-serif" font-size="27" font-weight="bold">Cloudgate Gompa · stair and prayer-wheel prototype</text><text x="40" y="77" font-family="sans-serif" font-size="15">Plan coordinates · provisional design · north is up</text>''']
def rect(x0,y0,x1,y1,colour):
    svg.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*scale:.1f}" height="{(y1-y0)*scale:.1f}" fill="{colour}" stroke="#9c8b76"/>')
def label(x,y,text,size=14):
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size}" fill="#393029">{escape(text)}</text>')
rect(-.3,-.4,19.5,11,'#e4dbc9')
rect(-.3,11,15,19,'#d2c2a9')
rect(24,-1.7,26.4,2.7,'#e2d1b3')
rect(27,-.3,45,1.3,'#c6a381')
rect(46,-1,47.2,2,'#d9c4a7')
label(X(3),Y(16),'Monastery hall')
label(X(4),Y(5),'Courtyard')
label(X(30),Y(3),'Bridge')
coords=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y,z in L.STAIR_PATH)
svg.append(f'<polyline points="{coords}" fill="none" stroke="#a79880" stroke-width="29" stroke-linecap="round" stroke-linejoin="round"/><polyline points="{coords}" fill="none" stroke="#315f86" stroke-width="3" stroke-dasharray="7 5"/>')
kora=[(x,y) for _,x,y in L.KORA]
svg.append('<polyline points="'+' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in kora)+'" fill="none" stroke="#315f86" stroke-width="2" stroke-dasharray="7 5"/>')
seen=set()
for x,y,z,fx,fy,run in L.WHEELS:
    stack='stacked pairs' in run
    if stack and (x,y) in seen: continue
    seen.add((x,y))
    colour='#8242a1' if stack else '#bf5334'
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4.4" fill="{colour}" stroke="#fff" stroke-width="1"/>')
    if stack: svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="1.7" fill="#fff"/>')
counts=Counter(w[5] for w in L.WHEELS)
label(1090,180,'WHEEL LOCATIONS',16)
for i,line in enumerate((f"Stair: {counts['the stair']}",f"West approach: {counts['the courtyard west approach']}",f"Hall front: {counts['the hall front west of the door']}",f"Stacked: {counts['the hall front stacked pairs upper']} pairs",f'Total: {len(L.WHEELS)} wheels','Blue dashes: walker route','Purple: two stacked wheels','N ↑')):
    label(1090,215+28*i,line,15)
label(40,650,'STAIR ELEVATION · height above sea-level reference (m)',16)
svg.append('<line x1="80" y1="840" x2="1050" y2="840" stroke="#9a8f80"/>')
dist=[0.0]
import math
for a,b in zip(L.STAIR_PATH,L.STAIR_PATH[1:]): dist.append(dist[-1]+math.dist(a[:2],b[:2]))
pts=' '.join(f'{80+950*d/dist[-1]:.1f},{840-(z-L.STAIR_BASE)*15:.1f}' for d,(_,_,z) in zip(dist,L.STAIR_PATH))
svg.append(f'<polyline points="{pts}" fill="none" stroke="#736454" stroke-width="5"/>')
label(70,864,f'Village {L.STAIR_BASE:.0f} m')
label(920,678,f'Courtyard {L.COURT_Z:.0f} m')
label(40,890,'Wheel positions and route are provisional; validate supports, walker clearance and camera framing.',14)
svg.append('</svg>')
path=Path(__file__).with_name('prayer-wheel-map.svg')
path.write_text(''.join(svg))
subprocess.run(['magick', '-background', 'none', str(path), str(path.with_suffix('.png'))], check=True)

# Some ImageMagick builds omit SVG path strokes. Draw the route and height
# trace explicitly in the PNG, then redraw the wheel dots above the route.
from PIL import Image, ImageDraw
png = path.with_suffix('.png')
im = Image.open(png).convert('RGB')
draw = ImageDraw.Draw(im)
route = [(X(x), Y(y)) for x,y,z in L.STAIR_PATH]
draw.line(route, fill='#a79880', width=25, joint='curve')
draw.line(route, fill='#315f86', width=3, joint='curve')
draw.line([(X(x),Y(y)) for x,y in kora], fill='#315f86', width=2)
seen = set()
for x,y,z,fx,fy,run in L.WHEELS:
    stack = 'stacked pairs' in run
    if stack and (x,y) in seen: continue
    seen.add((x,y))
    px,py = X(x),Y(y)
    draw.ellipse((px-4.4,py-4.4,px+4.4,py+4.4), fill='#8242a1' if stack else '#bf5334', outline='white', width=1)
    if stack: draw.ellipse((px-1.7,py-1.7,px+1.7,py+1.7),fill='white')
draw.line([(80+950*d/dist[-1],840-(z-L.STAIR_BASE)*15) for d,(_,_,z) in zip(dist,L.STAIR_PATH)], fill='#736454', width=5)
im.save(png, optimize=True)
