"""Generate the A3 field guide with ReportLab, Shapely and the level’s Blender generator."""
from math import sin, cos, radians
from pathlib import Path
import json
import re
import subprocess
from tempfile import TemporaryDirectory

from shapely import Polygon, box as clip_box, union_all
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from mailboxes import BRANCH_WEIGHT, named

HERE = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    data = Path(directory)/'wood.json'
    subprocess.run(['blender','--background','--factory-startup','--python-exit-code','1',
                    '--python',str(HERE/'profiles.py'),'--',str(data)],check=True)
    wood = json.loads(data.read_text())

# Format the shipped Forth with symbolic mailbox names and print line breaks.
level = (HERE.parents[2]/'wflevels/japanese_maple-standalone.iff').read_bytes()


def word(name):
    definitions = re.findall(rb': '+name.encode()+rb' [^;\x00]+;',level)
    assert len(definitions)==1, name
    return definitions[0].decode('ascii')


pose_ramp = named(word('m-ramp').split())
assert pose_ramp[2:4]==['POSE_AGE','read-mailbox']
ramp = named(word('m-age-ramp').split())
assert pose_ramp[3:]==ramp[3:]
assert ramp[2:4]==['TREE_AGE','read-mailbox']
ramp_lines = [' '.join(ramp[:2]),'  '+' '.join(ramp[2:4]),'  '+' '.join(ramp[4:])]
weights = word('m-weights').split()
end = weights.index(str(BRANCH_WEIGHT))
start = max(i for i in range(end) if weights[i]=='write-mailbox')+1
# Stage times are endpoints. The director stores each gap followed by its start.
parameters = ['T_SHOOTS','T_BRANCHES','T_CROWN']
times = [pose['age'] for pose in wood['profiles'][:3]]
next_age = wood['ages'][4]
expected = [token for a,b in zip(times,times[1:]) for token in (str(b-a),str(a),'m-ramp')]
assert weights[start:end] == expected+['-']
# With (start end) on the stack, over - swap leaves (duration start).
ramp_lines.append(': stage-ramp over - swap m-age-ramp ;')
weight_lines = [f'{parameters[0]} @ {parameters[1]} @ stage-ramp',
                f'{parameters[1]} @ {parameters[2]} @ stage-ramp -',
                ' '.join(named(weights[end:end+2]))]
assert weight_lines[-1]=='BRANCH_WEIGHT write-mailbox'

W, H = landscape(A3)
for style in ['Regular', 'Bold', 'Black', 'Italic']:
    pdfmetrics.registerFont(TTFont(style, '/usr/share/fonts/truetype/lato/Lato-'+style+'.ttf'))
pdfmetrics.registerFont(TTFont('Mono','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))
rl_config.useA85 = False  # Keep binary PDF streams compact.
pdf = Canvas(str(HERE/'japanese-maple-a3.pdf'), pagesize=(W,H), invariant=1)
pdf.setTitle('Japanese maple | Leaf anatomy, trunk growth and zForth')
pdf.setAuthor('World Foundry')
ink, cream, lime, red = '#173C36', '#FFF8E3', '#CCE19D', '#A43829'
sand = '#F6EFDE'


def box(x,y,w,h,colour,r=0):
    pdf.setFillColor(HexColor(colour))
    pdf.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)


def label(x,y,s,size=15,style='Regular',colour=ink,align='left'):
    pdf.setFillColor(HexColor(colour))
    pdf.setFont(style,size)
    width = pdfmetrics.stringWidth(s,style,size)
    x -= width * dict(left=0,center=.5,right=1)[align]
    assert x >= 0 and x+width <= W, s
    pdf.drawString(x,H-y,s)


def line(a,b,c=ink,w=1):
    pdf.setStrokeColor(HexColor(c))
    pdf.setLineWidth(w)
    pdf.setLineCap(1)
    pdf.line(a[0],H-a[1],b[0],H-b[1])


def dot(x,y,r,c):
    pdf.setFillColor(HexColor(c))
    pdf.circle(x,H-y,r,fill=1,stroke=0)


def leaf(x,y,width,fill,vein,n=7,angle=0,stalk=0,opening=1,stem=red):
    # Fan of major veins. Join each pair of tips through a deep sinus.
    angles = [-100,-68,-34,0,34,68,100] if n==7 else [-79,-40,0,40,79]
    lengths = [.52,.86,.98,1.08,.98,.86,.52] if n==7 else [.77,.99,1.08,.99,.77]
    def polar(a,r):
        return sin(radians(a))*r, -cos(radians(a))*r
    tips = [polar(a,r) for a,r in zip(angles,lengths)]
    scale = width/(2*max(t[0] for t in tips))
    def pos(p):
        # Project the folded blade into the page while keeping the stalk fixed.
        p = (p[0]*opening, p[1]-abs(p[0])*(1-opening))
        a = radians(angle)
        return (x+scale*(p[0]*cos(a)-p[1]*sin(a)),
                y+scale*(p[0]*sin(a)+p[1]*cos(a)))
    def mix(a,b,t):
        return tuple(u+(v-u)*t for u,v in zip(a,b))
    base = (0,0)
    cuts = [base]+[polar((a+b)/2,.37*min(l,r)) for a,b,l,r in
                   zip(angles,angles[1:],lengths,lengths[1:])]+[base]
    outline, veins = [], []
    for i,tip in enumerate(tips):
        veins.append((base,tip,1))
        for side in [-1,1]:
            cut = cuts[i+(side==1)]
            edge = [cut]
            for j in range(1,33):
                t = j/33
                a,b = mix(cut,tip,t)
                tooth = [0,.017,.003,.032][j%4]
                d = (.067+tooth)*sin(t*3.14159)*lengths[i]
                point = a-side*tip[1]*d,b+side*tip[0]*d
                edge.append(point)
                if j%8==7:
                    veins.append((mix(base,tip,.06+.83*t),point,.45))
            edge.append(tip)
            outline.extend(edge if side==-1 else edge[::-1])
    line((x,y),pos((0,stalk/scale)),stem,max(1,width*.013))
    path = pdf.beginPath()
    path.moveTo(x,H-y)
    for p in outline:
        u,v = pos(p)
        path.lineTo(u,H-v)
    path.close()
    pdf.setFillColor(HexColor(fill))
    pdf.drawPath(path,fill=1,stroke=0)
    for a,b,f in veins:
        line(pos(a),pos(b),vein,max(.24,width*.006*f))


box(0,0,W,H,ink)
label(22,41,'JAPANESE MAPLE',33,'Black',cream)
label(390,40,'Acer palmatum',26,'Italic',lime)
label(W-22,39,'A field guide to procedural growth',19,'Bold',cream,'right')
box(0,58,W,443,'#FFFFFF')
pdf.drawImage(str(HERE/'autumn-maple.png'),304,H-547,482,482,mask='auto')

# Feature names refer to the illustration. Dimensions below refer to the model.
def leader(x,y,tx,ty,end,text):
    label(x,y,text,13,'Black',red)
    start=x if tx>x else x+pdfmetrics.stringWidth(text,'Black',13)
    line((start,y+6),(end,y+6),red,.85)
    line((end,y+6),(tx,ty),red,.85)
    dot(tx,ty,3.4,cream)
    dot(tx,ty,2.1,red)


leader(363,416,605,305,473,'LOW FORK  [3]')
label(363,439,f"{wood['fork']:.2f} m above the grid",13,'Bold')
leader(681,433,588,451,673,'ROOT FLARE  [4]')
label(681,456,f"{wood['roots']} modelled roots",13,'Bold')

# All dimensions in the left panel are in physical points.
label(22,91,'LEAF ANATOMY',22,'Black')
label(22,113,'Garden leaf measurements [1]',14)
label(22,139,'Seven-lobed leaf',16,'Bold')
label(284,139,'Print at 100%',14,'Bold',red,'right')
pdf.saveState()
pdf.translate(0,23)
cx,cy = 137,329
half = 35*mm
leaf(cx,cy,2*half,'#478044','#D7E397',stalk=half)
for x in [cx-half,cx+half]:
    line((x,183),(x,278),ink,.65)
line((cx-half,190),(cx+half,190))
label(cx,181,'70 mm blade width',14,'Bold',ink,'center')
for y in [cy,cy+half]:
    line((143,y),(177,y),ink,.7)
line((172,cy),(172,cy+half))
label(183,376,'35 mm',14,'Bold')
label(183,394,'petiole',14)
line((199,236),(225,217),red)
label(242,215,'Toothed',13,'Bold',red)
label(242,231,'edge',13,'Bold',red)
line((100,314),(43,365),red)
label(23,383,'Main vein',14,'Bold',red)
pdf.restoreState()
label(22,427,'Blade width 50–100 mm',15,'Bold')
label(22,448,'Petiole length 30–40 mm',15,'Bold')
for x,n in [(227,5),(288,7)]:
    leaf(x,439,47,'#548348','#D9E697',n,stalk=12)
    label(x,467,str(n)+' lobes',13,'Bold',ink,'center')
label(22,483,'Leaves grow in opposite pairs on young shoots. [2]',12.5)

label(807,91,'SEASONAL PALETTE',22,'Black')
label(807,113,'Green-leaved form',14)
label(1169,91,'sRGB',15,'Mono',ink,'right')
tones = ('Shade','Midtone','Sunlit')
seasons = [
    ('Spring','New leaves unfold.',tones,('#72873D','#AAC854','#DCEB88')),
    ('Summer','The canopy fills out.',tones,('#204E35','#407D41','#8DB953')),
    ('Autumn','Leaves change at different rates.',('Gold','Orange','Scarlet'),('#F4B533','#E35F21','#B31C2C')),
    ('Winter','Bare shoots carry next year’s buds.',('Old bark','Twig','Bud'),('#49362F','#926044','#AF3640'))]


def swatch_ink(fill):
    # Pick the higher-contrast lettering for each printed sRGB sample.
    def linear(c):
        return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    r,g,b = (linear(v/255) for v in bytes.fromhex(fill[1:]))
    luminance = .2126*r+.7152*g+.0722*b
    return '#000000' if (luminance+.05)**2 >= .05*1.05 else '#FFFFFF'


for i,(name,caption,names,colours) in enumerate(seasons):
    y = 151+92*i
    label(838,y-8,name.upper(),16,'Black')
    label(1169,y-8,caption,13.5,'Regular',ink,'right')
    if i<3:
        leaf(818,y-10,24,colours[1],colours[2] if i!=2 else colours[0],angle=12,stalk=6)
    else:
        line((815,y-5),(822,y-24),colours[0],2.5)
        for u,v in [(817,y-10),(820,y-17)]:
            for sign in [-1,1]:
                line((u,v),(u+sign*7,v-4),colours[1],1.5)
                line((u+sign*7,v-4),(u+sign*8,v-7),colours[2],3)
        line((822,y-24),(823,y-27),colours[2],3)
    for j,(tone,c) in enumerate(zip(names,colours,strict=True)):
        x = 807+j*121
        box(x,y,121,57,c)
        foreground = swatch_ink(c)
        label(x+11,y+22,tone,15,'Black',foreground)
        label(x+11,y+44,c,14,'Mono',foreground)

label(22,531,'ONE LEAF THROUGH THE YEAR',17,'Black',cream)
label(W-22,531,'Model targets   •   Flat blade width',14,'Bold',lime,'right')
pdf.saveState()
pdf.translate(0,61)
# Flat blade width and petiole length in mm, then projected opening and pose.
stages = [
    ('Winter bud',0,0,0,0,'#AF3640','Outline already formed [5]'),
    ('Emerging',7,3,.45,0,'#DCEB88','Lobes held together'),
    ('Unfurling',21,12,.63,0,'#AAC854','Tips spread apart'),
    ('Expanding',42,24,.84,0,'#8DB953','Stalk lengthens'),
    ('Mature',70,35,1,0,'#79AD58','Blade fully open'),
    ('Autumn',70,35,1,0,'#F47C31','Pigments change'),
    ('Falling',70,35,.83,58,'#F4B533','Stalk detaches')]
for j,(name,width,petiole,opening,angle,fill,caption) in enumerate(stages):
    x = 91+168*j
    if j<6:
        line((x-29,678),(x+29,678),'#DFAF74',3)
    if j==0:
        line((x,677),(x,667),fill,8)
        line((x,668),(x,662),'#EE9A72',3)
    else:
        leaf(x,678-petiole if j<6 else 634,width,fill,cream,
             angle=angle,stalk=petiole,opening=opening,stem='#EFA572')
    if j==1:
        # Retain the common-scale silhouette below a magnified view.
        leaf(x,636,6*width,fill,cream,stalk=6*petiole,opening=opening,stem='#EFA572')
        label(x+19,628,'6×',12,'Bold',lime)
        line((x,658),(x,665),lime,.6)
    if j<6:
        for dy in (-4,4):
            line((x+78,642+dy),(x+84,642),lime,1.5)
        line((x+65,642),(x+84,642),lime,1.5)
    title = f'{name}  ·  {width} mm' if width else name
    label(x,700,title,15,'Bold',cream,'center')
    label(x,718,caption,12.5,'Regular',lime,'center')

pdf.restoreState()

# Orthographic front views of the lower two metres at one common scale.
box(0,668,W,139,sand)
label(22,691,'TRUNK GROWTH',17,'Black')
label(349,690,'Lower 2 m   •   Seed 42',13,'Bold',red,'right')
label(22,709,'Base width',12.5,'Bold')
label(22,723,'at each age',12.5)


def profile(x,ground,item):
    # Merge projected faces so the PDF contains a single vector silhouette
    # without the seams of thousands of separate triangles.
    faces = [Polygon(points).convex_hull for points in item['faces']]
    solid = union_all([p for p in faces if p.area > 1e-11],grid_size=.0001)
    solid = solid.intersection(clip_box(-1.4,0,1.4,2)).simplify(.001)
    path = pdf.beginPath()
    for part in getattr(solid,'geoms',[solid]):
        if part.geom_type!='Polygon':
            continue
        for ring in [part.exterior,*part.interiors]:
            for i,(u,v) in enumerate(ring.coords):
                (path.lineTo if i else path.moveTo)(x+27*u,H-ground+27*v)
            path.close()
    pdf.setFillColor(HexColor(ink))
    pdf.drawPath(path,fill=1,stroke=0)
    line((x-38,ground),(x+38,ground),ink,.65)
    label(x,ground+17,f"{item['age']} s",13,'Black',red,'center')
    label(x,ground+32,f"{100*item['width']:.1f} cm",12.5,'Bold',ink,'center')


for i,item in enumerate(wood['profiles']):
    profile(59+84*i,766,item)

# Cast1 at full growth. Frame the original capture just above the FPS overlay.
pdf.saveState()
frame = pdf.beginPath()
frame.rect(366,H-807,248,139)
pdf.clipPath(frame,stroke=0)
pdf.drawImage(str(HERE/'cast1.png'),355,H-820,270,270*9/16)
pdf.restoreState()
label(374,686,'CAST1',11,'Black',cream)

# A print view of the timing controls. All tracks share a scale and the
# three stages must arrive before the next fixed pose at 90 s.
label(630,691,'STAGE TIMING',17,'Black')
label(862,690,'LIVE',11.5,'Black',red,'right')
for i,(name,t) in enumerate(zip(parameters,times,strict=True)):
    y = 714+22*i
    label(630,y,name,12,'Mono')
    x = 719 + 103*t/next_age
    line((719,y-4),(822,y-4),'#C5C4A8',2)
    line((719,y-4),(x,y-4),ink,2)
    dot(x,y-4,4.6,red)
    label(862,y,f'{t} s',13,'Black',ink,'right')
label(630,779,'At 45 s, the branch and crown poses',12.5)
label(630,795,'each carry half the weight.',12.5)

# The mockup uses @ to read adjustable times from named zForth cells.
box(877,668,W-877,139,'#102F2A')
label(892,691,'zFORTH',17,'Black',cream)
label(W-22,690,'@ reads a stage time',12.5,'Bold',lime,'right')
for i,s in enumerate(ramp_lines):
    label(892,711+13*i,s,11.75,'Mono',cream)
for i,s in enumerate(weight_lines):
    label(892,768+13*i,s,11.75,'Mono',lime)

sources = [
    ('[1] HortFlora • Acer palmatum','https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f'),
    ('[2] Oregon State • Leaf form','https://landscapeplants.oregonstate.edu/plants/acer-palmatum'),
    ('[3] Arnold Arboretum • Twisted trees','https://arboretum.harvard.edu/stories/twisted-trees-in-the-arboretum/'),
    ('[4] Bonsai Tonight • Surface roots','https://bonsaitonight.com/2016/08/09/what-to-look-for-in-surface-roots/'),
    ('[5] Critchfield • Maple buds, p. 264','https://research.fs.usda.gov/download/treesearch/32750.pdf#page=26')]
for x,(title,url) in zip([22,235,448,704,947],sources):
    y = 829
    label(x,y,title,12,'Regular',cream)
    pdf.linkURL(url,(x,H-y-3,x+pdfmetrics.stringWidth(title,'Regular',12),H-y+12))
pdf.save()
