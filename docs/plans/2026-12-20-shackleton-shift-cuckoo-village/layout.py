"""Plan coordinates in metres. Camera faces +Y. Run with Python 3."""
from pathlib import Path
import json
from math import hypot, atan, degrees, tan, radians
here=Path(__file__).parent
sites=[(-21,10),(-32,13),(-44,16),(-55,20),(22,11),(34,14),(46,17),(58,20),(-28,31),(-42,33),(29,33),(44,36)]
bays=[(-9,-3),(-4.5,-3),(4.5,-3),(9,-3)]
route=[(0,-19,3.4),(19,-18,4),(44,-10,6),(69,4,12),(72,49,19),(50,65,16),(0,76,22),(-49,66,14),(-76,25,8),(-68,-12,4),(-47,-31,4),(-18,-29,5),(0,-19,3.4)]
for i,p in enumerate(sites):
    assert all(hypot(p[0]-q[0],p[1]-q[1])>9 for q in sites[:i])
for option in ('apron','switchback'):
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" width="1200" height="800"><rect width="1200" height="800" fill="#151a20"/>']
    def xy(x,y): return (600+6*x,490-6*y)
    def label(x,y,t,col='#e5e7e9',size=15):
        a,b=xy(x,y)
        s.append(f'<text x="{a}" y="{b}" text-anchor="middle" font-family="DejaVu Sans" font-size="{size}" fill="{col}">{t}</text>')
    def box(x,y,w,h,c,r=3):
        a,b=xy(x-w/2,y+h/2)
        s.append(f'<rect x="{a}" y="{b}" width="{6*w}" height="{6*h}" rx="{r}" fill="{c}"/>')
    def line(points,c,w,dash=''):
        coords=' '.join('%s,%s'%xy(*p) for p in points)
        s.append(f'<polyline points="{coords}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="{dash or "none"}"/>')
    for i in range(-95,96,10):
        line([(i,-42),(i,71)],'#222c33',1)
    for i in range(-42,72,10): line([(-95,i),(95,i)],'#222c33',1)
    label(-63,74,'01   /   THE APRON' if option=='apron' else '02   /   SWITCHBACK','#e9b864',22)
    label(62,74,'SOUTH POLAR RIDGE     /     PLAN VIEW')
    A=option=='apron'
    road=[(-96,-25),(-60,-30),(-35,-17),(0,-12),(48,-17),(88,9)] if A else [(-88,-40),(32,-32),(49,-20),(39,-10),(-35,-7),(-63,7),(-39,23),(82,49)]
    line(road,'#655746',28)
    line(road,'#ad9478',1,'6 5')
    if A: line([(x,y) for x,y,z in route],'#7dcfc3',2,'7 6')
    for x in [-58,-31,-4,23,50]:
        y=49+(x+58)*.09
        box(x,y,10,1.8,'#748de0')
        box(x,y,2,3,'#9eaece')
    label(-5,61,'VERTICAL SOLAR ARRAYS   /   RIDGE')
    line([(-58,49),(50,58.72),(62,48),(64,29),(8,18),(0,10)],'#df9c53',2)
    for i,(x,y) in enumerate(sites):
        if not A: y+=x*.19+3
        box(x,y,9,4,'#bac4ce' if i<6 else '#637384',12)
        label(x,y-4.8,str(i+1).zfill(2),'#bdc9d4',12)
    for x,y in [(-9,9),(9,9),(0,19)]:
        box(x,y,6.5,6.5,'#f3efe6',24)
        line([(x,y),(0,9),(0,2)],'#ddd7c3',9)
    box(0,1,7,3,'#f5ad51')
    label(0,28,'HABITATS')
    for x,y in bays: box(x,y,2.7,2.7,'#f2cb8f')
    for i in range(6): box(-68+i%3*5,-3+i//3*5,4,3,'#c39763')
    label(-64,7,'FREIGHT')
    label(0,-9,'EVA CLOCK   /   FOUR BAYS','#ffcf86',13)
    label(72,17,'RELAY')
    box(72,11,3,3,'#dbe5ef',12)
    label(-70,-20,'TO LANDING ZONE')
    label(45,-25,'ROVER TRAVERSE')
    line([(-6,0),(0,-19),(6,0)],'#7dcfc3',1.8)
    label(0,-24,'HOLD','#7dcfc3')
    line([(-88,-39),(-68,-39)],'#e0e5ea',4)
    label(-78,-36,'20 m')
    label(40,-40,'DASHED MINT   /   JOURNEY CAMERA' if A else 'CONCEPT   /   TWO BENCHES')
    (here/(option+'.svg')).write_text('\n'.join(s+['</svg>']))
(here/'site.json').write_text(json.dumps(dict(optional=sites,bays=bays,journey=route),indent=2))
