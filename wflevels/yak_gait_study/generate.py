"""Export the yak gait study: Cloudgate Gompa's lead caravan yak (body and four leg models, the village's own meshes
and yak sheet), a striped ground, a tracking camera and the director, in one Blender pass.

    blender --background --python-exit-code 1 --python wflevels/yak_gait_study/generate.py

Plan: docs/plans/2026-12-03-yak-gait-study.md. Modelled on wflevels/flag_spike (a study) and the village's generator.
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
import gait  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

NAME = 'yak_gait_study'
town, yaktex = gait.village('town', 'yaktex')

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()

yak_image = bpy.data.images.new('yak.tga', width=yaktex.W, height=yaktex.H, alpha=False)
yak_image.pixels.foreach_set(yaktex.pixels())
yak_image.filepath_raw = str(HERE / 'yak.tga')
yak_image.file_format = 'TARGA_RAW'
yak_image.save()


def yak_material(name, double, cutout=False):
    """As the village's generator: the yak sheet, solid parts single-sided, loose fur locks double-sided, and the close
    yaks' locks also alpha-cut (black texels are holes)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = yak_image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat['wf_double_sided'] = double
    mat['wf_alpha_cutout'] = cutout
    return mat


def flat(name, rgb):
    mat = bpy.data.materials.new(name)
    mat['wf_double_sided'] = True
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    mat['wf_prelit'] = True
    return mat


YAK_MATS = (yak_material('Yak', False), yak_material('Yak-fur', True), yak_material('Yak-fur-cut', True, True))
GROUND_MATS = (flat('ground-light', (.58, .53, .44)), flat('ground-dark', (.50, .45, .37)),
               flat('ground-marker', (.66, .22, .16)), flat('ground-field', (.54, .50, .42)),
               flat('sky', (.61, .76, .92)))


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
    if bounds or not data:
        obj['wf_original_bbox'] = bounds or (-.05, -.05, -.05, .05, .05, .05)
        obj['wf_had_authored_bbox'] = True
    return obj


def ground_mesh():
    """A lane of cross stripes (two tones every STRIPE, a red marker every stride) in a plain field, inside a sky box.
    Faces abut and never overlap, so nothing z-fights. The pattern repeats every stride, so the director's lap jump is
    invisible. The lane is cut in half-metre rows; the sky box stands well outside the cameras' reach."""
    stride, stripe, half_marker = gait.gompa.STRIDE, gait.STRIPE, .03
    # The lane runs wall to wall, so nothing at the horizon changes when the camera jumps back a track length: the field
    # and the sky box are plain, and the lane's edges run parallel to the walk. Both cameras stand over the lane.
    fx0, fy0, fx1, fy1, top = -19.5, -14.0, 19.5, 44.0, 14.0      # the field and the sky box, inside the room
    x0, x1, y0, y1 = fx0, fx1, -5.0, 2.5
    cuts = {x0, x1} | {round(i * stripe, 6) for i in range(math.ceil(x0 / stripe), math.floor(x1 / stripe) + 1)}      # on the stride markers
    for k in range(-20, 21):
        for e in (k * stride - half_marker, k * stride + half_marker):
            if x0 < e < x1:
                cuts.add(round(e, 6))
    cuts = sorted(cuts)
    verts, faces, slots = [], [], []

    def quad(a, b, c, d, slot):
        base = len(verts)
        verts.extend([a, b, c, d])
        faces.append((base, base + 1, base + 2, base + 3))
        slots.append(slot)

    def floor(xa, ya, xb, yb, slot):
        quad((xa, ya, 0), (xb, ya, 0), (xb, yb, 0), (xa, yb, 0), slot)

    rows = [y0 + .5 * i for i in range(int((y1 - y0) / .5) + 1)]
    for xa, xb in zip(cuts, cuts[1:]):
        mid = (xa + xb) / 2
        marker = abs(mid - round(mid / stride) * stride) < half_marker
        for ya, yb in zip(rows, rows[1:]):
            floor(xa, ya, xb, yb, 2 if marker else int(math.floor(mid / stripe)) % 2)
    for xa, ya, xb, yb in ((fx0, fy0, fx1, y0), (fx0, y1, fx1, fy1)):
        nx, ny = max(1, round((xb - xa) / 2)), max(1, round((yb - ya) / 2))     # 2 m tiles
        for i in range(nx):
            for j in range(ny):
                floor(xa + (xb - xa) * i / nx, ya + (yb - ya) * j / ny, xa + (xb - xa) * (i + 1) / nx,
                      ya + (yb - ya) * (j + 1) / ny, 3)
    corners = [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)]
    for (xa, ya), (xb, yb) in zip(corners, corners[1:] + corners[:1]):       # walls, facing in
        quad((xa, ya, 0), (xa, ya, top), (xb, yb, top), (xb, yb, 0), 4)
    quad((fx0, fy0, top), (fx0, fy1, top), (fx1, fy1, top), (fx1, fy0, top), 4)
    mesh = bpy.data.meshes.new('Ground')
    mesh.from_pydata(verts, [], faces)
    for mat in GROUND_MATS:
        mesh.materials.append(mat)
    for poly, slot in zip(mesh.polygons, slots):
        poly.material_index = slot
    mesh.update()
    return mesh


actor('Level', 'levelobj')
actor('Room', 'room', bounds=gait.ROOM)
direct = actor('Director', 'director')
actor('Player', 'player', (0, 6, 2), **{'Visibility Mailbox': 0})
pose = gait.at(1.0)                                       # where the director puts everything at 10:00:01
eye = tuple(pose['Camera', a] for a in 'xyz')
actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 60.,
                                  'FoggingCompleteDistance': 90.})
actor('LookAt', 'target', tuple(pose['LookAt', a] for a in 'xyz'))
actor('cs_wide', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
      'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': .1, 'Yon': 100.,
      'FOV': 60., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', lightType='Ambient', lightRed=.62, lightGreen=.62, lightBlue=.60)
sun = actor('Sun', 'light', lightType='Directional', lightRed=.78, lightGreen=.76, lightBlue=.69)
sun.rotation_euler = (0, math.radians(48), math.radians(58))
actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0x9cc2ea})
actor('Ground', 'platform', (0, 0, 0), ground_mesh())

t = town.Town()
town.walker_yak(t, gait.YAK, 1.0, load=True, visibility=1)
town.yak_legs(t, gait.YAK, 1.0, 1)
for name, (m, origin, cell) in t.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    for mat in YAK_MATS:
        mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name='UVMap')
    for k, poly in enumerate(mesh.polygons):
        poly.material_index = m.slots[k]
        for i, (u, v) in zip(poly.loop_indices, m.uvs[k]):
            uv.data[i].uv = (u, v)
    obj = actor(name, 'platform', tuple(pose[name, a] for a in 'xyz'), mesh, **{'Visibility Mailbox': cell})
    obj.rotation_euler = (pose[name, 'a'] * math.tau if (name, 'a') in pose else 0, 0, pose[name, 'c'] * math.tau)

indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
missing = [n for n in gait.ACTORS + ['Director'] if n not in indices]
assert not missing, f'actors the director writes are missing: {missing}'
direct['wf_Script'] = gait.script(indices)
(HERE / 'actor-map.json').write_text(json.dumps({'indices': indices}, indent=2) + '\n')
out = HERE / f'{NAME}-standalone.iff.txt'
out.write_text((ROOT / 'wflevels/globe_sun_ring/globe_sun_ring-standalone.iff.txt').read_text()
               .replace('globe_sun_ring', NAME).replace("'ROOM' 12000000l", "'ROOM' 16000000l"))
bpy.ops.wf.export_level(filepath=str(HERE / f'{NAME}.lev'))
tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in t.models.values())
print(f'Yak gait study: {len(indices)} actors, {tris} yak triangles')
