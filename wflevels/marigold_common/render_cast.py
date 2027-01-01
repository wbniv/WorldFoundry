"""Render the cast's design sheets with Cycles on the CPU (the Blender container has no GL).

    WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender --background --python-exit-code 1 \\
        --python wflevels/marigold_common/render_cast.py -- /build/mcv-p3 [figures|lineup|all] [NAME-PREFIX ...]

figures: each performer from the front, the side and behind at rest, then its own move; and the dog at its door.
lineup:  the four side by side as the square sees them. cast_sheet.py puts the pictures on one page.
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import marigold_cast as C  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
OUT, WHAT = Path(args[0]), args[1] if len(args) > 1 else 'all'
ONLY = args[2:]                                  # only the pictures whose name starts with one of these
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
world = scene.world = bpy.data.worlds.new('World')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.78, .76, .82, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = .75
C.atlas_image(HERE / 'textures/src').save(OUT / 'cast-atlas.png')
mat = bpy.data.materials.new('Cast')
mat.use_nodes = True
mat.use_backface_culling = True                  # as the engine draws it, so a hole or a flipped face shows
nodes, links = mat.node_tree.nodes, mat.node_tree.links
tex = nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(str(OUT / 'cast-atlas.png'))
bsdf = nodes['Principled BSDF']
bsdf.inputs['Roughness'].default_value = .8
links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
clear, mix, geo = nodes.new('ShaderNodeBsdfTransparent'), nodes.new('ShaderNodeMixShader'), nodes.new('ShaderNodeNewGeometry')
links.new(geo.outputs['Backfacing'], mix.inputs[0])
links.new(bsdf.outputs[0], mix.inputs[1])
links.new(clear.outputs[0], mix.inputs[2])
links.new(mix.outputs[0], nodes['Material Output'].inputs['Surface'])

sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
sun.data.energy, sun.data.angle = 2.6, .05
sun.rotation_euler = (math.radians(48), 0, math.radians(-32))
floor = bpy.data.meshes.new('Floor')
floor.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
ground = bpy.data.objects.new('Floor', floor)
gm = bpy.data.materials.new('Ground')
gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.58, .50, .42, 1)
floor.materials.append(gm)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
for o in (sun, ground, cam):
    scene.collection.objects.link(o)
scene.camera = cam


def put(f, pose=None, at=(0, 0, 0), turn=0.0):
    me = bpy.data.meshes.new(f.name)
    me.from_pydata(C.posed(f, pose) if pose else f.vertices, [], f.faces)
    me.materials.append(mat)
    uv = me.uv_layers.new(name='UVMap')
    for p, corners in zip(me.polygons, f.uvs):
        for i, (u, v) in zip(p.loop_indices, corners):
            uv.data[i].uv = (u, 1 - v)
    o = bpy.data.objects.new(f.name, me)
    o.location, o.rotation_euler = at, (0, 0, turn)
    scene.collection.objects.link(o)
    return o


def shoot(name, eye, look, size, fov):
    if ONLY and not name.startswith(tuple(ONLY)):
        return
    cam.location = eye
    cam.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.sensor_fit, cam.data.angle = 'VERTICAL', math.radians(fov)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = str(OUT / f'{name}.png')
    bpy.ops.render.render(write_still=True)


figures = {name: make() for name, make in C.PERFORMERS.items()}
if WHAT in ('figures', 'all'):
    for name, f in figures.items():
        key = name.split()[0]
        for view, turn, pose in (('front', 0, None), ('side', 90, None), ('back', 180, None), ('move', -20 if key != 'trumpeter' else 55, C.signature(f)[1])):
            o = put(f, pose, turn=math.radians(turn))
            shoot(f'{key}-{view}', (0, -9, 1.75), (0, 0, 1.36), (520, 720), 19)
            bpy.data.objects.remove(o)
    for view, turn in (('front', 0), ('three-quarter', 40), ('side', 90)):
        os = [put(C.xolo(p), turn=math.radians(turn)) for p in ('body', 'head')]
        shoot(f'xolo-{view}', (0, -5, .9), (0, 0, .62), (520, 520), 17)
        for o in os:
            bpy.data.objects.remove(o)
if WHAT in ('lineup', 'all'):
    for k, f in enumerate(figures.values()):
        put(f, at=(-3.45 + 2.3 * k, 0, 0))
    shoot('lineup', (0, -15, 2.3), (0, 0, 1.3), (1900, 660), 12.5)
