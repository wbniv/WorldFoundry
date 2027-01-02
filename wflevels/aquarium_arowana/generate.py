"""Build the independent bare Arowana tank through the established exporter."""
import importlib.util
import json
import math
import os
from pathlib import Path
import sys

import bpy

COMMON=Path(__file__).resolve().parent.parent/'aquarium_tanks'
HERE=Path(__file__).resolve().parent
REPO=HERE.parent.parent
sys.path.insert(0,str(COMMON))
sys.path.insert(0,str(REPO/'wftools'))
import wf_blender
from mesh import Mesh
import arowana
sys.path.insert(0,str(HERE))
import pigment
import tank_settings
LEVEL='aquarium_arowana'
spec=importlib.util.spec_from_file_location('tank_config',HERE/'config.py')
C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
PROFILE=os.environ.get('TANK_PROFILE','remote')
assert PROFILE in ('keyboard','touch','remote')
COUNT=1
ROWS=[]
HX=C.DIMENSIONS_M[0]*C.WORLD_SCALE/2
HY=C.DIMENSIONS_M[1]*C.WORLD_SCALE/2
HEIGHT=WATER=C.DIMENSIONS_M[2]*C.WORLD_SCALE
WALL=.127
SAND=.20
LIMIT_X,LIMIT_Y=HX-3.61,HY-1.35
OAD=REPO/'wftools/wf_oad/tests/fixtures'
COLORS=dict(arowana.COLORS,water=(1,1,1),frame=(.30,.55,.63),rim=(.53,.74,.79),
            stand=(.06,.09,.11),backdrop=(.018,.04,.065))
MATERIALS={}
def material(key):
    if key not in MATERIALS:
        mt = bpy.data.materials.new('tank-'+key)
        mt.use_nodes = True
        rgb = (*COLORS[key], 1)
        mt.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = rgb
        mt.diffuse_color = rgb
        if key in pigment.MAPS:
            tex=mt.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(HERE/pigment.MAPS[key]),check_existing=True)
            # World Foundry reads V down the atlas. Reflect it for Blender's
            # bottom-left image sampler without changing the exported UVs.
            uv=mt.node_tree.nodes.new('ShaderNodeTexCoord')
            flip=mt.node_tree.nodes.new('ShaderNodeMapping')
            flip.inputs['Scale'].default_value[1]=-1
            flip.inputs['Location'].default_value[1]=1
            mt.node_tree.links.new(uv.outputs['UV'],flip.inputs['Vector'])
            mt.node_tree.links.new(flip.outputs['Vector'],tex.inputs['Vector'])
            mt.node_tree.links.new(tex.outputs['Color'],mt.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
        if key=='ar_fin': mt['wf_double_sided']=True
        if key in ('water','ar_fin','ar_glint','ar_iris'): mt['wf_prelit']=True
        MATERIALS[key] = mt
    return MATERIALS[key]


def blender_mesh(mesh):
    data = bpy.data.meshes.new(mesh.name)
    data.from_pydata(mesh.vertices, [], mesh.faces)
    keys = list(dict.fromkeys(mesh.colors))
    for key in keys:
        data.materials.append(material(key))
    for poly, key in zip(data.polygons, mesh.colors):
        poly.material_index = keys.index(key)
    data.update()
    if hasattr(mesh,'uvs'):
        uv=data.uv_layers.new(name='Pigment')
        for poly in data.polygons:
            for li in poly.loop_indices:
                u,v=mesh.uvs[data.loops[li].vertex_index]
                uv.data[li].uv=(u,1-v)
    return data


def schema(obj, name):
    obj['wf_schema_path'] = str(OAD / (name+'.oad'))


def box_fields(obj, box):
    obj['wf_original_bbox'] = tuple(box)
    obj['wf_had_authored_bbox'] = True


def actor(name, mesh, pos=(0, 0, 0), kind='platform', visible=True, mesh_name=None):
    obj = bpy.data.objects.new(name, blender_mesh(mesh) if isinstance(mesh, Mesh) else mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema(obj, kind)
    obj['wf_Mobility'] = 'Anchored'
    obj['wf_Model Type'] = 'Mesh'
    obj['wf_Mass'] = 0.0
    obj['wf_Visibility Mailbox'] = int(visible)
    filename = (mesh_name or name.replace('-', '_'))+'.iff'
    assert len(filename) <= 30, filename
    obj['wf_Mesh Name'] = filename
    obj['wf_original_mesh_name'] = filename
    return obj


def cube(mesh, lo, hi, key):
    a, b, c = lo
    x, y, z = hi
    v = [(a,b,c),(x,b,c),(x,y,c),(a,y,c),(a,b,z),(x,b,z),(x,y,z),(a,y,z)]
    for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        mesh.face([v[i] for i in f], key)


def static_box(name, lo, hi, key, visible=True):
    m = Mesh(name)
    cube(m, lo, hi, key)
    return actor(name, m, kind='statplat', visible=visible)


bpy.ops.wm.read_factory_settings(use_empty=True)
pigment.bake(HERE)
wf_blender.register()
bpy.ops.wf.import_level(filepath=str(REPO/'wflevels/snowgoons-blender/snowgoons-blender.lev'))
classes = {'director':'Director','camera':'Camera','levelobj':'LevelObj','matte':'Matte',
           'light':'SunLight','room':'Room','camshot':'cs_wide','target':'LookAt','player':'Player'}
seen = set()
for obj in list(bpy.context.scene.objects):
    cls = Path(obj.get('wf_schema_path', '')).stem
    if cls not in classes or cls in seen:
        bpy.data.objects.remove(obj, do_unlink=True)
        continue
    seen.add(cls)
    obj.name = classes[cls]
    obj.location = (0, -20, 1)
    obj.rotation_euler = (0, 0, 0)
    obj.scale = (1, 1, 1)
    obj['wf_Mass'] = 0.0
    obj['wf_Model Type'] = 'None'
    obj['wf_Script'] = ''
    box_fields(obj, (-.1,-.1,-.1,.1,.1,.1))
assert seen == set(classes), seen

def bind(parts):
    from wf_blender.pose_chunk import joint_order
    from mathutils import Vector

    whole = arowana.Skin("ar_body")
    influences=[]
    for part in parts:
        start=len(whole.vertices)
        whole.vertices.extend(part.vertices)
        whole.faces.extend(tuple(start+i for i in face) for face in part.faces)
        whole.colors.extend(part.colors)
        whole.uvs.extend(part.uvs)
        for p,uv,owner in zip(part.vertices,part.uvs,part.owners):
            influences.append(arowana.weights(part.name,owner,p,uv))
    obj=actor("animal-00-ar_body",whole,C.SPAWN,mesh_name="ar_body")
    box_fields(obj,(-3.7,-1.5,-1.19,3.7,1.5,1.19))
    obj['wf_pose']=True
    arm=bpy.data.objects.new("Arowana",bpy.data.armatures.new("Arowana"))
    arm.location=C.SPAWN
    arm.show_in_front=True
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='EDIT')
    bones=arm.data.edit_bones
    for name,(parent,pivot) in arowana.JOINTS.items():
        bone=bones.new(name)
        bone.head=Vector(pivot)*arowana.MODEL_SCALE
        bone.tail=bone.head+Vector((0,.19,0))
        if parent: bone.parent=bones[parent]
        obj.vertex_groups.new(name=name)
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.modifiers.new('Arowana','ARMATURE').object=arm
    for i,group in enumerate(influences):
        for name,w in group.items():
            if w>0: obj.vertex_groups[name].add([i],w,'REPLACE')
    bpy.context.view_layer.update()
    names=[b.name for b in joint_order(arm)]
    assert names==list(arowana.joint_order())
    return arm, names


def preview(arm):
    # Export the neutral bind pose first. The editable loop is for Blender.
    scene=bpy.context.scene
    scene.frame_start,scene.frame_end,scene.render.fps=1,48,30
    for name,(axis,delay,_,amp,_) in arowana.STROKE.items():
        bone=arm.pose.bones[name]
        bone.rotation_mode='XYZ'
        for frame in range(1,50,3):
            phase=(frame-1)/48
            bone.rotation_euler[axis]=math.tau*amp*math.sin(math.tau*(phase-delay))
            bone.keyframe_insert(data_path="rotation_euler",index=axis,frame=frame)
    scene.timeline_markers.new("Cruise loop · 1–48", frame=1)
    scene.timeline_markers.new("Reverse · 60–180", frame=60)
    # Retain the looping playback range. Scrub the second take to see the
    # exact simulated translation, heading and local joint rotations.
    fish=bpy.data.objects['animal-00-ar_body']
    for obj in (arm,fish):
        obj.keyframe_insert(data_path="location",frame=49)
        obj.keyframe_insert(data_path="rotation_euler",frame=49)
    samples=json.loads(Path(os.environ['AROWANA_TURN']).read_text())
    for frame,sample in enumerate(samples,60):
        for obj in (arm,fish):
            obj.location=sample['location']
            obj.rotation_euler=[math.tau*v for v in sample['rotation']]
            obj.keyframe_insert(data_path="location",frame=frame)
            obj.keyframe_insert(data_path="rotation_euler",frame=frame)
        for i,name in enumerate(arowana.joint_order()):
            if name not in arowana.STROKE:
                continue
            axis=arowana.STROKE[name][0]
            bone=arm.pose.bones[name]
            bone.rotation_euler[axis]=math.tau*sample['pose'][3*i+axis]
            bone.keyframe_insert(data_path="rotation_euler",index=axis,frame=frame)
    scene.frame_end=180
    scene.use_preview_range=True
    scene.frame_preview_start,scene.frame_preview_end=1,48
    scene.frame_set(1)
    for obj in scene.objects:
        if obj.type=='MESH' and obj.get('wf_Visibility Mailbox')==0:
            obj.hide_render=True
            obj.display_type='WIRE'
    for tex in pigment.MAPS.values():
        bpy.data.images[tex].pack()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'arowana.blend'),compress=True)


meshes,_=arowana.models()
player=bpy.data.objects['Player']
hull=Mesh('player_hull')
cube(hull,(-.20,-.15,-.15),(.20,.15,.15),'backdrop')
player.data=blender_mesh(hull)
player.location=C.SPAWN
player['wf_Model Type']='Mesh'
player['wf_Mesh Name']='player_hull.iff'
player['wf_original_mesh_name']=player['wf_Mesh Name']
player['wf_Mobility']='Physics'
player['wf_Visibility Mailbox']=0
player['wf_Script Controls Input']='True'
box_fields(player,(-.20,-.15,-.15,.20,.15,.15))
for key,value in {'Mass':1,'Falling Acceleration':0,'Running Acceleration':0,
                  'Walking Acceleration':0,'Jumping Acceleration':0,'Running Deceleration':.05,
                  'Air Acceleration':0,'Horiz Air Drag':0,'Vert Air Drag':0,
                  'Max Air Speed':4,'Max Ground Speed':4,'Turn Rate':0,'Elasticity':0}.items():
    player['wf_'+key]=float(value)
arm,names=bind(meshes)
parts=['ar_body']
offsets=[(0,0,0)]

# The shell has no front pane; opaque inner walls suggest water.
static_box('tank-base',(-HX,-HY,0),(HX,HY,WALL),'frame')
water=arowana.Skin('water_back')
water.face([(-HX,HY,SAND),(HX,HY,SAND),(HX,HY,HEIGHT),(-HX,HY,HEIGHT)],
           'water',[(.005,.01),(.995,.01),(.995,.99),(.005,.99)])
actor('water-back',water,kind='statplat')
static_box('back-air',(-HX,HY-WALL,WATER),(HX,HY,HEIGHT),'backdrop')
for side in [-1,1]:
    lo,hi=(-HX,-HX+WALL) if side<0 else (HX-WALL,HX)
    static_box(f'tank-end-{side}',(lo,-HY,0),(hi,HY,HEIGHT),'frame')
static_box('front-collider',(-HX,-HY-WALL,0),(HX,-HY,HEIGHT),'frame',False)
rim=Mesh('rim')
for lo,hi in [((-HX,-HY,HEIGHT),(HX,-HY+.08,HEIGHT+.1)),((-HX,HY-.08,HEIGHT),(HX,HY,HEIGHT+.1)),
              ((-HX,-HY,HEIGHT),(-HX+.08,HY,HEIGHT+.1)),((HX-.08,-HY,HEIGHT),(HX,HY,HEIGHT+.1))]:
    cube(rim,lo,hi,'rim')
actor('rim',rim)
static_box('floor',(-HX+WALL,-HY+WALL,WALL),(HX-WALL,HY-WALL,SAND),'backdrop' if C.KIND in ('jellyfish','arowana') else 'sand')
static_box('stand',(-HX-.15,-HY-.15,-2.5),(HX+.15,HY+.15,-.025),'stand')
back_y=HY+1 if C.KIND=='arowana' else 3
static_box('room-backdrop',(-30,back_y,-5),(30,back_y+.1,20),'backdrop')
sun=bpy.data.objects['SunLight']
sun.rotation_euler=(0,math.radians(31),math.radians(100))
sun['wf_lightType']='Directional'
for ch,v in zip(('Red','Green','Blue'),(.54,.51,.40)):sun['wf_light'+ch]=v
amb=sun.copy();amb.name='AmbientLight';bpy.context.scene.collection.objects.link(amb)
amb['wf_lightType']='Ambient'
for ch,v in zip(('Red','Green','Blue'),(.64,.65,.68)):amb['wf_light'+ch]=v
look=bpy.data.objects['LookAt'];look.location=C.CLOSE_LOOK if C.KIND=='arowana' else (0,0,2.5)
wide=bpy.data.objects['cs_wide'];wide.location=C.WIDE_CAMERA if C.KIND=='arowana' else (0,-12,2.5)
for axis in 'XYZ':wide['wf_Position '+axis]='Absolute'
wide['wf_Rotation']='Fixed'
for key in ('Follow','Target','Track Object'):wide['wf_'+key]='LookAt'
close_look=look.copy();close_look.name='LookClose';close_look.location=C.CLOSE_LOOK
bpy.context.scene.collection.objects.link(close_look)
close=wide.copy();close.name='cs_close';close.location=C.CLOSE_CAMERA
for key in ('Follow','Target','Track Object'):close['wf_'+key]='LookClose'
bpy.context.scene.collection.objects.link(close)
cam=bpy.data.objects['Camera'];cam.location=close.location;cam['wf_Mass']=1
cam['wf_FoggingColor']=0x102b40;cam['wf_FoggingStartDistance']=14;cam['wf_FoggingCompleteDistance']=45
bpy.data.objects['Matte']['wf_Matte Type']='Color';bpy.data.objects['Matte']['wf_Background Color']=0x09141e
room=bpy.data.objects['Room'];room.location=(0,0,0);box_fields(room,(-60,-70,-6,60,30,40) if C.KIND=='arowana' else (-25,-30,-6,25,10,18))

# The tank's own holder (Speed; docs/plans/2026-12-11-aquarium-tank-settings.md).
settings=tank_settings.place(bpy,REPO,LEVEL)
tank_settings.raise_speed_caps(player, LEVEL)

objects=[o for o in bpy.context.scene.objects if o.get('wf_schema_path')]
indices={o.name:i+1 for i,o in enumerate(objects)}
player['wf_Script'],bpy.data.objects['Director']['wf_Script'],ar_values=arowana.scripts(
    indices,parts,offsets,PROFILE,C)
mailboxes={n:v for n,v in ar_values.items() if 700<=v<800}
settings_read=tank_settings.apply(REPO,LEVEL,indices[tank_settings.type_name(LEVEL)],player,bpy.data.objects['Director'])
(HERE/'actor-map.json').write_text(json.dumps(dict(level=LEVEL,**tank_settings.actor_map(LEVEL,indices,settings_read),title=C.TITLE,kind=C.KIND,count=COUNT,
    profile=PROFILE,indices=indices,mailboxes=mailboxes,parts=parts,offsets=offsets,
    rig=dict(joints=names,first_cell=800,status=799),
    animal=C.KIND,spawn=C.SPAWN,bottom=C.BOTTOM,top=C.TOP,limits=[LIMIT_X,LIMIT_Y],rows=ROWS,
    betta_fins=None,feeding=None),indent=2)+'\n')
print(f'[{LEVEL}] {COUNT} animals; {len(objects)} actors; profile={PROFILE}')
bpy.ops.wf.export_level(filepath=str(HERE/(LEVEL+'.lev')))
if os.environ.get('TANK_SAVE_RIG'):
    preview(arm)
