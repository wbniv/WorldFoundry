"""Verify Blender helper colours, including placement roles on shared geometry."""
from pathlib import Path
import sys

import bpy

repo, out, core = map(Path, sys.argv[sys.argv.index('--') + 1:])
sys.path[:0] = [str(core), str(repo / 'wftools')]
from wf_blender.export_level import VOLUME_COLORS, style_level_volumes, style_volume

cube = bpy.context.active_object
cube['wf_schema_path'] = '//actbox.oad'
cube['wf_Model Type'] = 'Mesh'
cube.data.materials.clear()
cube.data.materials.append(bpy.data.materials.new('Paint'))
expected = {}
for schema, operation in [('actbox', ''), ('actboxor', ''), ('room', ''),
                          ('actboxor', 'Include'), ('actbox', 'Exclude')]:
    role = operation or schema
    obj = bpy.data.objects.new(role, cube.data)
    bpy.context.collection.objects.link(obj)
    obj['wf_schema_path'] = f'//{schema}.oad'
    obj['wf_Model Type'] = 'None'
    if operation:
        obj['placement_operation'] = operation
    expected[obj.name] = role

proxy = bpy.data.objects.new('collision', cube.data)
bpy.context.collection.objects.link(proxy)
assert style_volume(proxy, collision_only=True)
assert style_level_volumes(bpy.context.scene.objects) == len(expected)
expected[proxy.name] = 'collision'
path = str(out / 'volumes.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
cube = bpy.data.objects['Cube']
assert not cube.hide_render and cube.display_type != 'WIRE'
assert len(cube.data.materials) == 1 and cube.data.materials[0].name == 'Paint'
for name, role in expected.items():
    obj = bpy.data.objects[name]
    assert obj.data == cube.data and not obj.hide_select
    assert obj.hide_render and obj.display_type == 'WIRE'
    assert all(abs(a - b) < 1e-6 for a, b in zip(obj.color, VOLUME_COLORS[role]))
    if role in ('Include', 'Exclude'):
        assert obj['placement_operation'] == role
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        assert area.spaces.active.shading.wireframe_color_type == 'OBJECT'
print('VOLUME DISPLAY OK')
