"""Render close-ups of the Gompa yaks with Cycles (CPU) so their modelling and texture can be judged without the engine.

    bash wflevels/monastery_village/yak_preview.sh OUT_PREFIX     (runs this in the Blender container)

Three yaks stand side by side as the level builds them: the stable yak (static body, head pivot, legs), a caravan yak
with its load, and a herd yak. Cameras: the three together, the stable yak, the caravan yak, from above, the close shot's
view, and three portraits of the stable yak's head (side, three-quarter, front). GOMPA_YAK_SHOTS=tag,tag renders only those;
GOMPA_YAK_COAT=Brown renders a coat (yak_coats.py); GOMPA_YAK_SAMPLES sets the Cycles samples (GOMPA_* reaches the container through scripts/level-build.sh). The alpha-cut fur material treats texels darker than 8/255 as holes, as the engine does.
"""
import math
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'clock_common')]
if os.environ.get('YAK_SRC'):            # render an older town.py (the 'before' pictures)
    sys.path.insert(0, os.environ['YAK_SRC'])
import layout as L  # noqa: E402
from town import build  # noqa: E402
from materials import SIZE, pixels, uv_material  # noqa: E402

OUT = Path(os.environ.get('YAK_OUT', '/tmp/yak'))
bpy.ops.wm.read_factory_settings(use_empty=True)


def image_material(name, img, cutout=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Linear'
    bsdf = nt.nodes.get('Principled BSDF')
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = .9
    if cutout:                     # as the engine does: a texel whose channels are all below 8 is a hole (alpha cutout)
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(tex.outputs['Color'], sep.inputs['Color'])
        mx1, mx2 = nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeMath')
        mx1.operation = mx2.operation = 'MAXIMUM'
        nt.links.new(sep.outputs[0], mx1.inputs[0])
        nt.links.new(sep.outputs[1], mx1.inputs[1])
        nt.links.new(mx1.outputs[0], mx2.inputs[0])
        nt.links.new(sep.outputs[2], mx2.inputs[1])
        gt = nt.nodes.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = (8 / 255 / 12.92)      # 8 of 255 in sRGB, as the linear value the node sees
        nt.links.new(mx2.outputs[0], gt.inputs[0])
        nt.links.new(gt.outputs[0], bsdf.inputs['Alpha'])
    return mat


atlas = bpy.data.images.new('gompa.tga', width=SIZE, height=SIZE, alpha=False)
atlas.pixels.foreach_set(pixels())
mats = [image_material('atlas', atlas)]
town = build()
if hasattr(town.models['Yak0'][0], 'uvs'):          # the painted yak sheet, when the yaks have their own UVs
    import yaktex
    yak_img = bpy.data.images.new('yak.tga', width=yaktex.W, height=yaktex.H, alpha=False)
    if os.environ.get('GOMPA_YAK_COAT'):          # a coat as the engine's table resolves the indexed sheet (yak_coats.py)
        import yak_coats
        yak_img.pixels.foreach_set(yak_coats.coat_pixels(os.environ['GOMPA_YAK_COAT']))
    else:
        yak_img.pixels.foreach_set(yaktex.pixels())
    mats = [image_material('yak', yak_img), image_material('yakfur', yak_img), image_material('yakcut', yak_img, cutout=True)]



def convert(name, m, at, rot=0.0, scale=1.0):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    uv = mesh.uv_layers.new(name='UVMap')
    explicit = hasattr(m, 'uvs')
    for k, (poly, color) in enumerate(zip(mesh.polygons, m.colors)):
        if explicit:
            poly.material_index = m.slots[k]
            for i, (u, v) in zip(poly.loop_indices, m.uvs[k]):
                uv.data[i].uv = (u, 1 - v)
        else:
            axes = sorted(range(3), key=lambda j: abs(poly.normal[j]))[:2]
            axes.sort()
            coords = [tuple(m.vertices[mesh.loops[i].vertex_index][j] for j in axes) for i in poly.loop_indices]
            low = tuple(map(min, zip(*coords)))
            high = tuple(map(max, zip(*coords)))
            for i, p in zip(poly.loop_indices, coords):
                u, v = ((p[j] - low[j]) / max(.0001, high[j] - low[j]) for j in (0, 1))
                au, av = uv_material(color, u, v)
                uv.data[i].uv = (au, av)         # the atlas is painted bottom-up; the engine flips it back, Blender does not
    for mat in mats:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = at
    obj.rotation_euler = (0, 0, math.tau * rot)
    return obj


def place(prefix, at, scale):
    """Add a yak's models about `at`, facing the camera (-y)."""
    for name in (prefix, prefix + 'Head', *(prefix + 'Legs' + t for t in ('FL', 'FR', 'RL', 'RR'))):
        if name in town.models:
            m, origin, _ = town.models[name]
            convert(name, m, tuple(o + a for o, a in zip(origin, at)))
    return at


for prefix, at in (('Yak0', (-3.2, 0, 0)), ('CaravanYak0', (0, 0, 0)), ('HerdYak0', (3.2, 0, 0))):
    place(prefix, at, 1)

floor = bpy.data.meshes.new('floor')
floor.from_pydata([(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new('floor', floor)
bpy.context.scene.collection.objects.link(fo)
fm = bpy.data.materials.new('snow')
fm.use_nodes = True
fm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (.82, .84, .88, 1)
floor.materials.append(fm)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = int(os.environ.get('GOMPA_YAK_SAMPLES', '48'))
sc.cycles.use_denoising = False
sc.cycles.transparent_max_bounces = 64      # many stacked cut locks: fewer bounces turn the holes black
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (.62, .72, .9, 1)
bg.inputs['Strength'].default_value = 1.1
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3.2
sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
sc.collection.objects.link(sun)


def shoot(tag, eye, target, lens=40):
    if os.environ.get('GOMPA_YAK_SHOTS') and tag not in os.environ['GOMPA_YAK_SHOTS'].split(','):
        return
    cam = bpy.data.objects.new('cam' + tag, bpy.data.cameras.new('cam' + tag))
    cam.data.lens = lens
    sc.collection.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.filepath = f'{OUT}-{tag}.png'
    bpy.ops.render.render(write_still=True)


if os.environ.get('YAK_PHASE'):
    # the gait: pose the caravan yak's four legs at the given cycle phases (as timeline.yak_legs does) and shoot it from the side
    import timeline as tl
    for ob in [o for o in bpy.data.objects if o.name.startswith(('Yak0', 'HerdYak'))]:      # nothing in front of the caravan yak
        bpy.data.objects.remove(ob)
    for ph in map(float, os.environ['YAK_PHASE'].split(',')):
        for tag, sx, sy, lag in tl.YAK_LEGS:
            if os.environ.get('YAK_PAIRS'):                # the old gait: front and rear pairs swing against each other, no lift
                lag = 0.0 if tag[0] == 'F' else .5
            ob = bpy.data.objects[f'CaravanYak0Legs{tag}']
            if '_z0' not in ob:
                ob['_z0'] = ob.location.z
            base = ob['_z0']
            ang = tl.GAIT * math.sin(math.tau * (ph - lag))
            ob.rotation_euler = (math.tau * ang, 0, 0)
            ob.location.z = base + (0.0 if os.environ.get('YAK_PAIRS') else tl.LIFT * max(0.0, -math.cos(math.tau * (ph - lag))))
        shoot(('pairs' if os.environ.get('YAK_PAIRS') else 'gait') + f'{int(ph * 100):02d}', (8.5, -.6, .55), (0, 0, .5), 42)
    raise SystemExit
shoot('line', (-4.5, -7.2, 2.6), (0, 0, .95), 32)
shoot('stable', (-3.2 - 1.6, -3.6, 1.6), (-3.2, -.3, 1.05), 40)
shoot('caravan', (2.6, -3.2, 1.8), (0, 0, 1.0), 40)
shoot('top', (-3.2 + 1.5, -6.5, 6.5), (-3.2, 0, .9), 32)          # from above, as the hour-call camera sees the stable yak
shoot('close', (-3.2 - 3.4, -3.8, 1.5), (-3.2, -.2, 1.3), 40)       # the close shot's low three-quarter view of the head
# the stable yak's head alone, as a portrait: side, three-quarter and front (the plan's reference comparisons)
HEAD = (-3.2, -.85 * 1.3 - .3, 1.15 * 1.3 - .1)
shoot('headside', (HEAD[0] - 3.0, HEAD[1] - .1, HEAD[2] + .05), HEAD, 50)
shoot('head34', (HEAD[0] - 1.9, HEAD[1] - 2.3, HEAD[2] + .3), HEAD, 50)
shoot('headfront', (HEAD[0], HEAD[1] - 3.0, HEAD[2] + .05), HEAD, 50)
