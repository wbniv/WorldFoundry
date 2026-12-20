"""Run inside Blender from test_pose_chunk.py."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import rig
from wf_blender.export_level import _encode_mesh_iff
from wf_blender.pose_chunk import collect

bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new('Seams')
mesh.from_pydata([(0, 0, 0)]*3 + [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)], [],
                 [(0, 3, 4), (1, 4, 5), (2, 5, 6), (0, 6, 3)])
mesh.update()
obj = bpy.data.objects.new('Seams', mesh)
bpy.context.scene.collection.objects.link(obj)
obj['wf_pose'] = True
arm = rig(obj)
obj.vertex_groups['root'].remove([1])
obj.vertex_groups['left'].add([1], 1, 'REPLACE')
mesh.attributes.new('wf_wave_offset', 'FLOAT_VECTOR', 'POINT').data[2].vector.x = 1
uv = mesh.uv_layers.new()
for i, loop in enumerate(uv.data):
    loop.uv = (.5 if i == 9 else 0, 0)
arm.location.x = 1
arm.scale = (2, 2, 2)
bpy.context.view_layer.update()
joints, _, _ = collect(obj)
assert joints[0][1:4] == (65536, 0, 0)
assert joints[1][1] == round((1 - 2*.52)*65536)
first = _encode_mesh_iff(obj, 'seams.iff')
assert first == _encode_mesh_iff(obj, 'seams.iff')
(Path(sys.argv[-1])/'seams.iff').write_bytes(first)
arm.scale.z = 3
bpy.context.view_layer.update()
try:
    collect(obj)
except ValueError as error:
    assert 'uniform scale' in str(error)
else:
    raise AssertionError('accepted non-uniform scale')
