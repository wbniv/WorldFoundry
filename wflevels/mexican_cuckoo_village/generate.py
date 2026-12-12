"""Export Marigold Plaza's grey-box (Phase 1): the scene, the cameras, the director and the actor map, in one Blender pass.

    blender --background --python-exit-code 1 --python wflevels/mexican_cuckoo_village/generate.py

Run by build.sh in the Blender container. Before exporting it runs the plan's layout checks (layout_data.checks),
the timeline self-test and the Journey clearance gate (clearance.py), and stops on any failure. Modelled on Yule
Lads' Cove's generate.py. Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Implementation phases", row 1.
"""
import json
import math
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OAS = ROOT / 'wfsource/source/oas'
sys.path[:0] = [str(ROOT / 'wftools'), str(HERE)]
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402
import director  # noqa: E402
from scene import build  # noqa: E402
from materials import SIZE, material_for, pixels, uv_material  # noqa: E402
from clearance import check  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

problems = L.D.checks()
assert not problems, f'layout_data.py: {problems}'
tl.selftest()

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.new('marigold.tga', width=SIZE, height=SIZE, alpha=False)
image.pixels.foreach_set(pixels())
image.filepath_raw = str(HERE / 'marigold.tga')
image.file_format = 'TARGA_RAW'
image.save()
material = bpy.data.materials.new('MarigoldGrey')
material.use_nodes = True
tex = material.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = image
bsdf = next(nd for nd in material.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
material.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
material['wf_double_sided'] = False             # solid models single-sided (HOWTO frame-budget pitfall)
glow = material.copy()
glow.name = 'MarigoldGrey-glow'
glow['wf_prelit'] = True                        # the dial keeps its colour and light (and is the capture's key)
flat = material.copy()
flat.name = 'MarigoldGrey-flat'
flat['wf_double_sided'] = True                  # the backdrop sheets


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
        obj['wf_Mesh Name'] = obj['wf_original_mesh_name'] = name + '.iff'
    else:
        obj['wf_original_bbox'] = bounds or (-.05, -.05, -.05, .05, .05, .05)
        obj['wf_had_authored_bbox'] = True
    return obj


actor('Level', 'levelobj')
actor('Room', 'room', bounds=L.ROOM)
direct = actor('Director', 'director')
actor('Player', 'player', (0, -16, 0.7), **{'Visibility Mailbox': 0})
eye, look = L.FRONT[:3], L.FRONT[3:]
actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 900.,
                                  'FoggingCompleteDistance': 1000.})
actor('LookAt', 'target', look)
actor('cs_main', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
      'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': L.HITHER, 'Yon': L.YON,
      'FOV': L.FOV_V, 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', lightType='Ambient', lightRed=.55, lightGreen=.55, lightBlue=.58)
sun = actor('Sun', 'light', lightType='Directional', lightRed=.62, lightGreen=.60, lightBlue=.55)
sun.rotation_euler = (0, math.radians(40), math.radians(58))
actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0xc8d4e0})   # grey-box sky; the dome is Phase 5

scene = build()
report = check(scene.models)
for name, (m, at, cell) in scene.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    mesh.materials.append({'glow': glow, 'flat': flat, 'plain': material}[material_for(name)])
    uv = mesh.uv_layers.new(name='UVMap')
    for poly, color in zip(mesh.polygons, m.colors):
        for i in poly.loop_indices:
            atlas_u, atlas_v = uv_material(color, 0.5, 0.5)     # flat colour: every corner at its tile's centre
            uv.data[i].uv = (atlas_u, 1 - atlas_v)              # textile writes rows in image order (row 0 at the top)
    actor(name, 'platform', at, mesh, **{'Visibility Mailbox': cell})

indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
missing = [nm for nm in director.ACTORS if nm not in indices]
assert not missing, f'actors the director writes are missing: {missing}'
direct['wf_Script'] = director.script(indices)
(HERE / 'actor-map.json').write_text(json.dumps({'indices': indices}, indent=2) + '\n')
bpy.ops.wf.export_level(filepath=str(HERE / f'{L.LEVEL}.lev'))
tris = {nm: m.triangles() for nm, (m, _, _) in scene.models.items()}
back = sum(t for nm, t in tris.items() if nm.startswith('Backdrop'))
print(f'Marigold Plaza grey-box: {len(indices)} actors, {len(tris)} models, {sum(tris.values()) - back} triangles '
      f'(+{back} in the hidden backdrop trial), {L.MAX_HOUSES} houses; clearance {report}')
