"""Geometry-only shading estimate. Reproduce with python3 wflevels/baseline/measure_phong.py."""
from functools import lru_cache
import json
import math
from pathlib import Path

import teapot as t


def unit(v):
    length = math.hypot(*v)
    return tuple(x / length for x in v) if length else (0, 0, 0)


def error(n, ref):
    # Mean squared error under six independent, axis-aligned white lights.
    return sum((max(0, sign*x) - max(0, sign*y))**2
               for x, y in zip(n, ref) for sign in (-1, 1)) / 6


def measure(n):
    samples = []
    verts, triangles = t.tessellate(n, samples=samples)

    @lru_cache(None)
    def corner(index, u, v):
        return t.normal(patches[index], u, v)

    patches = {id(p): p for p, _ in samples}
    def geometry():
        for tri, (patch, uv) in zip(triangles, samples, strict=True):
            normals = [corner(id(patch), *pair) for pair in uv]
            yield [verts[i] for i in tri], normals, uv, lambda pt, p=patch: t.normal(p, *pt)

    return compare(geometry())


def compare(geometry):
    total = flat = smooth = 0.0
    count = 0
    for points, normals, uv, reference in geometry:
        a, b, c = points
        face = unit(t._cross(t._sub(b, a), t._sub(c, a)))
        area = t._area(points, (0, 1, 2))
        count += 1
        for i in range(3):
            # Three symmetric interior samples with barycentric weights 4:1:1.
            def interpolate(values):
                return tuple((sum(axis) + 3*axis[i])/6 for axis in zip(*values))
            ref = reference(interpolate(uv))
            flat += area * error(face, ref)
            smooth += area * error(unit(interpolate(normals)), ref)
            total += area
    f, s = (math.sqrt(x/total) for x in (flat, smooth))
    return count, f, s, 100*(1-s/f)


def lantern_bridge():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lantern_bridge'))
    import town

    scene = town.Town()
    town.lanterns(scene)
    town.pool(scene)
    town.willow(scene, 0)

    def faces(name, color):
        mesh = scene.models[name][0]
        for face, key in zip(mesh.faces, mesh.colors, strict=True):
            if key == color:
                yield [mesh.vertices[i] for i in face]

    def triangles(face, normal):
        for i in range(1, len(face)-1):
            points = [face[0], face[i], face[i+1]]
            yield points, list(map(normal, points)), points, normal

    def ellipsoid(name, color, center, radii):
        def gradient(p):
            return unit([(x-c)/r**2 for x, c, r in zip(p, center, radii)])
        for face in faces(name, color):
            yield from triangles(face, gradient)

    def willow():
        # Each band joins two horizontal circles. Preserve creases between bands.
        sides = [f for f in faces('WillowTrunk0', 'bark') if len(f) == 4]
        rings = {}
        for face in sides:
            for x, y, z in face:
                rings.setdefault(z, set()).add((x, y))
        def circle(points):
            x, y = (math.fsum(axis)/len(points) for axis in zip(*points))
            return x, y, math.dist((x, y), next(iter(points)))
        circles = {z: circle(points) for z, points in rings.items()}
        for face in sides:
            lo, hi = face[0][2], face[-1][2]
            x, y, _ = circles[lo]
            dx, dy, dr = [(b-a)/(hi-lo) for a, b in zip(circles[lo], circles[hi])]
            def gradient(p):
                h = p[2]-lo
                u, v = unit((p[0]-x-h*dx, p[1]-y-h*dy))
                return unit((u, v, -dr-u*dx-v*dy))
            yield from triangles(face, gradient)

    yield 'willow', compare(willow())
    yield 'lantern', compare(ellipsoid('Lantern0', 'red', (0, 0, -.42), (.23, .23, .25)))
    yield 'carp', compare(ellipsoid('Carp', 'orange', (0, 0, 0), (.42, .13, .19)))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lantern-bridge', action='store_true')
    if parser.parse_args().lantern_bridge:
        print('object,triangles,flat_rmse,phong_rmse,reduction_pct')
        for name, row in lantern_bridge():
            print('%s,%d,%.5f,%.5f,%.1f' % (name, *row))
    else:
        cfg = json.loads(Path(__file__).with_name('baseline.json').read_text())['teapots']
        print('triangles,flat_rmse,phong_rmse,reduction_pct')
        for n in cfg['segments']:
            print('%d,%.5f,%.5f,%.1f' % measure(n), flush=True)
