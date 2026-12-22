"""Exercise actual Blender MODL serialization, name resolution and preflight."""
from pathlib import Path
import sys

import bpy

repo, out, core = map(Path, sys.argv[sys.argv.index('--')+1:])
sys.path[:0] = [str(core), str(repo/'wftools')]
from wf_blender.export_level import export_scene_to_lev, _plan_mesh_exports

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
level = out/'test.lev'


def actor(name, filename='', mesh=None):
    if mesh is None:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0,0,0), (1,0,0), (0,1,0)], [], [(0,1,2)])
        mesh.uv_layers.new(name='UVMap')
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj['wf_schema_path'] = str(repo/'wfsource/source/oas/statplat.oad')
    obj['wf_Mesh Name'] = filename
    return obj


a = actor('Birch')
b = actor('Oak')
b.location.x = 4
c = actor('Linked', mesh=b.data)
# A box-only instance must leave the slope of its linked neighbour intact.
c['wf_collision_box_only'] = True
helper = actor('Helper')
helper['wf_original_mesh_name'] = ''
scene.view_layers[0].update()
assert export_scene_to_lev(bpy.context, str(level))[0]
assert level.read_text().count('"birch.iff"') == 3
actors = level.read_text().split("{ 'OBJ'")[1:]
for obj in (b, c):
    chunk = next(chunk for chunk in actors if f'"{obj.name}"' in chunk)
    assert ('"slopeA"' in chunk) == (obj == b)
assert a['wf_Mesh Name'] == ''
c['wf_Mesh Name'] = 'Oak.IFF'
d = actor('Fourth', 'oak.iff')
assert export_scene_to_lev(bpy.context, str(level))[0]
assert level.read_text().count('"oak.iff"') == 4
before = {p:p.read_bytes() for p in out.iterdir()}
assert export_scene_to_lev(bpy.context, str(level))[0]
assert before == {p:p.read_bytes() for p in out.iterdir()}
d.data.uv_layers.active.data[0].uv.x = .5
ok, error = export_scene_to_lev(bpy.context, str(level))
assert not ok and all(s in error for s in ('Fourth','Linked','oak.iff','byte')), error
assert before == {p:p.read_bytes() for p in out.iterdir()}
d['wf_Mesh Name'] = ''
a['wf_Mesh Name'] = 'elm.iff'
objects = list(scene.objects)
plan = _plan_mesh_exports(objects, '', str(out))
assert plan == _plan_mesh_exports(objects[::-1], '', str(out))
assert plan[0] == {'Birch':'elm.iff','Oak':'elm.iff','Fourth':'fourth.iff','Linked':'oak.iff'}
helper['wf_Mesh Name'] = 'missing.iff'
assert not export_scene_to_lev(bpy.context, str(level))[0]
helper['wf_Mesh Name'] = '../escape.iff'
assert not export_scene_to_lev(bpy.context, str(level))[0]
helper['wf_Mesh Name'] = 'oak.iff'
helper.data['wf_bbox_proxy'] = True
ok, message = export_scene_to_lev(bpy.context, str(level))
assert ok, message
assert (out/'oak.iff').read_bytes() == before[out/'oak.iff']
library = out/'library'
library.mkdir()
(library/'OAK.IFF').write_bytes(b'other scene')
ok, message = export_scene_to_lev(bpy.context, str(level), str(library))
assert not ok and 'oak.iff' in message
assert (library/'OAK.IFF').read_bytes() == b'other scene'
helper['wf_Mesh Name'] = ''
ok, message = export_scene_to_lev(bpy.context, str(level), str(library))
assert not ok and 'shared library' in message
print('MESH REUSE OK')
