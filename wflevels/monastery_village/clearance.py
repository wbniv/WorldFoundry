"""Check the Journey and the boat against the exported town before cooking the level (plan "Build, with gates").

Samples every leg of the route (timeline.coefficients) against the scenery: the eye keeps 0.6 m from every
surface, and rays through the desktop near plane's corners and centre hit nothing. 
"""
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import layout as L
import timeline as tl

MOVERS = ('Dancer', 'Drummer', 'Horn', 'Yak', 'HerdYak', 'Wheel', 'Cloud', 'Snow', 'minute_hand', 'hour_hand', 'Door', 'Caravan',
          'Herder', 'Pack', 'Villager', 'Vulture', 'Smoke', 'Plume', 'Fall', 'Spray', 'WaterWheel', 'DialLit')


def check(models):
    points, faces = [], []
    for name, (mesh, origin, _) in models.items():
        if name.startswith(MOVERS):
            continue
        offset = len(points)
        points.extend(tuple(a + b for a, b in zip(p, origin)) for p in mesh.vertices)
        faces.extend(tuple(offset + i for i in face) for face in mesh.faces)
    world = BVHTree.FromPolygons(points, faces)
    nearest, samples, bad = float('inf'), 0, {}
    shots = [L.SHOTS[q] for q in L.SHOTS] + [L.YAK_SHOT, L.YAK_CLOSE]
    for leg, drop in ((leg, drop) for leg in range(len(L.JOURNEY)) for drop in (0.0, tl.NIGHT_DROP)):    # the night route flies lower
        co = tl.coefficients(leg)
        for step in range(161):
            u = step / 160
            pose = [((a * u + b) * u + c) * u + d for a, b, c, d in co]
            pose[2] -= drop
            eye = Vector(pose[:3])
            forward = (Vector(pose[3:]) - eye).normalized()
            right = forward.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(forward)
            distance = world.find_nearest(eye)[3]
            nearest = min(nearest, distance)
            if distance < .60:
                bad.setdefault(leg, []).append((u, tuple(round(c, 2) for c in eye), f'eye {distance:.2f} m'))
                continue
            half = math.tan(math.radians(30))
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    ray = forward + right * (x * half * 16 / 9) + up * (y * half)
                    samples += 1
                    if world.ray_cast(eye, ray.normalized(), ray.length + .10)[0] is not None:
                        bad.setdefault(leg, []).append((u, tuple(round(c, 2) for c in eye), f'near plane {x},{y}'))
    # the hour call's camera, from 12 s before the hour to the end of the show, for short and long counts
    def pose_at(hour, sec):
        h, m, s = (hour - 1, 59, 60 + sec) if sec < 0 else (hour, 0, sec)
        values = tl.frame(h, m, s)[0]
        return [values['Camera', a] for a in 'xyz'] + [values['LookAt', a] for a in 'xyz']
    for hour in (12, 1, 3, 6):
        for step in range(361):
            pose = pose_at(hour, -12 + step / 10)
            eye = Vector(pose[:3])
            forward = (Vector(pose[3:]) - eye).normalized()
            right = forward.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(forward)
            distance = world.find_nearest(eye)[3]
            nearest = min(nearest, distance)
            if distance < .60:
                bad.setdefault(f'hour {hour}', []).append((step / 10, tuple(round(c, 2) for c in eye), f'eye {distance:.2f} m'))
                continue
            half = math.tan(math.radians(30))
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    ray = forward + right * (x * half * 16 / 9) + up * (y * half)
                    samples += 1
                    if world.ray_cast(eye, ray.normalized(), ray.length + .10)[0] is not None:
                        bad.setdefault(f'hour {hour}', []).append((step / 10, tuple(round(c, 2) for c in eye), f'near plane {x},{y}'))
    for shot in shots:
        eye = Vector(shot[:3])
        distance = world.find_nearest(eye)[3]
        nearest = min(nearest, distance)
        if distance < .60:
            bad.setdefault('shot', []).append((0, shot[:3], f'eye {distance:.2f} m'))
    for leg, hits in bad.items():
        print(f'Journey leg {leg}: {len(hits)} failing samples; first {hits[0]}, last {hits[-1]}')
    if bad:
        raise ValueError(f'Journey clearance failed on legs {sorted(bad, key=str)}')
    print(f'Journey clearance: {nearest:.2f} m minimum eye distance; {samples} near-plane samples clear')
