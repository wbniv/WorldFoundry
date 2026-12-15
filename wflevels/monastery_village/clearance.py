"""Check the Journey and the boat against the exported town before cooking the level (plan "Build, with gates").

Samples every leg of the route (timeline.coefficients) against the scenery: the eye keeps 0.6 m from every
surface, and rays through the desktop near plane's corners and centre hit nothing. whole_hours() then runs the director's
own camera through full hours, side trips to the bridge and the gate included: it crosses no surface and, outside the
hour show, keeps ROOM from all of them.
"""
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import layout as L
import timeline as tl

MOVERS = ('Dancer', 'Drummer', 'Horn', 'Yak', 'HerdYak', 'Wheel', 'Cloud', 'Snow', 'minute_hand', 'hour_hand', 'Door', 'Caravan',
          'Herder', 'Pack', 'Villager', 'Vulture', 'Smoke', 'Plume', 'Fall', 'Spray', 'WaterWheel', 'DialLit')


def check(models, headings=None):
    points, faces = [], []
    headings = headings or {}
    for name, (mesh, origin, _) in models.items():
        if name.startswith(MOVERS):
            continue
        offset = len(points)
        c = math.tau * headings.get(name, 0.0)             # placed instances of shared meshes (houses) carry a heading
        cs, sn = math.cos(c), math.sin(c)
        points.extend((origin[0] + p[0] * cs - p[1] * sn, origin[1] + p[0] * sn + p[1] * cs, origin[2] + p[2])
                      for p in mesh.vertices)
        faces.extend(tuple(offset + i for i in face) for face in mesh.faces)
    world = BVHTree.FromPolygons(points, faces)
    nearest, samples, bad = float('inf'), 0, {}
    shots = [L.SHOTS[q] for q in L.SHOTS] + [L.YAK_SHOT, L.YAK_CLOSE, L.SHOW_RAISED]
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
    # the hour call's camera, from 12 s before the hour through the raised view and its release into the Journey (+50 s),
    # for short and long counts
    def pose_at(hour, sec):
        h, m, s = (hour - 1, 59, 60 + sec) if sec < 0 else (hour, 0, sec)
        values = tl.frame(h, m, s)[0]
        return [values['Camera', a] for a in 'xyz'] + [values['LookAt', a] for a in 'xyz']
    for hour in (12, 1, 3, 6):
        for step in range(621):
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
    whole_hours(world, bad)
    yak_head_check(models, bad)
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


ROOM = 3.0      # metres the eye keeps from every surface outside the hour show


def whole_hours(world, bad, hours=(10, 11, 22, 23)):
    """The camera as the director flies it, each second of two hours by day and two by night (the side trips repeat every
    half hour). Layout 2's camera flew through the hall wall at 3:12 past the hour: only the plain loop was checked (Will,
    2026-12-15)."""
    closest = (float('inf'), None)
    for hour in hours:
        before = None
        for sec in range(3600):
            values = tl.frame(hour, sec // 60, sec % 60)[0]
            eye = Vector([values['Camera', a] for a in 'xyz'])
            when = f'{hour}:{sec // 60:02d}:{sec % 60:02d}'
            if before is not None and (eye - before).length > 1e-6:
                step = eye - before
                if world.ray_cast(before, step.normalized(), step.length)[0] is not None:
                    bad.setdefault('whole hour', []).append((when, tuple(round(c, 2) for c in eye), 'crosses a surface'))
            before = eye
            if 60 <= sec < 3580:                           # the hour show works close in, and is checked above
                distance = world.find_nearest(eye)[3]
                closest = min(closest, (distance, when))
                if distance < ROOM:
                    bad.setdefault('whole hour', []).append((when, tuple(round(c, 2) for c in eye), f'eye {distance:.2f} m'))
    print(f'Whole-hour camera: {closest[0]:.2f} m closest outside the hour show, at {closest[1]}; hours {hours}')


NEAR = 1.0      # the engine's near plane (the desktop view: a fixed 60 degree field, 1 m hither; yak gait study, 2026-12-03)


def yak_head_check(models, bad, margin=.1):
    """The stable yak's head, horns and hair included, never comes inside the near plane during the hour call's push-in
    and close shot (it is posed as the director poses it: nodding about its own x, then turned to the yak's heading)."""
    import numpy as np
    if 'Yak0Head' not in models:
        return
    local = np.array(models['Yak0Head'][0].vertices)
    heading = .75 * math.tau
    rz = np.array([[math.cos(heading), -math.sin(heading), 0], [math.sin(heading), math.cos(heading), 0], [0, 0, 1]])
    closest = (float('inf'), None)
    for hour in (12, 1, 3, 6):
        for step in range(0, 361, 2):
            sec = -12 + step / 10
            h, m, s = (hour - 1, 59, 60 + sec) if sec < 0 else (hour, 0, sec)
            values = tl.frame(h, m, s)[0]
            a = values.get(('Yak0Head', 'a'), 0.0) * math.tau
            rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
            pos = np.array([values['Yak0Head', c] for c in 'xyz'])
            world = local @ (rz @ rx).T + pos
            eye = np.array([values['Camera', c] for c in 'xyz'])
            d = float(np.min(np.linalg.norm(world - eye, axis=1)))
            if d < closest[0]:
                closest = (d, (hour, round(sec, 1)))
            if d < NEAR + margin:
                bad.setdefault(f'yak head, hour {hour}', []).append((round(sec, 1), tuple(round(c, 2) for c in eye), f'head {d:.2f} m'))
    print(f'Yak head clearance: {closest[0]:.2f} m from the camera at its closest (hour {closest[1][0]}, {closest[1][1]} s); '
          f'near plane {NEAR} m')
