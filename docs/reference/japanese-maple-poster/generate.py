"""Generate the A3 field guide with Python 3, ReportLab and Lato."""
from math import sin, cos, radians
from pathlib import Path
from random import Random
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

W, H = A3
for style in ['Regular', 'Bold', 'Black', 'Italic']:
    pdfmetrics.registerFont(TTFont(style, '/usr/share/fonts/truetype/lato/Lato-'+style+'.ttf'))
pdf = Canvas(str(Path(__file__).with_name('japanese-maple-a3.pdf')), pagesize=A3, invariant=1)
pdf.setTitle('Japanese maple | Leaf anatomy, seasonal colour and procedural growth')
ink, cream, lime, red = '#173C36', '#FFF8E3', '#CCE19D', '#A43829'
green, sand = '#EBF2E7', '#F6EFDE'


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


def leaf(x,y,width,fill,vein,n=7,angle=0,stalk=0):
    # Fan of major veins. Join each pair of tips through a deep sinus.
    angles = [-100,-68,-34,0,34,68,100] if n==7 else [-79,-40,0,40,79]
    lengths = [.52,.86,.98,1.08,.98,.86,.52] if n==7 else [.77,.99,1.08,.99,.77]
    def polar(a,r):
        return sin(radians(a))*r, -cos(radians(a))*r
    tips = [polar(a,r) for a,r in zip(angles,lengths)]
    scale = width/(2*max(t[0] for t in tips))
    def pos(p):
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
    line((x,y),pos((0,stalk/scale)),red,max(1,width*.013))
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
label(24,46,'JAPANESE MAPLE',40,'Black',cream)
label(26,78,'Acer palmatum',23,'Italic',lime)
label(450,42,'From leaf veins to a branching crown',21,'Bold',cream)
label(450,73,'A field guide for procedural modelling',17,'Regular',lime)
box(0,100,W/2,790,green)
box(W/2,100,W/2,790,sand)
label(23,140,'LEAF ANATOMY',24,'Black')
label(23,168,'Typical dimensions from HortFlora [1]',16)
label(443,140,'SEASONAL PALETTE',24,'Black')
label(443,168,'One green-leaved form • artist-selected sRGB',16)

box(22,190,377,388,'#FCFCF2',12)
label(40,221,'Seven-lobed leaf',20,'Bold')
label(380,221,'1:1 at 100% print',14,'Bold',red,'right')
leaf(186,414,70*mm,'#478044','#D7E397',stalk=35*mm)
for x in [186-35*mm,186+35*mm]:
    line((x,266),(x,359),ink,.65)
line((186-35*mm,271),(186+35*mm,271))
label(186,259,'70 mm blade width',15,'Bold',ink,'center')
for y in [414,414+35*mm]:
    line((192,y),(226,y),ink,.7)
line((221,414),(221,414+35*mm))
label(232,463,'35 mm',15,'Bold')
label(232,482,'petiole',15)
line((248,321),(302,311),red)
label(308,306,'Toothed',14,'Bold',red)
label(308,323,'edge',14,'Bold',red)
line((149,399),(76,458),red)
label(42,477,'Main vein',14,'Bold',red)
label(40,554,'Blade width 50–100 mm   /   Petiole 30–40 mm',15,'Bold')

box(22,590,377,135,'#FCFCF2',12)
for x,n in [(77,5),(175,7)]:
    leaf(x,674,77,'#548348','#D9E697',n,stalk=18)
    label(x,713,str(n)+' lobes',13,'Bold',ink,'center')
label(237,619,'Shape varies',18,'Bold')
for i,t in enumerate(['Deep cuts divide a','single blade. The','middle lobe usually','extends furthest. [1]']):
    label(237,643+i*20,t,15)
box(22,737,377,133,'#FCFCF2',12)
line((127,848),(127,754),'#77523A',4)
for y in [780,825]:
    for sign in [-1,1]:
        leaf(127+sign*31,y,46,'#467340','#D3DF96',5,sign*90,31)
    dot(127,y,4,red)
label(237,768,'Opposite pairs',18,'Bold')
for i,t in enumerate(['Two leaf stalks meet','the twig at the same','node, one on each','side. [2]']):
    label(237,793+i*20,t)

seasons = [
    ('Spring','New leaves unfold.',['#72873D','#AAC854','#DCEB88']),
    ('Summer','The canopy fills out.',['#204E35','#407D41','#8DB953']),
    ('Autumn','Leaves change at different rates.',['#F4B533','#E35F21','#B31C2C']),
    ('Winter','Bare shoots carry next year’s buds.',['#49362F','#926044','#AF3640'])]
for i,(name,caption,colours) in enumerate(seasons):
    y = 190+173*i
    box(442,y,377,161,'#FFFCF1',12)
    label(550,y+32,name,21,'Black',red if i==2 else ink)
    label(550,y+56,caption,15)
    if i<3:
        leaf(491,y+104,80,colours[1],colours[2] if i!=2 else colours[0],angle=12,stalk=29)
    else:
        line((473,y+130),(504,y+40),colours[0],5)
        for u,v in [(482,y+104),(495,y+66)]:
            for sign in [-1,1]:
                line((u,v),(u+sign*16,v-13),colours[1],3)
                line((u+sign*16,v-13),(u+sign*19,v-20),colours[2],6)
        line((504,y+40),(507,y+30),colours[2],7)
    names = [['Shade','Midtone','Sunlit']]*2+[['Gold','Orange','Scarlet'],['Old bark','Twig','Bud']]
    for j,c in enumerate(colours):
        x = 586+j*87
        label(x,y+83,names[i][j],13,'Bold',ink,'center')
        box(x-36,y+91,72,30,c,4)
        label(x,y+142,c,13,'Bold',ink,'center')

label(24,929,'GENERATING A TREE',25,'Black',cream)
label(816,928,'Suggested rules for a digital model',16,'Regular',lime,'right')
for j,(title,lines) in enumerate([
    ('01   Shape the crown',['Scatter targets in a broad dome.','Grow towards nearby targets','and remove those reached. [3]']),
    ('02   Choose shoots',['Give well-lit buds more growth.','Let shaded shoots slow down','or die back over time. [4]']),
    ('03   Build the blade',['Fan veins from the stalk. Cut','deeply between tips, then add','small teeth along each edge.'])]):
    x = 25+j*270
    label(x,1039,title,18,'Bold',lime)
    for k,s in enumerate(lines):
        label(x,1065+19*k,s,15,'Regular',cream)
rng = Random(4)
for _ in range(82):
    x,y = rng.uniform(-93,93),rng.uniform(-26,26)
    if (x/93)**2+(y/26)**2<1:
        dot(143+x,974+y,1.8,lime)
for a,b in [((143,1012),(139,988)),((139,988),(95,974)),((139,988),(180,967)),
            ((95,974),(80,959)),((95,974),(65,978)),((180,967),(205,971))]:
    line(a,b,cream,3)
dot(478,958,10,'#F4B533')
for a,b in [((399,1011),(400,987)),((400,987),(454,955)),((400,987),(372,976)),
            ((430,969),(428,951))]:
    line(a,b,cream,3)
    dot(*b,4,lime)
leaf(678,997,84,'#DF6324',cream,stalk=17)
line((25,1122),(816,1122),lime,.6)
sources = [
    ('[1] HortFlora • Acer palmatum','https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f'),
    ('[2] Oregon State • Landscape Plants','https://landscapeplants.oregonstate.edu/plants/acer-palmatum'),
    ('[3] Runions (2008) • Space colonization','https://algorithmicbotany.org/papers/runionsa.th2008.html'),
    ('[4] Palubicki et al. (2009) • Self-organizing tree models','https://algorithmicbotany.org/papers/selforg.sig2009.html')]
for i,(title,url) in enumerate(sources):
    x,y = 25+400*(i%2),1146+21*(i//2)
    label(x,y,title,13,'Regular',cream)
    pdf.linkURL(url,(x,H-y-3,x+380,H-y+14))
pdf.save()
