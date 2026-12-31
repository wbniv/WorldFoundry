"""Rebuild the plan's original Cycles studies with Blender 5.0.

blender -b --factory-startup -t 4 --python-exit-code 1 -P render.py [-- slug ...]
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent
pi = math.pi
mesh = bpy.ops.mesh
scenes = {}


def study(fn):
    scenes[fn.__name__.replace('_', '-')] = fn
    return fn


def surface(name, color, metal=0, rough=.35, glow=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF').inputs
    shader['Base Color'].default_value = (*color, 1)
    shader['Metallic'].default_value = metal
    shader['Roughness'].default_value = rough
    if glow:
        shader['Emission Color'].default_value = (*color, 1)
        shader['Emission Strength'].default_value = glow
    return mat


def finish(mat, scale=None, bevel=0, smooth=True):
    obj = bpy.context.object
    if scale:
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new('Edge light', 'BEVEL')
        mod.width, mod.segments = bevel, 4
        mod.harden_normals = True
        obj.modifiers.new('Normals', 'WEIGHTED_NORMAL')
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    obj.data.materials.append(mat)
    return obj


def box(loc, size, mat, b=.04):
    mesh.primitive_cube_add(size=1, location=loc)
    return finish(mat, size, b, False)


def orb(loc, r, mat):
    mesh.primitive_uv_sphere_add(segments=64, ring_count=32, location=loc)
    return finish(mat, (r, r, r) if isinstance(r, (int, float)) else r)


def ring(loc, r, tube, mat, tilt=0):
    mesh.primitive_torus_add(major_radius=r, minor_radius=tube, major_segments=96,
                             minor_segments=32, location=loc, rotation=(tilt, 0, 0))
    return finish(mat)


def disc(loc, r, depth, mat):
    mesh.primitive_cylinder_add(vertices=96, radius=r, depth=depth, location=loc)
    return finish(mat, bevel=.025, smooth=False)


def point_at(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z', 'Y').to_euler()


def light(pos, watts, size, color=(1, .91, .78), target=(0, 0, 0), strip=0):
    bpy.ops.object.light_add(type='AREA' if size else 'POINT', location=pos)
    obj = bpy.context.object
    if size:
        point_at(obj, target)
        obj.data.size = size
        if strip:
            obj.data.shape = 'RECTANGLE'
            obj.data.size_y = strip
    obj.data.energy = watts
    obj.data.color = color
    return obj


def studio(width=9, pos=(4, -12, 6), target=(0, 0, 1), lamps=True, floor=True):
    bpy.ops.object.camera_add(location=pos)
    scene.camera = cam = bpy.context.object
    point_at(cam, target)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = width
    if floor:
        box((0, 0, -.1), (80, 80, .2), navy, 0)
    if lamps:
        light((-4, -4, 7), 1150, 4)
        light((2, 3, 5), 1350, 3, (.36, .77, 1))
        light((4, -4, 2), 270, 2, (1, .4, .18))


@study
def per_object_scale():
    studio(9.6, (4, -13, 6), (0, 0, 1.23))
    for i in range(-12, 13):
        for angle in (0, pi/2):
            box((i if angle == 0 else 0, i if angle else 0, 0), (.012, 25, .008), steel, 0).rotation_euler.z = angle
    for x, s, color in [(-3, .65, cream), (-.7, 1, jade), (2.35, 1.4, red)]:
        for dx in [-.71, .71]:
            for dy in [-.58, .58]:
                box((x+dx*s, dy*s, .45*s), (.14*s, .14*s, .9*s), brass)
            box((x+dx*s, .62*s, 1.62*s), (.14*s, .14*s, 1.58*s), brass)
        box((x, 0, s), (1.85*s, 1.6*s, .36*s), color, .14*s)
        box((x, .59*s, 2.1*s), (1.87*s, .37*s, .98*s), color, .16*s)


@study
def spawn_templates():
    studio(10.8, (3, -13, 5), (0, 0, 1.36))
    for i, x in enumerate([-3.9, -1.25, 1.33, 3.9]):
        disc((x, 0, .09), 1.12, .18, steel)
        ring((x, 0, .18), .98, .035, lit)
        mat = [jade, cream, red, brass][i]
        for a in (-1, 1):
            box((x+.36*a, 0, .4), (.55, .87, .45), navy, .12)
            orb((x+.78*a, 0, 1.13), (.22, .34, .43), brass)
        body = box((x, 0, 1.06), (1.31, .94, 1.11), mat, .26)
        head = box((x, 0, 2), (1.64, 1.12, .93), mat, .23)
        box((x, -.54, 2), (1.32, .17, .55), navy, .08)
        for a in (-1, 1):
            orb((x+.32*a, -.64, 2), (.09, .045, .16), lit)
        disc((x, 0, 2.64), .046, .42, brass)
        orb((x, 0, 2.89), .13, lit)
        if i == 0:
            for part in (body, head):
                part.modifiers.new('Template', 'WIREFRAME').thickness = .023


@study
def strip_lights():
    studio(8, (1, -12, 6), (0, 0, 1), False)
    chrome = surface('Polished steel', (.55, .65, .74), .96, .16)
    for y in (-1, .75):
        rod = disc((0, y, .58), .58, 6.2, chrome)
        rod.rotation_euler.y = pi/2
        for x in (-3.14, 3.14):
            disc((x, y, .58), .59, .1, brass).rotation_euler.y = pi/2
    for x in (-2.7, 2.7):
        box((x, .75, 1.73), (.07, .07, 1.75), steel)
    box((0, .75, 2.61), (5.65, .12, .12), lit)
    light((0, .75, 2.55), 190, 5.6, (.18, .9, 1), strip=.085)
    light((-1, -1.2, 2.4), 180, 0, (1, .29, .06))
    orb((-1, -1.2, 2.4), .12, hot)
    light((-4, 4, 5), 240, 3)


@study
def local_lamps():
    studio(10, (0, -12, 4), (0, 0, 1.6), False)
    for x in range(-8, 9):
        box((x, 1, 2), (.99, .45, 6), steel)
        for y in range(-6, 1):
            box((x, y, .01), (.99, .99, .04), navy)
    for x, tint, mat in [(-2.8, (1, .15, .035), hot), (2.8, (.05, .52, 1), lit)]:
        disc((x, .45, 3.9), .04, 3, brass)
        mesh.primitive_cone_add(vertices=64, radius1=.52, radius2=.14, depth=.54, location=(x, .45, 2.62))
        finish(brass)
        orb((x, .45, 2.25), .23, mat)
        light((x, .22, 1.94), 230, 0, tint)
        for sign in [-1, 1]:
            box((x+sign*.72, -.2, .42), (.72, .78, .8), cream, .08)
        ring((x, -.12, .05), 1.55, .02, mat)


@study
def calculated_shadows():
    studio(9.6, (0, -9, 11), (0, .05, .72), False, False)
    box((0, 0, -.1), (100, 100, .2), surface('Sand', (.55, .4, .25)))
    light((-3, 6, 9), 2800, .37)
    light((2, -4, 6), 260, 5, (.4, .8, 1))
    ring((-2.6, .73, 1.53), 1, .22, jade, .31)
    disc((.34, .67, 1.5), .5, 1.4, red).rotation_euler.y = pi/2
    for x in [-.36, 1.04]:
        orb((x, .67, 1.5), .5, red)
    orb((2.85, .7, 1.5), .78, steel)


@study
def brushed_metal():
    studio(7.8, (0, -10, 9), (0, 0, .42), False)
    light((-1.6, -3, 5), 950, 1.8)
    light((2, 4, 5), 1250, 4, (.38, .74, 1), strip=.4)
    for x, value in [(-1.85, 0), (1.85, 1)]:
        mat = surface('Gold', (.86, .43, .12), .93, .32)
        mat.node_tree.nodes.get('Principled BSDF').inputs['Anisotropic'].default_value = value
        ring((x, 0, .55), 1.25, .35, mat)
        disc((x, 0, .3), 1.18, .38, navy)
        for i in range(12):
            a = i*pi/6
            box((x+.76*math.sin(a), .76*math.cos(a), .51), (.055, .22, .04), cream, .01).rotation_euler.z = -a
        disc((x, 0, .65), .34, .4, mat)
        orb((x, 0, .89), .18, red)


@study
def phong_highlights():
    studio(8.4, (0, -11, 4.7), (0, 0, 1.48), False)
    light((-3, -4, 6), 920, 1)
    light((3, 4, 4), 1450, 4, (.1, .8, 1))
    for x, smooth in [(-1.99, False), (1.99, True)]:
        mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.65, location=(x, 0, 1.64))
        finish(jade, smooth=smooth)


@study
def cel_shading():
    studio(9.2, (1, -14, 4), (0, 0, 1.53))
    # Discrete face colours approximating a three-band diffuse shader.
    tones = [surface('Band', col, glow=.46) for col in
             [(.18, .015, .04), (.81, .065, .015), (.98, .39, .09)]]
    mesh.primitive_monkey_add(location=(-1.96, 0, 1.55))
    head = finish(tones[0], (1.46,)*3, smooth=False)
    for mat in tones[1:]:
        head.data.materials.append(mat)
    for poly in head.data.polygons:
        dot = poly.normal.dot(Vector((-.5, -.5, .69)))
        poly.material_index = int(dot > .02) + int(dot > .64)
    orb((2.17, 0, 1.46), 1.46, red)


@study
def jolt_physics():
    # Blender rigid bodies illustrate impact, independent of the runtime solver.
    studio(12, (2, -15, 5.8), (0, 0, 1.42), floor=False)

    def rigid(obj, mass=1, passive=False):
        bpy.context.view_layer.objects.active = obj
        bpy.ops.rigidbody.object_add()
        obj.rigid_body.type = 'PASSIVE' if passive else 'ACTIVE'
        obj.rigid_body.mass = mass
        obj.rigid_body.collision_shape = 'BOX'
        return obj.rigid_body

    rigid(box((0, 0, -.12), (80, 80, .24), navy), passive=True)
    for i in range(3):
        for j in range(3):
            rigid(box((.88*i-.6, 0, .443+.884*j), (.87,)*3, [cream, jade, brass][(i+j)%3], .075))
    ball = orb((-4.7, 0, .74), .73, red)
    rb = rigid(ball, 4)
    rb.collision_shape = 'SPHERE'
    rb.kinematic = True
    rb.keyframe_insert(data_path='kinematic', frame=5)
    rb.kinematic = False
    rb.keyframe_insert(data_path='kinematic', frame=6)
    for f in range(1, 6):
        ball.location.x = -4.7 + (f-1)*.45
        ball.keyframe_insert(data_path='location', frame=f)
    for f in range(1, 17):
        scene.frame_set(f)
    for x in [-4.6, -3.25, -1.9]:
        ring((x, 0, .015), .47, .022, lit)


@study
def impasto_shading():
    studio(8, (0, -3, 10), (0, 0, 0), False)
    light((-6, 2, 1.95), 1400, 1.2)
    light((2, -3, 5), 240, 4, (.28, .61, 1))
    rng = random.Random(23)
    yellow = surface('Cadmium', (1, .48, .025))
    blue = surface('Ultramarine', (.025, .12, .42))
    # Layer raised lozenges around a sun and a sweeping hill.
    for row in range(25):
        for col in range(24):
            x = col*.4-4.6+rng.uniform(-.12, .12)
            y = row*.23-2.7+rng.uniform(-.09, .09)
            r = math.hypot(x-1.2, y-.56)
            tint = rng.choice([jade, blue, blue, steel])
            a = math.atan2(y-.56, x-1.2)+pi/2
            if r < .91:
                tint = rng.choice([yellow, yellow, red, cream])
            elif r < 1.2:
                tint = yellow
            elif y < -.9+.42*math.cos(x*1.3):
                tint = rng.choice([jade, jade, navy, steel])
                a = -.54*math.sin(1.3*x)
            mesh.primitive_uv_sphere_add(segments=12, ring_count=6, location=(x, y, rng.uniform(.03, .14)))
            obj = finish(tint)
            obj.scale = (rng.uniform(.25, .53), .146, .10)
            obj.rotation_euler.z = a+rng.uniform(-.23, .23)


for slug, build in scenes.items():
    if '--' in sys.argv and slug not in sys.argv[sys.argv.index('--')+1:]:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Twilight')
    scene.world.color = (.075, .11, .18)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 936, 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'WEBP'
    scene.render.image_settings.quality = 93
    scene.render.filepath = str(OUT / (slug+'.webp'))
    navy = surface('Slate', (.018, .038, .065))
    steel = surface('Indigo', (.07, .16, .26), .32)
    brass = surface('Brass', (.91, .43, .097), .69)
    jade = surface('Lagoon', (.015, .4, .38), .23, .21)
    red = surface('Vermilion', (.82, .05, .018), .2, .24)
    cream = surface('Porcelain', (.89, .83, .63))
    lit = surface('Ice', (.06, .83, 1), glow=4)
    hot = surface('Filament', (1, .29, .06), glow=6)
    build()
    bpy.ops.render.render(write_still=True)
