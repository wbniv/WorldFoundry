"""Export the Tulpenkade model, clock director and actor map in one pass."""
import json
import math
import os
from pathlib import Path
import subprocess
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT/'wfsource/source/oas'
sys.path[:0] = [str(ROOT/'wftools'), str(HERE)]
from town import add_rain, build
from director import script, ROUTE, SKY_CELLS
import director as _director
_director.SKY_ALL=os.environ.get('DUTCH_SKY_ALL')=='1'
_director.STILL_DEFAULT=int(os.environ.get('DUTCH_STILL','0'))
from materials import SIZE, pixels, uv_material
import house_textures
import wf_blender
import wf_core
from wf_blender.export_level import _seed_defaults

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image=bpy.data.images.new('quay.tga',width=SIZE,height=SIZE,alpha=False)
image.pixels.foreach_set(pixels())
image.filepath_raw=str(HERE/'quay.tga')
image.file_format='TARGA_RAW'
image.save()
material=bpy.data.materials.new('Tulpenkade')
material.use_nodes=True
tex=material.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=image
shader=material.node_tree.nodes.get('Principled BSDF')
material.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
# Single-sided: the town's faces are wound outward, and drawing both sides doubled the Chromecast's work
# (Lantern Bridge on cast1: 47 to 53 fps). DUTCH_DOUBLE_SIDED=1 restores the old material for a budget probe.
material['wf_double_sided']=os.environ.get('DUTCH_DOUBLE_SIDED')=='1'


def actor(name, cls, at=(0,0,0), data=None, bounds=None, **fields):
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location=at
    schema=OAS/(cls+'.oad')
    obj['wf_schema_path']=str(schema)
    _seed_defaults(obj,wf_core.load_schema(str(schema)))
    values={'Mobility':'Anchored','Model Type':'Mesh' if data else 'None','Mass':0.,
            'Visibility Mailbox':1,'Moves Between Rooms':'False','Script':'',
            'Number Of Local Mailboxes':0,'Script Controls Input':'False'}
    for k,v in {**values,**fields}.items():
        obj['wf_'+k]=v
    if data:
        obj['wf_Mesh Name'] = ''  # automatic mesh naming and content reuse
    else:
        obj['wf_original_bbox']=bounds or (-.05,-.05,-.05,.05,.05,.05)
        obj['wf_had_authored_bbox']=True
    return obj


actor('Level','levelobj')
actor('Room','room',bounds=(-32,-32,-4,32,32,25))
director=actor('Director','director')
actor('Player','player',(0,2,.7),**{'Visibility Mailbox':0})
eye=ROUTE[0][:3]
actor('Camera','camera',eye,**{'Mobility':'Camera','Moves Between Rooms':'True','FoggingStartDistance':100.,'FoggingCompleteDistance':150.})
actor('LookAt','target',ROUTE[0][3:])
actor('cs_wide','camshot',eye,**{'Follow':'LookAt','Target':'LookAt','Track Object':'LookAt','Rotation':'Fixed',
      'Position X':'Absolute','Position Y':'Absolute','Position Z':'Absolute','Hither':.12,'Yon':95.,'FOV':52.,'Pan Time In Seconds':0.})
actor('Ambient','light',lightType='Ambient',lightRed=.64,lightGreen=.63,lightBlue=.62)
sun=actor('Sun','light',lightType='Directional',lightRed=.78,lightGreen=.76,lightBlue=.69)
sun.rotation_euler=(0,math.radians(40),math.radians(72))
actor('Sky','matte',**{'Matte Type':'Color','Background Color':0x869d9d})
holder=actor('DutchCuckooVillageSettings','dutchcuckoovillagesettings',**{'Editor Label':'Dutch Cuckoo Village'})
from clearance import check
town=build()
check(town.models)
# The camera can pass through falling water. Check the solid town first.
add_rain(town)
glow=material.copy()
glow.name='quay-glow'
glow['wf_prelit']=True
# The house walls and roofs have their own 1024 px page of Codex textures (house_textures.py), in the room's
# 2048 x 1024 page beside the atlas and the sky.
houses_image=bpy.data.images.load(str(house_textures.ATLAS))
houses_image.scale(*houses_image.size)          # loads the pixels, as sky_dome.py does; a lazy image saves nothing
houses_image.filepath_raw=str(HERE/'houses.tga')
houses_image.file_format='TARGA_RAW'
houses_image.save()
houses=bpy.data.materials.new('TulpenkadeHouses')
houses.use_nodes=True
htex=houses.node_tree.nodes.new('ShaderNodeTexImage')
htex.image=houses_image
houses.node_tree.links.new(htex.outputs['Color'],houses.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
houses['wf_double_sided']=material['wf_double_sided']
HOUSE_KEYS=set(house_textures.KEYS)


def house_uv(mesh,poly,key):
    """Map a house face at a constant real-world size: u along the face's level edge, v up it (up the slope on a
    roof, so the courses run along the eaves). A face larger than the tile stretches to fit; a smaller one takes a
    part of the tile chosen by its position, so neighbouring windows' strips do not all show the same corner."""
    from mathutils import Vector
    n=poly.normal
    tu=Vector((0,0,1)).cross(n)
    tu=Vector((1,0,0)) if tu.length<1e-4 else tu.normalized()
    tv=n.cross(tu).normalized()
    pts=[mesh.vertices[mesh.loops[i].vertex_index].co for i in poly.loop_indices]
    us=[p.dot(tu) for p in pts]; vs=[p.dot(tv) for p in pts]
    out=[]
    S=house_textures.METRES
    spans=[]
    for vals in (us,vs):
        lo,size=min(vals),max(vals)-min(vals)
        span=max(size,S)
        start=(lo/S-math.floor(lo/S))*S
        start=min(start,span-size)
        spans.append((lo,span,start))
    for i,(a,b) in zip(poly.loop_indices,zip(us,vs)):
        (lu,su,ou),(lv,sv,ov)=spans
        out.append((i,house_textures.uv(key,(a-lu+ou)/su,(b-lv+ov)/sv)))
    return out
for name,(m,at,cell) in town.models.items():
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices,[],m.faces)
    mesh.update()
    lit=name.startswith(('LitWindows','Lamplight'))
    mesh.materials.append(glow if lit else material)
    if not lit and HOUSE_KEYS & set(m.colors):
        mesh.materials.append(houses)
    uv=mesh.uv_layers.new(name='UVMap')
    for poly,color in zip(mesh.polygons,m.colors):
        if color in house_textures.SIGN_KEYS:
            poly.material_index=1
            points=[mesh.vertices[mesh.loops[i].vertex_index].co for i in poly.loop_indices]
            xs=[p.x for p in points]; zs=[p.z for p in points]
            for i,p in zip(poly.loop_indices,points):
                u=(p.x-min(xs))/max(.0001,max(xs)-min(xs))
                v=(p.z-min(zs))/max(.0001,max(zs)-min(zs))
                if color in ('fry_sizes','fry_sauces'):
                    u=1-u  # these inner shutter faces look toward +Y before opening
                a,b=house_textures.uv(color,u,v)
                uv.data[i].uv=(a,1-b)
            continue
        if color in HOUSE_KEYS:
            poly.material_index=1
            for i,(atlas_u,atlas_v) in house_uv(mesh,poly,color):
                uv.data[i].uv=(atlas_u,1-atlas_v)       # textile's row order, as for the atlas below
            continue
        # Project along the dominant normal to retain detail on roofs and façades.
        axes=sorted(range(3),key=lambda j:abs(poly.normal[j]))[:2]
        axes.sort()
        coords=[tuple(m.vertices[mesh.loops[i].vertex_index][j] for j in axes) for i in poly.loop_indices]
        low=tuple(map(min,zip(*coords)))
        high=tuple(map(max,zip(*coords)))
        for i,p in zip(poly.loop_indices,coords):
            u,v=((p[j]-low[j])/max(.0001,high[j]-low[j]) for j in (0,1))
            atlas_u,atlas_v=uv_material(color,u,v)
            # textile writes rows in image order; the runtime addresses row zero at the top.
            uv.data[i].uv=(atlas_u,1-atlas_v)
    actor(name,'platform',at,mesh,**{'Visibility Mailbox':cell})
# The skydome (HOWTO standard): a polder horizon all round, inside the room and the camera's far clip.
sys.path.insert(0,str(HERE.parent/'clock_common'))
import sky_dome
sky_dome.build(ROOT,HERE,'dutch-panorama-source.png','DutchSky',SKY_CELLS,radius=30,centre_z=4,height=20,horizon_v=.83)
indices={obj.name:i for i,obj in enumerate(bpy.context.scene.objects,1)}
figs=[indices['tower_figure_'+str(i)] for i in range(1,5)]
assert figs==list(range(figs[0],figs[0]+4))
catalog=json.loads(subprocess.check_output([ROOT/'wftools/wf_attr_edit/target/release/catalog',holder['wf_schema_path']],text=True))
fields={f['key']:f['index'] for f in catalog['fields'] if f['width']}
director['wf_Script']=script(indices,fields)
(HERE/'actor-map.json').write_text(json.dumps({'indices':indices},indent=2)+'\n')
bpy.ops.wf.export_level(filepath=str(HERE/'dutch_cuckoo_village.lev'))

# A Blender reference makes material and camera comparisons with the engine repeatable.
if os.environ.get('TULPENKADE_REVIEW'):
    from mathutils import Vector
    from director import STILL
    scene=bpy.context.scene
    for o in scene.objects:
        if o.type=='MESH':
            for loop in o.data.uv_layers.active.data:
                loop.uv.y=1-loop.uv.y
        if o.get('wf_Visibility Mailbox',1)!=1:
            o.hide_render=True
    scene.render.engine='CYCLES'
    scene.cycles.samples=5
    scene.world=bpy.data.worlds.new('Overcast sky')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.52,.64,.67,1)
    data=bpy.data.lights.new('Daylight','SUN')
    data.energy=2.4
    light=bpy.data.objects.new('Daylight',data)
    scene.collection.objects.link(light)
    light.rotation_euler=(math.radians(34),math.radians(-25),math.radians(-12))
    data=bpy.data.cameras.new('Aerial')
    data.lens=26
    camera=bpy.data.objects.new('Review camera',data)
    scene.collection.objects.link(camera)
    scene.camera=camera
    camera.location=STILL[:3]
    camera.rotation_euler=(Vector(STILL[3:])-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x,scene.render.resolution_y=960,540
    scene.render.resolution_percentage=100
    scene.render.filepath=os.environ['TULPENKADE_REVIEW']
    bpy.ops.render.render(write_still=True)
