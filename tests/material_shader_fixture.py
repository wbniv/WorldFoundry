"""Blender fixture for the desktop material test. Run in an isolated copy of Midnight Painters."""
from pathlib import Path
import sys

import bpy
from math import radians, tan
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "wftools"), str(root / "wflevels/midnight_painters")]
import layout
import wf_blender
from wf_blender import export_level as export

target = Path(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.load(str(target / "base.tga"))
vertices, faces = [], []
# Frame six panels in the same 16:9 front view used by material_shader_gl.py.
# Replace only Roads in the copy, accounting for its exported object origin.
eye = Vector(layout.FRONT[:3])
forward = (Vector(layout.FRONT[3:]) - eye).normalized()
right = forward.cross(Vector((0, 0, 1))).normalized()
up = right.cross(forward)
distance = 4.0
centre = eye + distance * forward - Vector((.0125, 19.9125, .055))
height = 2 * distance * tan(radians(layout.FOV_V) / 2)
pitch = height * (16 / 9) / 6
for i in range(6):
    origin = centre + (i - 2.5) * pitch * right
    vertices.extend(origin + u * pitch * right + v * height * up for u, v in
                    [(-.47, -.27), (.47, -.27), (.47, .27), (-.47, .27)])
    faces.append(tuple(range(4*i,4*i+4)))
mesh = bpy.data.meshes.new("Material slots")
mesh.from_pydata(vertices, [], faces)
obj = bpy.data.objects.new("Material slots",mesh)
bpy.context.collection.objects.link(obj)
uv = mesh.uv_layers.new()
for i, poly in enumerate(mesh.polygons):
    mat = bpy.data.materials.new("Surface")
    mat.use_nodes = True
    nt = mat.node_tree
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = image
    nt.links.new(node.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    mat['wf_double_sided'] = True
    if i:
        mat.wf_shader_picker = 'IMPA'
        mat.wf_relief = 'test_ridge.tga'
        mat.wf_STRN = 0 if i == 5 else .9
        mat.wf_RGHN = .2 if i == 3 else .8
        mat.wf_GLOS = .7
    mesh.materials.append(mat)
    poly.material_index = i
    for index,(u,v) in zip(poly.loop_indices, [(0,0),(1,0),(1,1),(0,1)]):
        uv.data[index].uv = (.5,.5) if i==4 else (1-u if i==3 else u,v)
path = str(target / 'roads.iff')
assert export._write_mesh_iff(obj, path)
slots = export._load_mesh_iff(path)[-1]
assert len(slots) == 6 and 'shader' not in slots[0]
assert slots[1] == slots[2] and slots[1] != slots[3]
assert slots[5]['shader']['wf_STRN'] == 0
assert export._make_blender_material("Imported",slots[1],image.filepath).wf_shader_picker == 'IMPA'
