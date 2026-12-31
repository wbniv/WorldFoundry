"""Render isolated asset review views from the editable village scene."""
import bpy
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parent
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=16
scene.render.resolution_x=1000;scene.render.resolution_y=900;scene.render.resolution_percentage=100
cam=bpy.data.objects['Review_camera'];scene.camera=cam
# A broad fill makes the reverse facades legible without changing the assets.
bpy.ops.object.light_add(type='AREA',location=(-2,10,12))
fill=bpy.context.object;fill.name='Review_fill';fill.data.energy=1200;fill.data.shape='DISK';fill.data.size=12
fill.rotation_euler=(Vector((1,0,1.5))-fill.location).to_track_quat('-Z','Y').to_euler()
# Temporary scale figures only: not part of the assets or exported level.
standins=[]
for idx,x in enumerate((-.87,-.29,.29,.87)):
    color=((.70,.27,.18,1),(.24,.43,.66,1),(.66,.49,.18,1),(.29,.51,.32,1))[idx]
    mat=bpy.data.materials.new('standin-%d' % idx);mat.diffuse_color=color
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-1.43,2.72))
    body=bpy.context.object;body.scale=(.16,.13,.27);body.data.materials.append(mat);standins.append(body)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.09,location=(x,-1.43,2.96))
    head=bpy.context.object;head.data.materials.append(mat);standins.append(head)
names=('pine_tree','standard_house','clock_tower','hour_hand','minute_hand','bird_door','house_glow','tower_glow','house_instance_1','house_instance_2','house_glow_1','house_glow_2')
views=[
 ('tree',('pine_tree',),(-10,-9,5),(-4.8,0,1.9),5),
 ('house-front',('standard_house',),(8,-10,6),(3.7,0,1.65),5.5),
 ('house-back',('standard_house',),(-1,10,6),(3.7,0,1.65),5.5),
 ('tower-front',('clock_tower','hour_hand','minute_hand','bird_door'),(7,-12,8),(0,0,2.8),8),
 ('tower-back',('clock_tower','hour_hand','minute_hand','bird_door'),(-7,12,8),(0,0,2.8),8),
 ('houses-dusk',('standard_house','house_instance_1','house_instance_2','house_glow','house_glow_1','house_glow_2'),(15,-18,10),(5,1.8,1.7),11),
]
for label,shown,position,target,scale in views:
 for name in names: bpy.data.objects[name].hide_render = name not in shown
 for placeholder in standins: placeholder.hide_render = label != 'tower-front'
 cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 scene.render.filepath=str(HERE/('review-'+label+'.png'));bpy.ops.render.render(write_still=True)
