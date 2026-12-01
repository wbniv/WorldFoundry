"""Spike: what does a wall of rippling prayer flags cost? (Cloudgate Gompa, before the grey-box.)

Every variant shows the same 240 flags (12 strings of 20; strings 10 and 11 are triangular
pennants). WF_FLAG_VARIANT picks how they move:

    static   fine mesh, one actor per string, no motion (the baseline)
    deform   fine mesh (3 x 2 quads a flag), one actor per string, fin-deform ripple
    deformlo coarse mesh (1 x 2 quads a flag), the same
    pivot    one rigid actor per flag, swung about the cord
    segment  one rigid actor per five flags, swung about the cord
"""
import math
import os
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / 'wftools')]
import wf_blender
import wf_core
from wf_blender.export_level import _seed_defaults

VARIANT = os.environ.get('WF_FLAG_VARIANT', 'deform')
assert VARIANT in ('static', 'deform', 'deformlo', 'pivot', 'segment'), VARIANT
NAME = 'flag_spike_' + VARIANT
OAS = ROOT / 'wfsource/source/oas'
STRINGS, FLAGS = 12, 20
PITCH, WIDTH, HEIGHT = .46, .42, .46
COLOURS = ((.18, .44, .82), (.93, .93, .90), (.76, .20, .17), (.25, .56, .31), (.89, .71, .17))

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()


def material(index, rgb):
    mat = bpy.data.materials.new(f'flag{index}')
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    mat['wf_prelit'] = True
    mat['wf_double_sided'] = True
    return mat


MATERIALS = [material(i, c) for i, c in enumerate(COLOURS)]


def actor(name, cls, data=None, pos=(0, 0, 0), fields=None, bounds=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = OAS / (cls + '.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {'Mobility': 'Anchored', 'Mass': 0.0, 'Model Type': 'Mesh' if data else 'None',
              'Visibility Mailbox': 1 if data else 0, 'Script': '', 'Script Controls Input': 'False',
              'Moves Between Rooms': 'False', 'Number Of Local Mailboxes': 0}
    values.update(fields or {})
    for key, value in values.items():
        obj['wf_' + key] = value
    if data:
        obj['wf_Mesh Name'] = name + '.iff'
        obj['wf_original_mesh_name'] = name + '.iff'
    if bounds or not data:
        obj['wf_original_bbox'] = tuple(bounds or (-.05, -.05, -.05, .05, .05, .05))
        obj['wf_had_authored_bbox'] = True
    return obj


def flag_mesh(name, flags, columns, rows, triangular):
    """flags: [(x of left edge, colour index)]. The cord is z=0 and the cloth hangs down.
    UV is what fin-deform reads: u = place along the whole string, v = 0 at the cord, 1 at the tip."""
    verts, uvs, faces, colours = [], [], [], []
    span = STRINGS and FLAGS*PITCH
    for left, colour in flags:
        base = len(verts)
        for r in range(rows + 1):
            v = r/rows
            for c in range(columns + 1):
                q = c/columns
                taper = (1 - v*.92) if triangular else 1.0
                x = left + WIDTH/2 + (q - .5)*WIDTH*taper
                verts.append((x, 0, -HEIGHT*v))
                uvs.append((min(1, max(0, (x + span/2)/span)), v))
        for r in range(rows):
            for c in range(columns):
                a = base + r*(columns + 1) + c
                faces.append((a, a + 1, a + columns + 2, a + columns + 1))
                colours.append(colour)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for mat in MATERIALS:
        mesh.materials.append(mat)
    layer = mesh.uv_layers.new(name='FinWeights')
    for poly, colour in zip(mesh.polygons, colours):
        poly.material_index = colour
        for li in poly.loop_indices:
            layer.data[li].uv = uvs[mesh.loops[li].vertex_index]
    mesh.update()
    return mesh


actor('Level', 'levelobj')
actor('Room', 'room', bounds=(-20, -20, -10, 20, 20, 15))
director = actor('Director', 'director')
actor('Player', 'player', pos=(0, 0, -5), fields={'Visibility Mailbox': 0})
actor('Camera', 'camera', pos=(0, -10.5, 0), fields={'Mobility': 'Camera', 'Moves Between Rooms': 'True',
      'FoggingStartDistance': 900., 'FoggingCompleteDistance': 1000.})
actor('LookAt', 'target', pos=(0, 0, 0))
actor('cs_wide', 'camshot', pos=(0, -10.5, 0), fields={'Follow': 'LookAt', 'Target': 'LookAt',
      'Track Object': 'LookAt', 'Rotation': 'Fixed', 'Position X': 'Absolute', 'Position Y': 'Absolute',
      'Position Z': 'Absolute', 'Hither': .5, 'Yon': 100., 'FOV': 55., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', fields={'lightType': 'Ambient', 'lightRed': .9, 'lightGreen': .9, 'lightBlue': .9})
actor('Background', 'matte', fields={'Matte Type': 'Color', 'Background Color': 0x34507a})

moving = []
half = FLAGS*PITCH/2
for s in range(STRINGS):
    z = 3.4 - s*.58
    flags = [(-half + i*PITCH, (i + s) % 5) for i in range(FLAGS)]
    triangular = s >= STRINGS - 2
    if VARIANT in ('static', 'deform', 'deformlo'):
        mesh = flag_mesh(f'string{s:02}', flags, 1 if VARIANT == 'deformlo' else 3, 2, triangular)
        moving.append(actor(f'String{s:02}', 'platform', mesh, pos=(0, 0, z)))
    else:
        group = 1 if VARIANT == 'pivot' else 5
        for start in range(0, FLAGS, group):
            part = flags[start:start + group]
            centre = (part[0][0] + part[-1][0] + WIDTH)/2
            mesh = flag_mesh(f'part{s:02}_{start:02}', [(x - centre, c) for x, c in part], 1, 1, triangular)
            moving.append(actor(f'Part{s:02}_{start:02}', 'platform', mesh, pos=(centre, 0, z)))

indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
first = indices[moving[0].name]
assert [indices[o.name] for o in moving] == list(range(first, first + len(moving)))
count = len(moving)
lines = [f'{indices["cs_wide"]} INDEXOF_CAMSHOT write-mailbox',
         ': fs-t INDEXOF_WALL_SECOND read-mailbox ;']
if VARIANT in ('deform', 'deformlo'):
    # phase amplitude sweep spread actor fin-deform; each string starts at its own phase
    lines += [': fs-one ( i -- ) 600 write-mailbox',
              '  fs-t .9 * 600 read-mailbox .19 * +',
              f'  .16 .03 1 600 read-mailbox {first} + fin-deform ;']
elif VARIANT in ('pivot', 'segment'):
    step = .047 if VARIANT == 'pivot' else .23
    lines += [': fs-one ( i -- ) dup 600 write-mailbox',
              f'  {step} * fs-t .9 * + sin-rev .07 *',
              f'  INDEXOF_ROTATION_A 600 read-mailbox {first} + write-actor-mailbox ;']
if VARIANT != 'static':
    lines.append(f': fs-all 0 601 write-mailbox begin 601 read-mailbox fs-one 601 read-mailbox 1 + dup 601 write-mailbox {count} = until ;')
    lines.append('fs-all')
# Device run: the five variants are one bundle in this order; each plays for HOLD seconds and
# loads the next (the level-chain mailboxes), so one install and one job measure all of them.
ORDER = ('static', 'deform', 'deformlo', 'pivot', 'segment')
HOLD = int(os.environ.get('WF_FLAG_HOLD', '35'))
here = ORDER.index(VARIANT)
if here + 1 < len(ORDER):
    lines += [': fs-now INDEXOF_WALL_MINUTE read-mailbox 60 * INDEXOF_WALL_SECOND read-mailbox + ;',
              f'610 read-mailbox {here + 1} = if else fs-now 611 write-mailbox {here + 1} 610 write-mailbox then',
              f'fs-now 611 read-mailbox - dup 0 < if 3600 + then {HOLD} > if {here + 1} 5000 write-mailbox 1 1905 write-mailbox then']
director['wf_Script'] = '\n'.join(lines) + '\n'

(HERE/'actors.txt').write_text(f'{VARIANT}: {count} flag actors, '
                              f'{sum(len(o.data.polygons)*2 for o in moving)} triangles (before double-siding)\n')
out = HERE.parent/NAME
out.mkdir(exist_ok=True)
(out/f'{NAME}-standalone.iff.txt').write_text(
    (ROOT/'wflevels/globe_sun_ring/globe_sun_ring-standalone.iff.txt').read_text().replace('globe_sun_ring', NAME))
bpy.ops.wf.export_level(filepath=str(out/f'{NAME}.lev'))
print((HERE/'actors.txt').read_text())
