"""Check the Journey and the boat against the exported town before cooking the level (plan "Build, with gates").

Samples every leg of the route (timeline.coefficients) against the scenery: the eye keeps 0.6 m from every
surface, and rays through the desktop near plane's corners and centre hit nothing. Then the boat must pass
under the bridge's arch with room to spare.
"""
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import layout as L
import timeline as tl

MOVERS = ('Dragon', 'Carrier', 'Pearl', 'Lion', 'Drummer', 'Sticks', 'Carp', 'Lid', 'Boat', 'minute_hand', 'hour_hand')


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
    for leg in range(len(L.JOURNEY)):
        co = tl.coefficients(leg)
        for step in range(161):
            u = step / 160
            pose = [((a * u + b) * u + c) * u + d for a, b, c, d in co]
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
    for leg, hits in bad.items():
        print(f'Journey leg {leg}: {len(hits)} failing samples, u {hits[0][0]:.2f}..{hits[-1][0]:.2f}; first {hits[0]}, last {hits[-1]}')
    if bad:
        raise ValueError(f'Journey clearance failed on legs {sorted(bad)}')
    print(f'Journey clearance: {nearest:.2f} m minimum eye distance; {samples} near-plane samples clear')
    # the boat under the arch: its highest point (canopy and boatman, 1.85 m above the water at most with the bob)
    # against the soffit across the boat's beam
    boat = models['Boat'][0]
    top = max(v[2] for v in boat.vertices) + L.WATER_Z + 0.03
    beam = max(abs(v[1]) for v in boat.vertices)
    # Sample the actual straight chords of the arch. An ideal circle overstates
    # headroom between vertices, especially near the sides of the opening.
    bridge, origin, _ = models['Bridge']
    arch = BVHTree.FromPolygons([Vector(p) + Vector(origin) for p in bridge.vertices], bridge.faces)
    soffit = math.inf
    for i in range(17):
        y = L.BOAT_Y + beam * (i / 8 - 1)
        hit, _, _, _ = arch.ray_cast(Vector((L.BRIDGE['x'], y, L.WATER_Z)), Vector((0, 0, 1)))
        if hit is None:
            raise ValueError(f'Gap under the bridge at y={y:.3f}')
        soffit = min(soffit, hit.z)
    if top > soffit - 0.15:
        raise ValueError(f'the boat ({top:.2f} m) does not clear the arch ({soffit:.2f} m)')
    print(f'Boat clearance under the bridge: {soffit - top:.2f} m')
