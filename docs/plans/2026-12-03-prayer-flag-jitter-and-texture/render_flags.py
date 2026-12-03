"""Cycles stills of Cloudgate Gompa's prayer flags, for the jitter and texture comparison (plan
docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md). Builds the level's scene with generate.py (GOMPA_FLAGS picks
the variant), poses every string with the engine's fin deformer at a frozen clock time, lights it and renders the shots.

    GOMPA_FLAGS=grid|jitter|printed [GOMPA_FLAG_CAP=.12 FLAG_TAG=jitter12] [FLAG_SET=k] FLAG_SHOTS=front,... FLAG_OUT=/build/stills \\
        blender --background --python-exit-code 1 --python render_flags.py

Run it in the Blender container (scripts/in-linux-container.sh with WF_CONTAINER_IMAGE=blender). CPU Cycles.
generate.py also rewrites the level's outputs in wflevels/monastery_village/; rebuild with build.sh afterwards.
"""
import math
import os
from pathlib import Path
import runpy
import sys

import bpy

ROOT = Path(__file__).resolve().parents[3]
LEVEL = ROOT / 'wflevels/monastery_village'
VARIANT = os.environ.get('GOMPA_FLAGS', 'printed')
OUT = Path(os.environ.get('FLAG_OUT', '/build/stills'))
SAMPLES = int(os.environ.get('FLAG_SAMPLES', '48'))
SIZE = tuple(int(v) for v in os.environ.get('FLAG_SIZE', '1280x720').split('x'))
TAG = os.environ.get('FLAG_TAG', VARIANT)     # the file name's variant part, e.g. jitter12 for GOMPA_FLAG_CAP=.12
CLOCK = (10, 20, 30)          # the pose: the clock the engine stills were taken at

# eye, look-at (WF metres: X right, Y away from the front camera, Z up); 60 degrees vertical, as the engine
SHOTS = {
    'front': ((7.0, -34.0, 12.0), (7.0, 11.0, 22.0)),          # long: the performance view (the Still view)
    'bridge': ((34.0, -12.0, 17.0), (28.0, 6.0, 13.0)),        # long: a Journey stop, strings 3 and 5 over the bridge
    'tower': ((-2.5, -1.5, 24.0), (-8.0, 9.0, 22.0)),          # mid: string 0 running down from the tower
    'courtyard': ((5.5, 4.6, 20.4), (8.6, 10.7, 22.3)),        # close: the courtyard string, about 6 m
    'detail': ((9.2, 8.7, 21.7), (9.7, 10.7, 22.25)),          # very close: a few flags, about 2 m
}
HIDE = ('LitWindows', 'SnowFlight', 'DialLit', 'Lamps', 'Smoke', 'Plume', 'Dancer', 'Drummer', 'Cymbal', 'GompaSkyWarm',
        'GompaSkyNight', 'Vulture', 'CaravanYak', 'PackYak', 'Herder', 'Villager', 'Spray')

os.environ['GOMPA_FLAGS'] = VARIANT
sys.argv = [str(LEVEL / 'generate.py')]
runpy.run_path(str(LEVEL / 'generate.py'), run_name='__main__')
sys.path.insert(0, str(LEVEL))
sys.path.insert(0, str(ROOT / 'wflevels/clock_common'))
import timeline as tl  # noqa: E402

scene = bpy.context.scene
writes = tl.frame(*CLOCK)[0]


def fin_pose(obj, phase, amplitude, sweep=.03, spread=1.0):
    """wfsource/source/renderassets/mesh_deformer.cc FinDeformer + fin_deform.h FinWaveWeight, in Python."""
    mesh = obj.data
    layer = mesh.uv_layers['FinWeights']
    uv = {}
    for loop in mesh.loops:
        uv[loop.vertex_index] = tuple(layer.data[loop.index].uv)
    roots = {}
    for i, v in enumerate(mesh.vertices):
        if uv[i][1] <= .00001:
            roots[round(uv[i][0] * 65536)] = (v.co.x, v.co.z)
    angle = math.fmod(phase, 1.0) * math.tau
    sine, cosine = math.sin(angle), math.cos(angle)
    amplitude = max(0., min(.25, amplitude))
    sweep = max(-.15, min(.15, sweep))
    spread = max(.55, min(1.1, spread))
    for i, v in enumerate(mesh.vertices):
        across, tip = uv[i]
        tip = max(0., min(1., tip))
        delay = tip * 2.4 + across * 9.42477796
        curl = tip * 1.3 + across * 1.1
        weight = tip * tip
        rx, rz = roots.get(round(across * 65536), (v.co.x, v.co.z))
        x, y, z = v.co
        v.co = (rx + (x - rx) * spread - weight * sweep,
                y + weight * amplitude * (sine * math.cos(delay) - cosine * math.sin(delay)),
                rz + (z - rz) * spread + weight * amplitude * .25 * (sine * math.sin(curl) + cosine * math.cos(curl)))
    mesh.update()


for obj in list(scene.objects):
    if obj.name.startswith(HIDE):
        obj.hide_render = True
    if obj.type == 'MESH' and obj.name.startswith(('String', 'Line')):
        fin_pose(obj, writes[obj.name, 'fin_phase'], writes[obj.name, 'fin_amp'])

FLAG_SET = int(os.environ.get('FLAG_SET', '0'))


def decoded_flags():
    """flags.tga's indices through palette table FLAG_SET, as a Blender image (rows bottom to top)."""
    import flags
    import flagtex
    table = flags.palette_tables()[FLAG_SET][1]
    idx = flagtex.indices()[::-1]
    image = bpy.data.images.new('flags-decoded', width=flagtex.W, height=flagtex.H, alpha=True)
    image.colorspace_settings.name = 'sRGB'
    px = []
    for row in idx:
        for i in row:                       # a torn texel (-1) is transparent, as ALPHA_CUTOUT makes it in the engine
            px += [table[3 * i] / 255, table[3 * i + 1] / 255, table[3 * i + 2] / 255, 1.0] if i >= 0 else [0, 0, 0, 0]
    image.pixels.foreach_set(px)
    return image


# the level's images are authored for the engine, which samples v from the top: flip v for Blender
for mat in bpy.data.materials:
    if not mat.node_tree:
        continue
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    for tex in [n for n in nodes if n.type == 'TEX_IMAGE']:
        coords = nodes.new('ShaderNodeTexCoord')
        flip = nodes.new('ShaderNodeMapping')
        flip.inputs['Scale'].default_value = (1, -1, 1)
        flip.inputs['Location'].default_value = (0, 1, 0)
        links.new(coords.outputs['UV'], flip.inputs['Vector'])
        links.new(flip.outputs['Vector'], tex.inputs['Vector'])
        tex.interpolation = 'Closest' if mat.name == 'PrayerFlag' else 'Linear'
        if mat.name == 'PrayerFlag':
            # the engine resolves each encoded index through palette table FLAG_SET; Cycles gets the decoded colours
            tex.image = decoded_flags()
            links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    if bsdf:
        bsdf.inputs['Roughness'].default_value = .85
    if bsdf and mat.name.startswith('flag') and not any(n.type == 'TEX_IMAGE' for n in nodes):
        # the flat flag colours are sRGB bytes the engine shows as they are; Blender reads a colour value as linear
        srgb = bsdf.inputs['Base Color'].default_value
        lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in srgb[:3]]
        bsdf.inputs['Base Color'].default_value = (*lin, 1)
    if mat.get('wf_opacity', 1.0) < 1.0 and bsdf:
        bsdf.inputs['Alpha'].default_value = mat['wf_opacity']
# the sky dome is a painted panorama: show it as it is, unlit
for obj in scene.objects:
    if obj.name.startswith('GompaSky') and obj.type == 'MESH':
        for slot in obj.material_slots:
            mat = slot.material
            if mat and mat.node_tree and not mat.get('_sky_done'):
                nodes, links = mat.node_tree.nodes, mat.node_tree.links
                tex = next(n for n in nodes if n.type == 'TEX_IMAGE')
                emit = nodes.new('ShaderNodeEmission')
                out = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
                links.new(tex.outputs['Color'], emit.inputs['Color'])
                links.new(emit.outputs['Emission'], out.inputs['Surface'])
                mat['_sky_done'] = True

sun = bpy.data.objects.new('RenderSun', bpy.data.lights.new('RenderSun', 'SUN'))
sun.data.energy = 3.2
sun.data.angle = math.radians(2)
sun.rotation_euler = (math.radians(52), 0, math.radians(-28))
scene.collection.objects.link(sun)
world = bpy.data.worlds.new('RenderSky')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.36, .52, .80, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.1
scene.world = world
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.seed = 20261203
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x, scene.render.resolution_y = SIZE
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
cam = bpy.data.objects.new('RenderCamera', bpy.data.cameras.new('RenderCamera'))
cam.data.sensor_fit = 'VERTICAL'
cam.data.angle = math.radians(60)
cam.data.clip_start = .05
cam.data.clip_end = 400
scene.collection.objects.link(cam)
scene.camera = cam
OUT.mkdir(parents=True, exist_ok=True)
for name in os.environ.get('FLAG_SHOTS', ','.join(SHOTS)).split(','):
    eye, look = SHOTS[name]
    cam.location = eye
    direction = [b - a for a, b in zip(eye, look)]
    from mathutils import Vector
    cam.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(OUT / (f'{name}-{TAG}.png' if not FLAG_SET else f'{name}-{TAG}-set{FLAG_SET}.png'))
    bpy.ops.render.render(write_still=True)
    print('rendered', scene.render.filepath, flush=True)
