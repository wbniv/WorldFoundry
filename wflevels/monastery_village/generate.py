"""Export Cloudgate Gompa: the mountain, the village, the monastery, the cast, the flags, the skydome, the director and
the actor map, in one Blender pass.

    blender --background --python-exit-code 1 --python wflevels/monastery_village/generate.py

Plan: docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md. Modelled on the Dutch and Lantern Bridge generators.
"""
import json
import math
import os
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
from town import build, horn_swell, split_dancers  # noqa: E402
from materials import COLORS, SIZE, pixels, uv_material  # noqa: E402
import flags  # noqa: E402
import flagtex  # noqa: E402
import yak_coats  # noqa: E402
import palettes  # noqa: E402
from texture_selection import texture_for  # noqa: E402
from texture_geometry import fragments  # noqa: E402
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


def textured(name, double=True, **fields):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat['wf_double_sided'] = double
    for k, v in fields.items():
        mat['wf_' + k] = v
    return mat


# The yak sheet is one indexed image and one table per coat, the Discus way (yak_coats.py, palettes.py): the materials
# carry TEXTURE_INDEXED and the 'Yak coat' setting selects the table at run time. build.sh attaches the table.
yak_image = bpy.data.images.load(str(yak_coats.write_index_image(HERE / yak_coats.INDEX_IMAGE)))
(HERE / 'monastery-palettes.bin').write_bytes(palettes.dplt())


def yak_material(name, double, cutout=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = yak_image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat['wf_double_sided'] = double
    mat['wf_alpha_cutout'] = cutout
    mat['wf_indexed_palette'] = True
    return mat


yak_solid = yak_material('Yak', False)             # the yaks' solid parts, wound outward
yak_fur = yak_material('Yak-fur', True)            # loose fur locks: seen from both sides
yak_cut = yak_material('Yak-fur-cut', True, True)  # the close yaks' locks: transparent texels (the ragged tips' gaps) are holes
material = textured('Gompa', double=False)        # solid models are wound outward: single-sided saves fill rate on the Chromecast
flat = textured('Gompa-flat')                      # models made of loose flat faces: wings

# Keep the reviewed textures separate.  The new single-room cook packs these
# images and the existing skies/flags/yaks into the permanent page itself.
source_materials = {}
def source_material(key, prelit=False, double=False, repeat=False):
    identity = (key, prelit, double, repeat)
    if identity in source_materials:
        return source_materials[identity]
    source = HERE / 'textures' / 'src' / (key + '.png')
    img = bpy.data.images.load(str(source), check_existing=True)
    # Cast1 has a 64 MB arena. Give the highest-impact images more of that budget.
    # Blender lazily loads PNG pixels; scale also materializes them for TGA.
    width, height = img.size
    edge = 128 if key == 'chimney-smoke' else 1024 if key.endswith('-tile2') or key in (
        'granite-cliff', 'granite-dark', 'clock-face',
        'house-wall', 'drystone', 'hall-whitewash', 'roof-edge', 'window',
        'earth-grass', 'flagstones', 'boulder',
    ) else 512
    scale = min(1.0, edge / max(width, height))
    img.scale(max(1, round(width * scale)), max(1, round(height * scale)))
    if key == 'brocade':
        # The reviewed Codex textile becomes one luminance map. Each dancer's
        # material resolves it through its own dark/light costume palette.
        pixels_ = list(img.pixels)
        for j in range(0, len(pixels_), 4):
            lum = .2126 * pixels_[j] + .7152 * pixels_[j + 1] + .0722 * pixels_[j + 2]
            pixels_[j:j + 3] = (lum, lum, lum)
        img.pixels.foreach_set(pixels_)
    # Textile resolves the image basename beside the level's exported meshes.
    img.filepath_raw = str(HERE / ('gompa-' + key + '.tga'))
    img.file_format = 'TARGA_RAW'
    img.save()
    mat = bpy.data.materials.new('Gompa-texture-' + key + ('-repeat' if repeat else '') + ('-lit' if prelit else '') + ('-double' if double else ''))
    mat.use_nodes = True
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    mat.node_tree.links.new(node.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat['wf_double_sided'] = double
    mat['wf_atlas_repeat'] = repeat
    if key == 'chimney-smoke':
        mat['wf_alpha_cutout'] = True
    if key == 'chimney-smoke':
        mat['wf_opacity'] = .82
    if key == 'brocade':
        mat['wf_texture_palette'] = True
        mat['wf_palette_texture'] = 'gompa-brocade.tga'
    if prelit:
        mat['wf_prelit'] = True
    source_materials[identity] = mat
    return mat

glow = textured('Gompa-glow', prelit=True)
fall = textured('Gompa-fall', prelit=True, opacity=L.FALL_OPACITY)          # the waterfall's streaks: translucent at a steady opacity
fallsheet = textured('Gompa-fallsheet', prelit=True, opacity=.4)             # the sheets of water over and under them
cloud = textured('Gompa-cloud', opacity=.82)
# the Cloud sea setting's mist layers (layout 2): translucent, so the cliff fades into them (Will: "clouds aren't
# generally opaque, are they?"); the floor beneath them and the Opaque setting's sea stay opaque
mist = textured('Gompa-mist', opacity=L.CLOUD_LAYERS[0][1])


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
        obj['wf_Mesh Name'] = ''  # automatic mesh naming and content reuse
    else:
        obj['wf_original_bbox'] = bounds or (-.05, -.05, -.05, .05, .05, .05)
        obj['wf_had_authored_bbox'] = True
    return obj


actor('Level', 'levelobj')
actor('Room', 'room', bounds=(-70, -70, -20, 80, 70, 70))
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
check(town.models, town.headings)


def rot2(x, y, c):
    return x * math.cos(math.tau * c) - y * math.sin(math.tau * c), x * math.sin(math.tau * c) + y * math.cos(math.tau * c)


def build_mesh(name, m):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    lit = name.startswith(('LitWindows', 'SnowFlight', 'DialLit', 'Mani', 'Lamps', 'Fall', 'WaterfallBrink'))
    explicit = hasattr(m, 'uvs')                       # the yaks carry their own UVs into the yak sheet
    plain = (flat if name.startswith(('Vulture', 'WaterWheel', 'WaterFlume')) else fallsheet if name.startswith('FallSheet') else fall if name.startswith('Fall')
             else glow if lit else mist if name.startswith('CloudLayer')
             else material if name in ('CloudSea', 'CloudFloor') else cloud if name.startswith(('Cloud', 'Smoke', 'Plume', 'Spray'))
             else material)
    cooked = []
    if not explicit:
        # Subdivide only faces using a source texture.  Each fragment fits in
        # one atlas tile; textile cannot wrap an individual packed image.
        vertices, faces = [], []
        for poly, color in zip(mesh.polygons, m.colors):
            key = texture_for(name, color, poly.normal.z)
            if name in ('TerracesOptimized', 'TerraceSidesSmall') and key in ('earth-grass', 'drystone'):
                key += '-half'
            points = [tuple(mesh.vertices[i].co) for i in poly.vertices]
            # The ornamental strip belongs on bands, not the entire tower wall.
            if name == 'Monastery' and key == 'red-frieze' and max(p[2] for p in points) - min(p[2] for p in points) > 2.1:
                key = None
            axes = sorted(sorted(range(3), key=lambda j: abs(poly.normal[j]))[:2])
            if key and name not in ('Dial', 'DialLit') and not name.startswith('Smoke'):
                # Larger repeats on extensive surfaces avoid thousands of
                # extra triangles; keep prop detail at four metres.
                repeat = (16.0 if name == 'Rock' or key.startswith('granite') else
                          8.0 if key.startswith('earth-grass') or name.startswith('Terraces') else
                          4.0 if name in ('Terraces', 'TerracesOptimized', 'TerraceSides', 'TerraceSidesSmall', 'Walls') else
                          8.0 if name == 'Monastery' or name.startswith('HouseBlock') else 4.0)
                pieces = fragments(points, axes, repeat=repeat)
            else:
                low = [min(p[a] for p in points) for a in axes]
                high = [max(p[a] for p in points) for a in axes]
                coords = [tuple((p[a] - low[j]) / max(.0001, high[j] - low[j])
                                for j, a in enumerate(axes)) for p in points]
                pieces = [(points, coords)]
            for points, coords in pieces:
                start = len(vertices)
                vertices.extend(points)
                faces.append(tuple(range(start, start + len(points))))
                # Both terrace variants retain identical geometry and UV layout.
                cooked.append((color, key, coords))
        mesh.clear_geometry()
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
    # Mailbox 3051 controls material slot 0. Smoke cards use the textured
    # material, so it must be first for the director's fade to reach them.
    smoke = name.startswith('Smoke') and not explicit
    smoke_material = source_material('chimney-smoke', double=True, repeat=False) if smoke else None
    for mat in ((yak_solid, yak_fur, yak_cut) if explicit else (smoke_material, plain) if smoke else (plain,)):
        mesh.materials.append(mat)
    uv = mesh.uv_layers.new(name='UVMap')
    colors = m.colors if explicit else [entry[0] for entry in cooked]
    slots = {'chimney-smoke': 0} if smoke else {}
    for k, (poly, color) in enumerate(zip(mesh.polygons, colors)):
        if explicit:
            poly.material_index = m.slots[k]
            for i, (u, v) in zip(poly.loop_indices, m.uvs[k]):
                uv.data[i].uv = (u, v)
            continue
        _, key, coords = cooked[k]
        if key:
            if key not in slots:
                slots[key] = len(mesh.materials)
                mesh.materials.append(source_material(key, prelit=name == 'DialLit',
                                                      double=plain is flat or name.startswith('Smoke'),
                                                      repeat=False))
            poly.material_index = slots[key]
            for i, (u, v) in zip(poly.loop_indices, coords):
                uv.data[i].uv = (u, 1 - v)
            continue
        if smoke:
            poly.material_index = 1  # untextured faces retain the plain cloud material
        for i, (u, v) in zip(poly.loop_indices, coords):
            atlas_u, atlas_v = uv_material(color, u, v)
            uv.data[i].uv = (atlas_u, 1 - atlas_v)
    return mesh


def costume_rig(obj, mesh):
    # A neutral existing palette rig changes only the robe material's
    # instance palette; all position weights are zero.
    obj['wf_lion_rig'] = True
    for attribute, kind in (('wf_lion_region', 'INT'), ('wf_lion_weight', 'FLOAT'),
                            ('wf_lion_pivot', 'FLOAT_VECTOR')):
        if attribute not in mesh.attributes:
            mesh.attributes.new(attribute, kind, 'POINT')


shared = {}                 # one datablock (so one .iff) per shared mesh: the houses' shapes, the wheel and its turner
for name, (m, at, cell) in town.models.items():
    if name == 'TerracesOptimized':
        cell = L.TERRACE_OPT_CELL
    for visibility_cell, names in L.PERFORMANCE_VISIBILITY.values():
        if name in names:
            cell = visibility_cell
            break
    if id(m) not in shared:
        shared[id(m)] = build_mesh(name, m)
    mesh = shared[id(m)]
    pos, rotc = at, town.headings.get(name, 0.0)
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
    if name.startswith(('Dancer', 'Drummer', 'Cymbalist')):
        costume_rig(obj, mesh)
    if name in L.HORNS:
        obj['wf_morph'] = mesh['wf_morph'] = True
        obj.shape_key_add(name='Basis')
        for k, place in enumerate(L.HORN_SWELL_AT):
            key = obj.shape_key_add(name=f'morph_swell{k}', from_mix=False)
            for v, point in zip(key.data, mesh.vertices):
                v.co = horn_swell(point.co, L.HORNS[name][3], place)
    obj.rotation_euler = (0, 0, rotc * math.tau)
    if name.startswith(('Dancer', 'Drummer')):
        obj.location = (L.DOOR[0], L.DOOR[1], L.COURT_Z + .04)

# the prayer-flag strings, the washing and the bunting: one coarse mesh each, rippled by the engine's fin deformer
# (docs/investigations/2026-12-02-prayer-flag-spike.md). flags.py places every flag off the grid and gives the UVs;
# GOMPA_FLAGS picks the variant ('printed', the default; 'jitter' and 'grid' for the comparison renders of
# docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md).
FLAG_VARIANT = os.environ.get('GOMPA_FLAGS', 'printed')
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
printed = None
if FLAG_VARIANT == 'printed':
    # one index image for every prayer flag (Discus's TEXTURE_INDEXED path): fifteen designs in five colour banks,
    # coloured by the level's palette table (flags.palette_tables(), attached to the standalone level by build.sh)
    flag_image = bpy.data.images.new('flags.tga', width=flagtex.W, height=flagtex.H, alpha=False)
    flag_image.pixels.foreach_set(flagtex.pixels())
    flag_image.filepath_raw = str(HERE / 'flags.tga')
    flag_image.file_format = 'TARGA_RAW'
    flag_image.save()
    printed = bpy.data.materials.new('PrayerFlag')
    printed.use_nodes = True
    tex = printed.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = flag_image
    printed.node_tree.links.new(tex.outputs['Color'], printed.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    printed['wf_prelit'] = True
    printed['wf_double_sided'] = True
    printed['wf_indexed_palette'] = True       # the image stores exact RGB555-encoded indices
    printed['wf_alpha_cutout'] = True          # the torn bottom edges: black texels are holes (flagtex.tatters())
# The live spacing morph was costly on cast1; bake Will's 30% variation.
for strand in flags.strands(FLAG_VARIANT, spacing=.3 if FLAG_VARIANT == 'printed' else None):
    mesh = bpy.data.meshes.new(strand.name)
    mesh.from_pydata(strand.vertices, [], strand.faces)
    for mat in ((printed,) if strand.printed else FLAG_MATS):
        mesh.materials.append(mat)
    for poly, colour in zip(mesh.polygons, strand.materials):
        poly.material_index = 0 if strand.printed else colour
    mesh.update()
    layer = mesh.uv_layers.new(name='FinWeights')
    for loop in mesh.loops:
        layer.data[loop.index].uv = strand.uvs[loop.vertex_index]
    cell = L.PERFORMANCE_VISIBILITY['Prayer flags'][0] if strand.name.startswith('String') else 1
    if strand.name.startswith('Line'):                 # a washing line or bunting shows with the later of its two houses
        cell = L.LINE_CELL0 + int(strand.name[4:])
    obj = actor(strand.name, 'platform', (0, 0, 0), mesh, **{'Visibility Mailbox': cell})

sky_dome.build(ROOT, HERE, 'gompa-panorama-source.png', 'GompaSky', L.SKY_CELLS, radius=88, centre_z=10, height=60,
               horizon_v=.55, dusk_source=L.DUSK_SOURCE if (HERE / L.DUSK_SOURCE).exists() else None,
               # GOMPA_FLAT_NADIR=0 keeps the cloud sea's texture at the nadir (the plan's wish; a visual change, not
               # yet Will's choice): the shipped level keeps the builder's default flattening
               flat_nadir=os.environ.get('GOMPA_FLAT_NADIR', '1') != '0')
# Append comparison actors after the original scene to preserve its actor indices.
for name, (model, at, cell) in split_dancers().models.items():
    if id(model) not in shared:
        shared[id(model)] = build_mesh(name, model)
    mesh = shared[id(model)]
    obj = actor(name, 'platform', at, mesh, **{'Visibility Mailbox': cell})
    if name.startswith('DancerBody'):
        costume_rig(obj, mesh)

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
