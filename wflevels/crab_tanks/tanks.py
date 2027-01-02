"""Eight square towers. Each crab can launch from its own moving waterline."""
import json
import math
from pathlib import Path
import subprocess
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'crab_choir'))
from level import cast, singer, pose
from generate import actor, bind, Mesh, place, export_scene_to_lev, wf_blender
from model import rgb

HUES = ('ff3256','ff842b','ffda32','31eda1','18e7e5','269eff','885aff','ff51bd')
QUIET, TRAVEL = 1.2, 2.7


class TankMesh(Mesh):
    """Keep the joints and silhouette while simplifying details only a few pixels wide."""

    def ball(self, p, r, c, n=9, m=5):
        # Keep the broad shell and the two eye highlights legible at TV distance.
        if n >= 16:
            n, m = 10, 5
        elif max(r) >= .15:
            n, m = 7, 4
        elif self.current.endswith("eye") and max(r) > .06:
            n, m = 7, 4
        else:
            n, m = 4, 2
        super().ball(p, r, c, n, m)

    def rod(self, a, b, r, t, c, n=6):
        super().rod(a, b, r, t, c, 4)


def panel(m, points, colours):
    m.faces.append(tuple(m.vertex(p, col) for p, col in zip(points, colours)))


def rect(m, x, z, w, h, y, col, top=None):
    panel(m, [(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)], [col,col,top or col,top or col])


def box(m, x, y, z, w, depth, h, col):
    p = [(x+w*i,y+depth*j,z+h*k) for k in (0,1) for j in (0,1) for i in (0,1)]
    for indices,gain in [((0,1,5,4),.8),((4,5,7,6),1),((2,6,7,3),.6),
                         ((1,3,7,5),.54),((0,4,6,2),.62),((0,2,3,1),.3)]:
        panel(m,[p[i] for i in indices],[tuple(c*gain for c in col)]*4)


def show(name, m, pos, shader=None, power=1., **fields):
    obj = place(name,m,pos,**fields)
    mat = obj.data.materials[0]
    if shader=='lit':
        mat['wf_prelit'] = False
        del mat['wf_baked_vertex_color']
        del obj['wf_baked_vertex_color']
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.17,.24,.33,1)
        return obj
    elif shader:
        mat['wf_shader']=shader
        if shader=='EMIS':
            mat['wf_ESTR']=power
    # Blender preview reads the same vertex paint the exporter packs.
    nodes=mat.node_tree.nodes
    colour=nodes.new('ShaderNodeVertexColor')
    colour.layer_name='shade'
    bsdf=nodes.get('Principled BSDF')
    mat.node_tree.links.new(colour.outputs['Color'],bsdf.inputs['Base Color'])
    if shader=='EMIS':
        mat.node_tree.links.new(colour.outputs['Color'],bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value=power
    return obj


def tower(i, kind, x, frames, feet):
    tint=HUES[i]
    def c(gain):
        return rgb(tint,gain)
    # Front-on staging with shallow side reveals. The engine uses a fixed 60 degree
    # vertical projection, so full-depth corners on the outer tanks would overlap.
    rect(frames,x-.5,0,1,4.5,.14,rgb('192f48'),rgb('0c1b30'))
    for side in (-1,1):
        for y in (-.155,.125):
            box(frames,x+.486*side-.012,y,0,.024,.026,4.5,rgb('7caccb' if y<0 else '3d5d7c'))
        box(frames,x+.486*side-.012,-.155,4.47,.024,.30,.03,rgb('9fbdd0'))
        rect(frames,x+.455*side-.006,.06,.012,4.34,-.167,rgb('527891'))
    for y in (-.155,.125):
        box(frames,x-.50,y,4.47,1,.026,.03,rgb('93c2df'))
    for j in range(21):
        width=.084 if j%5==0 else .04
        rect(frames,x+.46-width,QUIET+TRAVEL*j/20,width,.009,-.17,rgb('9bbad2'))
    box(feet,x-.53,-.185,-.16,1.06,.37,.16,rgb('57738c'))
    box(feet,x-.50,-.18,0,1,.04,.04,rgb('d3ecff'))
    m=Mesh()
    rect(m,-.47,-.085,.94,.042,-.2,c(1.4))
    show('Sill'+kind,m,(x,0,0),'EMIS',2.4)
    actor('Point'+kind,'light',pos=(x,-.34,.04),lightType='Point',
          lightRed=c(1)[0],lightGreen=c(1)[1],lightBlue=c(1)[2],
          **{'Point power':1.15,'Point range':.70,'Point power scale':.20,'Primary light':'False'})
    # A single vertex-coloured back layer leaves all the moving poses unobscured.
    m=Mesh()
    xs=(-.47,-.43,-.31,0,.31,.43,.47)
    gains=(1.12,.72,.55,.63,.55,.72,1.12)
    zs=(0,.12,.69,.96,1)
    light=(1.15,.73,.98,1.34,1.85)
    for j in range(len(xs)-1):
        for k in range(len(zs)-1):
            ids=((j,k),(j+1,k),(j+1,k+1),(j,k+1))
            panel(m,[(xs[a],.105,zs[b]) for a,b in ids],[c(gains[a]*light[b]) for a,b in ids])
    # Side faces connect the water to the front rails from oblique views.
    for xedge in (-.47,.47):
        panel(m,[(xedge,-.14,0),(xedge,.105,0),(xedge,.105,1),(xedge,-.14,1)],
              [c(.41),c(.65),c(.9),c(1.05)])
    show('Fill'+kind,m,(x,0,0))
    m=Mesh()
    panel(m,[(-.47,-.14,0),(.47,-.14,0),(.47,.105,0),(-.47,.105,0)],[c(1.12)]*4)
    show('Cap'+kind,m,(x,0,QUIET),'WATR',**{'Receive local light':'False'})
    m=Mesh()
    for j in range(16):
        a,b=j/16,(j+1)/16
        points=[(-.47+u*.94,-.15,.009*math.sin(math.tau*2*u)+z)
                for u,z in ((a,-.009),(b,-.009),(b,.009),(a,.009))]
        panel(m,points,[tuple(.44+.56*v for v in c(1))]*4)
    show('Edge'+kind,m,(x,0,QUIET),'EMIS',1.25)
    m=Mesh()
    for j in range(14):
        bx=.365*math.sin(j*11.4+i*1.7)
        bz=(j+.3)/14
        r=.008+.013*(j%4)/3
        for k in range(6):
            p,q=k*math.tau/6,(k+1)*math.tau/6
            panel(m,[(bx,.00,bz),(bx+r*math.cos(p),.00,bz+r*.46*math.sin(p)),
                     (bx+r*math.cos(q),.00,bz+r*.46*math.sin(q))],[c(.92),rgb('d4faff'),c(1.3)])
    show('Air'+kind,m,(x,0,0),**{'Visibility Mailbox':240+i})
    m=Mesh()
    rect(m,-.34,-.068,.68,.068,.07,c(.55),c(1.25))
    rect(m,-.34,0,.68,.068,.07,c(1.25),c(.55))
    show('Pulse'+kind,m,(x,0,.1),'EMIS',1.6,**{'Visibility Mailbox':250+i})
    # Scale each full rig independently. Legs cross the surface, eyes clear it.
    raw=singer(kind,1.)
    size=.46/max(abs(v[0]) for v in raw.points)
    m=singer(kind,size,mesh_factory=TankMesh)
    offset=-(.48 if kind=='Spider' else .18)*size
    pos=(x,-.1,QUIET+offset)
    obj=place('Crab'+kind,m,pos,**{'Visibility Mailbox':260})
    bones=bind(obj,m)
    original=singer(kind,size)
    detail=place('Detail'+kind,original,pos,**{'Visibility Mailbox':261})
    detail_bones=bind(detail,original)
    assert bones==detail_bones and m.joints==original.joints
    detail.hide_render=True
    return pose(kind,bones),10+3*len(bones)+2*(kind=='Decorator'),offset


def field_ids(cls):
    data=json.loads(subprocess.check_output([str(ROOT/'wftools/wf_attr_edit/target/release/catalog'),
                                             str(ROOT/'wfsource/source/oas'/(cls.lower()+'.oad'))]))
    return {f['key']:f['index'] for f in data['fields']}


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    actor('Level','levelobj')
    actor('Room','room',bounds=(-40,-40,-30,40,40,40))
    director=actor('Director','director')
    actor('Player','player',pos=(0,17,0))
    eye=(0,-5.85,2.75)
    actor('Camera','camera',pos=eye,Mobility='Camera',**{'Moves Between Rooms':'True','FoggingStartDistance':900.,'FoggingCompleteDistance':1000.})
    actor('LookAt','target',pos=(0,0,2.12))
    actor('cs_wide','camshot',pos=eye,Follow='LookAt',Target='LookAt',Rotation='Fixed',Hither=.2,Yon=100.,FOV=60.,
          **{'Track Object':'LookAt','Position X':'Absolute','Position Y':'Absolute','Position Z':'Absolute','Pan Time In Seconds':0.})
    actor('Ambient','light',lightType='Ambient',lightRed=.42,lightGreen=.49,lightBlue=.6)
    actor('Background','matte',**{'Matte Type':'Color','Background Color':0})
    actor('CrabTanksSettings','crabtankssettings')
    actor('LevelRenderSettings','levelrendersettings',**{'Authored aspect':1.77778,'Show framerate':0,'Bloom intensity':28,'Bloom radius':32,
          'Bloom quality':1,'Scene bloom':0,'Reflection':0,'Maximum surface height':1080})
    actor('Glint','light',pos=(0,0,2.),lightType='Point',lightRed=.93,lightGreen=.98,lightBlue=1.,
          **{'Point power':.14,'Point power scale':0.,'Point range':.55,'Primary light':'True'})
    frames,feet=Mesh(),Mesh()
    rect(frames,-18,-3,36,14,2,rgb('112338'),rgb('030816'))
    box(feet,-15,-13,-.30,30,16,.14,rgb('253555'))
    rigs=[tower(i,k,(i-3.5)*1.25,frames,feet) for i,k in enumerate(cast)]
    show('Frames',frames,(0,0,0))
    show('Floor',feet,(0,0,0),'lit')
    bpy.context.view_layer.update()
    ids={ob.name:i+1 for i,ob in enumerate(o for o in bpy.context.scene.objects if o.get('wf_schema_path'))}
    (out/'actors.json').write_text(json.dumps(ids,indent=2))
    settings=field_ids('CrabTanksSettings')
    lighting=field_ids('LevelRenderSettings')
    words=[]
    for field in ('Response','Crab motion','Full crab detail','Water surface','Bubbles','Camera drift','Test pattern','Crab momentum',
                  'Sills','Point lights','Surface light','Rising pulse','Reflection'):
        source='LevelRenderSettings' if field=='Reflection' else 'CrabTanksSettings'
        index=(lighting if field=='Reflection' else settings)[field]
        words.append(f": {field.lower().replace(' ','-')} {ids[source]} {index} property@ drop ;")
    words += [f": wide {ids['cs_wide']} ;",f": glint {ids['Glint']} ;",(HERE/'director.fth').read_text()]
    cues=[]
    for i,(kind,(poseword,count,offset)) in enumerate(zip(cast,rigs)):
        words.append(poseword)
        if kind in ('Blue','Bubbler'):
            cues.append('710 begin 0 over !c 1 + dup 797 >= until drop')
        cues.append(f'{i} band')
        for prefix,fn in [('Fill','fill-water'),('Edge','edge-light'),('Cap','cap-water'),('Air','bubbles-up'),
                          ('Pulse','accent'),('Point','spill'),('Sill','sill-light')]:
            cues.append(f'{ids[prefix+kind]} {fn}')
        crab,detail=ids['Crab'+kind],ids['Detail'+kind]
        cues.append(f'261 @c if {detail} else {crab} then >r '
                    f'{offset:.6f} r@ ride pose-{kind} 700 {count} 8 r> deform-block {800+i} !c')
    words.append(': tanks setup\n'+'\n'.join(cues)+'\nchoose ;\ntanks\n')
    script='\n'.join(words)
    director['wf_Script']=script
    assert ids['Director']==3 and len(ids)==86,ids
    (out/'director.fth').write_text(script)
    ok,msg=export_scene_to_lev(bpy.context,str(out/'crab_tanks.lev'))
    if not ok:
        raise RuntimeError(msg)


if __name__=='__main__':
    build(Path(sys.argv[-1]))
