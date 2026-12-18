"""Marigold Plaza Phase 0 spike levels (Blender, in the level-build container). One generator, four levels:

    mcvs_mip0   Mipmapping 0, every effect on; the front view, then the lakeshore, then the lookout; then mcvs_mip1
    mcvs_mip1   Mipmapping 1, the same; then mcvs_mip0b
    mcvs_mip0b  Mipmapping 0 again (the second A of the A/B/A), the same views, then holds
    mcvs_fx     Mipmapping 1, the front (held) view, each effect switched off in turn between all-on windows (A/B/A):
                papel picado strings, candle clusters (bodies, flames and halos), halos alone, marigolds, all four

    MCV_SPIKE=<variant> MCV_OUT=<dir> blender --background --python-exit-code 1 --python generate.py

The scene is scene.py's (the plan's layout, the real Codex maps). Each switch is a visibility mailbox written by the
director, so the B windows also stop the strings' fin-deform calls; the director prints `7700N` on stderr when phase
N starts and the frame profile's triangle and draw counts show the switch. The level order is the bundle order, so a
level chains to the next by LEVEL_TO_RUN (5000) and END_OF_LEVEL (1905), as the prayer-flag spike did.
Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Implementation phases", Phase 0 results.
"""
import math
import os
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'wftools'), str(HERE)]
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402
ORDER = ('mcvs_mip0', 'mcvs_mip1', 'mcvs_mip0b', 'mcvs_fx')     # the device bundle, in TOC order
NAME = 'mcvs_' + os.environ.get('MCV_SPIKE', 'fx')
assert NAME in ORDER + ('mcvs_alt', 'mcvs_page'), NAME          # mcvs_alt: desktop only, the question-13 alternative
# mcvs_page: no level to run, only the cook: every map of the plan's catalogue at the cells of one perm-page plan
# (MCV_PAGE=2048x2048, 2048x4096 or 4096x4096, the plan's table), to see what textile builds from them (spike 3)
if NAME == 'mcvs_alt':
    os.environ['MCV_LAYOUT'] = 'record'                         # the layout of record (the east hillside)
import scene as S  # noqa: E402
D = S.D
OUT = Path(os.environ.get('MCV_OUT', ROOT / 'build-docker/mcv-spike')) / NAME
OUT.mkdir(parents=True, exist_ok=True)
OAS = ROOT / 'wfsource/source/oas'
MIPMAPPING = 0 if NAME in ('mcvs_mip0', 'mcvs_mip0b') else 1
FX_PHASE = 25.0              # seconds a window of the effects schedule
# (strings, candles, halos, marigolds) on, per phase; phase 0 is warm-up; after the list, all on
FX = [(1, 1, 1, 1), (1, 1, 1, 1), (0, 1, 1, 1), (1, 1, 1, 1), (1, 0, 0, 1), (1, 1, 1, 1), (1, 1, 0, 1),
      (1, 1, 1, 1), (1, 1, 1, 0), (1, 1, 1, 1), (0, 0, 0, 0), (1, 1, 1, 1)]
VIEWS = [('front', D.FRONT_EYE, D.FRONT_LOOK, 30.0),            # first 10 s are warm-up
         ('lake', D.JOURNEY[1][1], (-14.0, -2.0, 1.5), 25.0),     # the lakeshore keyframe, looking along the shore
         ('lookout', *S.LOOKOUT[S.LAYOUT], 25.0)]
# Desktop-only review cameras on PapelW1 (never in a device schedule): down its length, and from above its side.
REVIEW = [('along', (-8.0, -11.0, 5.6), (-8.0, 0.0, 4.4)), ('above', (-3.2, -2.0, 9.0), (-8.0, -2.0, 4.4))]
# Desktop overrides through the debug bridge's set_mailbox: 630 = view number + 1 (front, lake, lookout, along,
# above), 631 = fx phase + 1. Zero (the default, and always on the device) leaves the schedule in charge.

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()

# ---- images and materials -------------------------------------------------------------------------------------------
IMAGES = {}
CUTOUT = ('papel-picado-strip', 'candles', 'flowers', 'clock-parts', 'xolo')   # maps with black-key holes


def image(key):
    if key not in IMAGES:
        img = bpy.data.images.load(str(S.SRC / (key + '.png')), check_existing=True)
        w, h = S.CELL[key]
        if key in CUTOUT:
            # Nearest, never filtered: a filtered downscale blends the black holes into dark non-key texels, so the
            # cook keys fewer of them and the rest draw as black fringes (measured on the strip: 29 % holes in the
            # source, 20 % keyed and 9 % dark after Blender's scale; 28.9 % keyed after nearest).
            import numpy as np
            sw, sh = img.size
            px = np.array(img.pixels[:], dtype=np.float32).reshape(sh, sw, 4)
            ys = (np.arange(h) * sh // h)[:, None]
            xs = (np.arange(w) * sw // w)[None, :]
            out = px[ys, xs]
            img.scale(w, h)
            img.pixels.foreach_set(out.ravel())
        else:
            img.scale(w, h)
        img.filepath_raw = str(OUT / ('mcv-' + key + '.tga'))          # textile finds it beside the level's meshes
        img.file_format = 'TARGA_RAW'
        img.save()
        IMAGES[key] = img
    return IMAGES[key]


MATS = {}


def material(key):
    if key in MATS:
        return MATS[key]
    src = {'flame': 'candles', 'halo': 'candles'}.get(key, key)
    mat = bpy.data.materials.new('mcv-' + key)
    mat.use_nodes = True
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = image(src)
    mat.node_tree.links.new(node.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    loose = key in ('papel-picado-strip', 'candles', 'flame', 'halo')
    mat['wf_double_sided'] = loose                     # solid models single-sided, loose flat faces double-sided
    if loose:
        mat['wf_alpha_cutout'] = True                  # black texels are holes (the papel picado's cut-outs)
    if key in ('papel-picado-strip', 'flame', 'halo'):
        mat['wf_prelit'] = True
    if key == 'halo':
        mat['wf_opacity'] = .55                        # the glow: translucent, sorted, no depth writes
    MATS[key] = mat
    return mat


# ---- actors ---------------------------------------------------------------------------------------------------------
def actor(name, cls, data=None, pos=(0, 0, 0), yaw=0.0, fields=None, bounds=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (0, 0, yaw)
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
        obj['wf_Mesh Name'] = name.lower() + '.iff'
        obj['wf_original_mesh_name'] = name.lower() + '.iff'
    if bounds or not data:
        obj['wf_original_bbox'] = tuple(bounds or (-.05, -.05, -.05, .05, .05, .05))
        obj['wf_had_authored_bbox'] = True
    return obj


def mesh_of(part):
    mesh = bpy.data.meshes.new(part.name)
    mesh.from_pydata(part.vertices, [], part.faces)
    mesh.materials.append(material(part.material))
    layer = mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:
        layer.data[loop.index].uv = part.uvs[loop.vertex_index]
    mesh.update()
    return mesh


actor('Level', 'levelobj')
actor('Room', 'room', bounds=(-32, -28, -6, 32, 30, 34))
direct = actor('Director', 'director')
actor('Player', 'player', pos=(0, -16, -3), fields={'Visibility Mailbox': 0})
actor('Camera', 'camera', pos=D.FRONT_EYE, fields={'Mobility': 'Camera', 'Moves Between Rooms': 'True',
      'FoggingStartDistance': 900., 'FoggingCompleteDistance': 1000.})
for view, eye, look in [v[:3] for v in VIEWS] + REVIEW:
    actor('tgt_' + view, 'target', pos=look)
    actor('cs_' + view, 'camshot', pos=eye, fields={
        'Follow': 'tgt_' + view, 'Target': 'tgt_' + view, 'Track Object': 'tgt_' + view, 'Rotation': 'Fixed',
        'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': .3, 'Yon': 160.,
        'FOV': 60., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', fields={'lightType': 'Ambient', 'lightRed': .55, 'lightGreen': .55, 'lightBlue': .58})
actor('Sun', 'light', pos=(0, -10, 20), fields={'lightType': 'Directional', 'lightRed': .62, 'lightGreen': .6,
      'lightBlue': .55}).rotation_euler = (0, math.radians(40), math.radians(58))
actor('Background', 'matte', fields={'Matte Type': 'Color', 'Background Color': 0x8fb4d8})
actor('Settings', 'levelsettings', fields={'Show framerate': 1, 'Mipmapping': MIPMAPPING})

if NAME == 'mcvs_page':
    PAGE = os.environ.get('MCV_PAGE', '2048x2048')
    big, huge = PAGE != '2048x2048', PAGE == '4096x4096'
    sys.path.insert(0, str(HERE.parent / 'textures'))
    import catalogue
    files = {'dial-face': 'dial-face-numerals'}             # the dial ships with its numerals composited
    for key, (cw, ch, tiles, *_r) in catalogue.PAGES.items():
        if cw == 0 or key in catalogue.ALTERNATIVES:
            continue
        cell = (512, 512) if tiles and big else (cw, ch)
        if key == 'dial-face' and big:
            cell = (1024, 1024)
        elif key == 'sky-panorama' and big:
            cell = (1536, 512)
        elif key == 'papel-picado-strip' and big:
            cell = (2048, 256)
        elif huge and not tiles and cw == ch == 512:
            cell = (1024, 1024)
        elif key == 'pennants-tricolour' and huge:
            cell = (1024, 256)
        S.CELL[key] = cell
        if key in files:                                        # load the composited file under the map's name
            img = bpy.data.images.load(str(S.SRC / (files[key] + '.png')))
            img.scale(*cell)
            img.filepath_raw = str(OUT / ('mcv-' + key + '.tga'))
            img.file_format = 'TARGA_RAW'
            img.save()
            IMAGES[key] = img
    tiling = [k for k, v in catalogue.PAGES.items() if v[2]]
    parts = []
    for n, key in enumerate(k for k in S.CELL if k in catalogue.PAGES):
        q = S.Part('Map' + key.replace('-', '')[:10], key, 'world')
        q.add([(n, 0, 0), (n + .9, 0, 0), (n + .9, 0, .9), (n, 0, .9)], [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append(q)
    S.TILING = tuple(tiling)
else:
    parts = S.parts()
for part in parts:
    actor(part.name, 'platform', mesh_of(part), pos=part.location, yaw=part.yaw,
          fields={'Visibility Mailbox': S.GROUPS[part.group]})

# ---- the director ---------------------------------------------------------------------------------------------------
here = ORDER.index(NAME) if NAME in ORDER else len(ORDER)
strings = [p.name for p in parts if p.group == 'strings']
lines = [
    ': sp-t INDEXOF_WALL_MINUTE read-mailbox 60 * INDEXOF_WALL_SECOND read-mailbox + ;',      # seconds since the hour
    ': sp-e 612 read-mailbox ;',                                                               # seconds since load
    ': sp-print 1 sys ; : sp-emit 0 sys ;',                                                     # zForth's own syscalls
    ': sp-on ( phase -- ) dup 613 read-mailbox = if drop else dup 613 write-mailbox 77000 + sp-print 10 sp-emit then ;',
]
for i, name in enumerate(strings):                                                             # Gompa's wave numbers
    lines.append(f': sp-fin{i} sp-t .9 * {.19 * i:.2f} + .16 .03 1 {{{{actor:{name}}}}} fin-deform ;')
lines.append(': sp-fins ' + ' '.join(f'sp-fin{i}' for i in range(len(strings))) + ' ;')
if NAME == 'mcvs_fx':
    # phase -> the four switches; a chain of tests (phases past the list are all on)
    tests = []
    for k, (a, b, c, d) in enumerate(FX):
        tests.append(f'dup {k} = if {a} 620 write-mailbox {b} 621 write-mailbox {c} 622 write-mailbox {d} 623 write-mailbox then')
    lines.append(': sp-switch ( phase -- phase ) 1 620 write-mailbox 1 621 write-mailbox 1 622 write-mailbox '
                 '1 623 write-mailbox ' + ' '.join(tests) + ' ;')
    run = [f'631 read-mailbox ?dup if 1- else sp-e {FX_PHASE} / floor then dup sp-on sp-switch drop',
           f'{{{{actor:cs_front}}}} INDEXOF_CAMSHOT write-mailbox']
else:
    ends = [sum(v[3] for v in VIEWS[:k + 1]) for k in range(len(VIEWS))]
    run = ['1 620 write-mailbox 1 621 write-mailbox 1 622 write-mailbox 1 623 write-mailbox',
           # view by elapsed time; mip0b and fx loop back to the front after the lookout
           f'sp-e {ends[-1]} mod dup {ends[0]} < if drop 0 else {ends[1]} < if 1 else 2 then then',
           'dup sp-on',
           f'dup 0 = if {{{{actor:cs_front}}}} INDEXOF_CAMSHOT write-mailbox then',
           f'dup 1 = if {{{{actor:cs_lake}}}} INDEXOF_CAMSHOT write-mailbox then',
           f'2 = if {{{{actor:cs_lookout}}}} INDEXOF_CAMSHOT write-mailbox then']
    if NAME in ('mcvs_mip0', 'mcvs_mip1'):
        run.append(f'sp-e {ends[-1]} > if {here + 1} INDEXOF_LEVEL_TO_RUN write-mailbox 1 INDEXOF_END_OF_LEVEL write-mailbox then')
lines += [
    # load time: mark the start once (610 holds this level's number + 1 after the first frame)
    f'610 read-mailbox {here + 1} = if else sp-t 611 write-mailbox {here + 1} 610 write-mailbox -1 613 write-mailbox then',
    'sp-t 611 read-mailbox - dup 0 < if 3600 + then 612 write-mailbox',
    *run,
    '630 read-mailbox ?dup if 1- ' + ' '.join(f'dup {k} = if {{{{actor:cs_{v[0]}}}}} INDEXOF_CAMSHOT write-mailbox then'
                                             for k, v in enumerate(VIEWS + REVIEW)) + ' drop then',
    '620 read-mailbox 700 write-mailbox',
    '621 read-mailbox 701 write-mailbox',
    '621 read-mailbox 622 read-mailbox & 702 write-mailbox',
    '623 read-mailbox 703 write-mailbox',
    'sp-t 4.6 * floor 2 mod 0= 621 read-mailbox & dup 704 write-mailbox 0= 621 read-mailbox & 705 write-mailbox',
    '620 read-mailbox if sp-fins then',
]
direct['wf_Script'] = '\n'.join(lines) + '\n'

(OUT / f'{NAME}-standalone.iff.txt').write_text(           # Cloudgate Gompa's arenas (a 4096-square page level)
    (ROOT / 'wflevels/monastery_village/monastery_village-standalone.iff.txt').read_text().replace('monastery_village', NAME))
mips = ','.join('mcv-' + k + '.tga' for k in S.TILING)
(OUT / 'textile.flags').write_text(f'PERMPAGEX=1024\nPERMPAGEY=1024\nMIPMAP_TEXTURES={mips}\n')
bpy.ops.wf.export_level(filepath=str(OUT / f'{NAME}.lev'))
tris = sum(p.triangles() for p in parts)
print(f'{NAME}: {len(parts)} mesh actors, {tris} triangles, Mipmapping {MIPMAPPING}')
