"""Build a standalone Signal Cathedral from prelit, faceted geometry."""
import sys
from math import cos, sin, pi, tau
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "crabs"))
from generate import actor, Mesh, place, export_scene_to_lev, wf_blender
from model import rgb

sky, mint, coral, gold = "60ceff", "50ffcf", "ff6249", "ffd177"
ivory, brass, ink = "fff2cd", "b58b5e", "101530"
inputs = [(-8,10,5), (-6,10,10), (-2.8,10,14), (2.8,10,14), (6,10,10), (8,10,5)]
hidden = [(-9,28,8),(-7,28,13),(-4,28,16),(0,28,18),(4,28,16),(7,28,13),(9,28,8),(0,28,4)]
outputs = [(0,46,16),(-5.5,46,9),(5.5,46,4.5)]
# The walls: one pitch range a bay, bass by the rose window. Homeboard sends ten left, then ten right.
ranges = ["4f8dff","3fb9ff","45dff0","62efc4","a5b8ff","c393ff","f08fd0","ff8f8f","ffb35c","ffe9a8"]
sill, height, half = 1.6, 13.8, 2.3


class Solid(Mesh):
    """Round shapes without the faces no viewer can see. The camera only looks down the hall, from these places."""
    eyes = [(x,y,z) for x in (-1.6,0,1.6) for y in (-15,-8,-2,4,10,16,23) for z in (8.8,11.6)]

    def seen(self, first, centre):
        """Keep the faces added since `first` that turn towards some eye. `centre` gives a point inside the solid."""
        kept=[]
        for f in self.faces[first:]:
            p=[self.points[i] for i in f]
            normal=[sum((p[i][(k+1)%3]-p[i-1][(k+1)%3])*(p[i][(k+2)%3]+p[i-1][(k+2)%3]) for i in range(len(p))) for k in range(3)]
            mid=[sum(v[k] for v in p)/len(p) for k in range(3)]
            inside=centre(mid)
            out=1 if sum(n*(a-b) for n,a,b in zip(normal,mid,inside))>=0 else -1
            if any(out*sum(n*(e-a) for n,e,a in zip(normal,eye,mid))>0 for eye in self.eyes):
                kept.append(f)
        self.faces[first:]=kept

    def rod(self, a, b, r, t, c, n=6, caps=True):
        first=len(self.faces)
        super().rod(a,b,r,t,c,n)
        if not caps:
            del self.faces[-2:]
        axis=[v-u for u,v in zip(a,b)]
        size=sum(v*v for v in axis)
        def centre(mid):
            f=min(.9,max(.1,sum((m-u)*v for m,u,v in zip(mid,a,axis))/size))
            return [u+f*v for u,v in zip(a,axis)]
        self.seen(first,centre)

    def ball(self, p, r, c, n=9, m=5):
        first=len(self.faces)
        super().ball(p,r,c,n,m)
        self.seen(first,lambda mid:p)


def face(m, points, color):
    m.faces.append(tuple(m.vertex(p, rgb(color)) for p in points))


def radial(p, r, a):
    return p[0]+r*cos(a), p[1], p[2]+r*sin(a)


def ring(m, p, radius, width, color, steps=64, dash=False):
    for i in range(steps):
        if dash and i%2:
            continue
        a,b = i*tau/steps,(i+1)*tau/steps
        face(m,[radial(p,radius+d,t) for d,t in ((0,a),(0,b),(width,b),(width,a))],color)


def rose():
    m = Solid()
    p = (0,57,10)
    for r in (1.7,2.1,5.2,6.5,7.4,7.8):
        ring(m,p,r,.085,brass,96)
    for i in range(24):
        a=i*tau/24
        for r,R,col in [(0,1.6,"8d5378"),(2.2,6.2,("463878","264785","734976")[i%3]),(6.25,7.3,"be6f61")]:
            pts=[radial(p,r,a),radial(p,(r+R)/2,a+.12),radial(p,R,a),radial(p,(r+R)/2,a-.12)]
            face(m,pts,col)
            for q,u in zip(pts,pts[1:]+pts[:1]):
                m.rod(q,u,.035,.035,brass,4,caps=False)
        m.ball(radial(p,7.58,a),(.1,)*3,gold,6,3)
    place("Rose",m)


def window(m, side, y):
    """Dark glass level with the columns' inner faces, and the leading that stays in front of the light."""
    slope,width=1.5,.17
    for k in range(-6,11):
        for d in (-1,1):
            z=k*1.3+(6.9 if d<0 else 0)
            # the part of z + d*slope*(a+half) that lies on the glass
            ends=sorted((v-z)*d/slope for v in (0,height-width))
            a,b=max(ends[0],0),min(ends[1],2*half)
            if b-a>.05:
                pts=[(a,0),(b,0),(b,width),(a,width)]
                face(m,[(side*10.98,y-half+u,sill+z+d*slope*u+v) for u,v in pts],"070b1a")
    # Nearest first here and in hall(): what is already covered costs the TV nothing.
    face(m,[(side*11.1,y+a,z) for a,z in ((-half,sill),(half,sill),(half,sill+height),(-half,sill+height))],"0d1630")


def meters():
    """A bar and a peak line for each range on each wall. The Director stretches one and lifts the other."""
    cues=[]
    for k in range(20):
        side,i=(-1 if k<10 else 1),k%10
        y=57-6*i
        bar,line=Mesh(),Mesh()
        face(bar,[(0,-half,0),(0,half,0),(0,half,height),(0,-half,height)],ranges[i])
        face(line,[(0,-half,0),(0,half,0),(0,half,.24),(0,-half,.24)],"fff6df")
        found=[]
        for name,mesh,x,z in (("Bar%02d"%k,bar,11.04,sill),("Peak%02d"%k,line,10.94,-5)):
            obj=place(name,mesh,(side*x,y,z))
            actors=[o for o in bpy.context.scene.objects if o.get("wf_schema_path")]
            found.append(actors.index(obj)+1)
        cues.append("%d %d %d meter"%(k,*found))
    return cues


def hall():
    for n,y in enumerate(range(-12,61,6)):
        m=Solid()
        for side in (-1,1):
            x=side*11.45
            m.rod((x,y,0),(x,y,12),.48,.38,"3b3658",10)
            for z in (.4,.77,11.5,12):
                m.rod((x,y,z),(x,y,z+.15),.65,.66,brass,10)
            m.ball((side*10.95,y,2.7),(.18,.24,.41),gold)
            for i in range(14):
                def rib(j,d):
                    a=j*pi/28
                    return side*(11.45+d)*cos(a),y,12+11.3*sin(a)
                m.rod(rib(i,0),rib(i+1,0),.27,.27,"504567",6,caps=False)
                m.rod(rib(i,-.35),rib(i+1,-.35),.043,.043,gold,4,caps=False)
            window(m,side,y-3)
            x=12*side
            face(m,[(x,y-6,0),(x,y,0),(x,y,25),(x,y-6,25)],ink)
        place("Arch%02d"%n,m)
    m=Mesh()
    for i in range(-6,6):
        for j in range(-3,10):
            x,y=i*2,j*6
            face(m,[(x,y,0),(x+2,y,0),(x+2,y+6,0),(x,y+6,0)],
                 ("10182f","14213b")[(i+j)%2])
    for i in range(-6,7):
        x=i*2
        face(m,[(x,-18,.015),(x+.035,-18,.015),(x+.035,60,.015),(x,60,.015)],
             brass if abs(i)==2 else "394660")
    face(m,[(-13,60,0),(13,60,0),(13,60,26),(-13,60,26)],"1a1b40")
    face(m,[(-13,-18,25),(13,-18,25),(13,60,25),(-13,60,25)],"0a1026")
    place("Marble",m)


def glazing():
    """Independent low/high thresholds light the floor beside every bay."""
    for j in range(8):
        for tier in range(2):
            m=Mesh()
            color=("4778bd", "59c6e4", "83ded4", "88abdf",
                   "ac86d2", "e29099", "efb573", "ffe1a5")[j]
            for y in range(0,61,6):
                for side in (-1,1):
                    x=side*(3.2+j*.72)
                    w=.09+.13*tier
                    face(m,[(x+a,y-3+b,.04+tier*.02) for a,b in
                            [(0,-2),(-w,0),(0,2),(w,0)]],color)
            box=500+j+8*tier
            place("Pane%d"%box,m,**{"Visibility Mailbox":box})


def network():
    motion = []
    def moving(name, mesh, pos, box, cue):
        obj = place(name,mesh,pos,**{"Visibility Mailbox":box})
        actors = [o for o in bpy.context.scene.objects if o.get("wf_schema_path")]
        motion.append(f"{cue} {actors.index(obj)+1}")

    m=Mesh()
    for sources,ends in ((inputs,hidden),(hidden,outputs[:1])):
        for p in sources:
            for q in ends:
                def strand(k):
                    f=k/10
                    return tuple(a+(b-a)*f-(2.4*sin(pi*f) if j==2 else 0)
                                 for j,(a,b) in enumerate(zip(p,q)))
                for i in range(10):
                    a,b=strand(i),strand(i+1)
                    face(m,[a,b,(b[0],b[1],b[2]+.034),(a[0],a[1],a[2]+.034)],"5982a7")
    place("Wires",m)
    for j,p in enumerate(inputs+hidden+outputs):
        m=Solid()
        radius=.52 if j<6 else .72 if j<14 else 1.05
        for d in (1.2,1.47):
            ring(m,p,radius*d,.039,sky if j<6 else gold,36)
        for k in range(12):
            m.ball(radial(p,radius*1.33,tau*k/12),(.054,)*3,ivory,5,3)
        m.rod(p,(p[0],p[1],23),.015,.015,brass,3)
        m.ball(p,(radius*.52,)*3,"364779")
        place("Pendant%02d"%j,m)
        for color,box in ([(sky,258+j)] if j<6 else
                         [(mint,265+j-6),(coral,273+j-6)] if j<14 else
                         [(sky,281)] if j==14 else [(gold,264)] if j==15 else [(coral,282)]):
            m=Mesh() if j<6 else Solid()    # the first six move
            m.ball(p,(radius,)*3,color,12,7)
            m.ball((p[0],p[1]-radius*.92,p[2]),(.24*radius,)*3,ivory)
            if j<6:
                m.points=[tuple(v-a for v,a in zip(q,p)) for q in m.points]
                moving("Core%d"%box,m,p,box,f"{p[0]} {p[2]} {j}")
                motion[-1]+=" voice"
            else:
                place("Core%d"%box,m,**{"Visibility Mailbox":box})
    for j,(x,_,z) in enumerate(hidden):
        m=Mesh()
        color=(coral, gold, ivory, mint, sky, mint, gold, coral)[j]
        ring(m,(0,0,0),.52,.15,color,32)
        m.ball((0,0,0),(.26,)*3,color)
        moving("Resonator%d"%j,m,(x,27,z),1,f"{x} {z} {j}")
        motion[-1]+=" lamp"
    for i in range(6):
        for offset,col in ((240,sky),(246,coral),(252,mint)):
            m=Mesh()
            ring(m,(0,50+(offset-240)*.06,10),4.3+i*1.01,.19 if offset==240 else .35,col,96,offset==240)
            place("Halo%d"%(offset+i),m,**{"Visibility Mailbox":offset+i})
    m=Mesh()
    m.ball((0,51,10),(1.68,.5,1.68),gold,24,12)
    ring(m,(0,51,10),9.55,.13,gold,96)
    place("Strike",m,**{"Visibility Mailbox":264})
    return motion


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    actor("Level","levelobj")
    actor("Room","room",bounds=(-30,-28,-10,30,75,40))
    director=actor("Director","director")
    actor("Player","player",pos=(0,17,0))
    eye=(0,-14,9)
    actor("Camera","camera",pos=eye,Mobility="Camera",**{"Moves Between Rooms":"True","FoggingStartDistance":900.,"FoggingCompleteDistance":1000.})
    actor("LookAt","target",pos=(0,55,9))
    actor("cs_wide","camshot",pos=eye,Follow="LookAt",Target="LookAt",Rotation="Fixed",
          Hither=.25,Yon=200.,FOV=32.,**{"Track Object":"LookAt","Position X":"Absolute",
          "Position Y":"Absolute","Position Z":"Absolute","Pan Time In Seconds":0.})
    actor("Ambient","light",lightType="Ambient",lightRed=1.,lightGreen=1.,lightBlue=1.)
    actor("Background","matte",**{"Matte Type":"Color","Background Color":0x070b1a})
    motion=meters()
    hall()
    rose()
    glazing()
    motion+=network()
    # A 4K TV draws the hall at 1080 rows and scales it up: at 2160 it could not hold 30 frames a second.
    actor("HallSettings","levelsettings",**{"Editor Label":"Signal Cathedral","Maximum surface height":1080})
    seed=701
    init=[]
    for k in range(56):
        seed=(1664525*seed+1013904223)%2**32
        init.append(f"{seed/2**32-.5:.7f} {400+k} write-mailbox")
    script=": init-weights\n"+"\n".join(init)+" ;\n"+(here/"director.fth").read_text()
    script+="\n: perform tick lens display "+" ".join(motion)+" forecast .5 > live & 1 & 281 putsc surprise abs .45 > 1 & 282 putsc ;\nperform\n"
    director["wf_Script"]=script
    bpy.context.view_layer.update()
    (out/"director.fth").write_text(script)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"signal_cathedral.blend"))
    ok,msg=export_scene_to_lev(bpy.context,str(out/"signal_cathedral.lev"))
    if not ok:
        raise RuntimeError(msg)


build(Path(sys.argv[-1]))
