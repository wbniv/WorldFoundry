"""Construct baseline actors explicitly, from an empty Blender scene.

Blender: --python generate.py -- --output <new.blend> --preset default
Export a reviewed file: --python generate.py -- --export <reviewed.blend>
Edit a reviewed file in place, keeping manual edits:
  --add-teapots <reviewed.blend>     append the TEAPOTS collection
  --settings-owners <reviewed.blend> swap the SampleSettings owners for FieldTypes and RuntimeSettings
  --add-sky <reviewed.blend>         append the SKY collection (three Mesh mattes) and the Time of day settings owner
"""
import argparse
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'wftools'))
sys.path.insert(0, str(HERE))
import wf_blender
import wf_core
from wf_blender.export_level import export_scene_to_lev, _seed_defaults
from prepare_assets import LABELS

C = json.loads((HERE / 'baseline.json').read_text())
MATERIALS = {}
COLLECTIONS = {}

def material(name, colour, texture=None):
    if name not in MATERIALS:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*colour, 1)
        m.use_nodes = True
        m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*colour, 1)
        if texture:
            m['wf_prelit'] = True
            node = m.node_tree.nodes.new('ShaderNodeTexImage')
            node.image = bpy.data.images.load(str(HERE / texture), check_existing=True)
            m.node_tree.links.new(node.outputs['Color'], m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
        MATERIALS[name] = m
    return MATERIALS[name]

def collection(name):
    if name not in COLLECTIONS:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
        COLLECTIONS[name] = col
    return COLLECTIONS[name]

def actor(name, cls, group='CORE', mesh=None, pos=(0,0,0), fields=None, bounds=None):
    obj = bpy.data.objects.new(name, mesh)
    collection(group).objects.link(obj)
    obj.location = pos
    schema = ROOT / 'wfsource/source/oas' / (cls + '.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    defaults = {'Mobility':'Anchored', 'Mass':0.0, 'Model Type':'Mesh' if mesh else 'None',
                'Visibility Mailbox':1 if mesh else 0, 'Script':'', 'Script Controls Input':'False',
                'Moves Between Rooms':'False', 'Number Of Local Mailboxes':0}
    defaults.update(fields or {})
    for key, value in defaults.items():
        obj['wf_' + key] = value
    obj['wf_baseline_collection'] = group
    obj['wf_original_mesh_name'] = (name.lower() + '.iff') if mesh else ''
    if mesh:
        obj['wf_Mesh Name'] = obj['wf_original_mesh_name']
    if bounds:
        obj['wf_original_bbox'] = tuple(bounds)
        obj['wf_had_authored_bbox'] = True
    elif not mesh:
        obj['wf_original_bbox'] = (-.05,-.05,-.05,.05,.05,.05)
        obj['wf_had_authored_bbox'] = True
    return obj

class Geometry:
    def __init__(self, name):
        self.name, self.vertices, self.faces, self.mats, self.uvs = name, [], [], [], []
    def face(self, vertices, mat, uv=None):
        start = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.append(tuple(range(start, start + len(vertices))))
        self.mats.append(mat)
        self.uvs.append(uv or [(0,0)] * len(vertices))
    def indexed(self, vertices, triangles, mat):
        """Append a welded triangle mesh, keeping its shared vertices."""
        start = len(self.vertices)
        self.vertices.extend(vertices)
        for t in triangles:
            self.faces.append(tuple(start + i for i in t))
            self.mats.append(mat)
            self.uvs.append([(0,0)] * 3)
    def box(self, lo, hi, mat):
        a,b,c=lo; x,y,z=hi
        v=[(a,b,c),(x,b,c),(x,y,c),(a,y,c),(a,b,z),(x,b,z),(x,y,z),(a,y,z)]
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.face([v[i] for i in f],mat)
    def mesh(self):
        data = bpy.data.meshes.new(self.name)
        data.from_pydata(self.vertices, [], self.faces)
        unique = list(dict.fromkeys(self.mats))
        for m in unique: data.materials.append(m)
        uv = data.uv_layers.new(name='UVMap')
        for p, m, coords in zip(data.polygons,self.mats,self.uvs):
            p.material_index = unique.index(m)
            for li, xy in zip(p.loop_indices, coords): uv.data[li].uv = xy
        data.update()
        return data

def label(g, text, x,y,z, width=1.8, vertical=False):
    i=LABELS.index(text); u=(i%4)/4; v=(i//4)/8
    mat=material('labels',(1,1,1),'labels.tga')
    height=width/4
    vertices=[(x,y,z),(x+width,y,z),(x+width,y,z+height),(x,y,z+height)] if vertical else [(x,y,z),(x+width,y,z),(x+width,y+height,z),(x,y+height,z)]
    g.face(vertices,mat,[(u,v+.125),(u+.25,v+.125),(u+.25,v),(u,v)])

def arrow(g, axis, mat):
    # Each tip is exactly the positive unit basis vector; no diagonal arrow.
    def point(t,a,b):
        v=[a,b,t] if axis==2 else [a,t,b] if axis==1 else [t,a,b]
        return tuple(v)
    lo=[-.025]*3;hi=[.025]*3;lo[axis]=0;hi[axis]=.8
    g.box(lo,hi,mat)
    ring=[point(.8,-.09,-.09),point(.8,.09,-.09),point(.8,.09,.09),point(.8,-.09,.09)]
    tip=point(1,0,0)
    # Correct orientation with centroid/normal, independent of axis permutation.
    from mathutils import Vector
    centre=Vector(point(.84,0,0))
    for v in [[ring[3],ring[2],ring[1],ring[0]]] + [[ring[i],ring[(i+1)%4],tip] for i in range(4)]:
        a,b,c=map(Vector,v[:3]); n=(b-a).cross(c-a)
        if n.dot(sum((Vector(q) for q in v),Vector())/len(v)-centre)<0: v.reverse()
        g.face(v,mat)
    lo=[-.015]*3;hi=[.015]*3;lo[axis]=-.25;hi[axis]=-.05
    g.box(lo,hi,mat)

def add_teapots():
    """A row of Utah teapots, one per tessellation level in baseline.json.

    Visual-only platform actors (no collision), in their own TEAPOTS collection. Called
    last so the existing actor indices do not move. Refuses to run twice on one scene.
    """
    import teapot
    if 'TEAPOTS' in bpy.data.collections:
        raise RuntimeError('TEAPOTS already exists; refusing to add the teapots twice')
    cfg = C['teapots']
    ceramic = material('teapot', tuple(cfg['colour']))
    for i, n in enumerate(cfg['segments']):
        vertices, triangles = teapot.tessellate(n, cfg['scale'])
        g = Geometry('teapot_%d' % len(triangles))
        g.indexed(vertices, triangles, ceramic)
        obj = actor('Teapot_%d' % len(triangles), 'platform', 'TEAPOTS', g.mesh(),
                    pos=(cfg['first_x'] + i * cfg['spacing'], cfg['row_y'], 0), fields={'Mass': 0.0})
        obj['wf_teapot_segments'] = n
        obj['wf_teapot_faces'] = len(triangles)
    # One mesh of standing label boards facing the spawn, from a small atlas of its own
    # (4 columns x 2 rows of 128 x 32 px, so a board is 4:1). Floor decals are unreadable
    # from the spawn at this distance and angle.
    atlas = material('teapot-labels', (1, 1, 1), 'teapot-labels.tga')
    labels = Geometry('teapot_labels')
    width, height = cfg['label_width'], cfg['label_width'] / 4
    for i in range(len(cfg['segments'])):
        u, v = (i % 4) / 4, (i // 4) / 2  # v runs down the atlas, as in label()
        x, y = cfg['first_x'] + i * cfg['spacing'] - width / 2, cfg['label_y']
        labels.face([(x, y, 0), (x + width, y, 0), (x + width, y, height), (x, y, height)], atlas,
                    [(u, v + .5), (u + .25, v + .5), (u + .25, v), (u, v)])
    actor('TeapotLabels', 'platform', 'TEAPOTS', labels.mesh(), fields={'Mass': 0.0})

SETTINGS_OWNERS = ('FieldTypes', 'RuntimeSettings')
RETIRED_OWNERS = ('SampleSettings', 'SampleSettings2', 'SampleSettings3')

def settings_owners():
    """The two settings owners, both on one spot so Pick in 3D shows "Objects here".

    FieldTypes carries scalar control examples and RuntimeSettings opens the engine's
    runtime diagnostics. On a reviewed file this also removes the three retired SampleSettings
    owners. Refuses if either owner is already there, so it never runs twice.
    """
    from field_types import POSITION
    present = [n for n in SETTINGS_OWNERS if n in bpy.data.objects]
    if present:
        raise RuntimeError('%s already exists; refusing to add the settings owners twice' % ', '.join(present))
    for name in RETIRED_OWNERS:
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    if 'CONFIG' in bpy.data.collections:  # a reviewed file: reuse its collection, never CONFIG.001
        COLLECTIONS.setdefault('CONFIG', bpy.data.collections['CONFIG'])
    for name, schema in [('FieldTypes', 'fieldtypes'), ('RuntimeSettings', 'runtimediagnostics')]:
        obj=actor(name, schema, 'CONFIG', pos=POSITION)
        obj['wf_Editor Label'] = 'Field types' if name == 'FieldTypes' else 'Runtime settings'

# The sky (docs/plans/2026-12-16-mesh-mattes.md, step 8): three Mesh mattes on one dome, each with a 3 x 6 pixel texture:
# four colours from the horizon (bottom) to the zenith (top), stretched round the dome by bilinear filtering. Night is
# opaque and farthest; Day and Warm fade over it by the device clock, or hold the moment Time of day picks.
SKY_LAYERS = (   # name, horizon -> zenith, Distance (farthest draws first), authored opacity
    ('SkyNight', ('#1d2a44', '#141f38', '#0c152b', '#060b1c'), 100.0, None),
    ('SkyDay',   ('#dfeaf2', '#b5d3ea', '#7fb0dc', '#4a86c5'), 99.0, .999),
    ('SkyWarm',  ('#f6b26b', '#e9876b', '#9c6b9e', '#4b4f8a'), 98.0, .999),
)
SKY_RADIUS, SKY_SEGMENTS = 100.0, 24
SKY_TEXELS = (3, 6)              # the smallest texture the engine samples cleanly for four colour stops

def sky_tga(colours):
    """The sky texture: 3 x 6 pixels, 72 bytes, for four colours from the horizon to the zenith.

    gfx/material.cc keeps only the whole part of u*(w-1) and v*(h-1), and the filter then blends the two columns and two
    rows that meet at that texel corner. Corner 0 blends in the texture's neighbour in the atlas, and a triangle whose
    three u (or v) are all 1 is wrapped back to 0, so the last corner is out too. What is left is corners 1 to w-2 and
    1 to h-2: one clean column needs 3 pixels across, and four stops need 6 down.
    Corner r shows the mean of rows r-1 and r, so the rows are the midpoints between stops and the end rows carry the
    slope on past the ends: the horizon and the zenith come out exact, and no two rows are equal, which would leave a
    flat band in the sky. The bottom row is never sampled."""
    c = [[int(x[i:i + 2], 16) for i in (1, 3, 5)] for x in reversed(colours)]        # zenith first, as v counts the rows
    mid = [[(p + q) / 2 for p, q in zip(x, y)] for x, y in zip(c, c[1:])]
    past = lambda end, inner: [2 * p - q for p, q in zip(end, inner)]
    rows = [past(c[0], mid[0])] + mid + [past(c[-1], mid[-1])] * 2
    rows = [[max(0, min(255, round(x))) for x in row] for row in rows]
    w, h = SKY_TEXELS
    assert len(rows) == h
    head = bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, w, 0, h, 0, 24, 0])
    return head + b''.join(bytes((b, g, r)) * w for r, g, b in reversed(rows))      # a TGA stores the bottom row first

def sky_rings():
    """(elevation, v) of each ring: straight down and the horizon take the horizon's colour, then one ring a colour stop.
    The half keeps a fixed-point product from truncating to the corner below, and every v stays under 1."""
    v = lambda corner: (corner + .5) / (SKY_TEXELS[1] - 1)
    return [(-math.pi / 2, v(4)), (0.0, v(4)), (math.asin(1 / 3), v(3)), (math.asin(2 / 3), v(2)), (math.pi / 2, v(1))]

def sky_dome(mat):
    """A sphere round the origin, faces inward, its rings on the texture's colour stops."""
    g, u = Geometry('sky'), 1.5 / (SKY_TEXELS[0] - 1)
    rings = sky_rings()
    at = lambda phi, j: (SKY_RADIUS * math.cos(math.tau * j / SKY_SEGMENTS) * math.cos(phi),
                         SKY_RADIUS * math.sin(math.tau * j / SKY_SEGMENTS) * math.cos(phi), SKY_RADIUS * math.sin(phi))
    for i, ((lo, vlo), (hi, vhi)) in enumerate(zip(rings, rings[1:])):
        for j in range(SKY_SEGMENTS):
            a, b, c, d = at(lo, j), at(lo, j + 1), at(hi, j + 1), at(hi, j)
            # wound clockwise seen from outside, so the face points in, at the camera; the pole rings are triangles
            if i == 0:
                g.face([d, c, a], mat, [(u, vhi), (u, vhi), (u, vlo)])
            elif i == len(rings) - 2:
                g.face([c, b, a], mat, [(u, vhi), (u, vlo), (u, vlo)])
            else:
                g.face([d, c, b, a], mat, [(u, vhi), (u, vhi), (u, vlo), (u, vlo)])
    return g

def add_sky():
    """The SKY collection and its Time of day owner, after everything else so every earlier actor keeps its index."""
    present = [n for n in ['SkySettings'] + [l[0] for l in SKY_LAYERS] if n in bpy.data.objects]
    if present:
        raise RuntimeError('%s already exists; refusing to add the sky twice' % ', '.join(present))
    sys.path.insert(0, str(ROOT / 'wflevels' / 'clock_common'))
    settings = actor('SkySettings', 'baselinesettings', 'CONFIG', pos=(2, -4, 1))
    settings['wf_Editor Label'] = 'Time of day'
    mb = C['mailboxes']
    for name, colours, distance, opacity in SKY_LAYERS:
        tga = name.lower() + '.tga'
        (HERE / tga).write_bytes(sky_tga(colours))
        mat = material(name.lower(), (1, 1, 1), tga)        # prelit: the sky keeps its own colour at night
        if opacity:
            mat['wf_opacity'] = opacity
        g = sky_dome(mat)
        cell = mb['sky_' + name[3:].lower()]
        actor(name, 'matte', 'SKY', g.mesh(), fields={'Model Type': 'Matte', 'Matte Type': 'Mesh', 'Distance': distance,
              'Visibility Mailbox': cell})   # one room, so not 'Moves Between Rooms': that would move the atlas to PERM
    write_scripts()

def add_phong():
    """Append the second row without renumbering existing actors."""
    import teapot
    from functools import lru_cache
    if 'PHONG' in bpy.data.collections:
        raise RuntimeError('PHONG already exists')
    cfg, mb = C['teapots'], C['mailboxes']
    for n in cfg['segments']:
        samples = []
        verts, tris = teapot.tessellate(n, cfg['scale'], samples=samples)
        lower = bpy.data.objects[f'Teapot_{len(tris)}']
        mesh = lower.data
        if len(mesh.polygons) != len(tris) or any(tuple(p.vertices) != tri for p, tri in zip(mesh.polygons, tris)):
            raise ValueError(f'{lower.name} topology changed')
        if any((v.co - Vector(pos)).length > 1e-5 for v, pos in zip(mesh.vertices, verts, strict=True)):
            raise ValueError(f'{lower.name} positions changed')
        attr = mesh.attributes.new('wf_normal', 'FLOAT_VECTOR', 'CORNER')
        patches = {id(p): p for p, _ in samples}

        @lru_cache(None)
        def corner(index, u, v):
            return teapot.normal(patches[index], u, v)

        attr.data.foreach_set('vector', [x for patch, uv in samples for pair in uv
                                          for x in corner(id(patch), *pair)])
        lower['wf_Visibility Mailbox'] = mb['lower_pots']
        upper = actor(f'Phong_{len(tris)}', 'platform', 'PHONG', mesh,
                      lower.location + Vector((0, cfg['row_depth'], 0)),
                      fields={'Visibility Mailbox': mb['upper_pots']})
        upper['wf_Mesh Name'] = upper['wf_original_mesh_name'] = lower['wf_Mesh Name']
        upper['wf_teapot_faces'] = len(tris)
        upper['wf_teapot_segments'] = n
    # Count boards stand on the floor in front of the first row.
    atlas = material('shading', (1, 1, 1), 'shading.tga')
    for name, depth, uv, box in [('FlatLabel', 0, 0, 'flat_label'),
                                  ('PhongLabel', cfg['row_depth'], .5, 'upper_pots'),
                                  ('SoloLabel', 0, .5, 'solo_label')]:
        geo = Geometry(name)
        geo.face([(-1,0,0), (1,0,0), (1,0,.5), (-1,0,.5)], atlas,
                 [(0,uv+.5), (1,uv+.5), (1,uv), (0,uv)])
        label = actor(name, 'platform', 'PHONG', geo.mesh(),
                      (cfg['first_x']-2.4, cfg['row_y']+depth, 0),
                      fields={'Visibility Mailbox': mb[box]})
        if name == 'SoloLabel':
            label['wf_Mesh Name'] = label['wf_original_mesh_name'] = 'phonglabel.iff'
    add_cel()
    for key in ('Flat row', 'Phong row'):
        bpy.data.objects['SkySettings']['wf_'+key] = 'True'
    bpy.context.scene['baseline_config'] = json.dumps(C)
    bpy.context.scene['baseline_actor_map'] = json.dumps(write_scripts())


def ground_rows():
    """Align the reviewed scene and newly generated comparisons on the grid."""
    cfg = C['teapots']
    objects = bpy.data.objects
    for obj in bpy.data.collections['PHONG'].objects:
        row = 2 if obj.name.startswith(('Cel_', 'CelLabel')) else int(obj.name.startswith('Phong'))
        obj.location.y = cfg['row_y'] + row * cfg['row_depth']
        obj.location.z = 0
    objects['TeapotLabels'].location = (0, 0, 0)
    objects['Follow'].location = C['camera']['offset']
    objects['TargetFollow'].location = C['camera']['target']
    bpy.context.scene['baseline_config'] = json.dumps(C)


def add_cel():
    """Add shared-mesh instances without rebuilding the reviewed scene."""
    if 'CelLabel' in bpy.data.objects:
        raise RuntimeError('Cel row already present')
    cfg, mb = C['teapots'], C['mailboxes']
    COLLECTIONS['PHONG'] = bpy.data.collections['PHONG']
    for pot in list(bpy.context.scene.objects):
        if not pot.name.startswith('Phong_'):
            continue
        clone = pot.copy()
        clone.name = pot.name.replace('Phong_', 'Cel_')
        clone.location.y += cfg['row_depth']
        clone['wf_Visibility Mailbox'] = mb['cel_pots']
        COLLECTIONS['PHONG'].objects.link(clone)
    atlas = material('cel-label', (1, 1, 1), 'cel-label.tga')
    geo = Geometry('CelLabel')
    geo.face([(-1,0,0), (1,0,0), (1,0,.5), (-1,0,.5)], atlas, [(0,1),(1,1),(1,0),(0,0)])
    mesh = geo.mesh()
    for name, depth, box in [('CelLabel', 2*cfg['row_depth'], 'cel_pots'), ('CelSoloLabel', 0, 'cel_solo')]:
        obj = actor(name, 'platform', 'PHONG', mesh, (cfg['first_x']-2.4, cfg['row_y']+depth, 0),
                    fields={'Visibility Mailbox': mb[box]})
        obj['wf_Mesh Name'] = obj['wf_original_mesh_name'] = 'cellabel.iff'
    ground_rows()
    bpy.data.objects['SkySettings']['wf_Cel row'] = 'True'
    bpy.data.objects['Camera']['wf_ToonBands'] = 3
    bpy.context.scene['baseline_config'] = json.dumps(C)
    bpy.context.scene['baseline_actor_map'] = json.dumps(write_scripts())


def row_script(ids):
    if 'PhongLabel' not in ids:
        return ': base-pots ;'
    import subprocess
    catalog = ROOT/'wftools/wf_attr_edit/target/release/catalog'
    oad = ROOT/'wfsource/source/oas/baselinesettings.oad'
    fields = {f['key']: f['index'] for f in json.loads(subprocess.check_output([catalog, oad]))['fields']}
    lines = [f": base-{key} {ids['SkySettings']} {fields[key.title()+' row']} property@ if else drop 1 then ;"
             for key in ('flat', 'phong', 'cel')]
    for prefix in ('Teapot', 'Phong', 'Cel'):
        lines.append(': base-set-' + prefix.lower())
        for name, index in ids.items():
            if name.startswith(prefix+'_'):
                lines.append(f'  dup INDEXOF_PHONG {index} write-actor-mailbox')
        lines.append('  drop ;')
    return chr(10).join(lines) + chr(10) + (HERE/'scripts/teapots.fth').read_text()


def write_scripts():
    """The player's and the director's scripts: generated actor and mailbox constants, then the .fth source."""
    sys.path.insert(0, str(ROOT / 'wflevels' / 'clock_common'))
    import time_of_day as tod
    # Numbered as export() numbers them: actors of excluded collections are detached first, so they take no index.
    objects = [o for o in bpy.context.scene.objects if o.get('wf_schema_path') and not o.get('wf_baseline_excluded')]
    ids = {o.name: i + 1 for i, o in enumerate(objects)}
    mb = C['mailboxes']
    header = '\\ Explicit generated baseline actor constants\n' + ''.join(f': base-{n.lower()} {ids[n]} ;\n' for n in ['Player', 'Follow', 'FirstPerson'])
    header += ''.join(f': base-{n.replace("_", "-")} {v} ;\n' for n, v in mb.items() if n not in ['count', 'scratch'])
    header += ''.join(f': base-spawn-{a} {v} ;\n' for a, v in zip('xyz', C['spawn']))
    header += f': base-spawn-heading {C["spawn_heading"]} ;\n'
    sky = ''
    if 'SkySettings' in ids:
        sky = (''.join(f': base-{n.lower()} {ids[n]} ;\n' for n in ['SkyDay', 'SkyWarm'])
               + tod.choice_word('base', ids['SkySettings'], tod.field_index(ROOT / 'wfsource/source/oas/baselinesettings.oad'))[0] + '\n'
               + (HERE / 'scripts/sky.fth').read_text())
    bpy.data.objects['Player']['wf_Script'] = header + (HERE / 'scripts/player.fth').read_text()
    bpy.data.objects['Director']['wf_Script'] = header + sky + row_script(ids) + '\n' + (HERE / 'scripts/baseline.fth').read_text()
    return ids

def relativize():
    """Make schema and texture references portable relative to the saved file."""
    for obj in bpy.context.scene.objects:
        if obj.get('wf_schema_path'):obj['wf_schema_path']=bpy.path.relpath(obj['wf_schema_path'])
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.relpath(image.filepath)
    pack_textures()

def pack_textures():
    """Store every texture inside the .blend, from the files prepare_assets.py writes: the
    exporter writes them out again, so baseline.blend builds without its loose .tga files."""
    for image in bpy.data.images:
        if not image.filepath:continue
        data=Path(bpy.path.abspath(image.filepath)).read_bytes()
        if not image.packed_file or image.packed_file.data!=data:image.pack(data=data,data_len=len(data))

def build(preset):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1
    mb=C['mailboxes']
    actor('Level','levelobj',fields={'Number Of Mailboxes':mb['count'],'Number Of Scratch Mailboxes':mb['scratch'],'Number Of Temporary Objects':16})
    actor('Room','room',bounds=C['room_bounds'])
    director=actor('Director','director')
    player_geo=Geometry('player')
    mat=material('player',(.85,.86,.79))
    # Simple round-ended visual, with its actual axis-aligned box in orange.
    rings=[(-.9,.03),(-.8,.22),(-.6,.3),(.6,.3),(.8,.22),(.9,.03)]
    for (z,r),(zz,rr) in zip(rings,rings[1:]):
        for i in range(12):
            a=math.tau*i/12;b=math.tau*(i+1)/12
            player_geo.face([(r*math.cos(a),r*math.sin(a),z),(r*math.cos(b),r*math.sin(b),z),(rr*math.cos(b),rr*math.sin(b),zz),(rr*math.cos(a),rr*math.sin(a),zz)],mat)
    for z,r,reverse in [(*rings[0],True),(*rings[-1],False)]:
        v=[(r*math.cos(math.tau*i/12),r*math.sin(math.tau*i/12),z) for i in range(12)]
        player_geo.face(list(reversed(v)) if reverse else v,mat)
    orange=material('hull',(.98,.63,.24))
    for a in [-.3,.3]:
        for b in [-.3,.3]: player_geo.box((a-.012,b-.012,-.9),(a+.012,b+.012,.9),orange)
    for z in [-.9,.9]:
        for a in [-.3,.3]:
            player_geo.box((-.3,a-.012,z-.012),(.3,a+.012,z+.012),orange)
            player_geo.box((a-.012,-.3,z-.012),(a+.012,.3,z+.012),orange)
    phys=C['physics']
    player=actor('Player','player',mesh=player_geo.mesh(),pos=C['spawn'],bounds=C['player_bounds'],fields={
        'Mobility':'Physics','Mass':phys['mass'],'Script Controls Input':'True','Step Size':.2,
        'Running Acceleration':phys['acceleration'],'Running Deceleration':phys['deceleration'],
        'Max Ground Speed':phys['max_speed'],'Max Air Speed':phys['max_speed'],
        'Jumping Acceleration':phys['jump'],'Falling Acceleration':phys['gravity'],
        'Horizontal Elasticity':0.0,'Vertical Elasticity':0.0,'Surface Friction':.9,'Turn Rate':3.0})
    player.rotation_euler.z=C['spawn_heading']*math.tau
    cam=C['camera']
    actor('Camera','camera',pos=(0,-12,4.92),fields={'Mobility':'Camera','Mass':1.0,'FoggingStartDistance':320.0,'FoggingCompleteDistance':350.0,'FoggingColor':0x172028})
    actor('CameraOrigin','target')
    actor('TargetFollow','target',pos=cam['target'])
    actor('TargetFirst','target',pos=(10,0,.65))
    for name,offset in [('Follow',cam['offset']),('FirstPerson',(-.15,0,.65))]:
        actor(name,'camshot',pos=offset,fields={'Follow':'CameraOrigin','Target':'TargetFollow' if name=='Follow' else 'TargetFirst','Track Object':'Player',
            'Rotation':'Track','Position X':'Relative','Position Y':'Relative','Position Z':'Relative',
            'Hither':cam['hither'],'Yon':cam['yon'],'FOV':cam['fov'],'Pan Time In Seconds':0.0})
    for name,kind,rgb in [('Directional','Directional',(.65,.65,.65)),('Ambient','Ambient',(.35,.35,.35))]:
        obj=actor(name,'light',fields=dict(lightType=kind,lightRed=rgb[0],lightGreen=rgb[1],lightBlue=rgb[2]))
        obj.rotation_euler=(.5,.7,.3)
    actor('Background','matte',fields={'Model Type':'None','Matte Type':'Color','Background Color':0x172028})
    floor=Geometry('floor'); size=C['floor_size'];half=size/2;step=C['grid_major']
    assert size % step == 0 and half % step == 0
    grid=material('grid',(1,1,1),'grid.tga')
    for x in range(int(-half),int(half),step):
        for y in range(int(-half),int(half),step):
            floor.face([(x,y,0),(x+step,y,0),(x+step,y+step,0),(x,y+step,0)],grid,[(0,0),(1,0),(1,1),(0,1)])
    slab=material('slab',(.12,.16,.20))
    # Sides/bottom only: no duplicate coplanar floor surface.
    lo=(-half,-half,-C['floor_depth']);hi=(half,half,0)
    a,b,c=lo;x,y,z=hi
    floor.face([(a,b,c),(a,y,c),(x,y,c),(x,b,c)],slab)
    for v in [[(a,b,c),(x,b,c),(x,b,z),(a,b,z)],[(x,b,c),(x,y,c),(x,y,z),(x,b,z)],[(x,y,c),(a,y,c),(a,y,z),(x,y,z)],[(a,y,c),(a,b,c),(a,b,z),(a,y,z)]]:floor.face(v,slab)
    actor('Floor','statplat','GROUND',floor.mesh(),bounds=(*lo,*hi))
    axes=Geometry('axes')
    for axis,rgb in enumerate([(.937,.325,.314),(.4,.733,.416),(.259,.647,.961)]):arrow(axes,axis,material('axis'+str(axis),rgb))
    actor('OriginAxes','platform','DEBUG_DEFAULT',axes.mesh(),fields={'Mass':0.0})
    cube=Geometry('unit_cube');cube.box((-.5,-.5,-.5),(.5,.5,.5),material('cube',(.55,.64,.69)))
    actor('UnitCube','statplat','DEBUG_DEFAULT',cube.mesh(),pos=(5,0,.5),bounds=(-.5,-.5,-.5,.5,.5,.5))
    guides=Geometry('guides')
    white=material('marks',(.8,.85,.85))
    for i in range(11):guides.box((i,-2.05,.005),(i+.025,-1.7,.025),white)
    guides.box((0,-2.05,.005),(10,-2.025,.025),white)
    # Spawn ring and +Y facing arrow: visual-only platform actor, zero mass.
    for i in range(32):
        a=math.tau*i/32;b=math.tau*(i+1)/32
        guides.face([(r*math.cos(t),-5+r*math.sin(t),.015) for r,t in [(.65,a),(.75,a),(.75,b),(.65,b)]],white)
    guides.face([(-.12,-4.6,.02),(.12,-4.6,.02),(0,-4.2,.02)],white)
    actor('SpawnRuler','platform','DEBUG_DEFAULT',guides.mesh(),fields={'Mass':0.0})
    labels=Geometry('coordinates')
    for text,x,y,z,w,vertical in [('X (1,0,0)',1.1,0,.035,1.8,False),('Y (0,1,0)',0,1.1,.035,1.8,False),('Z (0,0,1)',.1,0,1.08,1.8,True),('(0,0,0)',-1.9,-.6,.035,1.8,False),('SPAWN +Y',-1,-6,.035,2,False),('1 x 1 x 1',4.1,-.75,.035,1.8,False),('10 units',4,-2.65,.035,2,False)]:label(labels,text,x,y,z,w,vertical)
    for n in range(-100,101,10):
        for x,y in [(n-.9,-99),(n-.9,98),( -99,n-.22),(97,n-.22)]:label(labels,str(n),max(-99.7,min(97.9,x)),max(-99.7,min(99.2,y)),.025)
    actor('CoordinateLabels','platform','DEBUG_DEFAULT',labels.mesh(),fields={'Mass':0.0})
    from fixtures import add_fixtures
    add_fixtures(preset, actor, Geometry, material, label)
    # Settings actors provide scalar examples and runtime diagnostics.
    settings_owners()
    add_teapots()
    add_sky()
    add_phong()
    ids=write_scripts()
    bpy.context.scene['baseline_preset']=preset
    bpy.context.scene['baseline_config']=json.dumps(C)
    bpy.context.scene['baseline_actor_map']=json.dumps(ids)
    # A separate Blender inspection camera is never exported as an actor.
    data=bpy.data.cameras.new('AuthoringView');view=bpy.data.objects.new('AuthoringView',data)
    collection('AUTHORING_ONLY').objects.link(view);view.location=(14,-22,17)
    view.rotation_euler=(Vector((0,0,0))-view.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.camera=view;data.clip_end=400
    return ids

def export(path):
    # Exporter does not filter hidden collections. Explicitly detach fixture schemas
    # for collections whose export policy says they are excluded.
    detached={}
    for obj in bpy.context.scene.objects:
        if obj.get('wf_baseline_excluded') and obj.get('wf_schema_path'):
            detached[obj.name]=obj['wf_schema_path'];del obj['wf_schema_path']
    try:
        ok,msg=export_scene_to_lev(bpy.context,str(HERE/'baseline.lev'))
        if not ok:raise RuntimeError(msg)
        ids={o.name:i+1 for i,o in enumerate(o for o in bpy.context.scene.objects if o.get('wf_schema_path'))}
        (HERE/'actor-map.json').write_text(json.dumps({'indices':ids,'preset':bpy.context.scene.get('baseline_preset','default')},indent=2)+'\n')
        inventory=[dict(name=o.name,collection=o.get('wf_baseline_collection'),schema=Path(o['wf_schema_path']).name,position=list(o.location),bounds=list(o.get('wf_original_bbox',[])),properties={k[3:]:v for k,v in o.items() if k.startswith('wf_') and isinstance(v,(str,int,float))}) for o in bpy.context.scene.objects if o.get('wf_schema_path')]
        (HERE/'build').mkdir(exist_ok=True)
        (HERE/'build/scene-inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
        print(msg)
    finally:
        for name,schema in detached.items():bpy.data.objects[name]['wf_schema_path']=schema

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path);ap.add_argument('--export',type=Path);ap.add_argument('--overwrite',action='store_true');ap.add_argument('--preset',choices=C['presets'],default='default')
    ap.add_argument('--add-teapots',type=Path,metavar='BLEND',help='append the TEAPOTS collection to a reviewed Blender file, keeping its manual edits; refuses if it is already there')
    ap.add_argument('--settings-owners',type=Path,metavar='BLEND',help='replace the three SampleSettings owners of a reviewed Blender file with FieldTypes and RuntimeSettings, keeping its manual edits; refuses if they are already there')
    ap.add_argument('--add-sky',type=Path,metavar='BLEND',help='append the SKY collection (three Mesh mattes) and its Time of day owner to a reviewed Blender file, keeping its manual edits; refuses if it is already there')
    ap.add_argument('--pack-textures',type=Path,metavar='BLEND',help='store the current .tga files inside a reviewed Blender file, keeping its manual edits; run it again after prepare_assets.py changes one')
    ap.add_argument('--add-cel',type=Path,metavar='BLEND')
    ap.add_argument('--add-phong',type=Path,metavar='BLEND')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.add_cel:
        wf_blender.register();bpy.ops.wm.open_mainfile(filepath=str(args.add_cel.resolve()))
        add_cel();relativize();pack_textures()
        bpy.ops.wm.save_mainfile()
    elif args.add_phong:
        wf_blender.register();bpy.ops.wm.open_mainfile(filepath=str(args.add_phong.resolve()))
        add_phong();relativize()
        bpy.ops.wm.save_mainfile()
    elif args.pack_textures:
        bpy.ops.wm.open_mainfile(filepath=str(args.pack_textures.resolve()))
        pack_textures()
        bpy.ops.wm.save_mainfile()
        print('Packed into',args.pack_textures,':',', '.join(sorted(i.name for i in bpy.data.images if i.packed_file)))
    elif args.add_sky:
        wf_blender.register();bpy.ops.wm.open_mainfile(filepath=str(args.add_sky.resolve()))
        add_sky();relativize()
        bpy.ops.wm.save_mainfile()
        print('Added SKY to',args.add_sky)
    elif args.settings_owners:
        wf_blender.register();bpy.ops.wm.open_mainfile(filepath=str(args.settings_owners.resolve()))
        settings_owners();relativize()
        bpy.ops.wm.save_mainfile()
        print('Settings owners in',args.settings_owners,':',', '.join(o.name for o in bpy.data.collections['CONFIG'].objects))
    elif args.add_teapots:
        from prepare_assets import prepare
        prepare()
        wf_blender.register();bpy.ops.wm.open_mainfile(filepath=str(args.add_teapots.resolve()))
        add_teapots();relativize()
        bpy.ops.wm.save_mainfile()
        print('Added TEAPOTS to',args.add_teapots)
    elif args.export:
        wf_blender.register();bpy.ops.wm.open_mainfile(filepath=str(args.export.resolve()));export(args.export)
    else:
        out=(args.output or HERE/'build/baseline-generated.blend').resolve()
        if out.exists() and not args.overwrite:raise RuntimeError('Refusing to overwrite an existing Blender file; use --overwrite explicitly')
        out.parent.mkdir(parents=True,exist_ok=True);build(args.preset)
        bpy.ops.wm.save_as_mainfile(filepath=str(out))
        relativize()
        bpy.ops.wm.save_as_mainfile(filepath=str(out))
        print('Generated editable scene:',out)
