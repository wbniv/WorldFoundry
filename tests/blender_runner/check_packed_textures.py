"""Pictures packed in a .blend are written beside the meshes at export.

blender --background --factory-startup --python check_packed_textures.py -- REPO OUT WF_CORE_DIR
Run by test_packed_pictures_are_exported (tests/test_blender_addon_export.py).
"""
from pathlib import Path
import shutil
import struct
import sys

import bpy

repo, out, core = (Path(p) for p in sys.argv[sys.argv.index('--') + 1:])
sys.path[:0] = [str(core), str(repo / 'wftools')]
from wf_blender.export_level import _load_mesh_iff, export_scene_to_lev  # noqa: E402

SCHEMA = str(repo / 'wfsource/source/oas/statplat.oad')


def tga(shade):
    return struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 8, 8, 24, 0) + bytes([shade]) * 192


def actor(name, image=None, palette=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
    mesh.uv_layers.new(name='UVMap')
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if image:
        node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = image
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        mat.node_tree.links.new(node.outputs['Color'], bsdf.inputs['Base Color'])
    if palette:
        mat['wf_texture_palette'] = True
        mat['wf_palette_texture'] = palette
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    obj['wf_schema_path'] = SCHEMA
    bpy.context.scene.collection.objects.link(obj)


def load(path, pack=True):
    image = bpy.data.images.load(str(path))
    if pack:
        image.pack()
    return image


def export(folder):
    return export_scene_to_lev(bpy.context, str(folder / 'level.lev'))


# Author the scene: one packed file, one picture painted in Blender, one packed palette
# picture no node uses, one packed picture no mesh uses, and one loose file.
bpy.ops.wm.read_factory_settings(use_empty=True)
author = out / 'author'
author.mkdir()
for i, name in enumerate(('wood', 'shared', 'unused', 'loose')):
    (author / f'{name}.tga').write_bytes(tga(10 * i + 1))
actor('Wood', load(author / 'wood.tga'))
paint = bpy.data.images.new('Paint', 8, 8)
paint.pixels[0] = 0.5
paint.pack()
actor('Painted', paint)
load(author / 'shared.tga').use_fake_user = True
actor('Palette', palette='shared.tga')
load(author / 'unused.tga').use_fake_user = True
actor('Loose', load(author / 'loose.tga', pack=False))
bpy.ops.wm.save_as_mainfile(filepath=str(author / 'scene.blend'))

# Only the .blend moves.
alone = out / 'alone'
alone.mkdir()
shutil.copy(author / 'scene.blend', alone / 'scene.blend')
shutil.rmtree(author)
bpy.ops.wm.open_mainfile(filepath=str(alone / 'scene.blend'))
ok, message = export(alone)
assert ok, message
assert (alone / 'wood.tga').read_bytes() == tga(1)
assert (alone / 'shared.tga').read_bytes() == tga(11)
assert (alone / 'Paint.png').read_bytes()[:4] == b'\x89PNG'
assert not (alone / 'unused.tga').exists() and not (alone / 'loose.tga').exists()
assert 'wrote 3 packed textures: Paint.png, shared.tga, wood.tga' in message, message
for mesh, texture in (('wood', 'wood.tga'), ('painted', 'Paint.png'), ('palette', 'shared.tga'), ('loose', 'loose.tga')):
    assert _load_mesh_iff(str(alone / f'{mesh}.iff'))[-1][0]['tex'] == texture

# Again: nothing to write, same answer.
ok, message = export(alone)
assert ok and 'packed textures' not in message, message

# Painted on since it was packed: refused until it is packed again, then our copy is replaced.
paint = bpy.data.images['Paint']
before = (alone / 'Paint.png').read_bytes()
paint.pixels[1] = 1.0
assert paint.is_dirty
ok, message = export(alone)
assert not ok and 'Paint' in message and (alone / 'Paint.png').read_bytes() == before, message
paint.pack()
ok, message = export(alone)
assert ok and (alone / 'Paint.png').read_bytes() != before, message

# Somebody edited a file: refused, and untouched.
(alone / 'wood.tga').write_bytes(tga(99))
ok, message = export(alone)
assert not ok and 'wood.tga' in message and (alone / 'wood.tga').read_bytes() == tga(99), message
print('PACKED TEXTURES OK', bpy.app.version_string)
