"""Stage the original generator's meshes at the Director's phase-zero poses."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path('wflevels/crab_tanks').resolve()))
import tanks
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor_light import floor_preview

out = Path('build/ctperf/proof/preview').resolve()
out.mkdir(exist_ok=True,parents=True)
tanks.build(out)
scene = bpy.context.scene
objects = scene.objects
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
scene.cycles.max_bounces = 1
scene.cycles.use_denoising = True
scene.render.resolution_x,scene.render.resolution_y = 1280,720
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.world = bpy.data.worlds.new('Ambient')
scene.world.color = (.42,.49,.60)
cam = bpy.data.cameras.new('Comparison')
scene.camera = bpy.data.objects.new('Comparison',cam)
scene.collection.objects.link(scene.camera)
cam.sensor_fit = 'VERTICAL'
cam.lens = cam.sensor_height/(2*math.tan(math.pi/6))
for obj in list(objects):
    if obj.type!='MESH':
        continue
    if obj.name.startswith(('Detail','Pulse','Air')):
        obj.hide_render = True
        continue
    if obj.name=='Floor':
        continue
    mat = obj.data.materials[0]
    tree = mat.node_tree
    paint = tree.nodes.new('ShaderNodeVertexColor')
    paint.layer_name = 'shade'
    shader = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(paint.outputs[0],shader.inputs[0])
    tree.links.new(shader.outputs[0],tree.nodes['Material Output'].inputs[0])

lights = {}
for kind in tanks.cast:
    ob = objects['Point'+kind]
    light = bpy.data.lights.new(kind,'POINT')
    light.color = tuple(ob['wf_light'+key] for key in ('Red','Green','Blue'))
    light.use_custom_distance = True
    light.cutoff_distance = ob['wf_Point range']
    light.use_shadow = False
    lamp = bpy.data.objects.new('Spill'+kind,light)
    scene.collection.objects.link(lamp)
    lamp.location = ob.location
    lights[kind] = light

floor_preview(objects['Floor'], objects['Ambient'], [objects['Spill'+k] for k in tanks.cast])

def pose(kind, level, phase=0):
    sway = math.sin(math.tau*phase)
    height = 1.2 + 2.7*level
    objects['Fill'+kind].scale.z = height
    for key in ('Cap','Edge'):
        objects[key+kind].location.z = height
    for key,scale in [('Sill',.4+.6*level),('Edge',.4+.5*level)]:
        mat = objects[key+kind].data.materials[0]
        mat.node_tree.nodes['Emission'].inputs[1].default_value = mat['wf_ESTR']*scale
    lights[kind].energy = 4*math.pi*objects['Point'+kind]['wf_Point power']*(.2+.8*level)
    ob = objects['Crab'+kind]
    rig = objects[ob.name+'Rig']
    if 'pivot' not in ob:
        ob['pivot'] = ob.location.z - 1.2
    rig.location.z = ob.location.z = height + ob['pivot']
    rig.rotation_euler.x = ob.rotation_euler.x = -.04*math.tau
    for bone in rig.pose.bones:
        part = bone.name[1:]
        side = -1 if bone.name.startswith('l') else 1
        axis = 0
        if part=='arm':
            angle = -.021-.012*sway-level*(.14 if kind=='Fiddler' and side==1 else .072)
        elif part=='fore':
            axis,angle = 2,side*(.042+.035*level)
        elif part=='finger':
            axis,angle = 2,-side*(.018+.079*level)
        elif part=='eye':
            angle = -.015+.016*sway
        elif part and part[0].isdigit():
            axis = 0 if part.endswith('shin') else 2
            angle = side*.028*math.sin(math.tau*(phase+int(part[0])*.13))
        else:
            continue
        bone.rotation_mode = 'XYZ'
        bone.rotation_euler[axis] = angle*math.tau

for view,x in [('front',0),('side',1.55)]:
    scene.camera.location = (x,-5.85,2.75)
    scene.camera.rotation_euler = (Vector((0,0,2.12))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    for label,level in [('quiet',0),('half',.5),('full',1),('off',1)]:
        if label=='off' and x:
            continue
        for kind in tanks.cast:
            pose(kind,level)
            if label=='off':
                lights[kind].energy = 0
        bpy.context.view_layer.update()
        tree = objects['Floor'].data.materials[0].node_tree
        assert all(f.driver.is_valid for f in tree.animation_data.drivers)
        if view == 'front' and label != 'off':
            obj = objects['CrabFiddler'].evaluated_get(bpy.context.evaluated_depsgraph_get())
            top = max((obj.matrix_world @ v.co).z for v in obj.data.vertices)
            print('Fiddler', label, 'surface', objects['CapFiddler'].location.z,
                  'highest vertex', round(top,5), 'rim margin', round(4.50-top,5), flush=True)
        name = 'spill-off' if label=='off' else f'fiddler-{label}-{view}'
        if '--save' in sys.argv and name=='fiddler-full-front':
            # Give artists a camera view free of export helpers and a portable output path.
            for area in bpy.context.screen.areas:
                if area.type == 'VIEW_3D':
                    space = area.spaces.active
                    space.region_3d.view_perspective = 'CAMERA'
                    space.overlay.show_overlays = False
                    space.shading.type = 'RENDERED'
            for ob in objects:
                if ob.hide_render:
                    ob.hide_set(True)
            scene.render.filepath = '//fiddler-full-front.png'
            bpy.ops.wm.save_as_mainfile(filepath=str(out/'CrabTanks.blend'))
        if '--measure' in sys.argv:
            continue
        scene.render.filepath = str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)

if '--measure' in sys.argv:
    heights = []
    for step in range(32):
        pose('Fiddler', 1, step/32)
        bpy.context.view_layer.update()
        obj = objects['CrabFiddler'].evaluated_get(bpy.context.evaluated_depsgraph_get())
        heights.append(max((obj.matrix_world @ v.co).z for v in obj.data.vertices))
    print('Full sweep', max(heights), 'minimum rim margin', 4.5-max(heights))
