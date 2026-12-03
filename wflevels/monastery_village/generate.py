"""Export Cloudgate Gompa: the mountain, the village, the monastery, the cast, the flags, the skydome, the director and
the actor map, in one Blender pass.

    blender --background --python-exit-code 1 --python wflevels/monastery_village/generate.py

Plan: docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md. Modelled on the Dutch and Lantern Bridge generators.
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
from town import build  # noqa: E402
from materials import COLORS, SIZE, pixels, uv_material  # noqa: E402
import yaktex  # noqa: E402
from clearance import check  # noqa: E402
import sky_dome  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()
image = bpy.data.images.new('gompa.tga', width=SIZE, height=SIZE, alpha=False)
image.pixels.foreach_set(pixels())
image.filepath_raw = str(HERE / 'gompa.tga')
image.file_format = 'TARGA_RAW'
image.save()


def textured(name, double=True, **flags):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat['wf_double_sided'] = double
    for k, v in flags.items():
        mat['wf_' + k] = v
    return mat


yak_image = bpy.data.images.new('yak.tga', width=yaktex.W, height=yaktex.H, alpha=False)
yak_image.pixels.foreach_set(yaktex.pixels())
yak_image.filepath_raw = str(HERE / 'yak.tga')
yak_image.file_format = 'TARGA_RAW'
yak_image.save()


def yak_material(name, double, cutout=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = yak_image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat['wf_double_sided'] = double
    mat['wf_alpha_cutout'] = cutout
    return mat


yak_solid = yak_material('Yak', False)             # the yaks' solid parts, wound outward
yak_fur = yak_material('Yak-fur', True)            # loose fur locks: seen from both sides
yak_cut = yak_material('Yak-fur-cut', True, True)  # the close yaks' locks: black texels (the ragged tips' gaps) are holes
material = textured('Gompa', double=False)        # solid models are wound outward: single-sided saves fill rate on the Chromecast
flat = textured('Gompa-flat')                      # models made of loose flat faces: wings

glow = textured('Gompa-glow', prelit=True)
cloud = textured('Gompa-cloud', opacity=.82)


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
actor('Room', 'room', bounds=(-70, -70, -12, 80, 70, 70))
direct = actor('Director', 'director')
actor('Player', 'player', (7, -2, 20), **{'Visibility Mailbox': 0})
eye, look = L.FRONT[:3], L.FRONT[3:]
actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 250.,
                                  'FoggingCompleteDistance': 300.})
actor('LookAt', 'target', look)
actor('cs_wide', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
      'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': .2, 'Yon': 200.,
      'FOV': 60., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', lightType='Ambient', lightRed=.62, lightGreen=.62, lightBlue=.60)
sun = actor('Sun', 'light', lightType='Directional', lightRed=.78, lightGreen=.76, lightBlue=.69)
sun.rotation_euler = (0, math.radians(48), math.radians(58))
actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0x9cc2ea})
holder = actor('MonasterySettings', 'monasterysettings', **{'Editor Label': 'Cloudgate Gompa'})

town = build()
check(town.models)


def rot2(x, y, c):
    return x * math.cos(math.tau * c) - y * math.sin(math.tau * c), x * math.sin(math.tau * c) + y * math.cos(math.tau * c)


for name, (m, at, cell) in town.models.items():
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    lit = name.startswith(('LitWindows', 'SnowFlight', 'DialLit', 'Lamps', 'Fall'))
    explicit = hasattr(m, 'uvs')                       # the yaks carry their own UVs into the yak sheet
    plain = flat if name.startswith(('Vulture', 'WaterWheel')) else glow if lit else cloud if (
        name.startswith(('Cloud', 'Smoke', 'Plume', 'Spray')) and name != 'CloudSea') else material
    for mat in ((yak_solid, yak_fur, yak_cut) if explicit else (plain,)):
        mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name='UVMap')
    for k, (poly, color) in enumerate(zip(mesh.polygons, m.colors)):
        if explicit:
            poly.material_index = m.slots[k]
            for i, (u, v) in zip(poly.loop_indices, m.uvs[k]):
                uv.data[i].uv = (u, v)
            continue
        axes = sorted(range(3), key=lambda j: abs(poly.normal[j]))[:2]
        axes.sort()
        coords = [tuple(m.vertices[mesh.loops[i].vertex_index][j] for j in axes) for i in poly.loop_indices]
        low = tuple(map(min, zip(*coords)))
        high = tuple(map(max, zip(*coords)))
        for i, p in zip(poly.loop_indices, coords):
            u, v = ((p[j] - low[j]) / max(.0001, high[j] - low[j]) for j in (0, 1))
            atlas_u, atlas_v = uv_material(color, u, v)
            uv.data[i].uv = (atlas_u, 1 - atlas_v)
    pos, rotc = at, 0.0
    if name.startswith('Yak0Legs'):
        import town as _town
        sx, sy = next((x, y) for tag, x, y in _town.YAK_LEGS if tag == name[len('Yak0Legs'):])
        ox, oy = rot2(sx * 1.3, sy * 1.3, .75)
        pos, rotc = (L.YAK_STABLE[0] + ox, L.YAK_STABLE[1] + oy, L.COURT_Z + L.YAK_HIP * 1.3), .75
    elif name.startswith(('Yak0', 'HerdYak')):
        base = name[:-4] if name.endswith('Head') else name
        if base == 'Yak0':
            (x, y), z, c, s = L.YAK_STABLE, L.COURT_Z, .75, 1.3
        else:
            x, y, z, c, s = L.HERD[int(base[len('HerdYak'):])]
        if name.endswith('Head'):
            ox, oy = rot2(0, -.85 * s, c)
            pos = (x + ox, y + oy, z + 1.15 * s)
        else:
            pos = (x, y, z)
        rotc = c
    obj = actor(name, 'platform', pos, mesh, **{'Visibility Mailbox': cell})
    obj.rotation_euler = (0, 0, rotc * math.tau)
    if name.startswith(('Dancer', 'Drummer')):
        obj.location = (L.DOOR[0], L.DOOR[1], L.COURT_Z + .04)

# the prayer-flag strings: one coarse mesh each, rippled by the engine's fin deformer (docs/investigations/2026-12-02-prayer-flag-spike.md)
FLAG_MATS = []
for key in L.FLAG_COLOURS:
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    rgb = tuple(c / 255 for c in COLORS[key])
    mat.diffuse_color = (*rgb, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    mat['wf_prelit'] = True
    mat['wf_double_sided'] = True
    FLAG_MATS.append(mat)
for si, (x0, y0, z0, x1, y1, z1, sag) in enumerate(L.STRINGS):
    length = math.dist((x0, y0, z0), (x1, y1, z1))
    count = max(3, int(length / L.FLAG_PITCH))
    verts, uvs, faces, colours = [], [], [], []
    for f in range(count):
        base = len(verts)
        for r in range(3):
            v = r / 2
            for ci in range(2):
                u0 = (f + .08 + ci * .84) / count
                px, py, pz = x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, z0 + (z1 - z0) * u0 - sag * 4 * u0 * (1 - u0)
                verts.append((px, py, pz - L.FLAG_H * v))
                uvs.append((u0, v))
        for r in range(2):
            a = base + r * 2
            faces.append((a, a + 1, a + 3, a + 2))
            colours.append((f + si) % 5)
    mesh = bpy.data.meshes.new(f'String{si}')
    mesh.from_pydata(verts, [], faces)
    for mat in FLAG_MATS:
        mesh.materials.append(mat)
    layer = mesh.uv_layers.new(name='FinWeights')
    for poly, colour in zip(mesh.polygons, colours):
        poly.material_index = colour
        for li in poly.loop_indices:
            layer.data[li].uv = uvs[mesh.loops[li].vertex_index]
    mesh.update()
    actor(f'String{si}', 'platform', (0, 0, 0), mesh)

# washing and bunting: the same coarse fin-deformed strings; 'cloth' is square, 'pennant' a triangle
for li, (x0, y0, z0, x1, y1, z1, sag, kind) in enumerate(L.LINES):
    length = math.dist((x0, y0, z0), (x1, y1, z1))
    pitch = .85 if kind == 'cloth' else .55
    count = max(3, int(length / pitch))
    verts, uvs, faces, colours = [], [], [], []
    for f in range(count):
        base = len(verts)
        ua, ub = (f + .1) / count, (f + .9) / count
        um = (ua + ub) / 2
        def at(u, drop, v):
            verts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u - sag * 4 * u * (1 - u) - drop))
            uvs.append((u, v))
        if kind == 'cloth':
            h = .9
            for r in range(3):
                at(ua, h * r / 2, r / 2)
                at(ub, h * r / 2, r / 2)
            for r in range(2):
                a = base + r * 2
                faces.append((a, a + 1, a + 3, a + 2))
                colours.append(0 if (f + li) % 3 else 2)
        else:
            at(ua, 0, 0)
            at(ub, 0, 0)
            at(um, .45, 1)
            faces.append((base, base + 1, base + 2))
            colours.append(f % 5)
    mesh = bpy.data.meshes.new(f'Line{li}')
    mesh.from_pydata(verts, [], faces)
    for mat in FLAG_MATS:
        mesh.materials.append(mat)
    layer = mesh.uv_layers.new(name='FinWeights')
    for poly, colour in zip(mesh.polygons, colours):
        poly.material_index = colour
        for lp in poly.loop_indices:
            layer.data[lp].uv = uvs[mesh.loops[lp].vertex_index]
    mesh.update()
    actor(f'Line{li}', 'platform', (0, 0, 0), mesh)

sky_dome.build(ROOT, HERE, 'gompa-panorama-source.png', 'GompaSky', L.SKY_CELLS, radius=88, centre_z=10, height=60,
               horizon_v=.55, dusk_source=L.DUSK_SOURCE if (HERE / L.DUSK_SOURCE).exists() else None)
indices = {obj.name: i for i, obj in enumerate(bpy.context.scene.objects, 1)}
missing = [n for n in director.ACTORS if n not in indices]
assert not missing, f'actors the director writes are missing: {missing}'
schema = str(OAS / 'monasterysettings.oad')
catalog = json.loads(subprocess.check_output([ROOT / 'wftools/wf_attr_edit/target/release/catalog', schema], text=True))
fields = {f['key']: f['index'] for f in catalog['fields'] if f['width']}
direct['wf_Script'] = director.script(indices, fields)
(HERE / 'actor-map.json').write_text(json.dumps({'indices': indices, 'fields': fields}, indent=2) + '\n')
bpy.ops.wf.export_level(filepath=str(HERE / 'monastery_village.lev'))
tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in town.models.values())
print(f'Cloudgate Gompa: {len(indices)} actors, {tris} town triangles')
