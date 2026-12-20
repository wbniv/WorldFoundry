"""Export Yule Lads' Cove's grey-box: the scene, the cast, the director and the actor map, in one Blender pass.

    blender --background --python-exit-code 1 --python wflevels/iceland_cuckoo_village/generate.py

Run by build.sh in the Blender container. Plan: docs/plans/2026-12-02-icelandic-cuckoo-village.md (build gate 2).
Modelled on Lantern Bridge's generate.py; the IcelandVillageSettings holder carries the level's settings (phase 5).
"""
import json
import math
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
from scene import build  # noqa: E402
from materials import SIZE, material_for, pixels, uv_material  # noqa: E402
from clearance import check  # noqa: E402
import sky_dome  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

problems = L.site_obstructions()
if problems:
    raise ValueError('House placement: ' + '; '.join(problems))

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.new('iceland.tga', width=SIZE, height=SIZE, alpha=False)
image.pixels.foreach_set(pixels())
image.filepath_raw = str(HERE / 'iceland.tga')
image.file_format = 'TARGA_RAW'
image.save()
material = bpy.data.materials.new('IcelandCove')
material.use_nodes = True
tex = material.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = image
bsdf = next(nd for nd in material.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
material.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
material['wf_double_sided'] = False
glow = material.copy()
glow.name = 'IcelandCove-glow'
glow['wf_prelit'] = True                       # lit windows, lamps and the dial keep their light at night (HOWTO skydome step 6)
flat = material.copy()
flat.name = 'IcelandCove-flat'
flat['wf_double_sided'] = True                 # models built from loose flat faces (water, foam, grass) (HOWTO cast1 pitfall)
smoke_image = bpy.data.images.load(str(ROOT / 'wflevels/monastery_village/textures/src/chimney-smoke.png'), check_existing=True)
smoke_image.scale(128, 128)
smoke_image.filepath_raw = str(HERE / 'iceland-smoke.tga')
smoke_image.file_format = 'TARGA_RAW'
smoke_image.save()
smoke = bpy.data.materials.new('IcelandCove-smoke')
smoke.use_nodes = True
smoke_tex = smoke.node_tree.nodes.new('ShaderNodeTexImage')
smoke_tex.image = smoke_image
smoke.node_tree.links.new(smoke_tex.outputs['Color'], smoke.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
smoke['wf_double_sided'] = True
smoke['wf_alpha_cutout'] = True
smoke['wf_opacity'] = L.SMOKE_OPACITY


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
actor('Room', 'room', bounds=L.ROOM)
direct = actor('Director', 'director')
actor('Player', 'player', (0, -6, .7), **{'Visibility Mailbox': 0})
eye, look = L.FRONT[:3], L.FRONT[3:]
actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 100.,
                                  'FoggingCompleteDistance': 150.})
actor('LookAt', 'target', look)
actor('cs_wide', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
      'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': L.HITHER, 'Yon': 110.,
      'FOV': L.FOV_V, 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', lightType='Ambient', lightRed=.64, lightGreen=.63, lightBlue=.62)
sun = actor('Sun', 'light', lightType='Directional', lightRed=.78, lightGreen=.76, lightBlue=.69)
sun.rotation_euler = (0, math.radians(40), math.radians(58))
# The user-controlled settings object (docs/level-building.md, "Adding a settings object to a level", step 6): an empty
# actor of the level's own settings type, inside the room. Its fields are read by the director (step 7).
actor(L.SETTINGS_TYPE, L.SETTINGS_TYPE.lower(), (0, -6, 0.5), **{'Editor Label': "Yule Lads' Cove"})
actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0x9fb8c8})   # behind the dome; never seen

scene = build()
check(scene.models)
rest, _ = tl.frame(10, 8, 0)
for name, (m, at, cell) in scene.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    # lit windows and the dial keep their light at night (HOWTO: the dial stays readable at night); the chimney smoke
    # is translucent (materials.material_for)
    mesh.materials.append({'glow': glow, 'flat': flat, 'smoke': smoke, 'plain': material}[material_for(name)])
    uv = mesh.uv_layers.new(name='UVMap')
    for poly, color in zip(mesh.polygons, m.colors):
        # Project along the dominant normal so every face lands inside its colour's tile.
        axes = sorted(range(3), key=lambda j: abs(poly.normal[j]))[:2]
        axes.sort()
        coords = [tuple(m.vertices[mesh.loops[i].vertex_index][j] for j in axes) for i in poly.loop_indices]
        low = tuple(map(min, zip(*coords)))
        high = tuple(map(max, zip(*coords)))
        for i, p in zip(poly.loop_indices, coords):
            u, v = ((p[j] - low[j]) / max(.0001, high[j] - low[j]) for j in (0, 1))
            atlas_u, atlas_v = (u, v) if name.startswith('Smoke') else uv_material(color, u, v)
            uv.data[i].uv = (atlas_u, 1 - atlas_v)         # textile writes rows in image order (row 0 at the top)
    obj = actor(name, 'platform', at, mesh, **{'Visibility Mailbox': cell})
    obj.rotation_euler = tuple(rest.get((name, k), 0.0) * math.tau for k in 'abc')

# The skydome (HOWTO standard): open Atlantic, distant low volcanic slopes and cloud, painted by paint_sky.py.
sky_dome.build(ROOT, HERE, 'iceland-panorama-source.png', 'IcelandSky', L.SKY_CELLS, radius=L.SKY['radius'],
               centre_z=L.SKY['centre_z'], height=L.SKY['height'], horizon_v=L.SKY['horizon_v'],
               alternate=('IcelandSkyLow', L.LOW_SKY_CELLS, L.LOW_SKY_SEGMENTS, L.LOW_SKY_RINGS),
               layer_scales=(1.0, 1.0, 1.0), transparent_base=True)
indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
missing = [n for n in director.ACTORS if n not in indices]
assert not missing, f'actors the director writes are missing: {missing}'
catalog = json.loads(subprocess.check_output([ROOT / 'wftools/wf_attr_edit/target/release/catalog',
                                              str(OAS / (L.SETTINGS_TYPE.lower() + '.oad'))], text=True))
fields = {f['key']: f['index'] for f in catalog['fields'] if f['width']}
direct['wf_Script'] = director.script(indices, fields)
(HERE / 'actor-map.json').write_text(json.dumps({'indices': indices, 'fields': fields}, indent=2) + '\n')
bpy.ops.wf.export_level(filepath=str(HERE / 'iceland_cuckoo_village.lev'))
tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in scene.models.values())
print(f"Yule Lads' Cove: {len(indices)} actors, {tris} triangles (without the dome)")
