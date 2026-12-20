"""Export Lantern Bridge: the town, the troupe, the skydome, the director and the actor map, in one Blender pass.

    blender --background --python-exit-code 1 --python wflevels/lantern_bridge/generate.py

Plan: docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md. Modelled on the Dutch village's generate.py.
"""
import json
import math
import os
from pathlib import Path
import subprocess
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / 'wfsource/source/oas'
sys.path[:0] = [str(ROOT / 'wftools'), str(HERE), str(HERE.parent / 'clock_common')]
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402
import director  # noqa: E402
from town import build  # noqa: E402
from materials import SIZE, pixels, uv_material  # noqa: E402
from clearance import check  # noqa: E402
import sky_dome  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.new('lantern.tga', width=SIZE, height=SIZE, alpha=False)
image.pixels.foreach_set(pixels())
image.filepath_raw = str(HERE / 'lantern.tga')
image.file_format = 'TARGA_RAW'
image.save()
material = bpy.data.materials.new('LanternBridge')
material.use_nodes = True
tex = material.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = image
material.node_tree.links.new(tex.outputs['Color'], material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
# Budget probes (plan "Built", Device): LANTERN_DOUBLE_SIDED=1 restores the Dutch village's double-sided material,
# LANTERN_SKY_LAYERS=1 or 0 draws only the night dome or none, LANTERN_STILL=1 makes Still the default camera.
material['wf_double_sided'] = os.environ.get('LANTERN_DOUBLE_SIDED') == '1'
glow = material.copy()
glow.name = 'LanternBridge-glow'
glow['wf_prelit'] = True


# Four transparent sprays share the remaining 512 x 256 region of the 1024-square page.
sprays = bpy.data.images.load(str(HERE / 'willow.png'))
sprays.scale(512, 256)
sprays.filepath_raw = str(HERE / 'willow.tga')
sprays.file_format = 'TARGA_RAW'
sprays.save()
foliage = material.copy()
foliage.name = 'LanternBridge-willow'
foliage.node_tree.nodes.get(tex.name).image = sprays
foliage['wf_double_sided'] = True
foliage['wf_alpha_cutout'] = True


def actor(name, cls, at=(0, 0, 0), data=None, bounds=None, **fields):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = at
    schema = OAS / (cls + '.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {'Mobility': 'Anchored', 'Model Type': 'Mesh' if data else 'None', 'Mass': 0., 'Visibility Mailbox': 1,
              'Moves Between Rooms': 'False', 'Script': '', 'Number Of Local Mailboxes': 0, 'Script Controls Input': 'False'}
    for k, v in {**values, **fields}.items():
        obj['wf_' + k] = v
    if data:
        obj['wf_Mesh Name'] = ''  # automatic mesh naming and content reuse
    else:
        obj['wf_original_bbox'] = bounds or (-.05, -.05, -.05, .05, .05, .05)
        obj['wf_had_authored_bbox'] = True
    return obj


actor('Level', 'levelobj')
actor('Room', 'room', bounds=(-36, -36, -6, 36, 36, 32))
direct = actor('Director', 'director')
actor('Player', 'player', (0, -2, .7), **{'Visibility Mailbox': 0})
eye, look = L.FRONT[:3], L.FRONT[3:]
actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 100.,
                                  'FoggingCompleteDistance': 150.})
actor('LookAt', 'target', look)
actor('cs_wide', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
      'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': .12, 'Yon': 110.,
      'FOV': 60., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', lightType='Ambient', lightRed=.62, lightGreen=.62, lightBlue=.60)
sun = actor('Sun', 'light', lightType='Directional', lightRed=.78, lightGreen=.76, lightBlue=.69)
sun.rotation_euler = (0, math.radians(42), math.radians(64))
actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0xa9c4d4})
# LANTERN_NO_SETTINGS=1 leaves the settings holder out, for a frame-rate probe on an engine that predates its type:
# the director then reads every setting's default (property@ answers "not valid").
PROBE = os.environ.get('LANTERN_NO_SETTINGS') == '1'
holder = None if PROBE else actor('LanternBridgeSettings', 'lanternbridgesettings', **{'Editor Label': 'Lantern Bridge'})

willow_sprays = {name for tree in range(len(L.WILLOWS)) for name in L.willow_groups(tree)}
town = build()
check(town.models)
rest, _ = tl.frame(10, 8, 0)
for name, (m, at, cell) in town.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    lit = name.startswith(('LitWindows', 'LanternLit', 'LanternReflections'))
    spray = name in willow_sprays
    mesh.materials.append(foliage if spray else glow if lit else material)
    uv = mesh.uv_layers.new(name='UVMap')
    for poly, color in zip(mesh.polygons, m.colors):
        if spray:
            # Inset the spray edges to avoid sampling the neighbouring tile.
            tile, top, bottom = color
            left, right = (tile + .012) / 4, (tile + .988) / 4
            for i, point in zip(poly.loop_indices, ((left, top), (left, bottom), (right, bottom), (right, top))):
                uv.data[i].uv = point
            continue
        # Project along the dominant normal so roofs and walls keep their pattern's scale.
        axes = sorted(range(3), key=lambda j: abs(poly.normal[j]))[:2]
        axes.sort()
        coords = [tuple(m.vertices[mesh.loops[i].vertex_index][j] for j in axes) for i in poly.loop_indices]
        low = tuple(map(min, zip(*coords)))
        high = tuple(map(max, zip(*coords)))
        for i, p in zip(poly.loop_indices, coords):
            u, v = ((p[j] - low[j]) / max(.0001, high[j] - low[j]) for j in (0, 1))
            atlas_u, atlas_v = uv_material(color, u, v)
            uv.data[i].uv = (atlas_u, 1 - atlas_v)         # textile writes rows in image order (row 0 at the top)
    obj = actor(name, 'platform', at, mesh, **{'Visibility Mailbox': cell})
    obj.rotation_euler = tuple(rest.get((name, k), 0.0) * math.tau for k in 'abc')

# The skydome (HOWTO standard): misty Jiangnan hills and still water all round, inside the room and the far clip.
sky_dome.build(ROOT, HERE, 'lantern-panorama-source.png', 'LanternSky', L.SKY_CELLS, radius=34, centre_z=3.5,
               height=24, horizon_v=.80)
layers = int(os.environ.get('LANTERN_SKY_LAYERS', '3'))
for kind in ('Night', 'Day', 'Warm')[layers:] if layers < 3 else ():
    bpy.data.objects['LanternSky' + kind]['wf_Visibility Mailbox'] = 0      # never drawn
if os.environ.get('LANTERN_STILL') == '1':
    director.SETTINGS = (('still', 'Camera motion', 1),) + director.SETTINGS[1:]
indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
missing = [n for n in director.ACTORS if n not in indices and not (PROBE and n == 'LanternBridgeSettings')]
assert not missing, f'actors the director writes are missing: {missing}'
schema = str(OAS / 'lanternbridgesettings.oad')
catalog = json.loads(subprocess.check_output([ROOT / 'wftools/wf_attr_edit/target/release/catalog', schema], text=True))
fields = {f['key']: f['index'] for f in catalog['fields'] if f['width']}
if PROBE:
    indices['LanternBridgeSettings'] = 0
direct['wf_Script'] = director.script(indices, fields)
(HERE / 'actor-map.json').write_text(json.dumps({'indices': indices, 'fields': fields}, indent=2) + '\n')
bpy.ops.wf.export_level(filepath=str(HERE / 'lantern_bridge.lev'))
tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in town.models.values())
print(f'Lantern Bridge: {len(indices)} actors, {tris} town triangles')
