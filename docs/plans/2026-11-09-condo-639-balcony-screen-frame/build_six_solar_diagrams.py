"""Review diagrams: six narrow solar modules and complete standalone DC connections."""
from pathlib import Path
from html import escape
P=Path(__file__).resolve().parent
RED='#bf3434'; NEG='#293b4b'; BLUE='#0057b8'; GREEN='#26794c'
class Drawing:
 def __init__(self,name,h=1100):
  self.name=name; self.h=h
  self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}" role="img"><rect width="1200" height="{h}" fill="white"/>']
 def text(self,x,y,t,size=23,weight='normal',color=NEG,anchor='start'):
  self.a.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(t)}</text>')
 def lines(self,x,y,items,size=22,gap=30):
  for i,t in enumerate(items):self.text(x,y+i*gap,t,size)
 def rect(self,x,y,w,h,fill='#f0f5f8',stroke='#8195a4',r=7):
  self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
 def box(self,x,y,w,h,title,lines=(),fill='#f0f5f8'):
  self.rect(x,y,w,h,fill);self.text(x+15,y+30,title,24,'bold');self.lines(x+15,y+59,lines,20,27)
 def path(self,d,color=NEG,width=4,dash=''):
  self.a.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
 def dot(self,x,y,color=RED):self.a.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}"/>')
 def terminal(self,x,y,label,color=NEG):
  self.a.append(f'<circle cx="{x}" cy="{y}" r="7" fill="white" stroke="{color}" stroke-width="3"/>');self.text(x,y-15,label,20,'bold',color,'middle')
 def finish(self):
  self.a.append('</svg>');s='\n'.join(self.a);(P/(self.name+'.svg')).write_text(s);return s

# 1. Dimensions: measured opening, listed module, and explicitly illustrative frame geometry.
d=Drawing('six-solar-layout',1450)
d.text(25,38,'Six-frame solar layout · dimensions in millimetres',31,'bold')
d.text(25,76,'Opening: measured by Will. PV: seller size. Carrier profiles/gaps remain illustrative assumptions.',21)
d.text(25,108,'A4 at 100%: full opening 1:20; enlarged carrier 1:12.5. Do not scale cuts from a viewer.',20)
def hdim(x1,x2,yy,origin,label,size=21):
 d.path(f'M{x1} {origin}V{yy+8}M{x2} {origin}V{yy+8}M{x1} {yy}H{x2}',BLUE,1.7)
 d.path(f'M{x1-5} {yy+5}L{x1+5} {yy-5}M{x2-5} {yy+5}L{x2+5} {yy-5}',BLUE,2)
 d.text((x1+x2)/2,yy-12,label,size,'bold',BLUE,'middle')
def vdim(y1,y2,xx,origin,label,size=21):
 d.path(f'M{origin} {y1}H{xx+8}M{origin} {y2}H{xx+8}M{xx} {y1}V{y2}',BLUE,1.7)
 d.path(f'M{xx-5} {y1+5}L{xx+5} {y1-5}M{xx-5} {y2+5}L{xx+5} {y2-5}',BLUE,2)
 tx=xx-12;ty=(y1+y2)/2
 d.a.append(f'<text x="{tx}" y="{ty}" transform="rotate(-90 {tx} {ty})" font-family="sans-serif" font-size="{size}" font-weight="bold" fill="{BLUE}" text-anchor="middle">{escape(label)}</text>')
def pv(px,py,k,label):
 d.rect(px,py,330*k,810*k,'#183e61','#608ca8',1)
 for n in range(1,4):d.path(f'M{px+n*330*k/4} {py}V{py+810*k}', '#6b94b0',.8)
 for n in range(1,13):d.path(f'M{px} {py+n*810*k/13}H{px+330*k}', '#6b94b0',.8)
 d.text(px+165*k,py+405*k,label,21,'bold','#fff','middle')
# Complete opening: six positions at one consistent scale.
x,y,k=95,180,.3125
ow,oh=2680*k,1110*k;face=25*k;edge=20*k;cw=(2680-50)/6*k;ch=1060*k
d.rect(x,y,ow,oh,'#202b31','#202b31',0)
for i in range(6):
 cx=x+face+i*cw;cy=y+face
 d.rect(cx,cy,cw,ch,'#26343d','#26343d',0)
 d.rect(cx+edge,cy+edge,cw-2*edge,ch-2*edge,'#d6e1df','#8a9b99',0)
 px=cx+(cw-330*k)/2;py=cy+ch-edge-20*k-810*k
 pv(px,py,k,f'PV{i+1}')
 d.text(cx+cw/2,y+oh+31,f'Carrier {i+1}',18,'bold',NEG,'middle')
hdim(x,x+ow,145,y,'2680 · opening width · measured',23)
vdim(y,y+oh,1090,x+ow,'1110 · opening height · measured',22)
# Width of a carrier is not the same dimension as the solar module.
hdim(x+face,x+face+cw,640,y+oh,'≈438.3 · one carrier',20)
d.text(530,625,'Six × 50 W advertised = 300 W total',23,'bold')
d.text(530,660,'No permanent mullions between the six carriers.',20)
d.text(25,707,'One carrier enlarged · 1:12.5 at A4 100%',26,'bold')
# Enlarged carrier and actual listed module share one consistent scale.
ex,ey,ek=750,790,.50
cw=438.333333*ek;ch=1060*ek;edge=20*ek
ix,iy=ex+edge,ey+edge;iw,ih=cw-2*edge,ch-2*edge
px=ex+(cw-330*ek)/2;py=ey+ch-edge-20*ek-810*ek
d.rect(ex,ey,cw,ch,'#26343d','#26343d',0)
d.rect(ix,iy,iw,ih,'#d6e1df','#8a9b99',0)
pv(px,py,ek,'50 W PV')
hdim(ex,ex+cw,763,ey,'≈438.3 · carrier outside width',20)
vdim(ey,ey+ch,700,ex,'≈1060 · carrier outside height',20)
vdim(iy,iy+ih,1015,ex+cw,'≈1020 · clear face height',20)
vdim(py,py+810*ek,1120,px+330*ek,'810 · solar panel height',22)
hdim(ix,ix+iw,1360,ey+ch,'≈398.3 · clear face width',20)
hdim(px,px+330*ek,1417,ey+ch,'330 · solar panel width',22)
# Gap callouts avoid text squeezed inside the narrow clearance.
d.text(ex+cw/2,iy+40,'190 above PV',19,'bold',BLUE,'middle')
d.text(ex+cw/2,iy+66,'example gap',18,anchor='middle')
d.path(f'M{ix} {py+220}H{px}M{ix} {py+212}V{py+228}M{px} {py+212}V{py+228}',BLUE,2)
d.path(f'M{(ix+px)/2} {py+220}H620V1125',BLUE,1.7)
d.text(350,1114,'≈34.2 each side',21,'bold',BLUE)
d.text(350,1143,'between clear face edge and PV',18)
bottom=py+810*ek
d.path(f'M{px+50} {bottom}V{iy+ih}M{px+43} {bottom}H{px+57}M{px+43} {iy+ih}H{px+57}',BLUE,2)
d.path(f'M{px+50} {(bottom+iy+ih)/2}H620V1245',BLUE,1.7)
d.text(350,1235,'20 below PV',21,'bold',BLUE)
d.text(350,1264,'example lower mounting clearance',18)
d.box(25,775,555,265,'What each dimension means',[
 '2680 × 1110: the measured wall opening.',
 '≈438.3 × 1060: example carrier envelope.',
 '≈398.3 × 1020: example visible clear face.',
 '330 × 810: listed solar module size.',
 '25: assumed perimeter face width.',
 '20: assumed carrier edge width.',
 '45: proposed frame depth, into the room.',
],fill='#f0f5f8')
d.lines(25,1320,[
 'Gaps need backing/fillers and rain seals.',
 '190 + 810 + 20 = 1020 height (example).',
 '34.2 + 330 + 34.2 ≈ 398.3 width.',
 'Shop confirms rebates and cutting sizes.'
],19,30)
layout=d.finish()

# 2. Six independent removable modules, all parallel, branch protection, isolator, surge protection.
d=Drawing('six-solar-array-wiring',1120)
d.text(25,38,'PV wiring · six removable modules → one shared MPPT',30,'bold')
d.text(25,75,'6P concept: all positives join; all negatives join. Add modules independently.',22)
for i in range(6):
 x=35+i*193
 d.box(x,115,165,145,f'PV{i+1}', ['330 × 810 mm','50 W advertised','RAW DC + / −'],'#e8f0f7')
 xp=x+45;xn=x+120
 d.terminal(xp,260,'+',RED);d.terminal(xn,260,'−',NEG)
 d.path(f'M{xp} 267V300',RED)
 d.rect(xp-21,300,42,48,'#fff4e6','#9c7335',0);d.text(xp,331,f'F{i+1}',18,'bold',NEG,'middle')
 d.path(f'M{xp} 348V425',RED);d.dot(xp,425)
 d.path(f'M{xn} 267V475',NEG);d.dot(xn,475,NEG)
 d.text(x+82,385,f'C{i+1}: removable pair',17,anchor='middle')
d.path('M60 425H1130',RED,6);d.path('M60 475H1130',NEG,6)
d.text(30,415,'PV+',20,'bold',RED);d.text(30,511,'PV−',20,'bold',NEG)
d.text(25,560,'F1–F6: PV-rated branch fuses; ratings follow actual module reverse-current/fuse limits.',21)
d.box(435,625,430,100,'SW-PV · DC two-pole isolator',['Disconnects both PV conductors for servicing.'])
d.path('M550 425V625',RED);d.dot(550,425)
d.path('M745 475V625',NEG);d.dot(745,475,NEG)
d.box(435,800,430,135,'MPPT · XTRA4210N G3 BLE',['PV+ / PV− inputs at top','BAT+ / BAT− continue to battery circuit','40 A charging; 520 W PV at 12 V'])
d.path('M550 725V800',RED);d.path('M745 725V800',NEG)
d.terminal(550,800,'PV+',RED);d.terminal(745,800,'PV−',NEG)
d.path('M550 935V985',RED);d.path('M745 935V985',NEG)
d.text(648,1025,'BAT pair → battery/DC diagram',23,'bold',BLUE,'middle')
d.box(30,625,315,135,'SPD · PV surge arrester',['Across PV+ / PV−, with PE','Match actual PV voltage.','For unattended operation.'],'#f4f8ed')
d.path('M130 425V625',RED,3);d.dot(130,425)
d.path('M270 475V625',NEG,3);d.dot(270,475,NEG)
d.path('M185 760V820',GREEN,4)
d.path('M160 820H210M168 830H202M177 840H193',GREEN,3)
d.text(185,875,'PE / protective earth',19,'bold',GREEN,'middle')
d.lines(900,665,['Pairs connect only','at marked dots.','Crossing lines','without dots','do not join.','Protect / label','each connector.'],21,32)
d.text(25,1090,'Conditional: verify raw DC terminals, Vmp, Voc, Isc and parallel-operation suitability first.',22,'bold',BLUE)
array=d.finish()

# 3. Power terminal diagram. Fuse all positive branches and protect battery close to its terminal.
d=Drawing('six-solar-battery-dc-wiring',1220)
d.text(25,38,'Battery and DC distribution · complete positive and return paths',29,'bold')
d.text(25,75,'12.8 V battery bus; regulated 12 V and 24 V outputs. Red = positive; dark = negative.',22)
d.box(720,120,430,135,'MPPT controller',['PV input from diagram 2','LiFePO4 4S; set battery charge limit'])
d.terminal(805,255,'BAT+',RED);d.terminal(1060,255,'BAT−',NEG)
d.box(30,120,340,135,'BAT · battery + BMS',['Planning: 12.8 V 50 Ah','Thailand-market purchase'])
d.terminal(115,255,'+',RED);d.terminal(290,255,'−',NEG)
d.rect(85,305,60,45,'#fff4e6','#9c7335',0);d.text(115,334,'F0',22,'bold',NEG,'middle')
d.path('M115 262V305',RED)
d.box(30,390,340,90,'SW-BAT · battery isolator',['F0 within 150 mm of battery positive.'])
d.path('M115 350V390',RED);d.path('M115 480V530H1130',RED,6)
d.path('M290 262H385V585H1130',NEG,6)
d.text(385,517,'B+ positive bus',23,'bold',RED);d.text(385,616,'B− negative bus',23,'bold',NEG)
d.rect(775,350,60,45,'#fff4e6','#9c7335',0);d.text(805,379,'FC',22,'bold',NEG,'middle')
d.path('M805 262V350M805 395V530',RED);d.dot(805,530)
d.path('M1060 262V585',NEG);d.dot(1060,585,NEG)
d.rect(475,655,60,45,'#fff4e6','#9c7335',0);d.text(505,684,'FD',22,'bold',NEG,'middle')
d.path('M505 530V655',RED);d.dot(505,530)
d.box(390,745,310,90,'LVD · low-voltage cutoff',['Loads off; charging stays on.'])
d.path('M505 700V745M505 835V880H1000',RED)
# LVD sensing return, shown dashed and explicitly labelled; selected device must switch positive.
d.path('M650 585V745',NEG,2,'7 6');d.dot(650,585,NEG)
d.text(690,725,'B− sensing / supply',18)
for x,title,desc,f in [(130,'R12 · buck–boost',['Regulated 12 V','Battery voltage varies.'],'F12'),(775,'R24 · boost',['Regulated 24 V','Same 12.8 V battery input.'],'F24')]:
 xp=x+70;xn=x+275
 d.rect(xp-28,905,56,40,'#fff4e6','#9c7335',0);d.text(xp,932,f,20,'bold',NEG,'middle')
 d.path(f'M{xp} 880V905M{xp} 945V975',RED);d.dot(xp,880)
 d.path(f'M{xn} 585H350V950H{xn}V975' if x==130 else f'M{xn} 585V975',NEG);d.dot(xn,585,NEG)
 d.box(x,975,335,105,title,desc)
 d.terminal(xp,975,'IN+',RED);d.terminal(xn,975,'IN−',NEG)
 d.path(f'M{xp} 1080V1120',RED);d.path(f'M{xn} 1080V1120',NEG)
 d.text(x+167,1155,'OUT+ / OUT− → fused load circuits',20,'bold',BLUE,'middle')
# Extend the switched-positive line left to R12 as well.
d.path('M200 880H505',RED);d.dot(505,880)
d.text(25,1200,'FC = charge-branch fuse; FD = distribution fuse. F0, FC, FD, F12/F24 sized to actual cables/devices.',20)
battery=d.finish()

# 4. Load wiring and full-system overview, all devices matched to diagram IDs.
d=Drawing('six-solar-load-connections',690)
d.text(25,38,'The two output rails · switches, branch fuses and load returns',29,'bold')
for x,volt,kind in [(30,'12 V','R12 · buck–boost'),(625,'24 V','R24 · boost')]:
 d.box(x,95,530,90,kind,[f'IN from battery/LVD; OUT is regulated {volt}.'])
 d.path(f'M{x+95} 185V240H{x+470}',RED,5)
 d.path(f'M{x+490} 185V500H{x+95}',NEG,5)
 d.text(x+10,233,'OUT+',20,'bold',RED);d.text(x+400,535,'OUT−',20,'bold',NEG)
 for j,label in enumerate([f'{volt} lights',f'{volt} DC socket']):
  cx=x+100+j*255
  d.path(f'M{cx} 240V280',RED);d.dot(cx,240)
  d.rect(cx-30,280,60,40,'#fff4e6','#9c7335',0);d.text(cx,307,'Fuse',18,'bold',NEG,'middle')
  d.path(f'M{cx} 320V345L{cx+16} 375M{cx} 380V400',RED)
  d.text(cx+25,369,'Switch',18)
  d.box(cx-70,400,190,65,label,[])
  d.path(f'M{cx+95} 465V500',NEG);d.dot(cx+95,500,NEG)
 d.text(x+20,585,'Output fuses protect each outgoing cable.',21)
 d.text(x+20,620,'Use different / clearly keyed sockets for 12 V and 24 V.',19)
d.text(25,675,'Each load gets its own + and − pair. Never join the 12 V and 24 V positive rails.',22,'bold',BLUE)
loads=d.finish()

# Mounting detail: an explicit proposal, not a claim that the purchased panel has suitable holes.
d=Drawing('six-solar-mounting-detail',1170)
d.text(25,38,'How it is fixed · removable cassette and captive turn clips',28,'bold')
d.text(25,76,'The flexible panel is not structural. The mesh carries none of its weight.',23)
d.text(25,110,'This detail is for the revised quote; actual panel attachment and frame section remain unconfirmed.',20)
# Front elevation of one carrier, same physical aspect ratio as the full elevation.
x,y,k=80,185,.50;cw=438.333*k;ch=1060*k
platex,platey=x+10*k,y+10*k;platew,plateh=cw-20*k,ch-20*k
px,py=platex+(platew-330*k)/2,y+210*k
# Support plate fills the carrier; grey area remains above and beside the PV.
d.rect(x,y,cw,ch,'#26343d','#26343d',0)
d.rect(platex,platey,platew,plateh,'#d7dfe4','#78909f',0)
d.rect(px,py,330*k,810*k,'#183e61','#608ca8',1)
for n in range(1,4):d.path(f'M{px+n*330*k/4} {py}V{py+810*k}', '#6b94b0',.8)
for n in range(1,12):d.path(f'M{px} {py+n*810*k/12}H{px+330*k}', '#6b94b0',.8)
# Catch dots are locations, not unverified physical hardware shapes.
for xx,yy in [(5,180),(5,530),(5,880),(438.333-5,180),(438.333-5,530),(438.333-5,880),(438.333/2,5),(438.333/2,1055)]:
 d.dot(x+xx*k,y+yy*k,'#c67a22')
d.text(x+cw/2,y+ch/2,'SOLAR',21,'bold','#fff','middle')
d.text(x+cw/2,y+ch/2+30,'PANEL',21,'bold','#fff','middle')
d.text(70,160,'OUTDOOR FACE · one carrier',22,'bold')
d.path(f'M{x+cw-9} {y+38}H370V220',BLUE,2)
d.lines(385,205,['1 · Captive clips attach to the carrier.', 'Turn them by hand to release the cassette.', 'Their screws stay fixed during normal use.'],21,30)
d.path(f'M{platex+platew/2} {platey+25}H370V325',BLUE,2)
d.lines(385,310,['2 · Rigid support plate behind panel.', 'Its edges sit against fixed frame stops.', 'Closed clips retain the cassette securely.'],21,30)
d.path(f'M{px+165*k} {py+220*k}H370V425',BLUE,2)
d.lines(385,415,['3 · Panel attaches to support plate.', 'Use only an approved bonding system', 'or the panel’s existing fixing holes.', 'Exact method needs its mounting guide.'],21,30)
d.text(70,755,'Clip positions and number are illustrative; shop proves wind retention and tool-free handling.',20)
# Dimensioned top section: equal world-unit scaling in width and depth.
# PV/backing thickness and actual groove position are not specified; show face planes only.
d.text(25,810,'TOP SECTION · scale 1:5 at A4 100% · width and depth use the same scale',22,'bold')
tx,ty,tk=310,910,1.25;tw=438.333333*tk;td=45*tk;te=20*tk
# Bounding frame profiles are illustrative envelopes, not an extrusion machining section.
d.rect(tx,ty,te,td,'#26343d','#26343d',0)
d.rect(tx+tw-te,ty,te,td,'#26343d','#26343d',0)
d.rect(tx+10*tk,ty-5*tk,tw-20*tk,2*tk,'#91a3b1','#8195a4',0)
d.path(f'M{tx+(438.333333-330)*tk/2} {ty-5*tk}H{tx+(438.333333+330)*tk/2}', '#183e61',5)
d.path(f'M{tx+te} {ty+td}H{tx+tw-te}',GREEN,2,'5 5')
d.text(tx+tw/2,875,'OUTDOORS · cassette face plane',21,'bold',BLUE,'middle')
d.text(tx+tw/2,1020,'ROOM · mesh plane at rear face in this example',20,'bold',GREEN,'middle')
vdim(ty,ty+td,950,tx+tw,'45 · frame depth',20)
d.lines(25,1070,[
 'Backing 2 mm, front 5 mm outdoors of frame seat; PV thickness remains TBC.',
 'Inset frame seat so PV/hardware stay inside wall; complete assembly depth ≤100 mm.',
 'This section shows the declared 45 mm frame envelope, not an unverified layer gap.',
 'Profile outlines are envelopes; the actual aluminium extrusion section is TBC.'
],19,30)
mounting=d.finish()

from build_solar_mounting_3d import build_3d
views3d=build_3d(Drawing)

style='''<style>
.solar-dpage{font:10pt/1.28 sans-serif;color:#213746;break-before:page;break-inside:avoid}.solar-dpage:first-child{break-before:auto}.solar-dpage h1{font-size:17pt;margin:0 0 3mm}.solar-dpage h2{font-size:11pt;margin:3mm 0 1mm}.solar-dpage p{font-size:9pt;line-height:1.35;margin:2mm 0}.solar-dpage svg{display:block;width:100%;height:auto}.solar-dpage table{border-collapse:collapse;width:100%;font-size:8.2pt;line-height:1.25}.solar-dpage td,.solar-dpage th{border:1px solid #9cabb5;padding:1.4mm;text-align:left}.solar-dpage th{background:#eaf0f4}.solar-dpage tr{break-inside:avoid}.solar-dpage thead{display:table-header-group}.solar-dpage a{color:#0057b8}.solar-dpage .note{padding:2mm;background:#eef4f8;border-left:3px solid #0057b8}.solar-dpage small{font-size:8pt}
</style>'''
sections=[]
sections.append('<section class="solar-dpage"><h1>10 · Six-frame solar layout</h1>'+layout+'<p class="note">Proposal for the installer’s revised quote: retain the six mesh carriers and provide removable solar support, backing and retention. No separate weather-sheet purchase; confirm complete solar/rain assembly fit. Dimensions shown are proportions, not a cutting schedule. Sealing and panel weight require the actual product and shop sections.</p></section>')
sections.append('<section class="solar-dpage"><h1>10b · Solar mounting detail · proposal</h1>'+mounting+'<p class="note"><b>Removal:</b> unplug the isolated PV branch, bring the whole carrier indoors, then release the captive clips by hand on its outdoor face. Lift off the supported solar/rain cassette; the mesh stays fitted. No routine screw removal. The installer must demonstrate a workable sequence and specify the stops, clip security, permanent fixing engagement, handles, seals and plate stiffness. The plate and fillers are intended to form the rain barrier, with seals and drainage; the proposed aluminium material/gauges need prototype proof and an itemized quote. Solar panels alone do not fill the opening.</p></section>')
sections.append('<section class="solar-dpage"><h1>4b · Three-dimensional mounting views</h1>'+views3d+'<p class="note">Mesh-only is the usual state. The supported solar/rain cassette is an occasional attachment. Tool-free catches replace screw-off strips as the proposed routine release. With PV on the outdoor side of the mesh, removal requires bringing the carrier indoors first. A room-side in-place cassette is an alternative only if mesh shading and different sealing/access details are accepted. Ease, weight, latch security and rain performance remain unproved until the shop demonstrates a full-size sample.</p></section>')
sections.append('<section class="solar-dpage"><h1>11 · Solar modules and charge-controller connections</h1>'+array+'<p class="note"><b>Solar OFF:</b> open SW-PV. No solar charging or solar-delivered power; panels stay facing outdoors. Battery-powered loads remain available. Illuminated PV-side wiring stays live. <b>Solar ON:</b> close SW-PV with battery connected and controller configured. One-panel proof uses PV1 only; isolate and cap unused branches. Do not connect USB outputs to the MPPT or use the bundled controllers in this shared-controller circuit. Match a locking outdoor DC connector and polarity to the actual rear interface; do not assume it is MC4.</p></section>')
sections.append('<section class="solar-dpage"><h1>12 · Battery, protection and regulated DC</h1>'+battery+'<p class="note">The battery BMS provides cell protection; the separate LVD handles normal load cutoff. MPPT LOAD terminals are unused in this external-distribution design. A small AGM proof battery is an alternative only with its own verified charge profile, current limit and adequate load capacity. Do not parallel unlike battery chemistries.</p></section>')
rows=[('PV1–PV6 → MPPT','Each raw PV + through its branch fuse to PV+ combiner; each PV − to PV− combiner; both through SW-PV to MPPT PV+/PV−.'),('Battery + → bus','Battery + → F0 close to terminal → SW-BAT → B+ bus. Battery BMS remains part of battery protection.'),('Battery − → bus','Battery − → B− bus; all charging and converter input returns terminate here.'),('MPPT → battery','MPPT BAT+ → FC → B+ bus; MPPT BAT− → B− bus. Charging remains available when LVD disconnects loads.'),('Buses → regulators','B+ → FD → positive-switching LVD → F12 → R12 IN+ and F24 → R24 IN+. Both IN− terminals → B− bus.'),('Regulators → applications','Each regulator OUT+ → branch fuse → user switch → load +. Load − → that regulator OUT−. Size regulators and wires to actual watts and run lengths.'),('PE / surge / housing','PV SPD → protective earth; controller housing earthing and module bonding follow manufacturer instructions and site design. PE is not a mains power feed.'),('Controller setup','EPEVER XTRA4210N G3 BLE reference: 40 A charge, 40 A maximum PV input current, 520 W PV at 12 V; MPPT battery+2 V to 72 V; PV Voc ≤92 V at 25°C and ≤100 V at cold limit. Set lithium voltage/profile explicitly. G3 brochure confirms adjustable charge current; exact minimum setting not established. BLE provides app access.'),('Before connection','Verify raw-output Vmp/Voc/Isc, reverse-current rating, polarity, connector and parallel suitability. Check aggregate Isc, cold Voc and hot Vmp against controller. Fuse values, cable sizes, converter wattages and battery charge limit remain product/load dependent.')]
tr=''.join('<tr><td>'+escape(a)+'</td><td>'+escape(b)+'</td></tr>' for a,b in rows)
sections.append('<section class="solar-dpage"><h1>13 · Loads and point-to-point connection schedule</h1>'+loads+'<table><thead><tr><th style="width:25%">Connection / equipment</th><th>Terminals and purpose</th></tr></thead><tbody>'+tr+'</tbody></table><p><b>Operating sequence:</b> with PV isolated and load switches off, connect battery, configure and verify charging limits, connect the protected load circuit, then PV; disconnect in reverse order. Follow the selected controller manual. Mount indoors with ventilation; the EPEVER reference requires 150 mm clearance above/below.</p><p><b>Sources:</b> <a href="https://ai24shop.com/product/38314">proposed narrow module and variant</a>; <a href="https://www.epever.com/wp-content/uploads/2024/01/XTRA-N-G3-BLE-Manual-EN-V1.8.pdf">EPEVER manual, §§2.3, 2.5 and 6</a>; <a href="https://device.report/m/110fc4019b8cd65709a6ddfc16ad870f82e34c9989fe6204bd343479a8f8461a">EPEVER G3 brochure: current-limiting feature</a>; <a href="https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html">DC wiring reference</a>.</p></section>')
# Embedded sheets use page breaks even after existing content.
fragment=style+'\n'.join(sections)
(P/'six-solar-diagram-pages.html').write_text(fragment)
print('Built embedded SVG diagram pages for the existing balcony specification.')
