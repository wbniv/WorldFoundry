"""Mist, receding ridgelines and a fixed, uneven garden bank."""
import math
import random

import bpy
import numpy as np
import model
import sky_dome
from clock_mesh import Mesh


def panorama():
    # Blender stores the bottom row first. Match the dome's v = .55 horizon.
    rng = np.random.default_rng(164)
    y = np.arange(256)[:, None]
    angle = np.arange(1024) * (math.tau / 1023)

    def waves(start, stop):
        return sum(np.sin(angle * k + rng.uniform(0, math.tau)) / k
                   for k in range(start, stop))

    def mix(a, b, t):
        return a + (np.array(b) - a) * np.clip(t, 0, 1)[..., None]

    image = mix(np.array([.87, .86, .68]), [.12, .40, .64], (y - 109) / 120)
    haze = [.82, .84, .70]
    # Wisps follow the contours without repeating the mountains.
    image = mix(image, haze, .45 * np.exp(-((y - 133 - 10 * waves(2, 19)) / 6)**2))
    for i, tint in enumerate(([.32, .49, .54], [.16, .33, .35], [.055, .18, .16], [.025, .095, .063])):
        ridge = 114 - 14 * i + 9 * waves(2, 48) + 2 * waves(48, 130)
        if i >= 2:
            # Irregular cedar spires break the two closest silhouettes.
            for x in range(0, 1024, 3):
                h = rng.uniform(.8, 3.4)
                for dx in range(-2, 3):
                    j = (x + dx) % 1024
                    ridge[j] += h * (1 - abs(dx) / 3)
        layer = mix(np.array(tint), haze, (ridge - y) / 32)
        image = mix(image, layer, ridge - y + .5)
    image = mix(image, [.045, .12, .067], (76 - y) / 24)
    rgba = np.concatenate([image, np.ones((256, 1024, 1))], axis=2)
    return sky_dome._flat_nadir(sky_dome._seamless(rgba))


def sky(here, actor):
    pixels = panorama()
    # Preserve latitude detail at eye level. Close the two poles with fans.
    mesh = sky_dome._dome('hills', 34, 0, 34, .55, segments=48,
                          rings=(-90, -55, -40, -30, -20, -10, 0, 10, 20, 35, 55, 90))
    # Spend most rows around the horizon where ridges and mist are visible.
    for uv in mesh.uv_layers.active.data:
        uv.uv.y = float(np.interp(uv.uv.y, [.02, .43, .55, .73, .95],
                                  [.02, .25, .55, .91, .95]))
    for name, cell, tint in [('PondDay', 701, (1, 1, 1)), ('PondWarm', 702, (1, .49, .25)),
                             ('PondNight', 703, (.045, .095, .21))]:
        layer = pixels.copy()
        layer[..., :3] *= tint
        image = sky_dome._save(here, name, layer, (1024, 256))
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat['wf_prelit'] = True
        nodes = mat.node_tree.nodes
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = image
        shader = nodes.get('Principled BSDF')
        mat.node_tree.links.new(tex.outputs['Color'], shader.inputs['Base Color'])
        mat.node_tree.links.new(tex.outputs['Color'], shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value = 1
        part = mesh.copy()
        part.materials.append(mat)
        obj = actor(name, 'matte', part, fields={'Model Type': 'Matte', 'Matte Type': 'Mesh',
                    'Distance': 34., 'Moves Between Rooms': 'True', 'Visibility Mailbox': cell})
        obj['wf_Mesh Name'] = obj['wf_original_mesh_name'] = name + '.iff'
        obj.hide_render = obj.hide_viewport = cell != 701


def bank():
    mesh = Mesh('bank')
    bushes = Mesh('shrubs')
    rng = random.Random(83)
    # Join the four centre tiles under the flat apron. Only this buried
    # join follows the grid. All visible contours use evenly spaced bearings.
    strips = []
    for i in range(80):
        a = math.tau * (i / 80 - 3/8)
        u, v = math.cos(a), math.sin(a)
        inner = 5 / max(abs(u), abs(v))
        section = model.bank_profile(a)
        # Split the flat apron so no face stretches beyond a 5 m moss tile.
        radii = [(inner, -.14), ((inner + section[0][0]) / 2, -.14), *section]
        strips.append([(r*u, r*v, z) for r, z in radii])

    for i, a in enumerate(strips):
        b = strips[(i+1) % len(strips)]
        for j in range(len(a)-1):
            mesh.face([a[j], a[j+1], b[j+1], b[j]], 'moss')
        # One broken line of foliage at the crest. Avoid stacks of cutouts
        # down the slope, especially on the right of the tipper approach.
        if i >= 20 and i % 2 == 0 and rng.random() < .88:
            x, y, z = a[4]
            angle = math.atan2(y, x) + rng.uniform(-.48, .48)
            r = rng.uniform(1.4, 2.1)
            u, v = r * math.cos(angle), r * math.sin(angle)
            h = r * rng.uniform(.68, 1.04)
            offset = rng.uniform(-.35, .25)
            cx, cy = x + offset*u/r, y + offset*v/r
            base = z - .56
            bushes.face([(cx-v, cy+u, base), (cx+v, cy-u, base),
                         (cx+v+.28*u, cy-u+.28*v, base+h),
                         (cx-v+.28*u, cy+u+.28*v, base+h)], 'thicket')
    return mesh, bushes
