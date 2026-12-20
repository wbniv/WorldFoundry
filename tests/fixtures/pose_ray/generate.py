"""Spotted ray. See docs/plans/2026-12-21-unified-animation.md."""
import sys
from math import cos, exp, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'wftools'))
import wf_blender
import wf_core
from wf_blender.export_level import _seed_defaults, export_scene_to_lev
from wf_blender.pose_chunk import joint_order


def actor(name, cls, mesh=None, pos=(0, 0, 0), bounds=None, **fields):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = ROOT / 'wfsource/source/oas' / (cls + '.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {'Mobility': 'Anchored', 'Mass': 0., 'Model Type': 'Mesh' if mesh else 'None',
              'Visibility Mailbox': int(bool(mesh)), 'Script': '', 'Script Controls Input': 'False',
              'Moves Between Rooms': 'False', 'Number Of Local Mailboxes': 0, **fields}
    for key, value in values.items():
        obj['wf_' + key] = value
    if mesh:
        obj['wf_Mesh Name'] = name.lower() + '.iff'
        obj['wf_baked_vertex_color'] = 'shade'
    obj['wf_original_bbox'] = bounds or (-.05, -.05, -.05, .05, .05, .05)
    obj['wf_had_authored_bbox'] = True
    return obj


def make_mesh(name, points, faces, colours):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1, 1, 1, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (1, 1, 1, 1)
    mat['wf_prelit'] = mat['wf_double_sided'] = mat['wf_baked_vertex_color'] = True
    mesh.materials.append(mat)
    shade = mesh.color_attributes.new('shade', 'BYTE_COLOR', 'CORNER')
    for loop in mesh.loops:
        shade.data[loop.index].color_srgb = (*colours[loop.vertex_index], 1.)
    return mesh


def seabed():
    """A static depth and scale reference behind the moving silhouette."""
    points, faces, colours = [], [], []
    steps = 64
    for j in range(steps + 1):
        for i in range(steps + 1):
            x, y = (i-32)*1.45, (j-25)*1.45
            a = .6*x + .3*y + .6*sin(.86*y)
            b = .88*y - .36*x + .47*cos(.85*x)
            ripple = max(0, 1 - 2.4*abs(sin(2*a) + .8*cos(2*b)))**2
            light = exp(-.012*(x*x + (y-9)**2))
            depth = .06 + light*(.62 + .25*sin(a)**2 + .13*ripple)
            colours.append((.018 + .013*depth, .085 + .24*depth, .19 + .25*depth))
            p = len(points)
            points.append((x, y, -3))
            if i and j:
                faces.append((p-steps-2, p-steps-1, p, p-1))
    actor('Seabed', 'platform', make_mesh('Water', points, faces, colours),
          bounds=(-47, -37, -3.1, 47, 57, -2.9))


def ray_mesh():
    points, faces, colours, arch, waves = [], [], [], [], []

    def vertex(x, y, z, rgb, camber=0., offset=(0, 0, 0), delay=0.):
        points.append((x, y, z))
        colours.append(rgb)
        arch.append(camber)
        waves.append((offset, delay))
        return len(points) - 1

    # Closed elliptical sections running from nose to trailing edge.
    sections, sides = 48, 32
    for i in range(sections + 1):
        x = 3.2 * (2 * i / sections - 1)
        r = abs(x) / 3.2
        front = -1.28 + 1.72 * r**1.28
        back = .455 + .805 * exp(-5*r) + .32 * sin(pi*r)
        for k in range(sides):
            angle = tau * k / sides
            u = (1 - cos(angle)) / 2
            y = front + u * (back - front)
            z = (.009 + .34 * exp(-42*r*r) + .13*(1-r)**.6) * sin(angle)
            z += .19*r**3 + .05*(1-r)*cos(4*u)
            light = max(0, sin(angle)) * (.6 + .4 * cos(pi*r))
            rgb = (.04 + .08*light, .28 + .44*light, .53 + .4*light)
            if k > sides//2:
                rgb = (.43, .82, .88)
            elif k <= 1 or k == sides//2:
                rgb = (.14, .87, .94)
            elif 3 <= k <= 13 and (i + k//3) % 4 == 0 and k % 3 == 0:
                rgb = (.84, 1., .94)
            vertex(x, y, z, rgb, .35*sin(pi*u)*sin(pi*r),
                   (0, 0, .26*u*u*(.1 + sin(pi*r))), .32*u + .2*r)
            if i:
                a, b = i*sides + k, i*sides + (k+1) % sides
                faces.append((a-sides, a, b, b-sides))
    faces.extend([tuple(range(sides)), tuple(reversed(range(sections*sides, (sections+1)*sides)))])
    # The tail uses the root joint. The wave alone propagates to its tip.
    for i in range(25):
        u = i / 24
        radius = .13*(1-u)**2 + .015
        start = len(points)
        for k in range(8):
            a = tau*k/8
            vertex(radius*cos(a), .84 + 3*u, radius*sin(a) - .18*u,
                   (.08, .48 + .27*sin(a), .68 + .22*sin(a)), 0, (.58*u, 0, .09*u), .3 + .8*u)
            if i:
                p, q = start+k, start+(k+1)%8
                faces.append((p-8, q-8, q, p))
    # A pair of gold eyes and dark pupils protrude through the leading edge.
    for sign in (-1, 1):
        for y, z, radius, colour in ((-.76, .295, .127, (1., .71, .18)), (-.83, .359, .079, (.015, .07, .16))):
            for j in range(7):
                b = pi*(j/6 - .5)
                start = len(points)
                for k in range(12):
                    a = tau*k/12
                    vertex(.328*sign + radius*cos(a)*cos(b), y + radius*sin(a)*cos(b), z + radius*sin(b), colour)
                    if j:
                        p, q = start+k, start+(k+1)%12
                        faces.append((p-12, q-12, q, p))
    mesh = make_mesh('Ray', points, faces, colours)
    obj = actor('Ray', 'platform', mesh, bounds=(-3.6, -1.5, -2.5, 3.6, 4., 2.5))
    obj['wf_pose'] = True
    obj.shape_key_add(name='Basis')
    key = obj.shape_key_add(name='morph_arch', from_mix=False)
    mesh.attributes.new('wf_wave_offset', 'FLOAT_VECTOR', 'POINT')
    mesh.attributes.new('wf_wave_delay', 'FLOAT', 'POINT')
    for i, (offset, delay) in enumerate(waves):
        key.data[i].co.z += arch[i]
        mesh.attributes['wf_wave_offset'].data[i].vector = offset
        mesh.attributes['wf_wave_delay'].data[i].value = delay
    return obj


def rig(ray):
    arm = bpy.data.objects.new('Wings', bpy.data.armatures.new('Wings'))
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    bones = arm.data.edit_bones
    for name, x, parent in [('root', 0, None), ('left', -.52, 'root'), ('left_tip', -1.78, 'left'),
                            ('right', .52, 'root'), ('right_tip', 1.78, 'right')]:
        bone = bones.new(name)
        bone.head = (x, 0, 0)
        bone.tail = bone.head + Vector((0, .3, 0))
        if parent:
            bone.parent = bones[parent]
        ray.vertex_groups.new(name=name)
    bpy.ops.object.mode_set(mode='OBJECT')
    ray.modifiers.new('Wings', 'ARMATURE').object = arm
    for v in ray.data.vertices:
        x = abs(v.co.x)
        side = 'left' if v.co.x < 0 else 'right'
        wing = min(1., max(0., (x - .42) / .5))
        tip = min(1., max(0., (x - 1.42) / .72))
        for name, weight in [('root', 1-wing), (side, wing-tip), (side+'_tip', tip)]:
            if weight:
                ray.vertex_groups[name].add([v.index], weight, 'REPLACE')
    return arm


def script(index, arm):
    channels = ['phase sin-rev .45 * .5 +'] + ['0']*5 + ['1']*4
    for bone in joint_order(arm):
        turn = '0'
        if bone.parent:
            turn = 'phase .14 - sin-rev .063 *' if bone.name.endswith('tip') else 'phase sin-rev .072 *'
            if bone.name.startswith('right'):
                turn += ' negate'
        channels.extend(['0', turn, '0'])
    channels.extend(['phase', '1'])
    writes = '\n'.join(f'  {v} {700+i} write-mailbox' for i, v in enumerate(channels))
    return (f'\\ Spotted ray\n: phase INDEXOF_TIME read-mailbox 3 / ;\n: swim\n{writes}\n'
            f'  700 {len(channels)} 8 {index} deform-block 727 write-mailbox ;\nswim\n')


def generate(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    eye = (1.6, -3.2, 2.86)
    actor('Level', 'levelobj')
    actor('Room', 'room', bounds=(-60, -60, -20, 60, 60, 30))
    director = actor('Director', 'director')
    actor('Player', 'player', pos=(0, 15, 0))
    actor('Camera', 'camera', pos=eye, Mobility='Camera', **{'Moves Between Rooms': 'True',
          'FoggingStartDistance': 900., 'FoggingCompleteDistance': 1000.})
    actor('LookAt', 'target', pos=(0, .42, 0))
    actor('cs_wide', 'camshot', pos=eye, Follow='LookAt', Target='LookAt', Rotation='Fixed', Hither=1.,
          Yon=200., FOV=30., **{'Track Object': 'LookAt', 'Position X': 'Absolute', 'Position Y': 'Absolute',
                               'Position Z': 'Absolute', 'Pan Time In Seconds': 0.})
    actor('Ambient', 'light', lightType='Ambient', lightRed=1., lightGreen=1., lightBlue=1.)
    actor('Background', 'matte', **{'Matte Type': 'Color', 'Background Color': 0x051934})
    actor('Sun', 'light', lightType='Directional', lightRed=0., lightGreen=0., lightBlue=0.)
    actor('Settings', 'levelsettings', **{'Show framerate': 0})
    seabed()
    ray = ray_mesh()
    arm = rig(ray)
    bpy.context.view_layer.update()
    actors = [o.name for o in bpy.context.scene.objects if o.get('wf_schema_path')]
    director['wf_Script'] = script(actors.index(ray.name) + 1, arm)
    ok, message = export_scene_to_lev(bpy.context, str(out/'pose_ray.lev'))
    if not ok:
        raise RuntimeError(message)


if __name__ == '__main__':
    generate(Path(sys.argv[sys.argv.index('--')+1]))
