"""Run on the reopened preview in background Blender. Never save the edits."""
import math

import bpy

objects = bpy.context.scene.objects
tree = objects['Floor'].data.materials[0].node_tree
drivers = tree.animation_data.drivers
lamps = [ob for ob in objects if ob.type == 'LIGHT' and ob.name.startswith('Spill')]
assert len(lamps) == 8


def verify(lamp, path, expected):
    bpy.context.view_layer.update()
    assert all(f.driver.is_valid for f in drivers)
    matches = []
    for f in drivers:
        ref = f.driver.variables[0].targets[0]
        if ref.id in (lamp, lamp.data) and ref.data_path == path:
            value = tree.path_resolve(f.data_path)
            matches.append(value[f.array_index] if hasattr(value, '__len__') else value)
    assert len(matches) == 1 and math.isclose(matches[0], expected, abs_tol=1e-5), (path, matches)


for lamp in lamps:
    lamp.location.x += .2
    lamp.data.energy = 0
    lamp.data.cutoff_distance = .5
    lamp.data.color[1] = .33
    verify(lamp, 'location[0]', lamp.location.x)
    verify(lamp, 'energy', 0)
    verify(lamp, 'cutoff_distance', .5)
    verify(lamp, 'color[1]', .33)
print('Verified position, power, cutoff and colour on eight reopened Blender Points')
