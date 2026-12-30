"""Generate the A3 field guide with Python 3, ReportLab and Lato."""
from math import sin, cos, radians
from pathlib import Path
from random import Random
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

W, H = landscape(A3)
for style in ['Regular', 'Bold', 'Black', 'Italic']:
    pdfmetrics.registerFont(TTFont(style, '/usr/share/fonts/truetype/lato/Lato-'+style+'.ttf'))
pdf = Canvas(str(Path(__file__).with_name('japanese-maple-a3.pdf')), pagesize=(W,H), invariant=1)
pdf.setTitle('Japanese maple | Leaf anatomy, seasonal colour and procedural growth')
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
label(22,43,'JAPANESE MAPLE',34,'Black',cream)
label(417,43,'Acer palmatum',27,'Italic',lime)
label(W-22,41,'A field guide for procedural modelling',20,'Bold',cream,'right')
box(0,63,W,487,'#FFFFFF')
pdf.drawImage(str(Path(__file__).with_name('autumn-maple.png')),
              290,H-603,525,525,mask='auto')

# All dimensions in the left panel are in physical points.
label(22,100,'LEAF ANATOMY',22,'Black')
label(22,124,'Typical dimensions from HortFlora [1]',14)
label(22,153,'Seven-lobed leaf',16,'Bold')
label(284,153,'Print at 100%',14,'Bold',red,'right')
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
label(23,456,'Blade width 50–100 mm',15,'Bold')
label(23,477,'Petiole length 30–40 mm',15,'Bold')
for x,n in [(233,5),(296,7)]:
    leaf(x,476,47,'#548348','#D9E697',n,stalk=12)
    label(x,505,str(n)+' lobes',13,'Bold',ink,'center')
label(23,528,'The middle lobe is usually the longest. [1]',13)

label(820,100,'SEASONAL PALETTE',22,'Black')
label(820,124,'One green-leaved form • artist-selected sRGB',15)
seasons = [
    ('Spring','New leaves unfold.',['#72873D','#AAC854','#DCEB88']),
    ('Summer','The canopy fills out.',['#204E35','#407D41','#8DB953']),
    ('Autumn','Leaves change at different rates.',['#F4B533','#E35F21','#B31C2C']),
    ('Winter','Bare shoots carry next year’s buds.',['#49362F','#926044','#AF3640'])]
for i,(name,caption,colours) in enumerate(seasons):
    y = 138+101*i
    box(815,y,357,94,sand,9)
    label(826,y+21,name,16,'Black',red if i==2 else ink)
    label(919,y+21,caption,13.5)
    if i<3:
        leaf(862,y+70,60,colours[1],colours[2] if i!=2 else colours[0],angle=12,stalk=17)
    else:
        line((853,y+85),(872,y+38),colours[0],5)
        for u,v in [(860,y+69),(867,y+52)]:
            for sign in [-1,1]:
                line((u,v),(u+sign*16,v-13),colours[1],3)
                line((u+sign*16,v-13),(u+sign*19,v-20),colours[2],6)
        line((872,y+38),(875,y+32),colours[2],7)
    names = [['Shade','Midtone','Sunlit']]*2+[['Gold','Orange','Scarlet'],['Old bark','Twig','Bud']]
    for j,c in enumerate(colours):
        x = 946+j*89
        label(x,y+42,names[i][j],13,'Bold',ink,'center')
        box(x-36,y+48,72,21,c,4)
        label(x,y+85,c,13,'Bold',ink,'center')

label(22,587,'ONE LEAF THROUGH THE YEAR',18,'Black',cream)
label(W-22,587,'Model targets • flat blade width',15,'Bold',lime,'right')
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

line((22,731),(W-22,731),lime,.6)
steps = [
    ('Shape the crown',['Grow towards nearby targets.','Remove those reached. [3]']),
    ('Choose shoots',['Favour well-lit buds and slow','shaded shoots. [4]']),
    ('Build the blade',['Keep the same lobes as the','blade opens and grows.']),
    ('Place opposite pairs',['Attach two leaves at each','node on the young twig. [2]'])]
for j,(title,lines) in enumerate(steps):
    x = 100+290*j
    label(x,754,title,16,'Bold',lime)
    for k,s in enumerate(lines):
        label(x,773+16*k,s,13.5,'Regular',cream)

# Place each diagram in a common strip beside its description.
def icon_frame(x,cx,cy):
    pdf.saveState()
    pdf.translate(x,H-766)
    pdf.scale(.7,.7)
    pdf.translate(-cx,cy-H)


icon_frame(57,475,540)
rng = Random(4)
for _ in range(82):
    x,y = rng.uniform(-51,51),rng.uniform(-22,22)
    if (x/51)**2+(y/22)**2<1:
        dot(475+x,529+y,1.5,lime)
for a,b in [((475,573),(474,542)),((474,542),(447,532)),((474,542),(495,526)),
            ((447,532),(440,518)),((447,532),(431,536)),((495,526),(511,531))]:
    line(a,b,cream,2)
pdf.restoreState()
icon_frame(347,475,630)
dot(508,604,9,'#F4B533')
for a,b in [((465,661),(466,634)),((466,634),(487,604)),((466,634),(441,620)),
            ((476,620),(470,604))]:
    line(a,b,cream,3)
    dot(*b,4,lime)
pdf.restoreState()
icon_frame(637,727,640)
leaf(727,660,78,'#DF6324',cream,stalk=17)
pdf.restoreState()
icon_frame(927,1024,643)
line((1024,674),(1024,611),'#DFAF74',4)
for y in [624,661]:
    for sign in [-1,1]:
        leaf(1024+sign*27,y,32,'#9FCA73',cream,5,sign*90,27)
    dot(1024,y,3,cream)
pdf.restoreState()
line((22,803),(W-22,803),lime,.6)
sources = [
    ('[1] HortFlora • Acer palmatum','https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f'),
    ('[2] Oregon State • Leaf form','https://landscapeplants.oregonstate.edu/plants/acer-palmatum'),
    ('[3] Runions • Space colonization','https://algorithmicbotany.org/papers/runionsa.th2008.html'),
    ('[4] Palubicki et al. • Tree models','https://algorithmicbotany.org/papers/selforg.sig2009.html'),
    ('[5] Critchfield • Maple buds, p. 264','https://research.fs.usda.gov/download/treesearch/32750.pdf#page=26')]
for i,(title,url) in enumerate(sources):
    x,y = 22+230*i,827
    label(x,y,title,12,'Regular',cream)
    pdf.linkURL(url,(x,H-y-3,x+225,H-y+12))
pdf.save()
