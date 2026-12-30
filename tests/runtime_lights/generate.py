"""Blender: a small level that uses every runtime light. A brushed shield with a relief picture on the left, three beads on
the right, one lamp, and a ring that stops its light. Run by run.sh: generate.py OUT_DIR VARIANT (VARIANTS below)."""
from pathlib import Path
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'wftools'), str(ROOT / 'wftools/wf_blender')]
import relief  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

out, variant = Path(sys.argv[-2]), sys.argv[-1]
LAMP = {'Lamp reach': 30., 'Lamp power': 50., 'Lamp limit': 1.5}
VARIANTS = {                                             # what the lamp is; 'near' is the one the others are compared with
    'near': LAMP, 'sun': {}, 'spot': {**LAMP, 'Lamp cone': 24.}, 'strip': {**LAMP, 'Lamp length': 5.},
    'shadow': {**LAMP, 'Lamp shadows': 'True'},
}
OAS = ROOT / 'wfsource/source/oas'
bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()

# The shield: 128 texels across, brushed round its centre, with a boss, six rivets and three grooves.
N, RADIUS = 128, 1.3
x, y = np.meshgrid((np.arange(N) - (N - 1) / 2) / (N / 2), (np.arange(N) - (N - 1) / 2) / (N / 2))
r, texel = np.hypot(x, y), 2 / N
height = np.zeros((N, N))
dome = lambda d, size: .45 * size * (1 - np.clip(d / size, 0, 1) ** 2)
height += dome(r, .26)
for k in range(6):
    height += dome(np.hypot(x - .62 * math.cos(k * math.pi / 3), y - .62 * math.sin(k * math.pi / 3)), .10)
for ring in (.40, .82, .92):
    height -= .8 * np.clip(.03 - abs(r - ring), 0, None)


def picture(name, rgb):
    image = bpy.data.images.new(name, N, N, alpha=True)
    full = np.dstack([rgb, np.full((N, N), 255, np.uint8)])
    image.pixels.foreach_set((full[::-1].astype(np.float32) / 255).ravel())
    image.filepath_raw, image.file_format = str(out / (name + '.tga')), 'TARGA'
    image.save()
    return image


base = picture('shield', np.broadcast_to(np.array((150, 104, 48), np.uint8), (N, N, 3)))
picture('shield-relief', relief.along_grain(relief.slopes(height, (texel, texel)), 'centre'))


def material(name, group, rgb, image=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    if image:
        node = mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image = image
        mat.node_tree.links.new(node.outputs['Color'], shader.inputs['Base Color'])
        mat['wf_relief'] = 'shield-relief.tga'
    mat['wf_double_sided'] = True
    mat['wf_shader'], mat['wf_GRUP'], mat['wf_SHIN'] = 'METL', group, 1.
    return mat


def actor(name, cls, data=None, pos=(0, 0, 0), fields=None, bounds=None, schema=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = schema or OAS / (cls + '.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {'Mobility': 'Anchored', 'Mass': 0.0, 'Model Type': 'Mesh' if data else 'None', 'Visibility Mailbox': 1 if data else 0,
              'Script': '', 'Script Controls Input': 'False', 'Moves Between Rooms': 'False', 'Number Of Local Mailboxes': 0, **(fields or {})}
    for key, value in values.items():
        obj['wf_' + key] = value
    if data:
        obj['wf_Mesh Name'] = obj['wf_original_mesh_name'] = name + '.iff'
    if bounds or not data:
        obj['wf_original_bbox'] = tuple(bounds or (-.05, -.05, -.05, .05, .05, .05))
        obj['wf_had_authored_bbox'] = True
    return obj


def shield():
    """A flat square facing the viewer, one corner grain round its centre: 24 x 24 cells, so the direction turns smoothly."""
    n = 24
    at = lambda i: -RADIUS + 2 * RADIUS * i / n
    data = bpy.data.meshes.new('Shield')
    data.from_pydata([(at(i), 0, at(j)) for j in range(n + 1) for i in range(n + 1)], [],
                     [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)
                      for j in range(n) for i in range(n) if math.hypot(i - (n - 1) / 2, j - (n - 1) / 2) < n / 2])
    data.materials.append(material('shield', 0, (1, 1, 1), base))
    data.uv_layers.new(name='UVMap')
    data.attributes.new('wf_grain', 'FLOAT_VECTOR', 'CORNER')
    data.attributes.new('wf_normal', 'FLOAT_VECTOR', 'CORNER')            # Phong and Cel ask for these, even on a flat part
    uv, grain = data.uv_layers['UVMap'], data.attributes['wf_grain']      # after all exist: adding one moves the others
    for corner in data.attributes['wf_normal'].data:
        corner.vector = (0, -1, 0)
    for poly in data.polygons:
        for loop, v in zip(poly.loop_indices, poly.vertices):
            p = data.vertices[v].co
            uv.data[loop].uv = ((1 + (p.x / RADIUS + 1) / 2 * (N - 2)) / N, (1 + (p.z / RADIUS + 1) / 2 * (N - 2)) / N)
            way = poly.normal.cross(p)
            grain.data[loop].vector = way.normalized() if way.length > 1e-4 else Vector((1, 0, 0))
    return data


def bead(name, radius, rgb):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=radius)
    made = bpy.context.object
    data = made.data.copy()
    bpy.data.objects.remove(made)
    data.materials.clear()
    data.materials.append(material(name, 1, rgb))
    normal = data.attributes.new('wf_normal', 'FLOAT_VECTOR', 'CORNER')
    for poly in data.polygons:
        for loop, v in zip(poly.loop_indices, poly.vertices):
            normal.data[loop].vector = data.vertices[v].co.normalized()
    return data


actor('Level', 'levelobj')
actor('Room', 'room', bounds=(-20, -20, -20, 20, 20, 20))
actor('Director', 'director')
actor('Player', 'player', pos=(0, 12, 0))
actor('Camera', 'camera', pos=(0, -4.2, 0), fields={'Watercolor': 'True', 'Mobility': 'Camera', 'Moves Between Rooms': 'True',
                                                  'FoggingStartDistance': 900., 'FoggingCompleteDistance': 1000.})
actor('LookAt', 'target')
actor('Shot', 'camshot', pos=(0, -4.2, 0), fields={'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
      'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': 1., 'Yon': 100., 'FOV': 50., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', fields={'lightType': 'Ambient', 'lightRed': .25, 'lightGreen': .25, 'lightBlue': .25})
place = Vector((-.6, -4.5, 3.))
lamp = actor('Lamp', 'light', pos=place, fields={'lightType': 'Lamp', 'lightRed': .7, 'lightGreen': .62, 'lightBlue': .5,
                                                 'Lamp shadows': 'False', **VARIANTS[variant]})
lamp.rotation_euler = (Vector((-.3, 0, 0)) - place).to_track_quat('X', 'Z').to_euler()
hoop = actor('Hoop', 'light', pos=place * .5, fields={'lightType': 'Blocker', 'Blocker shape': 'Ring', 'Blocker radius': .5,
                                                      'Blocker inner radius': .3, 'Blocker length': .05})
hoop.rotation_euler = place.to_track_quat('Z', 'Y').to_euler()
actor('Background', 'matte', fields={'Matte Type': 'Color', 'Background Color': 0x101820})
actor('TourbillonSettings', 'tourbillonsettings', schema=out / 'oas/tourbillonsettings.oad')
actor('Shield', 'platform', shield(), pos=(-1.6, 0, 0))
for n, (radius, z, rgb) in enumerate(((.7, .7, (.62, .64, .66)), (.45, -.55, (.72, .45, .18)), (.3, -1.35, (.5, .1, .12)))):
    actor(f'Bead{n}', 'platform', bead(f'Bead{n}', radius, rgb), pos=(1.7, 0, z))
bpy.ops.wf.export_level(filepath=str(out / 'runtime_lights.lev'))
