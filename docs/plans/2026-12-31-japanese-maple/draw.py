"""Rebuild plan figures with ReportLab, Lato and Poppler. Run from any directory."""
from pathlib import Path
import math, random, subprocess, tempfile
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as colour

base = Path(__file__).resolve().parent
tmp = tempfile.TemporaryDirectory()
pdf = Path(tmp.name) / 'figure.pdf'
for f in ['Regular','Bold','Black']:
    fm.registerFont(TTFont(f, '/usr/share/fonts/truetype/lato/Lato-'+f+'.ttf'))
ink, mint, gold, paper, coral = '#102C2B','#B9E4C3','#FFCA69','#FFF9EB','#F5754C'

def start(height, bg=ink):
    global c,h
    h = height
    c = Canvas(str(pdf), pagesize=(1200,h))
    rect(0,0,1200,h,bg)

def finish(name):
    c.save()
    subprocess.run(['pdftoppm','-singlefile','-png','-r','96',str(pdf),str(base/name)],check=True)

def rect(x,y,w,height,col):
    c.setFillColor(colour(col))
    c.rect(x,h-y-height,w,height,stroke=0,fill=1)

def line(x,y,u,v,col,w=1):
    c.setLineCap(1)
    c.setStrokeColor(colour(col))
    c.setLineWidth(w)
    c.line(x,h-y,u,h-v)

def dot(x,y,r,col):
    c.setFillColor(colour(col))
    c.circle(x,h-y,r,stroke=0,fill=1)

def text(x,y,s,size=20,col=paper,font='Bold',center=False):
    c.setFillColor(colour(col))
    c.setFont(font,size)
    (c.drawCentredString if center else c.drawString)(x,h-y,s)

def grid():
    rect(0,260,1200,415,'#223137')
    for j in range(-50,51):
        line(600,260,600+j*213,675,'#617379' if j%10==0 else '#415358',1)
    for j in range(-3,26):
        y = 260+2400/(10+j)
        line(0,y,1200,y,'#829797' if j%10==0 else '#415358',1)

start(675,'#152329')
grid()
text(35,41,'JAPANESE MAPLE    /    FRAMING STUDY',17,mint)
text(35,76,'Autumn   ·   120 seconds',25)
# A reference illustration placed over a perspective drawing of the test floor.
c.drawImage(str(base.parents[1]/'reference/japanese-maple-poster/autumn-maple.png'),
            311,h-540,495,495,mask='auto')
for i in range(41):
    y=500-11.4*i
    line(930,y,930+(31 if i%10==0 else 15 if i%5==0 else 7),y,gold,2)
    if i%10==0:
        text(973,y+6,str(i//10)+' m',18,gold)
line(930,500,930,44,gold,3)
for i in range(-4,5):
    x=600+i*133
    line(x,522,x+(x-600)*.06,538,gold,2)
    text(600+i*140,565,str(i),18,gold,center=True)
line(68,522,1132,522,gold,3)
line(224,327,224,459,'#BAC6BE',69)
line(216,323,216,451,'#E3E7D8',43)
for x in [185,263]:
    line(x,290,x,498,gold,2)
for y in [290,498]:
    line(185,y,263,y,gold,2)
text(224,264,'1.8 m player',18,paper,center=True)
text(600,636,'Floor ruler     /     1 m divisions',19,mint,center=True)
finish('view')

start(500,'#0D191D')
rect(38,25,1124,450,'#17322E')
text(68,79,'Level Settings',32)
text(930,76,'Japanese maple',22,mint)
for j,title in enumerate(['Growth','Tree','View','Display','About']):
    y=107+57*j
    rect(68,y,255,50,'#31463F' if not j else '#233C38')
    text(88,y+33,title,22)
rect(68,107,5,50,gold)
for i,(name,value) in enumerate([('Growth speed','1×'),('Initial age','0 s'),('Seed','42'),('Random seed on entry','Off')]):
    y=107+i*72
    rect(350,y,778,65,'#47784D' if not i else '#233C38')
    text(368,y+31,name,21)
    text(1054,y+31,value,21,gold)
    if i<2:
        line(371,y+48,1108,y+48,'#69817A',4)
        end=739 if not i else 371
        line(371,y+48,end,y+48,gold,4)
        dot(end,y+48,6,gold)
rect(350,107,5,65,gold)
text(351,425,'Change the rate while keeping the current age.',19,mint,'Regular')
text(68,454,'Hold Space to open',17,gold)
text(351,454,'Pause    /    ¼×    /    ½×    /    1×    /    2×    /    4×    /    8×',17,gold)
finish('settings')

def leaf(x,y,r,a,col,opening=1):
    p=c.beginPath()
    p.moveTo(x,h-y)
    tips=[]
    for j in range(-3,4):
        d=a+j*.55*opening
        t=r*(1-.055*j*j)
        for offset,length in [(-.26,.31),(-.125,.68),(0,1),(.125,.68),(.26,.31)]:
            u=x+t*length*math.sin(d+offset*opening)
            v=y-t*length*math.cos(d+offset*opening)
            p.lineTo(u,h-v)
            if offset==0: tips.append((u,v))
    p.close()
    c.setFillColor(colour(col))
    c.drawPath(p,fill=1,stroke=0)
    for u,v in tips:
        line(x,y,u,v,'#D7E698',r*.012)

start(375,paper)
text(29,42,'ONE SHOOT   /   THE SAME ATTACHMENT THROUGHOUT',19,ink,'Black')
for i,(stage,w,l,o) in enumerate([('Emerging',7,3,.38),('Unfurling',21,12,.60),('Expanding',42,24,.83),('Mature',70,35,1)]):
    x=147+i*300
    if i: line(x-150,72,x-150,340,'#D9DCCB')
    line(x-83,256,x+83,256,'#67422E',10)
    line(x,256,x,256-2*l,'#B85B38',3)
    leaf(x,256-2*l,1.28*w,0,['#90B340','#7BA243','#568A40','#387344'][i],o)
    dot(x,256,6,coral)
    text(x,82,stage,22,ink,'Bold',True)
    text(x,302,f'{w} mm blade',22,ink,'Bold',True)
    text(x,331,f'{l} mm stalk',18,'#526D60','Regular',True)
finish('shoot')

start(363)
text(29,41,'GROWTH   /   FRONT ELEVATION',18,mint,'Black')
for i,(sec,age) in enumerate([(0,.12),(10,.32),(30,.56),(60,.79),(120,1)]):
    x=122+i*239
    rng=random.Random(24)
    for j in range(5):
        line(x-108,290-j*53,x+108,290-j*53,'#47615A' if j else mint,1)
    def fork(x,y,a,l,depth):
        a+=rng.uniform(-.22,.22)
        size=min(1,max(0,age*5-(4-depth)))
        u,v=x+.79*l*math.sin(a)*size,y-l*math.cos(a)*size
        if size:
            line(x,y,u,v,'#C99162',max(1,(depth+1)*1.75*age))
        if depth:
            for turn in [-.68,.12,.74]:
                fork(u,v,.48*a+turn,l*.74,depth-1)
        if size and (depth==0 or age*5<=5-depth):
            for k in range(4):
                leaf(u,v,8+3*k,a+k*1.65,[mint,'#7FB763','#A7C548','#4D9855'][k])
    fork(x,290,.1,72,4)
    text(x,334,str(sec)+' s',22,gold,'Bold',True)
finish('growth')

# Read the actual runtime track so the diagram stays in sync with Blender.
import sys
sys.path.insert(0, str(base.parents[2]/'wflevels/japanese_maple'))
from tour import pose

start(594)
text(36,45,'GROWTH TOUR    /    TOP VIEW',18,mint,'Black')
text(589,45,'SEED 42    /    CAMERA HEIGHT ABOVE THE GRID',18,mint,'Black')

def project(p):
    return 278+p[0]*46,255-p[1]*46

for i in range(-5,6):
    x,_=project((i,0))
    line(x,71,x,531,'#47615A')
for j in range(-6,5):
    _,y=project((0,j))
    line(48,y,508,y,'#47615A')
dot(278,255,9,coral)
text(296,261,'Trunk',17)
track = [project(pose(i/4)[0]) for i in range(481)]
for p,q in zip(track,track[1:]):
    line(*p,*q,gold,3)
for i in [48,164,251,346,433]:
    x,y=track[i]
    u,v=track[i+2]
    angle=math.atan2(v-y,u-x)
    for turn in (-.57,.57):
        line(x,y,x-12*math.cos(angle+turn),y-12*math.sin(angle+turn),gold,3)
for i,(age,label) in enumerate([(0,'First shoot'),(18,'Low fork'),(52,'Back of the crown'),
                                (78,'Outer branch'),(90,'Over the canopy'),(120,'Full tree and rulers')]):
    p=pose(age)[0]
    y=108+i*78
    for x0,y0 in [project(p),(606,y)]:
        dot(x0,y0,17,gold)
        text(x0,y0+6,str(i+1),18,ink,'Black',True)
    text(646,y+7,f'{age} s',21,gold)
    text(728,y+7,label,23)
    text(1064,y+7,f'{p[2]:.2f} m',21,mint)
    line(588,y+38,1150,y+38,'#47615A')
text(48,570,'Each square is one metre wide.',18,mint)
finish('tour')
