"""Generate and export the standalone Japanese maple Blender scene."""
from functools import partial
import json
from math import radians
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT/'wfsource/source/oas'
sys.path[:0] = [str(HERE), str(HERE.parent)]
from baseline import generate as base
from wf_blender.scene_file import save_if_asked
import maple_mesh
import director
import tour

bpy.ops.wm.read_factory_settings(use_empty=True)
base.wf_blender.register()
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.resolution_x,scene.render.resolution_y = 1600,900
scene.render.fps = 30
scene.frame_end = 3601
actor = base.actor
spawn = (-3.5,0,.92)
eye,target = tour.pose(0)
# Append only the reviewed Baseline actors we need. Keep the source untouched.
names = ['Level','Room','Director','Player','Camera','CameraOrigin','TargetFollow',
         'Follow','Directional','Ambient','Background','Floor']
with bpy.data.libraries.load(str(HERE.parent/'baseline/baseline.blend')) as (_, dest):
    dest.objects = names[:]
for obj in dest.objects:
    base.collection('CORE').objects.link(obj)
    obj['wf_schema_path'] = str(OAS/Path(obj['wf_schema_path']).name)
by_name = bpy.data.objects
player = by_name['Player']
player.location = spawn
player['wf_Script'] = (HERE.parent/'baseline/scripts/player.fth').read_text()
player['wf_Visibility Mailbox'] = 101
by_name['Floor']['wf_Visibility Mailbox'] = 100
by_name['Camera'].location = eye
by_name['Follow'].location = (-3,0,1.35)
by_name['TargetFollow'].location = (0,3,.35)
actor('TreeTarget','target',pos=target)
actor('TreeView','camshot',pos=eye,fields={
    'Follow':'TreeTarget','Target':'TreeTarget','Track Object':'TreeTarget','Rotation':'Fixed',
    'Position X':'Absolute','Position Y':'Absolute','Position Z':'Absolute',
    'Hither':1.,'Yon':1000.,'FOV':60.,'Pan Time In Seconds':0.})
actor('MapleSettings','maplesettings',fields={'Editor Label':'Japanese maple'})

ruler = base.Geometry('rulers')
marks = base.material('mark',(.99,.77,.36))
marks['wf_prelit'] = True
def bar(a,b):
    ruler.box(a,b,marks)

bar((-4,-.81,.006),(4,-.785,.021))
bar((3.45,0,.001),(3.473,.025,4.01))
for i in range(81):
    x = i/10-4
    length = .24 if i%10==0 else .12 if i%5==0 else .055
    bar((x-.008,-.8-length,.006),(x+.008,-.8,.021))
    if i<=40:
        bar((3.45,0,i/10),(3.45+length,.025,i/10+.017))
actor('Rulers','platform',mesh=ruler.mesh(),fields={'Visibility Mailbox':102})

layers = maple_mesh.plant(HERE/'spray.tga',partial(actor,group='MAPLE'),include_full=True)
scene.frame_set(scene.frame_end)
cam = bpy.data.cameras.new('Review')
cam.clip_start = 1.
cam.sensor_fit = 'VERTICAL'
cam.angle = radians(60)
view = bpy.data.objects.new('Review',cam)
base.collection('AUTHORING_ONLY').objects.link(view)
view.rotation_mode = 'QUATERNION'
previous = None
for frame in range(1,scene.frame_end+1,15):
    pos,focus = tour.pose((frame-1)/scene.render.fps)
    view.location = pos
    rotation = (Vector(focus)-Vector(pos)).to_track_quat('-Z','Y')
    if previous is not None:
        rotation.make_compatible(previous)
    view.rotation_quaternion = previous = rotation
    view.keyframe_insert('location',frame=frame)
    view.keyframe_insert('rotation_quaternion',frame=frame)
scene.camera = view
bpy.context.view_layer.update()
objects = [o for o in scene.objects if o.get('wf_schema_path')]
ids = {o.name:i+1 for i,o in enumerate(objects)}
catalog = json.loads(subprocess.check_output([ROOT/'wftools/wf_attr_edit/target/release/catalog',
                                              OAS/'maplesettings.oad']))
fields = {f['key']:f['index'] for f in catalog['fields']}
by_name['Director']['wf_Script'] = director.script(ids,fields,layers,spawn)
(HERE/'actor-map.json').write_text(json.dumps({'indices':ids},indent=2)+'\n')
save_if_asked()   # task blend: the scene as a person should see it, before the export's changes
maple_mesh.prepare_export()
ok,message = base.export_scene_to_lev(bpy.context,str(HERE/'japanese_maple.lev'))
if not ok:
    raise RuntimeError(message)
