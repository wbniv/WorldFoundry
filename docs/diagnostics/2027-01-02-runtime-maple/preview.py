"""Exercise the existing Blender artist materials and keys on native Garden output."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

level = Path(__file__).resolve().parents[3] / 'wflevels/japanese_maple'
sys.path.insert(0, str(level))
import maple_mesh
import tree


def actor(name, kind, *, mesh, **kwargs):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def check_part(source, name):
    count, triangles = map(int, next(source).split())
    group = tree.Group()
    winds = []
    for _ in range(count):
        row = list(map(float, next(source).split()))
        group.vertex([Vector(row[i:i+3]) for i in range(0, 18, 3)], row[18:21])
        if name in ('GardenTips', 'GardenSprays'):
            group.uv.append(row[21:23])
        winds.append(group.pose[-1][-1] + Vector(row[23:26]))
    group.faces = [tuple(map(int, next(source).split())) for _ in range(triangles)]
    maple_mesh.make_group(name, group, tree.GARDEN[name], (0, 0, 0), level/'spray.tga', actor)
    obj = bpy.data.objects[name]
    mesh = obj.data
    assert len(mesh.polygons) == triangles and not mesh.validate()
    assert bool(mesh.uv_layers) == bool(group.uv)
    keys = mesh.shape_keys.key_blocks
    assert len(keys) == 7
    for key, expected in zip(keys, [group.pose[-1], *group.pose[:-1], winds], strict=True):
        assert max((v.co-p).length for v, p in zip(key.data, expected, strict=True)) < 1e-6
    return count


with Path(sys.argv[sys.argv.index('--')+1]).open() as source:
    for seed in (42, 43, 298, 65535):
        assert int(next(source)) == seed
        bpy.ops.wm.read_factory_settings(use_empty=True)
        names = ('GardenWood', 'GardenLeaves', 'GardenTips', 'GardenSprays')
        print('seed', seed, 'vertices', sum(check_part(source, name) for name in names))
    assert not source.read()
