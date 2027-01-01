"""Marigold kit: export a village's grey-box in one Blender pass (run inside the Blender container by a level's
generate.py): the materials, the room, the cameras and lights, the scene, the director and the actor map.

Before exporting it runs the plan's layout checks (layout.D.checks), the timeline self-test and the Journey clearance
gate (marigold_clearance.py), and stops on any failure. Modelled on Yule Lads' Cove's generate.py.
Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Implementation phases".

    export(here, title, layout, timeline, director, scene)     here: the level's directory; scene: scene.build()
"""
import json
import math
from pathlib import Path

import bpy

import wf_blender
import wf_core
from wf_blender.export_level import _seed_defaults
from wf_blender.pose_chunk import joint_order
from marigold_cast import atlas_image, problems as cast_problems
from marigold_clearance import check
from marigold_clock import dial_problems
from marigold_materials import SIZE, material_for, pixels, uv_material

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


def export(here, title, L, tl, director, scene):
    problems = L.D.checks() + dial_problems(L.D)
    problems += [p for name, (m, _, _) in scene.models.items() if material_for(name) == 'cast' for p in cast_problems(m)]
    assert not problems, f'{L.D.__name__}.py: {problems}'
    tl.selftest()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    image = bpy.data.images.new('marigold.tga', width=SIZE, height=SIZE, alpha=False)
    image.pixels.foreach_set(pixels())
    image.filepath_raw = str(here / 'marigold.tga')
    image.file_format = 'TARGA_RAW'
    image.save()
    material = bpy.data.materials.new('MarigoldGrey')
    material.use_nodes = True
    tex = material.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    bsdf = next(nd for nd in material.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    material.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    material['wf_double_sided'] = False             # solid models single-sided (HOWTO frame-budget pitfall)
    glow = material.copy()
    glow.name = 'MarigoldGrey-glow'
    glow['wf_prelit'] = True                        # the dial keeps its colour and light (and is the capture's key)
    flat = material.copy()
    flat.name = 'MarigoldGrey-flat'
    flat['wf_double_sided'] = True                  # the backdrop sheets

    atlas_image(HERE / 'textures/src', 512).save(here / 'marigold_cast.tga', compression=None)
    cast = bpy.data.materials.new('MarigoldCast')
    cast.use_nodes = True
    tex = cast.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(here / 'marigold_cast.tga'))
    bsdf = next(nd for nd in cast.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
    cast.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    cast['wf_double_sided'] = False

    actor('Level', 'levelobj')
    actor('Room', 'room', bounds=L.ROOM)
    direct = actor('Director', 'director')
    actor('Player', 'player', (0, -16, 0.7), **{'Visibility Mailbox': 0})
    eye, look = L.FRONT[:3], L.FRONT[3:]
    actor('Camera', 'camera', eye, **{'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingStartDistance': 900.,
                                      'FoggingCompleteDistance': 1000.})
    actor('LookAt', 'target', look)
    actor('cs_main', 'camshot', eye, **{'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed',
          'Position X': 'Absolute', 'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': L.HITHER, 'Yon': L.YON,
          'FOV': L.FOV_V, 'Pan Time In Seconds': 0.})
    actor('Ambient', 'light', lightType='Ambient', lightRed=.55, lightGreen=.55, lightBlue=.58)
    sun = actor('Sun', 'light', lightType='Directional', lightRed=.62, lightGreen=.60, lightBlue=.55)
    sun.rotation_euler = (0, math.radians(40), math.radians(58))
    actor('Sky', 'matte', **{'Matte Type': 'Color', 'Background Color': 0xc8d4e0})   # grey-box sky; the dome is Phase 5

    report = check(L, tl.CAMERA, scene.models)
    bones = {}
    for name, (m, at, cell) in scene.models.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(m.vertices, [], m.faces)
        mesh.update()
        mesh.materials.append({'glow': glow, 'flat': flat, 'plain': material, 'cast': cast}[material_for(name)])
        uv = mesh.uv_layers.new(name='UVMap')
        # textile writes rows in image order, so a picture's top row is v = 0 here. The cast's corners count down from the
        # top already; the grey-box atlas is drawn from the bottom up, every corner at its flat tile's centre.
        corners = m.uvs if hasattr(m, 'uvs') else [((u, 1 - v),) * 3 for u, v in (uv_material(c, 0.5, 0.5) for c in m.colors)]
        for poly, face in zip(mesh.polygons, corners):
            for i, at_uv in zip(poly.loop_indices, face):
                uv.data[i].uv = at_uv
        obj = actor(name, 'platform', at, mesh, **{'Visibility Mailbox': cell})
        if len(getattr(m, 'joints', ())) > 1:
            bones[name] = rig(obj, m)

    indices = {obj.name: i for i, obj in enumerate((o for o in bpy.context.scene.objects if o.type != 'ARMATURE'), 1)}
    missing = [nm for nm in director.ACTORS if nm not in indices]
    assert not missing, f'actors the director writes are missing: {missing}'
    for p in tl.TROUPE.performers:
        assert bones[p.actor] == p.bones, f'{p.actor}: the exporter orders the bones {bones[p.actor]}'
    direct['wf_Script'] = director.script(indices)
    (here / 'actor-map.json').write_text(json.dumps({'indices': indices, 'bones': bones}, indent=2) + '\n')
    bpy.ops.wf.export_level(filepath=str(here / f'{L.LEVEL}.lev'))
    tris = {nm: m.triangles() for nm, (m, _, _) in scene.models.items()}
    back = sum(t for nm, t in tris.items() if nm.startswith('Backdrop'))
    print(f'{title} grey-box: {len(indices)} actors, {len(tris)} models, {sum(tris.values()) - back} triangles '
          f'(+{back} in the hidden backdrop trial), {L.MAX_HOUSES} houses; clearance {report}')
