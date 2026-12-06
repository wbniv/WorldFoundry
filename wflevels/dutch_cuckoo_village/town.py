"""Model Tulpenkade in metres around the shared clock tower's balcony pivots."""
import math
import random
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'clock_common'), str(HERE.parent/'cuckoo_village')]
from clock_mesh import Mesh
from house_textures import WALLS, ROOFS
import timeline as village


class Town:
    def __init__(self):
        self.models = {}

    def mesh(self, name, at=(0,0,0), visibility=1):
        mesh = Mesh(name)
        self.models[name] = (mesh, at, visibility)
        return mesh


def board(m, x, y, z, w, d, h, color):
    m.box((x-w/2,y-d/2,z), (x+w/2,y+d/2,z+h), color)


def ellipsoid(m, centre, size, color, segments=9, rings=5):
    first = len(m.vertices)
    m.sphere((0,0,0),1,color,segments=segments,rings=rings)
    for i in range(first,len(m.vertices)):
        m.vertices[i]=tuple(centre[j]+v*size[j] for j,v in enumerate(m.vertices[i]))


def spar(m, start, end, width, color):
    """Square timber between arbitrary points, with flat ends."""
    dx,dy,dz=(b-a for a,b in zip(start,end))
    length=math.sqrt(dx*dx+dy*dy+dz*dz)
    normal=math.hypot(dx,dy)
    a=(-dy/normal,dx/normal,0) if normal else (1,0,0)
    b=(dy*a[2]-dz*a[1], dz*a[0]-dx*a[2], dx*a[1]-dy*a[0])
    offsets=[tuple(width*.5*(i*a[k]+j*b[k]/length) for k in range(3)) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
    rings=[[tuple(o[k]+p[k] for k in range(3)) for o in offsets] for p in (start,end)]
    m.face(rings[0][::-1],color)
    m.face(rings[1],color)
    for i in range(4):
        j=(i+1)%4
        m.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]],color)


def roof(m,x,y,z,w,d,h,color,end=None):
    first=len(m.faces)
    m.prism_xz([(x-w/2,z),(x+w/2,z),(x,z+h)], y-d/2,y+d/2,color)
    if end:
        m.colors[first]=m.colors[first+1]=end      # the gable ends are wall, not roof


def pane(m,x,y,z,w,h,color):
    m.quad_y(x-w/2,z,x+w/2,z+h,y,'cream')
    m.quad_y(x-w*.41,z+.045,x+w*.41,z+h-.045,y-.012,color)
    board(m,x,y-.023,z+.045,.026,.018,h-.09,'cream')
    board(m,x,y-.024,z+h*.57,w*.83,.018,.026,'cream')


def house(m,lit,x,y,w,d,h,kind,wall):
    front=y-d/2
    board(m,x,y,.12,w,d,h,wall)
    roof(m,x,y,.12+h,w*1.07,d+.09,w*.46,ROOFS[(kind*3+1)%len(ROOFS)],end=wall)
    # The raised front gables mask the sloping roof, with limestone coping along each step.
    for tier in range(3 if kind%3==0 else 0):
        width=w*(.70-tier*.20)
        board(m,x,front,h+.11+tier*.19,width,.14,.19,wall)
        board(m,x,front-.012,h+.275+tier*.19,width+.045,.17,.045,'stone')
    if kind%3==1:
        # Bell gable: concave shoulders with a rounded crown and pale coping.
        profile=[(-.50,0),(.50,0),(.50,.075),(.35,.13),(.245,.25),(.18,.46),(-.18,.46),(-.245,.25),(-.35,.13),(-.50,.075)]
        poly=[(x+a*w,h+.12+b*w) for a,b in profile]
        m.prism_xz(poly,front-.085,front+.035,wall)
        for p,q in zip(poly[2:],poly[3:]):
            m.beam(p,q,.047,front-.105,front-.055,'stone')
        m.disc_y(x,h+.62*w,.085,front-.11,'cream')
    if h>1.7:
        # Every tall house carries a hoist (Will, 2026-12-02: "all tall buildings in dutch village need winch/hoist"):
        # a loft door under a beam near the top of the gable, a pulley block, and a rope with its hook.
        beam=h+.12+(.40 if kind%3 in (0,1) else .20)
        board(m,x,front-.08,beam-.66,.32,.065,.44,'green')
        spar(m,(x,front-.07,beam),(x,front-.55,beam),.074,'wood')
        spar(m,(x,front-.12,beam-.02),(x,front-.40,beam+.12),.03,'wood')            # the brace under it
        board(m,x,front-.50,beam-.13,.07,.07,.09,'dark')                              # the pulley block
        spar(m,(x,front-.50,beam-.13),(x,front-.50,beam-.62-.18*(kind%3)),.014,'dark')
        hook=beam-.62-.18*(kind%3)
        spar(m,(x,front-.50,hook),(x,front-.47,hook-.05),.02,'dark')
        spar(m,(x,front-.47,hook-.05),(x,front-.52,hook-.08),.02,'dark')
    board(m,x,front-.055,h+.08,w+.06,.09,.055,'slate')
    board(m,x+w*.47,front-.07,.15,.035,.036,h-.016,'slate')
    board(m,x+w*.27,y+d*.18,h+.39,.17,.20,.52,wall)
    board(m,x+w*.27,y+d*.18,h+.88,.21,.24,.065,'stone')
    board(m,x,front-.016,.13,.32,.06,.9,'cream')
    board(m,x,front-.057,.14,.26,.025,.81,'green')
    for off in (-.30,.30):
        for floor in (.48,h*.66):
            xx=x+w*off
            pane(m,xx,front-.04,floor,w*.22,.46,'glass')
            # Inset four luminous panes leave the pale glazing bars visible.
            for col in (-1,1):
                for row in (0,1):
                    lit.quad_y(xx+col*w*.055-w*.034,floor+.07+row*.22,
                               xx+col*w*.055+w*.034,floor+.20+row*.22,front-.068,'glow')
    for side in (-1,1):
        for offset in (-.23,.23):
            board(m,x+side*w*.502,y+offset*d,.72,.035,.29,.56,'cream')
            board(m,x+side*(w*.503+.022),y+offset*d,.77,.02,.23,.45,'glass')
    for off in (-.25,.25):
        board(m,x+w*off,y+d*.501,.66,.30,.05,.5,'glass')


def boat(m,length,width,cargo=False):
    for height,factor in ((.06,.68),(.22,1)):
        pts=[(x*length,y*width,height) for x,y in ((-.5,0),(-.38,-.48),(.35,-.48),(.5,0),(.35,.48),(-.38,.48))]
        ring=[(x*factor,y*factor,z) for x,y,z in pts]
        if height==.06:
            bottom=ring
        else:
            for i in range(6):
                j=(i+1)%6
                m.face([bottom[i],bottom[j],ring[j],ring[i]],'wood')
            m.face(ring,'oak')
    if cargo:
        for i,col in enumerate(('red','cream','yellow')):
            xx=(i-1)*length*.22
            board(m,xx,0,.23,length*.20,width*.70,.16,'wood')
            for k in range(6):
                ellipsoid(m,(xx+(k%3-1)*.12,(k//3-.5)*.19,.46),(.075,.075,.12),col,6,3)


def tree(m,x,y,scale,blossom):
    m.column_z(x,y,.16,.16+1.08*scale,.075*scale,'wood',7)
    for dx,dy,z in ((-.3,.05,1.28),(.28,.05,1.36),(.02,-.18,1.63)):
        ellipsoid(m,(x+dx*scale,y+dy*scale,z*scale),(.46*scale,.42*scale,.43*scale),'pink' if blossom else 'tree',8,4)


# Grow the field toward the front (-Y), keeping the canal edge and mill fixed.
FRONT_ROWS = 8
ROW_PITCH = .38
FIELD_EXTENSION = FRONT_ROWS * ROW_PITCH


def flower_beds(t):
    randomizer=random.Random(913)
    for group in range(4):
        m=t.mesh('TulipBeds'+str(group))
        for row in range(-FRONT_ROWS,5):
            y=-7.0+row*ROW_PITCH
            x0=-10+group*5.2
            board(m,x0+2.15,y,.125,4.7,.30,.04,'mud')
            for plant in range(15):
                x=x0+plant*.31+randomizer.uniform(-.03,.03)
                if group==0 and plant<5 and 0<=row<4:
                    continue
                height=randomizer.uniform(.22,.32)
                m.prism_xz([(x-.13,.18),(x+.015,.18),(x-.08,.18+height*.88)],y-.015,y+.012,'leaf')
                m.prism_xz([(x-.01,.18),(x+.08,.18),(x+.13,.18+height)],y-.01,y+.015,'green')
                # Tulip cup flares from a point to a scalloped rim.
                color=('red','cream','yellow','red')[group]
                ring=[(x+.072*math.cos(i*math.pi/3),y+.072*math.sin(i*math.pi/3),.2+height+.04*(i%2)) for i in range(6)]
                for i in range(6):
                    m.face([(x,y,.15+height),ring[(i+1)%6],ring[i]],color)
                m.face(ring,color)


def mill(t,name,x,y,large):
    base=t.mesh(name+'Body',(x,y,.12))
    if large:
        for k in range(5):
            base.column_z(0,0,k*.51,(k+1)*.51,1.05-.12*k,'dark',12)
        base.column_z(0,0,1.12,1.22,1.12,'white',16)
        for a in range(12):
            angle=a*math.tau/12
            pt=(1.07*math.cos(angle),1.07*math.sin(angle))
            spar(base,(*pt,1.2),(*pt,1.48),.04,'cream')
            end=(1.07*math.cos(angle+math.tau/12),1.07*math.sin(angle+math.tau/12))
            spar(base,(*pt,1.48),(*end,1.48),.04,'cream')
        roof(base,0,0,2.50,1.33,1.32,.52,'slate')
        hub_z,offset,radius=2.43,-.83,1.89
    else:
        for dx in (-.36,.36):
            for dy in (-.31,.31):
                spar(base,(dx,dy,0),(0,0,.85),.105,'oak')
        board(base,0,0,.63,.88,.72,.85,'rose')
        roof(base,0,0,1.47,.97,.85,.36,'slate')
        pane(base,0,-.375,.93,.27,.32,'glass')
        for k in range(5):
            board(base,0,.66-k*.054,.07+k*.13,.30,.075,.035,'oak')
        hub_z,offset,radius=1.41,-.45,1.08
    sails=t.mesh(name+'Sails',(x,y+offset,hub_z+.12))
    for blade in range(4):
        a=blade*math.pi/2
        def point(r,w):
            return (r*math.sin(a)+w*math.cos(a),r*math.cos(a)-w*math.sin(a))
        for w in (0,.14*radius):
            sails.beam(point(radius*.13,w),point(radius,w),.032,-.04,.025,'cream')
        for k in range(4,11):
            sails.beam(point(radius*k/10,0),point(radius*k/10,.14*radius),.026,-.045,.035,'white')
    sails.cylinder_y(0,0,.096,-.10,.06,'gold',10)


def person(m,x,y,z,coat='coat',height=1):
    def egg(dx,dy,dz,a,b,c,col):
        ellipsoid(m,(x+dx*height,y+dy*height,z+dz*height),(a*height,b*height,c*height),col,8,4)
    for dx in (-.075,.075):
        egg(dx,-.035,.075,.072,.11,.074,'oak')
    egg(0,0,.26,.16,.105,.21,coat)
    egg(0,-.012,.50,.104,.09,.12,'skin')
    egg(0,0,.595,.127,.115,.053,'dark')
    for dx in (-.15,.15):
        egg(dx,-.056,.29,.047,.076,.12,coat)
        egg(dx,-.105,.22,.046,.046,.049,'skin')


def clock_tower(t):
    m=t.mesh('Stadhuis')
    board(m,0,.47,.12,3.6,2.54,1.98,'brick')
    roof(m,0,.47,2.09,3.76,2.69,.88,'tile')
    board(m,0,-.10,.16,2.35,1.93,5.06,'stone')
    for z,width in ((1.96,2.56),(2.48,2.68),(3.44,2.48),(4.93,2.46),(5.92,2.53)):
        board(m,0,-.10,z,width,2.03,.095,'cream')
    for x in (-.81,0,.81):
        m.quad_y(x-.31,.23,x+.31,1.42,-1.078,'dark')
        m.disc_y(x,1.42,.31,-1.079,'dark')
        for j in range(5):
            board(m,x+(j-2)*.091,-1.10,.30,.055,.05,.69+j*.115,'brass')
    board(m,0,-1.46,village.FIG_Z0-.13,2.68,.96,.13,'stone')
    for x in village.FIG_X:
        m.quad_y(x-.245,village.FIG_Z0,x+.245,3.19,-1.08,'umber')
        m.disc_y(x,3.19,.245,-1.081,'umber')
    for x in (-1.26,-.59,0,.59,1.26):
        board(m,x,-1.86,village.FIG_Z0,.045,.04,.14,'cream')
    board(m,0,-1.86,village.FIG_Z0+.14,2.60,.045,.035,'brass')
    cx,cy,cz=village.DIAL
    m.disc_y(cx,cz,.60,cy+.011,'cobalt',48)
    m.disc_y(cx,cz,.56,cy+.008,'cream',48)
    for i in range(60):
        a=i*math.tau/60
        direction=(math.sin(a),math.cos(a))
        p=lambda r:(r*direction[0],cz+r*direction[1])
        m.beam(p(.427 if i%5==0 else .51),p(.54),.034 if i%5==0 else .013,cy+.002,cy+.006,'cobalt')
    for name,length,width,y in [('hour_hand',.345,.050,cy-.007),('minute_hand',.475,.030,village.MINUTE_Y)]:
        h=t.mesh(name,(cx,y,cz))
        h.prism_xz([(-width,-.06),(width,-.06),(width*.8,length*.76),(0,length),(-width*.8,length*.76)],-.009,0,'cobalt')
        h.disc_y(0,0,.058,-.012,'brass')
    # Four open arcades form the bell chamber above the solid dial stage.
    for side in range(4):
        s=Mesh('arcade')
        for x in (-1.04,-.35,.35,1.04):
            board(s,x,-.99,5.03,.12,.15,.91,'stone')
        for x in (-.70,0,.70):
            for sign in (-1,1):
                s.beam((x+sign*.30,5.63),(x,5.93),.075,-1.068,-.93,'cream')
            s.beam((x,5.65),(x,5.88),.035,-1.07,-.94,'cream')
            s.column_z(x,-.72,5.39,5.43,.16,'brass',10)
            s.column_z(x,-.72,5.43,5.6,.115,'brass',10)
        a=side*math.pi/2
        for face,c in zip(s.faces,s.colors):
            m.face([(x*math.cos(a)-y*math.sin(a),-.1+x*math.sin(a)+y*math.cos(a),z) for x,y,z in (s.vertices[i] for i in face)],c)
    corners=[(-1.22,-1.18,6.02),(1.22,-1.18,6.02),(1.22,.98,6.02),(-1.22,.98,6.02)]
    for i,p in enumerate(corners):
        m.face([p,corners[(i+1)%4],(0,-.1,7.19)],'slate')
        m.column_z(p[0]*.88,p[1]*.88,5.98,6.27,.082,'cream',6)
    m.column_z(0,-.1,7.14,7.53,.028,'gold',7)
    m.prism_xz([(-.28,7.40),(.24,7.48),(-.17,7.56)],-.13,-.08,'gold')
    for i,(name,x) in enumerate(zip(village.FIG_NAMES,village.FIG_X)):
        f=t.mesh(name,(x,village.FIG_HOME_Y,village.FIG_Z0))
        person(f,0,0,0,('green','rose','coat','umber')[i],.95)
        if i==0:
            board(f,0,-.17,.23,.33,.18,.047,'oak')
            for dx in (-.09,0,.09):
                ellipsoid(f,(dx,-.17,.30),(.045,.045,.05),'gold')
        elif i==1:
            for j,c in enumerate(('cream','red','yellow')):
                dx=.08+j*.075
                spar(f,(.13,-.15,.24),(dx,-.15,.48+j*.043),.018,'leaf')
                ellipsoid(f,(dx,-.15,.50+j*.043),(.052,.048,.068),c,7,3)
        elif i==2:
            board(f,.15,-.13,.24,.027,.027,.45,'oak')
            board(f,.22,-.13,.54,.16,.024,.135,'cobalt')
        else:
            for j in range(3):
                f.cylinder_y(.15,.235,.092-j*.017,-.17-j*.01,-.14,'oak',12)
    bx,by,bz=village.BIRD_REST
    m.quad_y(-.19,bz-.025,.19,bz+.25,-1.13,'dark')
    hatch=t.mesh('Hatch',(-.20,-1.15,bz-.025))
    board(hatch,.19,0,0,.38,.04,.29,'green')
    bird=t.mesh(village.BIRD_NAME,village.BIRD_REST,213)
    ellipsoid(bird,(0,-.03,.07),(.103,.14,.089),'oak')
    ellipsoid(bird,(0,-.13,.16),(.072,.072,.076),'cream')
    spar(bird,(0,-.18,.16),(0,-.26,.15),.045,'gold')


BRIDGE=(-5.9,-4.35,.22)
SPAN=2.65
BERTHS=(-9.45,3.75)
WATER_Y=-3.05


def waterways(t):
    land=t.mesh('Banks')
    board(land,0,1.5-FIELD_EXTENSION/2,-.72,24,19+FIELD_EXTENSION,.58,'wood')
    board(land,0,1.5-FIELD_EXTENSION/2,-.15,23.85,18.85+FIELD_EXTENSION,.15,'water')
    for x,y,w,d,col in [(0,-6.12-FIELD_EXTENSION/2,23.75,3.55+FIELD_EXTENSION,'grass'),(-2.65,4.57,18.45,12.54,'pave'),(10.08,4.57,3.55,12.54,'grass')]:
        board(land,x,y,-.07,w,d,.20,col)
    # The coping and bollards sat centred on the quay edges (y -4.345 and -1.70), half over the water; now they sit on
    # the quay with a 2 cm lip, and the bollards wholly on land.
    for y,inward in ((-4.36,-1),(-1.71,1)):
        edge=-4.345 if inward<0 else -1.70
        for i in range(41):
            x=-11.65+i*.58
            if inward>0 and x+.283>6.575 and x-.283<8.305:
                continue                      # the side canal's mouth: no stones across open water
            board(land,x,edge+inward*.05,.032,.566,.14,.108,'stone')
            if i%4==0:
                land.column_z(x,edge+inward*.08,.04,.42,.06,'oak',8)
    for y in (4.5,9.2):
        # Masonry arch, with a through opening above the canal.
        for i in range(12):
            a,b=i*math.pi/12,(i+1)*math.pi/12
            pts=[(7.43+r*math.cos(v),.1+r*.47*math.sin(v)) for r,v in ((.94,a),(1.18,a),(1.18,b),(.94,b))]
            land.prism_xz(pts,y-.38,y+.38,'brick' if i%2 else 'rose')
        for side in (-1,1):
            for i in range(9):
                x=6.29+i*.28
                z=.16+.5*math.sin(math.pi*i/8)
                board(land,x,y+side*.36,z,.28,.085,.13,'stone')
    x,y,z=BRIDGE
    leaf=t.mesh('BridgeLeaf',BRIDGE)
    arm=t.mesh('BridgeBeam',(x,y,z+1.90))
    chains=t.mesh('BridgeChains',(x,y+SPAN,z))
    for i in range(19):
        board(leaf,0,(i+.5)*SPAN/19,-.055,1.17,SPAN/19-.008,.085,'oak')
    for dx in (-.59,.59):
        board(land,x+dx,y,.13,.13,.17,2.09,'white')
        spar(land,(x+dx,y-.55,.14),(x+dx,y,1.6),.08,'white')
        board(arm,dx,.83,0,.103,3.66,.13,'white')
        spar(chains,(dx,0,.026),(dx,0,1.95),.031,'dark')
        for k in range(5):
            board(leaf,dx,k*SPAN/4,0,.043,.043,.32,'white')
        board(leaf,dx,SPAN/2,.32,.053,SPAN,.038,'white')
    board(arm,0,-.83,-.09,1.40,.31,.30,'green')
    board(land,x,y,2.21,1.42,.16,.10,'white')
    barge=t.mesh('BulbBarge',(BERTHS[0],WATER_Y,0))
    boat(barge,2.05,.65,True)
    wake=t.mesh('Wake',(BERTHS[0],WATER_Y,.035),215)
    for sign in (-1,1):
        for end in (-1,1):
            spar(wake,(end*.65,sign*.30,0),(end*1.17,sign*.48,0),.026,'ripple')
    for i,(xx,yy) in enumerate(((6.7,-1.93),(7.44,5.8))):
        boat(t.mesh('Dinghy'+str(i),(xx,yy,0)),1.22,.48)
    for i in range(6):
        board(land,3.9+(i-2.5)*.23,-4.15,.16,.21,.72,.095,'oak')
    for xx in (3.25,4.55):
        land.column_z(xx,-3.92,0,.44,.078,'oak')
    board(land,4.3,-4.24,.255,.32,.28,.21,'wood')


MARKET=(-.15,5.85)
def stalls(t):
    m=t.mesh('WeighHouse')
    x,y=MARKET
    board(m,x,y+.76,.13,2.63,1.5,2.13,'brick')
    roof(m,x,y+.76,2.24,2.78,1.64,.94,'tile')
    m.quad_y(x-.80,.18,x+.80,1.73,y-.009,'dark')
    for side in (-1,1):
        board(m,x+side*.94,y-.05,.15,.26,.12,1.65,'green')
    for i in range(11):
        board(m,x+(i-5)*.246,y-.50,1.77,.246,1.03,.08,'cream' if i%2 else 'red')
    for xx in (x-1.20,x+1.20):
        board(m,xx,y-.94,.14,.052,.052,1.63,'green')
    y-=.65
    board(m,x-.77,y,.57,.92,.45,.09,'oak')
    for dx in (-1.12,-.44):
        board(m,x+dx,y,.13,.07,.34,.45,'wood')
    for dx,count in ((-1.05,3),(-.76,2)):
        for j in range(count):
            m.column_z(x+dx,y,.66+j*.115,.765+j*.115,.145,'cheese',16)
    person(m,x-.48,y+.24,.14,'green',1.19)
    board(m,x+.36,y,.14,.075,.075,1.26,'wood')
    beam=t.mesh('Balance',(x+.36,y,1.36))
    board(beam,0,0,-.022,.95,.055,.044,'brass')
    for name,dx in [('CheesePan',-.45),('WeightPan',.45)]:
        pan=t.mesh(name,(x+.36+dx,y,.67))
        pan.column_z(0,0,0,.043,.185,'brass',14)
        for px in (-.15,.15):
            spar(pan,(px,0,.035),(0,0,.68),.016,'dark')
        if dx>0:
            pan.column_z(0,0,.046,.17,.075,'dark')
    wheel=t.mesh('WeighedWheel',(x-.39,y,.66))
    wheel.column_z(0,0,0,.113,.147,'cheese',18)
    hand=t.mesh('MerchantHand',(x-.39,y,.73))
    ellipsoid(hand,(0,.13,.005),(.07,.14,.057),'green')
    ellipsoid(hand,(0,.03,0),(.056,.056,.045),'skin')
    for xx,yy in [(2.65,4.75),(-2.8,5.3)]:
        for i in range(7):
            board(m,xx+(i-3)*.21,yy,1.33,.21,.82,.075,'green' if i%2==0 else 'cream')
        for dx in (-.63,.63):
            board(m,xx+dx,yy,.13,.055,.055,1.21,'oak')
        board(m,xx,yy,.64,1.42,.62,.08,'oak')
        for j,c in enumerate(('red','cream','yellow')):
            xx1=xx+(j-1)*.40
            m.column_z(xx1,yy,.72,.94,.12,'glass')
            for k in range(4):
                ellipsoid(m,(xx1+.10*math.cos(k*1.6),yy+.10*math.sin(k*1.6),1.04),(.065,.06,.11),c,6,3)
    board(m,x-2,y-1,.47,.86,.45,.08,'oak')
    for dx in (-.22,.22):
        m.cylinder_y(x-2,.36,.19,y-1+dx-.024,y-1+dx+.024,'wood',14)
    for k in range(2):
        m.column_z(x-2+k*.26,y-1,.56,.68,.15,'cheese',16)



# The coffeeshop is front-row house 3 (the stepped gable beside the bridge landing) with its street dressing added
# around it, so the house mesh and every actor index stay where they were. Plan: docs/plans/2026-12-04-dutch-village-coffeeshop.md
COFFEE_X=-4.30
COFFEE_FRONT=-.22-1.55/2
COFFEE_W=1.95            # widened from 1.38 (Will, 2026-12-05: "a bit wider and look like de dampkring")


def bicycle(m,x,y,heading,frame='black',crate=False,ground=.13):
    """A Dutch town bike (omafiets) standing on its kickstand at (x,y); its front points along `heading` degrees.
    Upright handlebars, a step-through frame, mudguards, a rear rack, and optionally a front crate. 0.46 m wheelbase before the scale."""
    c,s=math.cos(math.radians(heading)),math.sin(math.radians(heading))
    def P(lx,ly,lz):
        return (x+(lx*c-ly*s)*S,y+(lx*s+ly*c)*S,ground+lz*S)       # the paving top is z .13, the courtyard grass .175
    S=1.35                                                              # the village is toy scale: bikes are drawn large
    R=.125
    def sp(p,q,w,col):
        spar(m,p,q,w*S,col)
    for hub in (-.23,.23):                                              # wheels: a ring of 10 spars and a hub
        for k in range(10):
            a0,a1=k*math.tau/10,(k+1)*math.tau/10
            sp(P(hub+R*math.cos(a0),0,.14+R*math.sin(a0)),P(hub+R*math.cos(a1),0,.14+R*math.sin(a1)),.022,'black')
        sp(P(hub,-.012,.14),P(hub,.012,.14),.03,'brass')
        board_pts=[P(hub-.075,0,.14+R+.012),P(hub+.075,0,.14+R+.012)]
        sp(board_pts[0],board_pts[1],.03,frame)                      # the mudguard over the wheel
    sp(P(.23,0,.14),P(.19,0,.32),.016,frame)                         # fork
    sp(P(.19,0,.32),P(.0,0,.17),.020,frame)                          # the low, step-through down tube
    sp(P(.0,0,.17),P(-.06,0,.34),.018,frame)                         # seat tube
    sp(P(.0,0,.17),P(-.23,0,.14),.014,frame)                         # chain stay
    sp(P(-.06,0,.34),P(-.23,0,.14),.012,frame)                       # seat stay
    sp(P(.19,0,.32),P(.165,0,.40),.016,'dark')                       # stem
    sp(P(.165,.085,.40),P(.165,-.085,.40),.014,'dark')               # upright handlebars
    for side in (-1,1):
        sp(P(.165,side*.085,.40),P(.15,side*.095,.375),.018,'dark')  # grips swept back
    sp(P(-.095,0,.355),P(-.01,0,.355),.032,'wood')                   # saddle
    sp(P(-.28,0,.215),P(-.16,0,.215),.05,'dark')                     # rear rack
    sp(P(-.02,.03,.08),P(-.03,.03,.17),.01,'dark')                   # chain guard
    sp(P(-.05,-.025,.0),P(-.04,-.06,.14),.01,'dark')                 # kickstand
    if crate:
        for sx in (-.07,.07):
            for sy in (-.05,.05):
                sp(P(.25+sx*.4,sy,.19),P(.25+sx*.4,sy,.27),.012,'oak')
        sp(P(.19,0,.27),P(.31,0,.27),.1,'oak')                       # the front crate


def ellipse_y(m,cx,cz,rx,rz,y,color,n=28):
    """A flat ellipse in the x-z plane at depth y, facing the street (-y)."""
    m.face([(cx+rx*math.cos(k*math.tau/n),y,cz+rz*math.sin(k*math.tau/n)) for k in range(n)],color)


def arch_y(m,cx,z0,width,z1,y,color,n=10):
    """A round-arched panel facing -y: square-cornered from z0 up to z1, then a half circle on top."""
    r=width/2
    pts=[(cx-r,y,z0),(cx+r,y,z0)]+[(cx+r*math.cos(math.pi*k/n),y,z1+r*math.sin(math.pi*k/n)) for k in range(n+1)]
    m.face(pts,color)


def medallion(m,cx,cz,half,yb,reach=1.25):
    """De Dampkring's panel ornament, from photographs (plan, 2026-12-06): on a niche face at depth yb, a gilt-framed
    blue square with red and orange roses below it, and standing forward of it a silver frame round amber glass with a
    green jewel, from which four sculpted silver arms reach out in 3D, each ending in a gilt boss. Layers step 1 cm."""
    board(m,cx,yb-.01,cz-half*1.06,half*2.12,.01,half*2.12,'gold')
    board(m,cx,yb-.02,cz-half*.94,half*1.88,.01,half*1.88,'stained')
    for dx,r,col in ((-.75,.27,'red'),(.0,.22,'clay'),(.72,.25,'red')):
        m.disc_y(cx+dx*half,cz-half*1.36,r*half,yb-.01,col,10)
    board(m,cx,yb-.035,cz-half*.40,half*.80,.02,half*.80,'silver')
    board(m,cx,yb-.05,cz-half*.29,half*.58,.01,half*.58,'cheese')
    m.disc_y(cx,cz,half*.10,yb-.062,'teal',8)
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        a=(cx+dx*half*.40,yb-.04,cz+dz*half*.40)
        b=(cx+dx*half*reach,yb-.04,cz+dz*half*reach)
        spar(m,a,b,half*.24,'silver')
        mid=(cx+dx*half*(.40+reach)/2,yb-.045,cz+dz*half*(.40+reach)/2)
        ellipsoid(m,mid,(half*(.22 if dx else .15),.016,half*(.15 if dx else .22)),'silver',8,4)
        ellipsoid(m,b,(half*.20,.01,half*.20),'gold',8,4)


def coffeeshop(t):
    m=t.mesh('Coffeeshop')
    x0,fy,w=COFFEE_X,COFFEE_FRONT,COFFEE_W
    L=x0-w/2
    def X(f):
        """A position across the shopfront, as a fraction of its width measured on the photograph."""
        return L+f*w
    # De Dampkring's shopfront, after a photograph (plan, section 2026-12-06): carved Art Nouveau joinery in honey
    # varnish, three tall windows under arched stained glass, a glazed door under an oval sign, a panelled side door,
    # four turned columns with green-glass beads, a slate canopy with a garland. Coplanar layers step forward at least
    # 1 cm: closer layers flickered on the device. The earlier black-and-gold guess was made without a photograph.
    F0=fy-.10                                                            # the shopfront's face
    board(m,x0,fy-.085,.13,w-.02,.03,1.30,'varnish')                   # the joinery's backing, z .13-1.43
    board(m,x0,F0-.015,1.36,w,.03,.05,'varnish')                       # cornice ledge
    # three tall windows over a pale plinth carved with scrolls and an orange roundel
    wins=(X(.083),X(.183),X(.282))
    board(m,X(.1775),F0-.005,.13,.60,.01,.105,'white')                # 0.1 m: a third of the first build's (Will, 2026-12-06)
    prev=None
    for k in range(25):
        px,pz=X(.04)+k*(X(.315)-X(.04))/24,.182+.026*math.sin(k*.9)
        if prev:
            spar(m,(prev[0],F0-.016,prev[1]),(px,F0-.016,pz),.009,'slate')
        prev=(px,pz)
    m.disc_y(X(.1775),.182,.024,F0-.03,'clay',14)
    for wx in wins:
        board(m,wx,F0-.005,.265,.17,.01,.705,'glass')
    for f in (.03,.133,.233,.325):                                       # sash stiles and mullions
        board(m,X(f),F0-.01,.235,.028,.02,.765,'varnish')
    for z in (.235,.97):                                                 # bottom and top rails
        board(m,X(.1775),F0-.01,z,.60,.02,.03,'varnish')
    for wx in wins:                                                      # the arched transoms: a cream niche
        arch_y(m,wx,1.06,.15,1.20,F0-.01,'cream')                       # and the medallion
        medallion(m,wx,1.165,.042,F0-.01,reach=1.3)
    # the glazed entrance door under the oval sign
    dx=X(.513)
    board(m,dx,F0-.005,.13,.33,.01,.84,'varnish')
    board(m,dx,F0-.015,.45,.25,.01,.46,'glass')
    board(m,dx,F0-.015,.17,.25,.01,.23,'oak')
    board(m,dx+.13,F0-.03,.56,.02,.02,.09,'gold')                       # handle
    ellipse_y(m,dx,1.20,.21,.135,F0-.01,'clay')                         # the orange cartouche
    ellipse_y(m,dx,1.215,.165,.095,F0-.02,'cobalt')                     # the dark-blue oval
    for k in range(9):                                                   # its gold script, as lettering bars
        board(m,dx-.12+k*.03,F0-.03,1.19 if k%2 else 1.20,.018,.008,.055 if k%3 else .07,'gold')
    for k in range(9):                                                   # and the small line under it
        board(m,dx-.06+k*.015,F0-.02,1.085,.009,.008,.022,'gold')
    sx=X(.637)                                                           # the narrow side panel with notices
    board(m,sx,F0-.005,.13,.09,.01,.84,'varnish')
    board(m,sx,F0-.015,.48,.065,.01,.38,'glass')
    for zz,col in ((.74,'cream'),(.62,'cream'),(.52,'green')):
        board(m,sx,F0-.025,zz,.045,.01,.07,col)
    # the panelled side door under a square stained panel
    rx=X(.837)
    board(m,rx,F0-.005,.13,.29,.01,.86,'varnish')
    board(m,rx,F0-.015,.62,.09,.01,.17,'glass')
    board(m,rx,F0-.015,.36,.11,.01,.02,'dark')                          # letterbox
    board(m,rx,F0-.015,.16,.21,.01,.16,'oak')
    board(m,rx-.11,F0-.03,.52,.02,.02,.04,'gold')
    # over it, a moulded frame round a round-arched niche with the medallion (not a cross: Will, 2026-12-06, "looks
    # like a swedish flag ... the things coming from the center are silver extensions in 3d")
    board(m,rx,F0-.005,1.05,.27,.01,.29,'varnish')
    arch_y(m,rx,1.07,.21,1.205,F0-.02,'cream')
    medallion(m,rx,1.165,.062,F0-.02,reach=1.25)
    # four turned columns on carved brackets, each with a gilded ring, a green-glass bead and a capital, and a gilded
    # carved pilaster above it in the sign band
    for cx in (X(.34),X(.39),X(.70),X(.957)):
        cy=F0-.045
        board(m,cx,F0-.03,.26,.07,.06,.22,'varnish')
        ellipsoid(m,(cx,F0-.065,.32),(.03,.02,.05),'varnish',8,4)
        m.column_z(cx,cy,.48,.51,.04,'gold',10)
        m.column_z(cx,cy,.51,.97,.022,'varnish',10)
        ellipsoid(m,(cx,cy,.66),(.04,.04,.11),'varnish',10,5)
        ellipsoid(m,(cx,cy,.90),(.034,.034,.032),'teal',10,5)
        m.column_z(cx,cy,.935,.955,.032,'gold',10)
        board(m,cx,F0-.03,.96,.08,.06,.07,'varnish')
        board(m,cx,F0-.015,1.04,.04,.01,.30,'varnish')
        board(m,cx,F0-.025,1.07,.012,.01,.24,'gold')
        for zz in (1.09,1.19,1.29):
            m.disc_y(cx,zz,.018,F0-.04,'gold',10)
    # the slate canopy, its garland and small lights
    left,right=L-.02,x0+w/2+.02
    for i in range(6):
        a0=left+(right-left)*i/6
        b0=left+(right-left)*(i+1)/6
        top=[(a0,F0,1.46),(b0,F0,1.46),(b0,F0-.10,1.42),(a0,F0-.10,1.42)]     # shallow, as in the photo: a
        m.face(top,'slate')                                                    # deeper one hid the transoms
        m.face(top[::-1],'slate')                                              # from the Journey's height
    board(m,x0,F0-.10,1.39,right-left,.02,.035,'slate')
    board(m,x0,F0-.03,1.455,w-.06,.05,.05,'leaf')
    for k in range(13):
        ellipsoid(m,(L+.08+k*(w-.16)/12,F0-.06,1.475),(.014,.014,.014),'yellow',6,3)
    def leaf(lx,lz,R,y,disc='cream'):
        """A seven-finger leaf (each finger a thin triangle), optionally on a disc: a leaf, not a blob."""
        if disc:
            m.disc_y(lx,lz,R*1.22,y+.023,disc,24)
        for ang,length in ((90,1.0),(62,.86),(118,.86),(36,.62),(144,.62),(14,.38),(166,.38)):
            a=math.radians(ang)
            ux,uz=math.cos(a),math.sin(a)
            px,pz=-uz,ux
            base=.10*R
            m.prism_xz([(lx+ux*.12*R+px*base,lz+uz*.12*R+pz*base),(lx+ux*.12*R-px*base,lz+uz*.12*R-pz*base),
                        (lx+ux*R*length,lz+uz*R*length)],y,y+.02,'leaf')
    # The projecting sign, like the real one: red, a yellow border and a yellow oval; the leaf sits on the oval where the
    # real sign has its name (Will asked for a leaf sign, 2026-12-04). It hangs from an arm off the landing-side wall,
    # facing the approach from the bridge and the canal.
    ax=L
    spar(m,(ax,fy-.06,1.80),(ax-.34,fy-.06,1.80),.025,'dark')
    for ddx in (-.10,-.30):
        spar(m,(ax+ddx,fy-.06,1.80),(ax+ddx,fy-.06,1.68),.008,'dark')
    sgx,sgz=ax-.19,1.57
    board(m,sgx,fy-.06,sgz-.11,.32,.02,.22,'red')
    for bz in (sgz-.10,sgz+.088):
        board(m,sgx,fy-.075,bz,.30,.01,.012,'yellow')
    for bx in (sgx-.145,sgx+.145):
        board(m,bx,fy-.075,sgz-.10,.012,.01,.20,'yellow')
    ellipse_y(m,sgx,sgz,.10,.075,fy-.08,'yellow')
    leaf(sgx,sgz,.06,fy-.11,disc=None)
    # No terrace: De Dampkring has no tables outside (Will, 2026-12-06: "need to smoke inside"); the tables, the cup and
    # its steam are gone.
    # Menu board: a dark A-frame with chalk lines, on the pavement clear of the shopfront.
    mx,my=x0+w*.40,fy-.36
    board(m,mx,my,.14,.20,.025,.30,'dark')
    for k in range(4):
        board(m,mx,my-.014,.18+k*.065,.15-.03*(k%2),.006,.014,'cream')
    for dx in (-.08,.08):
        spar(m,(mx+dx,my+.01,.14),(mx+dx*1.4,my+.12,.14),.015,'wood')
    # Parked bicycles: two on the landing side of the coffeeshop, one on the quay past the fry shop's queue, one by the courtyard pump,
    # and a pair in front of the weigh house (Will, 2026-12-04: "there should be more bicycles, dutch style ofc").
    bikes=t.mesh('Bicycles')
    # Dutch bikes are brown or black (Will, 2026-12-05: "generally, bikes are brown or black").
    for bx,by,hd,col,cr in ((x0-w/2-.13,-.62,90,'black',True),(x0-w/2-.13,-.05,270,'wood',False),
                            (4.50,-1.39,180,'oak',True),(-8.25,2.10,0,'black',False),
                            (-7.30,3.45,45,'wood',True),(-1.05,4.30,0,'black',False),(1.05,4.38,180,'oak',True)):
        bicycle(bikes,bx,by,hd,col,cr,.175 if (bx,by)==(-7.30,3.45) else .13)


def dampkring_house(m,lit,w,d,wall):
    """The coffeeshop's house above the shopfront, after the photographs (plan 2026-12-06): plain brick, two upper
    floors of four tall white sash windows in two pairs, pale blinds drawn most of the way down behind the glass, a
    flat stone cornice, no gable and no hoist. Photos show only the first floor: the second is assumed to match it.
    Local coordinates, centred on the house, front at -d/2, as house() writes them."""
    front=-d/2
    top=2.90
    board(m,0,0,.12,w,d,top-.12,wall)
    board(m,0,0,top-.01,w-.02,d-.02,.03,'slate')                         # the flat roof
    board(m,0,front-.035,top-.10,w+.06,.10,.08,'stone')                 # cornice
    board(m,0,front-.02,top-.13,w+.02,.06,.03,'stone')
    board(m,-w*.49,front-.02,.15,.035,.036,top-.30,'slate')             # downpipe at the left, as in the photo
    for z0,h in ((1.58,.50),(2.22,.46)):                                # two upper floors
        board(m,0,front-.02,z0-.05,w*.98,.04,.035,'stone')              # a stone sill course
        for f in (.14,.38,.62,.86):
            x=(f-.5)*w
            pane(m,x,front-.04,z0,.30,h,'glass')
            m.quad_y(x-.30*.41,z0+h*.30,x+.30*.41,z0+h-.045,front-.06,'white')   # the pale blind, most of the way down
            m.quad_y(x-.30*.41,z0+h*.26,x+.30*.41,z0+h*.30,front-.065,'stone')  # its bottom rail
            for col in (-1,1):                                           # night: the blinds glow warm
                lit.quad_y(x+col*.30*.205-.30*.17,z0+h*.30,x+col*.30*.205+.30*.17,z0+h-.06,front-.075,'glow')

def coffeeshop_glow(lit):
    """Warm light in the shop windows and door glass at night, on the coffeeshop house's lit-window stagger; the
    shopfront covers the house's own ground-floor panes and their glow."""
    x0,fy,w=COFFEE_X,COFFEE_FRONT,COFFEE_W
    L=x0-w/2
    y=fy-.10-.03
    for f in (.083,.183,.282):
        lit.quad_y(L+f*w-.071,.28,L+f*w+.071,.95,y,'glow')
    d=L+.513*w
    lit.quad_y(d-.115,.46,d+.115,.90,y,'glow')
    for f,half,yb in ((.083,.042,fy-.11),(.183,.042,fy-.11),(.282,.042,fy-.11),(.837,.062,fy-.12)):
        cx=L+f*w                                                         # the medallions' amber glass
        lit.quad_y(cx-half*.29,1.165-half*.29,cx+half*.29,1.165+half*.29,yb-.058,'glow')


VLEMINCKX_X=2.49         # the fry shop is front-row house 5, across the town hall from De Dampkring (Will, 2026-12-06: "move it
                         # to the front row! fries are soooo important!!!"); the canal in front leaves the camera a clear run
FRIET_OPEN=660            # Vleminckx opens 11:00 every day (vleminckxdesausmeester.nl, 2026-12-06), in minutes of the day
FRIET_CLOSE=(1140,1200)   # and closes 19:00, or 20:00 on Thursdays
FRY_QUEUE_VIS=225         # the queue's visibility mailbox
FRY_OPENING=.95           # the serving window's width; each door leaf is half of it


def vleminckx_house(m,lit,w,d,wall):
    """The fry shop, after Vlaams Friteshuis Vleminckx in Amsterdam (photographs, plan 2026-12-06): a ground-floor shop
    in a narrow brick house. Cream front under a burgundy awning with a scalloped edge, a cream sign lettered in dark
    red, a wide serving window with a stainless counter onto a white-tiled interior (fryers, a menu board, a server in
    white); the ground floor is an open shell so the interior shows. Brick above with two white windows and a flat
    cornice. Local coordinates, centred on the house, front at -d/2, as house() writes them; the doors and the queue
    are their own meshes (vleminckx())."""
    front=-d/2
    inner=front+.90                                                       # the shop's back wall
    top=2.40
    board(m,0,(inner+d/2)/2,.12,w,d/2-inner,top-.12,wall)                 # the house behind the shop, full height
    board(m,0,(front+inner)/2,1.45,w,inner-front,top-1.45,wall)           # and over it
    jw=(w-FRY_OPENING)/2
    for side in (-1,1):
        board(m,side*(w/2-.03),(front+inner)/2,.12,.06,inner-front,1.33,'white')
        board(m,side*(w/2-jw/2),front+.025,.48,jw,.05,.52,'white')
    board(m,0,front+.025,.12,w,.05,.36,'white')                           # below the counter
    board(m,0,front+.025,1.0,w,.05,.45,'white')                           # over the window
    board(m,0,inner-.006,.12,w-.12,.012,1.33,'white')                     # the tiled back wall
    board(m,0,(front+inner)/2,.12,w-.12,inner-front-.05,.01,'stone')      # floor
    for dx in (-.30,.30):                                                 # fryers
        board(m,dx,inner-.12,.13,.30,.18,.62,'silver')
    board(m,0,inner-.017,.84,.72,.01,.34,'cream')                         # the menu board
    for k in range(5):
        for side in (-1,1):
            board(m,side*.18,inner-.027,.92+k*.05,.28,.008,.012,'dark')
    person(m,-.08,front+.42,.14,'white',1.15)                             # the server
    board(m,0,front-.045,.48,FRY_OPENING+.06,.14,.03,'silver')            # the counter
    # the cream sign over the window, lettered in dark red: HOMEMADE FRIES / ANNO 1887 / VLEMINCKX / SAUSMEESTERS /
    # VEGETARIAN / PRICE NOT INCLUDES SAUS, as lettering bars
    board(m,0,front-.01,1.03,FRY_OPENING+.04,.02,.27,'white')
    for z,count,bw,bh in ((1.255,12,.022,.016),(1.232,7,.014,.010),(1.16,9,.05,.055),(1.118,11,.02,.016),
                          (1.090,9,.02,.014),(1.062,16,.015,.010)):
        pitch=bw*1.45
        for k in range(count):
            board(m,-(count-1)*pitch/2+k*pitch,front-.025,z,bw,.01,bh,'maroon')
    # the burgundy awning above it, sloping out, with a scalloped edge and a white trim line
    left,right=-w/2-.02,w/2+.02
    for i in range(6):
        a0=left+(right-left)*i/6
        b0=left+(right-left)*(i+1)/6
        top_=[(a0,front-.01,1.43),(b0,front-.01,1.43),(b0,front-.40,1.32),(a0,front-.40,1.32)]
        m.face(top_,'maroon')
        m.face(top_[::-1],'maroon')
    board(m,0,front-.41,1.31,right-left,.012,.02,'white')
    for k in range(9):
        ellipse_y(m,left+(k+.5)*(right-left)/9,1.31,(right-left)/18,.05,front-.42,'maroon',16)
    # brick above: two white windows, lit at night, a stone sill, a flat cornice and roof
    board(m,0,front-.02,1.53,w*.96,.04,.035,'stone')
    for xx in (-w*.25,w*.25):
        pane(m,xx,front-.04,1.62,.34,.50,'glass')
        for col in (-1,1):
            lit.quad_y(xx+col*.34*.205-.34*.17,1.67,xx+col*.34*.205+.34*.17,2.07,front-.07,'glow')
    board(m,0,front-.035,top-.10,w+.04,.10,.08,'stone')
    board(m,0,0,top-.01,w-.02,d-.02,.03,'slate')


def vleminckx(t):
    """The fry shop's doors and queue, in world coordinates. The two black glazed doors are their own meshes, hinged
    at the serving window's edges and built shut across it; the director swings them open at 11:00 and shut at closing
    (fry-hours in director.py). The queue lines up along the quay beside the right-hand door, shown only while open."""
    x,fy=VLEMINCKX_X,-.22-1.55/2
    half=FRY_OPENING/2
    for name,side in (('FryDoorL',-1),('FryDoorR',1)):
        d=t.mesh(name,(x+side*half,fy,0))
        cx=-side*half/2                                                   # the leaf runs from the hinge to the middle
        board(d,cx,-.02,.13,half,.03,.87,'black')
        board(d,cx,-.02,.55,half*.72,.05,.36,'glass')
        if side<0:                                                        # the upright sign, on the street face:
            board(d,.27,-.045,.52,.15,.01,.44,'white')                    # VLAAMS / FRITES / HUIS / SINDS 1957
            for row,(count,bh) in enumerate(((6,.03),(6,.03),(4,.03),(9,.016))):
                for k in range(count):
                    board(d,.27-(count-1)*.0105+k*.021,-.055,.88-row*.095,.013,.008,bh,'black')
    q=t.mesh('FryQueue',visibility=FRY_QUEUE_VIS)
    person(q,x+half+.20,fy-.46,.14,'coat')
    person(q,x+half+.55,fy-.47,.14,'green')
    person(q,x+half+.95,fy-.48,.14,'cobalt')
    cx,cy=x+half+1.05,fy-.58                                              # the paper cone, red and white, with chips
    for k in range(4):
        q.column_z(cx,cy,.36+k*.025,.36+(k+1)*.025,.012+.008*k,'white' if k%2 else 'red',8)
    for dx in (-.012,0,.012):
        spar(q,(cx+dx,cy,.44),(cx+dx*1.6,cy+.005,.49),.008,'cheese')


# Each flight starts above the weathervane and ends inside the plinth.
RAIN_GROUPS = 24
RAIN_CELL = 230
RAIN_TOP = 9.0
RAIN_TRAVEL = 9.6
RAIN_WIND = .115
RING_FRAMES = 8


def add_rain(t):
    rng = random.Random(1119)
    for group in range(RAIN_GROUPS):
        mesh = t.mesh(f'RainFlight{group:02}', visibility=RAIN_CELL+group)
        # Jittered positions distribute every batch across the whole town.
        for row in range(8):
            for col in range(10):
                x = -11.8 + (col+rng.random())*2.24
                y = -7.8 - FIELD_EXTENSION + (row+rng.random())*(18.48+FIELD_EXTENSION)/8
                z = rng.uniform(0, .23)
                length = rng.uniform(.16, .29)
                width = rng.uniform(.012, .023)
                tail = (x-length*RAIN_WIND, y, z+length)
                for dx,dy in ((width/2,0), (0,width/2)):
                    mesh.face([(x-dx,y-dy,z), (x+dx,y+dy,z), tail], 'rain')


def build():
    t=Town()
    waterways(t)
    clock_tower(t)
    flower_beds(t)
    mill(t,'PostMill',-10.03,-6.03,False)
    # The polder mill's gallery (radius 1.12 m) reached y 2.70 and the back-row house at x 9.8 starts at y 2.525, so the
    # mill ran 0.17 m into it (Will, 2026-12-04: "windmill directly in front of the house, perhaps even touching it"),
    # and at y 1.13 it was still only 0.27 m clear ("still seems rather close ... when you have space in front of it").
    # The free strip runs from the quay edge (y -1.70) to the house front (2.525): centred at y 0.45 the gallery is
    # 0.96 m from the house and 1.03 m from the quay edge.
    mill(t,'PolderMill',10.0,0.45,True)
    stalls(t)
    coffeeshop(t)
    vleminckx(t)
    lights=[t.mesh('LitWindows'+str(i),visibility=200+i) for i in range(8)]
    rows=[(-.22,[-10.7,-8.85,-7.0,COFFEE_X,-2.42,VLEMINCKX_X,4.29]),
          (3.30,[-10.7,-8.92,-4.68,4.98,9.8]),(6.14,[-10.7,-8.92,-4.68,4.98,9.8]),
          # The tenth back-row house sat at 5.9; at 1.64 m wide it stood 0.15 m in the side canal (Will, 2026-12-02:
          # "some objects extend into the water"). At 5.74 its wall stops at the canal edge; only its eave, 2 m up, overhangs.
          (9.28,[-10.7,-8.8,-6.96,-5.11,-3.27,-1.43,.41,2.25,4.09,5.74,9.85])]
    count=0
    for row,xx in rows:
        for x in xx:
            m=t.mesh('Gable%02d'%count,(x,row,0))
            # Lit panes share a visibility actor per stagger; convert their local vertices to world space.
            lit=lights[count%len(lights)]
            offset=len(lit.vertices)
            coffee=(row==-.22 and x==COFFEE_X)      # house 3 is the coffeeshop: wider, in red-brown brick like De Dampkring's
            if coffee:                              # De Dampkring's own house: two upper floors, flat cornice, no hoist
                dampkring_house(m,lit,COFFEE_W,1.55,'w_red')
            elif row==-.22 and x==VLEMINCKX_X:      # the fry shop's house
                vleminckx_house(m,lit,1.38+.13*(count%3),1.55,WALLS[(count*5)%len(WALLS)])
            else:
                house(m,lit,0,0,1.38+.13*(count%3),1.55,1.50+.27*(count%4),count,WALLS[(count*5)%len(WALLS)])
            for i in range(offset,len(lit.vertices)):
                a,b,c=lit.vertices[i]
                lit.vertices[i]=(a+x,b+row,c)
            if coffee:
                coffee_lit=lit
            count+=1
    coffeeshop_glow(coffee_lit)
    m=t.mesh('Courtyard')
    board(m,-6.85,4.7,.135,2.35,2.9,.04,'grass')
    for x,y in ((-7.64,5.5),(-5.98,5.45),(-8.3,2),(-10.9,7.5),(3.28,7.5),(9.9,8.01)):
        tree(m,x,y,.91,y>5)
    for xx in (-7.76,-5.93):
        board(m,xx,4.54,.35,.36,.84,.08,'oak')
        board(m,xx+.14,4.54,.42,.065,.84,.30,'green')
    m.column_z(-6.81,3.69,.13,.88,.10,'dark')
    spar(m,(-6.81,3.69,.83),(-6.50,3.69,.55),.05,'dark')
    # The shed's right-hand legs stood at x 6.6, in the side canal (it starts at 6.575; Will, 2026-12-02); at 5.9 they
    # stand on the quay, and only the rails run down into the main canal.
    yard=t.mesh('Slipway')
    for dx in (-.61,.61):
        for dy in (-.57,.57):
            board(yard,5.9+dx,.04+dy,.14,.09,.09,1.18,'oak')
        spar(yard,(5.9+dx,-1.89,.04),(5.9+dx,.75,.47),.075,'wood')
    roof(yard,5.9,.04,1.33,1.57,1.47,.54,'tile')
    boat(t.mesh('YardHull',(5.9,.04,.42)),1.45,.53)
    for xx,yy in ((5.7,3.31),(9.11,6.12),(4.44,-.99)):
        spar(yard,(xx,yy,.14),(xx,yy,2.24),.09,'wood')
        spar(yard,(xx,yy,2.21),(xx-.52,yy,2.21),.075,'wood')
        spar(yard,(xx-.49,yy,2.20),(xx-.49,yy,1.74),.017,'dark')
        board(yard,xx-.3,yy-.25,.14,.34,.39,.32,'oak')
    # The east quay lamp post stood at x 2.15, where the fry shop's left door now swings out; it moves beside the town hall.
    for xx,yy in ((-2.9,-1.38),(1.32,-1.37),(-7.58,2.25),(2.85,3.7)):
        yard.column_z(xx,yy,.14,1.1,.041,'dark')
        board(yard,xx,yy,1.10,.14,.14,.18,'cream')
        person(yard,xx+.24,yy,.14,'coat')
    rng=random.Random(592)
    water=t.mesh('WaterGlints')
    rings=[t.mesh('RainRings'+str(frame),visibility=217+frame) for frame in range(RING_FRAMES)]
    reflections=[t.mesh('Lamplight'+str(i),visibility=200+i) for i in range(8)]
    for i in range(8):
        x=-9.85+i*2.76
        for j in range(5):
            board(reflections[i],x+.11*math.sin(j*2.3),-1.92-j*.15,.045,.26-.024*j,.034,.002,'glow')
    for i in range(64):
        xx=rng.uniform(-11.45,11.45)
        yy=rng.uniform(-4.19,-1.88)
        board(water,xx,yy,.03,.20+rng.random()*.36,.028,.005,'ripple')   # 3 cm up: a centimetre over the water flickered on the device (Lantern Bridge)
    # Each impact grows about a fixed point, then rests before the next drop.
    for i in range(120):
        if i < 88:
            x,y = rng.uniform(-11.6,11.6), rng.uniform(-4.17,-1.89)
        else:
            x,y = rng.uniform(6.81,8.13), rng.uniform(-1.4,10.55)
        phase = rng.randrange(RING_FRAMES)
        extent = rng.uniform(.085,.16)
        for age in range(5):
            radius = extent*(age+1)/5
            inner = radius - .012
            mesh = rings[(phase+age)%RING_FRAMES]
            for j in range(8):
                a,b = j*math.tau/8, (j+1)*math.tau/8
                mesh.face([(x+r*math.cos(angle),y+r*math.sin(angle),.04)
                           for r,angle in ((inner,a),(radius,a),(radius,b),(inner,b))], 'ripple')
    drip=t.mesh('Runoff',(-4.01,2.49,0),216)
    for i in range(6):
        ellipsoid(drip,(0,0,.26+i*.21),(.027,.028,.058),'rain',6,3)
    return t
