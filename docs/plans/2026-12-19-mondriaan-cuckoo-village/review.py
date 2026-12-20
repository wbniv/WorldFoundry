"""Rebuild the standalone review pages after layout_data.py. Run here."""
import base64
import json
from pathlib import Path

layout = json.loads(Path('layout.json').read_text())
palette = [p['hex'] for p in json.loads(Path('palette-study/palette.json').read_text())['palette']]
sky,air,sea,white,stone,sand,gold,ink,red,wood,blue,brown = palette

def page(name, title, contents, hint='Drawing from layout.json'):
    Path(name+'.html').write_text(f"""<!doctype html><meta charset=utf-8><title>Pier Boogie · {title}</title>
<style>*{{box-sizing:border-box}}body{{width:1440px;margin:0;background:{white};color:{ink};font:22px system-ui}}header{{height:90px;display:flex;align-items:center;gap:28px;padding:0 45px}}b{{background:{ink};color:{gold};padding:8px 14px}}small{{margin-left:auto}}canvas,svg{{display:block}}</style>
<header><b>PIER BOOGIE</b> <strong>{title}</strong><small>{hint}</small></header>{contents}""")

for name,title in [('district-high','Default · both quays'),('grey-held','Maximum · performance'),('grey-west','Maximum · west approach'),
                   ('grey-high','Maximum · full footprint'),('wire-held','Wireframe · performance'),
                   ('wire-high','Wireframe · full footprint'),('front','Front elevation'),
                   ('day','Day · 10:08'),('dusk','Dusk · colour study'),('night','Night · 22:08'),
                   ('show','Hour · signal positions')]:
    page(name,title,f"""<canvas width="1440" height="810"></canvas><script>
const view="{name}",L={json.dumps(layout)},palette={json.dumps(palette)}
{Path('scene.js').read_text()}</script>""",'Layout drawing · drag to orbit' if name!='front' else 'Orthographic drawing')

for n in (0,layout['default_houses'],len(layout['houses'])):
    items=['<svg width="1440" height="810">']
    def rect(x,y,w,h,fill):
        items.append(f'<rect x="{720+23*(x-w/2)}" y="{359-23*(y+h/2)}" width="{23*w}" height="{23*h}" fill="{fill}"/>')
    rect(0,-2,48,32,sea)
    rect(0,3,46,12,stone)
    for s in [-15,15]:
        rect(s,-7.5,15,9,stone)
    rect(0,1.9,4,3.8,red)
    rect(0,-2,12.4,4,ink)
    rect(0,-11,1.78,14,gold)
    for x,y,z in layout['marks']:
        rect(x,y,.7,.7,white)
    for i,(x,y,w,d,*_) in enumerate(layout['houses'][:n],1):
        rect(x,y,w,d,blue)
        items.append(f'<text x="{720+23*x}" y="{367-23*y}" fill="{white}" text-anchor="middle">{i}</text>')
    for key,color,dash in [('eyes',red,'none'),('tour',ink,'9 8')]:
        points=' '.join(f'{720+23*x},{359-23*y}' for x,y,z in layout[key])
        items.append(f'<polygon points="{points}" stroke="{color}" stroke-dasharray="{dash}" stroke-width="3" fill="none"/>')
    page('sites-'+str(n),f'Plan · {n} workshops',''.join(items)+'</svg>','Journey in red · outer tour dashed · 48 × 32 m')

import subprocess
import tempfile
temp = tempfile.TemporaryDirectory()

def embedded(name):
    size = '256x144' if name=='card' else '820x'
    source = 'beat' if name=='card' else name
    data = subprocess.check_output(['convert',source+'.png','-thumbnail',size,'-quality','85','jpg:-'])
    return 'data:image/jpeg;base64,'+base64.b64encode(data).decode()

for name,active,fields in [('settings','Pier Boogie',['Camera motion    Journey','Time of day    Local clock',
        'Parade    On','Window lights    On','Water glints    On','Pier lights    On','Seasonal events    On',
        f"Houses    ◀  {layout['default_houses']}  ▶     (0–{len(layout['houses'])})",'Numerals    ◀  None  ▶     Roman   Arabic']),
        ('display','Display',['Show framerate    On','Mipmapping    On']),
        ('about','About',['Name    Pier Boogie','Version    1.0.0','Artwork'])]:
    nav=''.join(f'<div class="{"sel" if t==active else ""}">{t}</div>' for t in ['Pier Boogie','Display','About','↺ Defaults'])
    rows=''.join(f'<div class="{"sel" if t.startswith("Houses") else ""}">{t}</div>' for t in fields)
    if name=='about':
        rows+=f'<img width="256" height="144" src="{embedded("card")}"><p>OK opens the artwork · Back returns</p>'
    page(name,'Level Settings',f"""<style>main{{background:#152d27;color:#efeee4;padding:32px 50px;height:750px;width:1200px;margin:auto}}aside{{float:left;width:270px}}section{{margin-left:310px}}div{{padding:11px 18px;white-space:pre}}.sel{{background:#4a7f52}}p{{color:#afbfba}}</style>
<main><h2>Level Settings</h2><aside>{nav}</aside><section>{rows}</section></main>""",'Form replica · proposed defaults')

page('concept','Two readings of the same shoreline',
    ''.join(f'<article style="float:left;width:50%;padding:16px"><img width="688" src="{embedded(k)}"><h2>{t}</h2>{c}</article>' for k,t,c in [
      ('beat','01   The interrupted pier','Proposed direction · B220 / B323<br>Make the path itself keep time. Give the four signals different backings.'),
      ('shore','02   The painted light','Alternative · A684 / A687<br>Keep the distinct bays. Leave more air above the lantern.')]),
    'Concept paintings · visual targets')

# Draw the actual shared strokes and segments in the square clock.
import math
import sys
sys.path.insert(0,'../../howto/cuckoo-clock-village/numerals-and-dial')
import dial_numerals as dn

svg=['<svg width="1440" height="810" text-anchor="middle">',
     f'<rect width="1440" height="405" fill="{sky}"/><rect y="405" width="1440" height="405" fill="{ink}"/>']
for late in [False,True]:
    for col,style in enumerate(['none','roman','arabic']):
        cx,cy=240+480*col,204+405*late
        label=style.capitalize()+(' · default' if not col else '')
        svg.append(f'<text x="{cx}" y="{cy-147}" fill="{white if late else ink}">{label}</text>')
        svg.append(f'<g transform="translate({cx} {cy}) scale(82)" fill="#202020"><rect x="-1.5" y="-1.5" width="3" height="3" fill="#eeeeee" stroke="#202020" stroke-width=".04"/>')
        for i in range(12):
            svg.append(f'<rect transform="rotate({30*i})" x="-.0325" y="-1.40" width=".065" height=".21"/>')
            angle=i*math.pi/6
            x,y=.91*math.sin(angle),-.91*math.cos(angle)
            if style=='none':
                continue
            text=dn.labels(style,late)[i]
            if style=='arabic':
                for x0,y0,x1,y1 in dn.seven_segment_boxes(text,.25):
                    svg.append(f'<rect x="{x+x0}" y="{y-y1}" width="{x1-x0}" height="{y1-y0}"/>')
            else:
                size=dict(dn.LABEL_SIZES[style],h=.26,r=.91)
                assert dn.label_fit(style,size,1.185,.08) is None
                for p,q in dn.strokes(text,size['h'],size['t'],size['gap']):
                    points=' '.join(f'{x+a},{y-b}' for a,b in dn.quad(p,q,size['h']*size['t']))
                    svg.append(f'<polygon points="{points}"/>')
        for rev,length,width in zip(dn.hand_revs(10+12*late,8,0),(.64,1.08),(.104,.065)):
            svg.append(f'<rect transform="rotate({360*rev})" x="{-width/2}" y="{-length}" width="{width}" height="{length}"/>')
        svg.append('<circle r=".08"/></g>')
        svg.append(f'<text x="{cx}" y="{cy+165}" fill="{white if late else ink}">{"22" if late else "10"}:08</text>')
page('numerals','Numerals',''.join(svg)+'</svg>','Same neutral face · up to one label ring')
