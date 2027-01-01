"""Marigold kit: export a village in one Blender pass (run inside the Blender container by a level's
generate.py): the materials, the room, the cameras and lights, the scene, the director and the actor map.

Before exporting it runs the plan's layout checks (layout.D.checks), the timeline self-test and the Journey clearance
gate (marigold_clearance.py), and stops on any failure. Modelled on Yule Lads' Cove's generate.py.
Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Implementation phases".

    export(here, title, layout, timeline, director, scene)     here: the level's directory; scene: scene.build()
"""
import json
import math
import subprocess
from pathlib import Path

import bpy

import wf_blender
import wf_core
import sky_dome
from wf_blender.export_level import _seed_defaults
from wf_blender.pose_chunk import joint_order
from marigold_cast import atlas_image, problems as cast_problems
from marigold_clearance import check
from marigold_clock import dial_problems
import marigold_life as LIFE
from marigold_materials import MIPMAPPED, SIZE, look, map_image, material_for, pixels, uv_material

HERE = Path(__file__).resolve().parent
OAS = HERE.parents[1] / 'wfsource/source/oas'
REACH = (-1.3, -1.3, -0.1, 1.3, 1.3, 3.0)        # a performer's box at any pose and any turn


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


def rig(obj, figure):
    """Bind a marigold_cast figure's mesh to its bones, each aligned with the mesh (docs/howto/pose-rigging.md).
    Returns the bones in the engine's channel order."""
    arm = bpy.data.objects.new(obj.name + 'Rig', bpy.data.armatures.new(obj.name + 'Rig'))
    bpy.context.scene.collection.objects.link(arm)
    arm.location = obj.location
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for name, (pivot, parent) in figure.joints.items():
        bone = arm.data.edit_bones.new(name)
        bone.head, bone.tail = pivot, (pivot[0], pivot[1] + .15, pivot[2])
        if parent:
            bone.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    groups = {name: obj.vertex_groups.new(name=name) for name in figure.joints}
    for i, owners in enumerate(figure.weights):
        for name, w in owners:
            groups[name].add([i], w, 'ADD')
    obj.modifiers.new('Rig', 'ARMATURE').object = arm
    obj['wf_pose'] = True
    obj['wf_original_bbox'], obj['wf_had_authored_bbox'] = REACH, True
    return [b.name for b in joint_order(arm)]


def panorama(source, roll):
    """The sky's picture, turned by `roll` of its width, so that the volcano stands where the level wants it."""
    from PIL import Image
    im = Image.open(source).convert('RGB')
    shift = round(im.width * roll)
    out = Image.new('RGB', im.size)
    # the seam the turn brings into view is faded: the picture's two edges do not quite meet
    edge = 96
    flat = im.copy()
    strip = im.crop((0, 0, edge, im.height)).transpose(Image.FLIP_LEFT_RIGHT)
    mask = Image.linear_gradient('L').rotate(90).resize((edge, im.height))
    flat.paste(strip, (im.width - edge, 0), mask)
    out.paste(flat, (shift, 0))
    out.paste(flat, (shift - im.width, 0))
    return out


def export(here, title, L, tl, director, scene):
    problems = L.D.checks() + dial_problems(L.D)
    problems += [p for name, (m, *_) in scene.models.items() if material_for(name) == 'cast' for p in cast_problems(m)]
    assert not problems, f'{L.D.__name__}.py: {problems}'
    tl.selftest()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    image = bpy.data.images.new('marigold.tga', width=SIZE, height=SIZE, alpha=False)
    image.pixels.foreach_set(pixels())
    image.filepath_raw = str(here / 'marigold.tga')
    image.file_format = 'TARGA_RAW'
    image.save()
    atlas_image(HERE / 'textures/src', 512).save(here / 'marigold_cast.tga', compression=None)
    materials = {}

    def material(key):
        """The material of a key: the cast's atlas, a texture map, or the flat tones (one material for all of them)."""
        way = look(key)
        name = 'MarigoldCast' if key == 'cast' else 'mc-' + key if way['source'] or way['tone'] else 'MarigoldTones'
        if name in materials:
            return materials[name]
        mat = materials[name] = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = next(nd for nd in mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        if way['tone']:
            bsdf.inputs['Base Color'].default_value = (*(c / 255 for c in way['tone']), 1.0)
        else:
            file = here / {'MarigoldCast': 'marigold_cast.tga', 'MarigoldTones': 'marigold.tga'}.get(name, f'mc-{way["source"]}.tga')
            if way['source'] and not any(str(file) == bpy.path.abspath(im.filepath_raw) for im in bpy.data.images):
                map_image(HERE / 'textures/src', way['source']).save(file, compression=None)
            tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image = bpy.data.images.load(str(file), check_existing=True)
            mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        mat['wf_double_sided'] = way['loose']            # solid models single-sided (HOWTO frame-budget pitfall)
        if way['glowing']:
            mat['wf_prelit'] = True
        if way['cutout']:
            mat['wf_alpha_cutout'] = True
        if way['opacity']:
            mat['wf_opacity'] = way['opacity']
        return mat

    actor('Level', 'levelobj')
    actor('Room', 'room', bounds=L.ROOM)
    direct = actor('Director', 'director')
    actor('Player', 'player', (0, -16, 0.7), **{'Visibility Mailbox': 0})
    eye, gaze = L.FRONT[:3], L.FRONT[3:]
    actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 900.,
                                      'FoggingCompleteDistance': 1000.})
    actor('LookAt', 'target', gaze)
    actor('cs_main', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
          'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': L.HITHER, 'Yon': L.YON,
          'FOV': L.FOV_V, 'Pan Time In Seconds': 0.})
    actor('Ambient', 'light', lightType='Ambient', lightRed=.55, lightGreen=.55, lightBlue=.58)
    sun = actor('Sun', 'light', lightType='Directional', lightRed=.62, lightGreen=.60, lightBlue=.55)
    sun.rotation_euler = (0, math.radians(40), math.radians(58))
    actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0xc8d4e0})   # behind the sky's domes

    report = check(L, tl.CAMERA, scene.models)
    bones = {}
    for name, (m, at, cell, *turned) in scene.models.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(m.vertices, [], m.faces)
        mesh.update()
        # textile writes rows in image order, so a picture's top row is v = 0 here. The cast's and the maps' corners
        # count down from the top already; the tones' atlas is drawn from the bottom up, each corner at its tile's centre.
        cast = material_for(name) == 'cast'
        slots = []
        uv = mesh.uv_layers.new(name='UVMap')
        for poly, key, corners in zip(mesh.polygons, ['cast'] * len(m.faces) if cast else m.colors, m.uvs):
            mat = material(key)
            if mat not in slots:
                slots.append(mat)
                mesh.materials.append(mat)
            poly.material_index = slots.index(mat)
            if look(key)['tone']:
                corners = ((0, 0), (1, 0), (0, 1))
            elif corners is None:
                u, v = uv_material(key, 0.5, 0.5)
                corners = ((u, 1 - v),) * 3
            for i, at_uv in zip(poly.loop_indices, corners):
                uv.data[i].uv = at_uv
        obj = actor(name, 'platform', at, mesh, **{'Visibility Mailbox': cell})
        if turned:                                       # a string, turned to its cord's heading
            obj.rotation_euler = (0, 0, math.radians(turned[0]))
        if len(getattr(m, 'joints', ())) > 1:
            bones[name] = rig(obj, m)

    panorama(HERE / 'textures/src/sky-panorama.png', L.SKY['roll']).save(here / 'marigold-sky.png')
    sky_dome.build(OAS.parents[2], here, 'marigold-sky.png', 'MarigoldSky', LIFE.SKY_CELLS, radius=L.SKY['radius'], centre_z=0,
                   height=L.SKY['height'], horizon_v=L.SKY['horizon_v'])
    actor(LIFE.SETTINGS_TYPE, LIFE.SETTINGS_TYPE.lower(), (0, -6, 0.5), **{'Editor Label': title})

    indices = {obj.name: i for i, obj in enumerate((o for o in bpy.context.scene.objects if o.type != 'ARMATURE'), 1)}
    missing = [nm for nm in director.D.actors if nm not in indices]
    assert not missing, f'actors the director writes are missing: {missing}'
    for p in tl.TROUPE.performers:
        assert bones[p.actor] == p.bones, f'{p.actor}: the exporter orders the bones {bones[p.actor]}'
    catalog = json.loads(subprocess.check_output([str(OAS.parents[2] / 'wftools/wf_attr_edit/target/release/catalog'),
                                                  str(OAS / f'{LIFE.SETTINGS_TYPE.lower()}.oad')], text=True))
    fields = {f['key']: f['index'] for f in catalog['fields']}
    direct['wf_Script'] = director.script(indices, {label: fields[label] for _, label, _ in LIFE.SETTINGS})
    (here / 'actor-map.json').write_text(json.dumps({'indices': indices, 'bones': bones, 'fields': {label: fields[label] for _, label, _ in LIFE.SETTINGS}}, indent=2) + '\n')
    bpy.ops.wf.export_level(filepath=str(here / f'{L.LEVEL}.lev'))
    mips = [f'mc-{k}.tga' for k in MIPMAPPED if (here / f'mc-{k}.tga').exists()]
    (here / 'textile.flags').write_text('PAGEX=1024\nPAGEY=1024\nPERMPAGEX=1024\nPERMPAGEY=1024\nCOMPACT_BINARY_ALPHA=1\n'
                                        f'MIPMAP_TEXTURES={",".join(mips)}\n')
    tris = sum(m.triangles() for m, *_ in scene.models.values())
    print(f'{title}: {len(indices)} actors, {len(scene.models)} models, {tris} triangles, {L.MAX_HOUSES} houses; clearance {report}')
