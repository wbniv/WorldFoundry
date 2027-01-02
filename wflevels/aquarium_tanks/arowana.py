"""Asian arowana in the Aquarium's 10:1 world. The mouth faces +X."""

import math
import re
from pathlib import Path
import sys
from mesh import Mesh

TOTAL_LENGTH = 6.5
MODEL_SCALE = TOTAL_LENGTH / 5.94
TAIL_X = -3.25 * MODEL_SCALE
NOSE_X = 2.69 * MODEL_SCALE
COLORS = dict(ar_body=(1,1,1), ar_fin=(1,1,1), ar_gold=(.99,.68,.27),
              ar_lip=(.91,.51,.21), ar_edge=(.18,.09,.045), ar_cheek=(.67,.40,.13),
              ar_eye=(.014,.027,.035), ar_iris=(1,.63,.13), ar_glint=(1,1,.93))

# x, half-width, low and high contour. The caudal peduncle is shallow,
# the belly hangs below the shoulder and the lower jaw projects forward.
SECTIONS = [
    (-2.48,.025,.024,.115),(-2.37,.09,-.105,.22),(-2.14,.135,-.165,.272),
    (-1.83,.19,-.236,.32),(-1.49,.255,-.358,.40),(-1.02,.316,-.472,.47),
    (-.45,.36,-.567,.525),(.20,.394,-.62,.57),(.75,.408,-.632,.59),
    (1.23,.409,-.604,.587),(1.58,.381,-.537,.549),(1.86,.341,-.409,.479),
    (2.10,.295,-.271,.413),(2.34,.218,-.119,.354),(2.53,.131,.055,.327),
    (2.635,.056,.179,.298),(2.654,.019,.221,.274)
]


def section(x):
    i = next(i for i,p in enumerate(SECTIONS[1:]) if x <= p[0]+1e-8)
    a,b = SECTIONS[i:i+2]
    l,r = SECTIONS[max(0,i-1)],SECTIONS[min(len(SECTIONS)-1,i+2)]
    dx=b[0]-a[0]
    t=(x-a[0])/dx
    # Cubic Hermite in X, with common derivatives at each station.
    return tuple(a[k]+(b[k]-a[k])*t*t*(3-2*t)
                 +dx*t*(1-t)*((1-t)*(b[k]-l[k])/(b[0]-l[0])-t*(r[k]-a[k])/(r[0]-a[0]))
                 for k in (1,2,3))


def flank(x, z):
    w,b,t = section(x)
    return w*math.sqrt(max(0,1-((2*z-b-t)/(t-b))**2))


class Skin(Mesh):
    def __init__(self,name):
        super().__init__(name)
        self.uvs=[]
        self.owners=[]

    def face(self, points, color, uv=None, owner='head'):
        super().face(points,color)
        self.uvs.extend(uv or [(0,0)]*len(points))
        self.owners.extend([owner]*len(points))


def trunk():
    m=Skin('ar_body')
    stations=[a[0]+(b[0]-a[0])*j/3 for a,b in zip(SECTIONS,SECTIONS[1:]) for j in range(3)]
    stations.append(SECTIONS[-1][0])
    for side in (-1,1):
        rings=[]
        for x in stations:
            w,low,high=section(x)
            ring=[]
            for j in range(21):
                theta=math.pi*(j/20-.5)
                ring.append(((x,side*w*math.cos(theta),(low+high+(high-low)*math.sin(theta))*.5),
                             ((x+2.57)/5.32,.012+.976*j/20)))
            rings.append(ring)
        for a,b in zip(rings,rings[1:]):
            for j in range(20):
                row=[a[j],b[j],b[j+1],a[j+1]]
                if side>0: row.reverse()
                points,uv=zip(*row)
                m.face(points,'ar_body',uv,'spine')
        for i in (0,-1):
            ring=rings[i]
            if (i==0)==(side<0): ring=ring[::-1]
            points,uv=zip(*ring)
            m.face(points,'ar_body',uv,'spine')
        def line(xz,r,c,offset=.006,owner='head'):
            start=len(m.vertices)
            m.swept_tube([(x,side*(flank(x,z)+offset),z) for x,z in xz],r,c,6)
            m.owners[start:]=[owner]*(len(m.vertices)-start)
        # The free edge of the operculum sweeps back behind the eye.
        for dx,r,c in [(0,.019,'ar_cheek'),(.026,.012,'ar_gold')]:
            line([(1.51+dx-.19*math.sin(j*math.pi/11), .405-j*.078) for j in range(12)],r,c)
        line([(1.56,-.35),(1.72,-.30),(1.91,-.19),(2.04,-.10)],.015,'ar_gold')
        # Lower jaw and the dark line above the jaw remain connected at the hinge.
        lip=[(1.98,-.066),(2.12,-.018),(2.30,.052),(2.45,.119),(2.55,.166),(2.63,.223)]
        line(lip,.021,'ar_edge',.013)
        line([(x,z-.038) for x,z in lip],.031,'ar_lip',.021,'jaw')
        line([(x,z+.023) for x,z in lip],.012,'ar_gold',.012)
        # A dark limbus, amber iris, pupil and two catchlights per eye.
        y=flank(2.075,.191)
        for dx,dy,dz,rx,ry,rz,key,n in [
            (0,.004,0,.166,.055,.153,'ar_gold',18),
            (0,.026,0,.148,.046,.142,'ar_edge',18),
            (0,.048,0,.126,.037,.122,'ar_iris',20),
            (.012,.072,.005,.087,.024,.091,'ar_eye',18),
            (.045,.095,.052,.028,.010,.028,'ar_glint',10),
            (-.018,.094,-.041,.011,.007,.011,'ar_glint',8)]:
            m.ellipsoid((2.075+dx,side*(y+dy),.191+dz),(rx,ry,rz),key,n,8 if n>10 else 4)
        m.ellipsoid((2.425,side*(flank(2.425,.236)+.003),.236),(.036,.016,.021),'ar_edge',10,6)
    start=len(m.vertices)
    m.ellipsoid((2.592,0,.182),(.098,.144,.062),'ar_lip',16,8)
    m.owners[start:]=['jaw']*(len(m.vertices)-start)
    return m


def fan(name, count, edge):
    # Each strip follows one ray. Bind the inner row inside the skin.
    m=Skin(name)
    grid=[]
    for i in range(count+1):
        u=i/count
        start,end=edge(u)
        row=[]
        for j in range(6):
            v=j/5
            point=[a+v*(b-a) for a,b in zip(start,end)]
            point[1]+=.009*math.sin(math.pi*v)*math.cos(i*math.pi)
            row.append((tuple(point),(.005+.99*u,.009+.982*v)))
        grid.append(row)
    for a,b in zip(grid,grid[1:]):
        for j in range(5):
            points,uv=zip(a[j],b[j],b[j+1],a[j+1])
            m.face(points,'ar_fin',uv,'spine')
    return m


def models():
    def tail(u):
        angle=(2*u-1)*.795
        r=.99-.16*(2*u-1)**4-.011*(1-math.cos(math.tau*u*16))
        return (-2.235,0,.055+.286*(u-.5)),(-2.26-r*math.cos(angle),0,.054+r*math.sin(angle))
    parts=[trunk(),fan('ar_tail',32,tail)]
    for name,sign,stop in [('ar_dorsal',1,-.46),('ar_anal',-1,.19)]:
        def median(u):
            x=-2.245+(stop+2.245)*u
            base=section(x)[2 if sign>0 else 1]
            h=.06+.285*math.sin(math.pi*u)**.47+.11*(1-u)
            return (x,0,base-sign*.074),(x-.39*(1-u)-.075*math.sin(math.pi*u),0,
                   base+sign*(h-.017*math.cos(32*math.pi*u)))
        parts.append(fan(name,32,median))
    for label,x,z,w,length in [('pec',1.48,-.235,.68,1.38),('pelvic',.23,-.505,.34,.66)]:
        for side,tag in [(-1,'near'),(1,'far')]:
            def paired(u):
                bow=math.sin(math.pi*u)
                return ((x-.105*u,side*(flank(x,z)-.033),z-.025*u),
                        (x-length*(.48+.49*bow+.18*(1-u)),side*(.34+w*(.94-.8*u+.25*bow)),
                         z-.17-.27*u-.08*bow))
            parts.append(fan(f'ar_{label}_{tag}',16,paired))
    for side,tag in [(-1,'near'),(1,'far')]:
        m=Skin('ar_barbel_'+tag)
        m.swept_tube([(2.605,side*.082,.202),(2.73,side*.114,.249),
                      (2.91,side*.139,.275),(3.10,side*.17,.291),(3.245,side*.221,.349)],.019,'ar_gold',8)
        parts.append(m)
    for m in parts:
        m.vertices=[tuple(v*MODEL_SCALE for v in p) for p in m.vertices]
    return parts, [(0,0,0)]*len(parts)


# Aligned bind frames keep every hinge in the same local XYZ basis.
JOINTS = {
    'head':(None,(1.35,0,0)),
    'spine':('head',(.63,0,0)),
    'waist':('spine',(-.46,0,0)),
    'peduncle':('waist',(-1.52,0,.05)),
    'tail':('peduncle',(-2.26,0,.055)),
    'jaw':('head',(1.98,0,-.066)),
}
for tag,side in [('near',-1),('far',1)]:
    JOINTS['pec_'+tag]=('head',(1.48,side*.32,-.235))
    JOINTS['pelvic_'+tag]=('spine',(.23,side*.24,-.505))
    JOINTS['barbel_'+tag]=('jaw',(2.605,side*.082,.202))


def joint_order(parent=None):
    for name in sorted(k for k,(p,_) in JOINTS.items() if p==parent):
        yield name
        yield from joint_order(name)


def weights(part, owner, pos, uv):
    if part.startswith('ar_barbel'):
        return {part[3:]:1.}
    if part.startswith(('ar_pec','ar_pelvic')):
        name=part[3:]
        w=min(1.,(uv[1]-.009)*1.85)
        return {JOINTS[name][0]:1-w,name:w}
    if owner!='spine':
        return {owner:1.}
    x=pos[0]/MODEL_SCALE
    for name,span in [('spine',.49),('waist',.48),('peduncle',.39),('tail',.28)]:
        parent,(pivot,_,_)=JOINTS[name]
        f=(pivot+span-x)/(2*span)
        if f<=1:
            t=max(0,f)
            return {parent:1-t,name:t}
    return {'tail':1.}


# Rotation channel, delay in turns, stroke at rest and at cruise, and turn bias.
# The Blender action uses the same parameters at cruise.
STROKE = {
    'spine':(2,0,.0019,.004,.016),
    'waist':(2,.145,.003,.009,.030),
    'peduncle':(2,.285,.005,.016,.039),
    'tail':(2,.435,.009,.029,.043),
    'jaw':(1,.05,.003,.003,0),
}
for tag,sign in [('near',1),('far',-1)]:
    STROKE['barbel_'+tag]=(2,.3,.004*sign,.006*sign,0)
    STROKE['pec_'+tag]=(0,.25*sign,.017*sign,.036*sign,0)
    STROKE['pelvic_'+tag]=(0,.12*sign,.011*sign,.018*sign,0)


def pose_script(actor):
    words=[': ar-drive fish-speed@ aq-v / fish-clamp01 ;',
           ': ar-stroke fish-ph-swim fish@ swap - fish-sin ;',
           ': ar-rig-tick fish-phases .25 fish-ph-swim fish-advance fish-channels',
           f'0 0 0 fish-place {actor} fish-put',
           f'fish-a@ fish-body-b fish@ fish-body-c fish@ {actor} fish-orient']
    names=list(joint_order())
    for i,name in enumerate(names):
        channels=['0']*3
        if name in STROKE:
            axis,delay,lo,hi,bias=STROKE[name]
            phase=f'{delay} ar-stroke'
            if name.startswith(('pec_', 'pelvic_', 'jaw')):
                phase=f'fish-ph-pec fish@ {delay} - fish-sin'
            value=f'{phase} ar-drive {hi-lo:.6f} * {lo} + *'
            if bias:
                lag={'waist':'ar-waist','peduncle':'ar-stalk','tail':'ar-tip'}.get(name)
                bend='ar-bend fish@'
                if lag:
                    bend=f'ar-uniform fish@ if ar-bend fish@ else {lag} fish@ then'
                value+=f' {bend} {bias} * +'
            if name.startswith('pec_'):
                sign=1 if name.endswith('near') else -1
                # The inside fin opens more. Stay inside the original brake envelope.
                value+=f' fish-brake fish@ {sign*.019} ar-bend fish@ .011 * + * +'
            channels[axis]=value
        for axis,value in enumerate(channels):
            words.append(f'{value} {800+3*i+axis} write-mailbox')
    words.append(f'800 {len(names)*3} 8 {actor} deform-block 799 write-mailbox ;')
    return '\n'.join(words)+'\n'


def scripts(indices, parts, offsets, profile, config):
    # Reuse the canonical library and controller directly; only headers and the
    # additional appendage poses are species-specific.
    aquarium=Path(__file__).resolve().parent.parent/'aquarium'
    sys.path.insert(0,str(aquarium))
    import clownfish as cf
    def word(name,value):return f': {name} {value:.7f} ;\n'
    header='\\ Asian arowana, x10 scale. Game motion tuning.\n: fish-off 0 ;\n'
    tuning={'fish-bob-amp':.018,'fish-tail-idle-amp':.012,'fish-tail-idle-hz':.7,
            'fish-tail-app':1.0,'fish-tail-swim-amp':.038,'fish-tail-hz-max':3,
            'fish-counter-yaw':0,'fish-pec-idle-hz':.65,'fish-pec-hz-hi':1.2,
            'fish-pec-v-hi':3,'fish-pec-sync-lo':.5,'fish-pec-sync-hi':2,
            'fish-pec-idle-amp':.025,'fish-pec-swim-amp':.025,'fish-pec-brake':.045,
            'fish-sway-yaw':.003,'fish-sway-pitch':.002}
    for name,value,_,_ in cf.TUNABLES:header+=word(name,tuning.get(name,value))
    for name,_ in cf.MAILBOXES:header+=word(name,cf.MB[name])
    header+=word('fish-actor-player',indices['Player'])
    state=['prev','mode','dart-t','dart-req','in-b','dx','dy','dz','vx','vy','vz','t1','cap','brake','flat','was-moving']
    steer=['yaw','yaw-w','yaw-t','pitch','pitch-w','pitch-t','roll','speed','cyc','burst','fx','fy','fz','pushed','lox','hix','loy','hiy','loz','hiz']
    values={**{'aq-'+n:700+j for j,n in enumerate(state)},**{'aq-'+n:740+j for j,n in enumerate(steer)},
        'aq-sway-b':720,'aq-touch':int(profile=='touch'),'aq-remote':int(profile=='remote'),
        'aq-ix':config.DIMENSIONS_M[0]*config.WORLD_SCALE/2-.23,'aq-iy':config.DIMENSIONS_M[1]*config.WORLD_SCALE/2-.23,'aq-zlo':config.BOTTOM,'aq-zhi':config.TOP,'aq-zmin':.7,
        # Conservative envelope includes bob, scales, all fins and animated barbels.
        'aq-box-cx':0,'aq-box-cz':0,'aq-box-hx':3.70,'aq-box-hy':1.50,'aq-box-hz':1.19,
        'aq-v':2.8,'aq-burst-v':2.6,'aq-cycle':1.3,'aq-duty':.55,'aq-tau-a':.22,
        'aq-tau-c':1,'aq-tau-glide':.45,'aq-tau-dart':.18,'aq-dart-v':4,'aq-dart-time':.30,
        'aq-yaw-wn':6,'aq-yaw-zeta':1,'aq-yaw-wmax':.23,'aq-pitch-wn':4,'aq-pitch-zeta':1,
        'aq-pitch-wmax':.08,'aq-pitch-max':1/12,'aq-pitch-diag':1/18,'aq-bank':.35,
        'aq-bank-max':8/360,'aq-turn-dip':.55,'aq-tau-wall':1.0,'aq-flatten-d':1,
        'aq-zone-x':0,'aq-zone-y':0,'aq-zone-z':config.CLOSE_LOOK[2],'aq-zone-in':4,'aq-zone-out':5,
        'aq-shot-a':indices['cs_wide'],'aq-shot-b':indices['cs_close'],'aq-look-b':indices['LookClose'],
        'aq-look-b-x':0,'aq-look-b-z':config.CLOSE_LOOK[2],'aq-look-follow':.4}
    ar_state=['init','neutral','cool','turn','radius','yaw-cap','error','state','room-mb','bend',
              'cam-x','cam-z','cam-init','target-last','turn-side','yaw-old']
    values.update({'ar-'+n:760+j for j,n in enumerate(ar_state)})
    # Settings cells 776..778 are filled by tank_settings.apply. The separate
    # screensaver input driver owns 780..782.
    values.update({'ar-tight':776, 'ar-uniform':777, 'ar-middle':778, 'ar-height-last':779,
                   'ar-wide':783, 'ar-waist':784, 'ar-stalk':785, 'ar-tip':786,
                   'ar-demo':787, 'ar-leg':789,
                   'ar-start-z':config.SPAWN[2], 'ar-arc-radius':2.4, 'ar-arc-speed':2.1})
    values.update({'ar-length':6.5,'ar-radius-cruise':6.5*.75,'ar-radius-wall':6.5*1.25,
        'ar-recovery':1.2,'ar-pivot-rate':.18,'ar-turn-speed':.9,
        'ar-inner-x':values['aq-ix'],'ar-inner-y':values['aq-iy'],
        'ar-bottom':config.BOTTOM,'ar-top':config.TOP,'ar-sweep-xy':4.25,'ar-sweep-z':3.30})
    for n,v in values.items():header+=word(n,v)
    lib=(aquarium/'clownfish_idle.fth').read_text()
    swim=(aquarium/'aquarium_swim.fth').read_text()
    # Species controller extends shared input/trig/physics primitives only.
    motion=(Path(__file__).resolve().parent/'arowana_motion.fth').read_text()
    lib=re.sub(r': fish-dt\b.*?;', ': fish-dt INDEXOF_DELTA_TIME read-mailbox .05 min ;',lib,flags=re.S)
    pose=pose_script(indices['animal-00-ar_body'])
    # The close shot travels with the demo. Pull back gradually at each
    # end so the whole arc reads, then restore the authored shot on takeover.
    for axis,value in zip('xyz',config.CLOSE_CAMERA):
        header+=word('ar-close-'+axis,value)
    camera="""
: ar-track-axis
 >r dup r> aq-look-b write-actor-mailbox ;
: ar-track
 aq-shot-b INDEXOF_CAMSHOT write-mailbox
 INDEXOF_X_POS aq-player@ INDEXOF_X_POS ar-track-axis
 .85 * INDEXOF_X_POS aq-shot-b write-actor-mailbox
 INDEXOF_Y_POS aq-player@ INDEXOF_Y_POS ar-track-axis
 7.8 - INDEXOF_X_POS aq-player@ aq-sq .023 * - INDEXOF_Y_POS aq-shot-b write-actor-mailbox
 INDEXOF_Z_POS aq-player@ INDEXOF_Z_POS ar-track-axis
 .6 + INDEXOF_Z_POS aq-shot-b write-actor-mailbox
 2 ar-cam-init fish! ;
: ar-restore
 ar-close-x INDEXOF_X_POS aq-shot-b write-actor-mailbox
 ar-close-y INDEXOF_Y_POS aq-shot-b write-actor-mailbox
 ar-close-z INDEXOF_Z_POS aq-shot-b write-actor-mailbox
 aq-zone-y INDEXOF_Y_POS aq-look-b write-actor-mailbox
 0 ar-cam-init fish! ;
: ar-camera-tick
 ar-demo fish@ if ar-track else
 ar-cam-init fish@ 2 = if ar-restore then
 aq-zone-d2 aq-in-b fish@
 if aq-zone-out aq-sq > if 0 aq-in-b fish! then
 else aq-zone-in aq-sq < if 1 aq-in-b fish! then then
 aq-in-b fish@ if aq-shot-b else aq-shot-a then INDEXOF_CAMSHOT write-mailbox
 ar-cam-init fish@ 0 = if
  aq-look-b-x ar-cam-x fish! aq-look-b-z ar-cam-z fish! 1 ar-cam-init fish!
 then
 aq-look-b-x INDEXOF_X_POS aq-player@ aq-look-b-x - aq-look-follow * +
 ar-cam-x fish@ - fish-dt .6 / fish-clamp01 * ar-cam-x fish@ + dup ar-cam-x fish!
 INDEXOF_X_POS aq-look-b write-actor-mailbox
 aq-look-b-z INDEXOF_Z_POS aq-player@ aq-look-b-z - aq-look-follow * +
 ar-cam-z fish@ - fish-dt .6 / fish-clamp01 * ar-cam-z fish@ + dup ar-cam-z fish!
 INDEXOF_Z_POS aq-look-b write-actor-mailbox then ;
"""
    base=header+lib+swim+motion
    # The embedded zForth dictionary is bounded. Compile just the definitions
    # reachable from each entry, preserving the canonical source order.
    def compact(source, entry):
        source='\n'.join(line.split('\\',1)[0] for line in source.splitlines())
        definitions=re.findall(r':\s+(\S+)\s+(.*?);',source,re.S)
        bodies=dict(definitions); needed=set(); pending=entry.split()
        while pending:
            name=pending.pop()
            if name in bodies and name not in needed:
                needed.add(name); pending.extend(bodies[name].split())
        return '\n'.join(': '+name+' '+' '.join(body.split())+' ;'
                         for name,body in definitions if name in needed)+'\n'+entry+'\n'
    return compact(base,'ar-player-tick'),compact(base+pose+camera,'ar-rig-tick ar-camera-tick'),values
