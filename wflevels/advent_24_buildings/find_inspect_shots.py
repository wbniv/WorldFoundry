"""Find a clear camera place for every view of every house (Inspect houses, docs/plans/2026-12-17-advent-inspect-houses.md).

Reads the built scene, casts rays from each candidate eye to points on the part of the house that the view is about, and keeps
the place that sees the most of it. Writes inspect_shots.py, which layout.py reads. Run it after a house changes shape:

    task blend -- advent_24_buildings --no-open
    WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash -c 'cd /src && blender --background \\
        build-docker/blend/advent_24_buildings.blend --python-exit-code 1 --python wflevels/advent_24_buildings/find_inspect_shots.py'
"""
import math
import random
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout as L  # noqa: E402

VIEWS = L.INSPECT_VIEWS
# Nothing here hides a house: the sky, what moves, what is off by default, and the thin things in front of a door.
SKIP = re.compile(r'Star|Night|Tod|Sky|Smoke|Snow(Flight)|Flames|Candles|Plain_|Focus|Lock|Card|Surprise|Room|Level|Windows|Lit$|SideLit|Director|Player|Camera|LookAt|cs_|Ambient|Background|AdventSettings')
GROUND = re.compile(r'Terrace|Bank|River|Forest|Tree')
SAMPLES, CLEAR = 90, 0.8                                             # rays a view; metres between the eye and anything solid
rng = random.Random(24)

verts, polys, house, mids, normals, areas = [], [], [], [], [], []
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or SKIP.search(o.name):
        continue
    base, m = len(verts), o.matrix_world
    verts += [m @ v.co for v in o.data.vertices]
    for p in o.data.polygons:
        ids = [base + i for i in p.vertices]
        c = sum((verts[i] for i in ids), Vector()) / len(ids)
        n = (m.to_3x3() @ p.normal).normalized()
        door = 0
        if not GROUND.search(o.name):
            for d in range(1, 25):
                x, y, z = L.building_origin(d)
                w, dep, _, _ = L.BODY[d]
                if abs(c.x - x) < w / 2 + .6 and abs(c.y - y) < dep / 2 + .6 and c.z > z - .05:
                    door = d
        polys.append(ids); house.append(door); mids.append(c); normals.append(n); areas.append(p.area)
# A door that stands open hides what is behind it as well as a shut one does (the built scene has them shut).
solid_verts, solid_polys = list(verts), list(polys)
for d in range(1, 25):
    o, hinge = bpy.data.objects[f'Plaque{d:02}'], Vector(L.plaque_hinge(d))
    base, turn = len(solid_verts), Matrix.Rotation(L.OPEN_REV * math.tau, 3, 'Z')
    solid_verts += [hinge + turn @ (o.matrix_world @ v.co - hinge) for v in o.data.vertices]
    solid_polys += [[base + i for i in p.vertices] for p in o.data.polygons]
tree = BVHTree.FromPolygons(solid_verts, solid_polys)
tops = {d: max(verts[i].z for k, ids in enumerate(polys) if house[k] == d for i in ids) for d in range(1, 25)}
pts = {d: [verts[i] for k, ids in enumerate(polys) if house[k] == d for i in ids] for d in range(1, 25)}


def subject(d, view):
    """Points on the part of the house the view is about, spread by area: (point, normal)."""
    x, y, z = L.building_origin(d)
    eave = z + L.BODY[d][2]
    want = {'whole': lambda c, n: n.y < -.3 or (n.z > .3 and c.z > z + .5), 'left': lambda c, n: n.x < -.6, 'right': lambda c, n: n.x > .6,
            'roof': lambda c, n: n.z > .25 and c.z > min(eave, z + .6 * (tops[d] - z)) - .4}[view]
    ks = [k for k in range(len(polys)) if house[k] == d and want(mids[k], normals[k]) and areas[k] > 1e-4]
    out = []
    for k in rng.choices(ks, [areas[k] for k in ks], k=SAMPLES):
        a, b, c = (verts[i] for i in polys[k][:3])
        u, v = rng.random(), rng.random()
        if u + v > 1:
            u, v = 1 - u, 1 - v
        out.append((a + (b - a) * u + (c - a) * v, normals[k]))
    return out


def place(look, az, el, dist):
    a, e = math.radians(az), math.radians(el)
    return Vector(look) + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def look_at(d, view):
    if view == 'door':
        return L.plaque_centre(d)
    x, y, z = L.building_origin(d)
    return (x, y, z + L.INSPECT_LOOK[view == 'roof'] * (tops[d] - z))


def screen(eye, look, points):
    f = (Vector(look) - eye).normalized(); r = Vector((f.y, -f.x, 0)).normalized(); u = r.cross(f)
    t = math.tan(math.radians(30))
    for p in points:
        q = p - eye; z = q.dot(f)
        yield (abs(q.dot(r)) / (z * t * 16 / 9), abs(q.dot(u)) / (z * t)) if z > .3 else (9, 9)


def sees(eye, p, n=None):
    q = p - eye
    if n is not None and n.dot(q) >= 0:
        return False
    hit = tree.ray_cast(eye, q.normalized(), q.length - .06)
    return hit[0] is None


RANGES = {'whole': (range(-40, 41, 10), range(5, 46, 5), range(8, 21)), 'left': (range(-90, -25, 5), range(5, 66, 5), range(5, 17)),
          'right': (range(30, 91, 5), range(5, 66, 5), range(5, 17)), 'roof': (range(-20, 21, 10), range(25, 56, 5), range(6, 16))}


def best(d, view):
    look = look_at(d, view)
    if view == 'door':                                               # straight on, so a door that hangs off its painted ring shows
        c = Vector(look)
        rim = [c + Vector((L.PLAQUE_R * .9 * math.cos(a), -.1, L.PLAQUE_R * .9 * math.sin(a))) for a in (k * math.pi / 6 for k in range(12))]
        options = [(sum(sees(place(look, 0, el, r), p) for p in rim) / 12 - .004 * el - .01 * abs(r - 4.5), 0, el, r) for el in range(0, 41, 5) for r in (4.5, 3.5, 5.5)
                   if (tree.find_nearest(place(look, 0, el, r))[3] or 9) > CLEAR]
        s, az, el, r = max(options)
        return round(s + .004 * el + .01 * abs(r - 4.5), 2), az, el, r
    points = subject(d, view)
    top = None
    azs, els, rs = RANGES[view]
    for az in azs:
        for el in els:
            for r in rs:
                eye = place(look, az, el, r)
                near = tree.find_nearest(eye)[3]
                if near is not None and near < CLEAR:
                    continue
                edge = [max(a, b) for a, b in screen(eye, look, pts[d] if view == 'whole' else [p for p, _ in points])]
                inside = sum(e < .9 for e in edge) / len(edge)
                if inside < (1 if view == 'whole' else .97):
                    continue
                seen = square = 0
                for p, n in points:
                    if sees(eye, p, None if view == 'whole' else n):
                        seen += 1
                        square += abs(n.dot((p - eye).normalized()))
                seen /= SAMPLES; square /= SAMPLES
                # whole: the front, as straight on as it can be. Sides and roof: seen, and not at a grazing angle.
                score = seen - .004 * abs(az) - .004 * abs(el - 15) - .012 * r if view == 'whole' else seen + .7 * square - .012 * r - (.002 * abs(az) if view == 'roof' else 0)
                if top is None or score > top[0]:
                    top = (score, round(seen, 2), az, el, r)
    return top[1:]


shots, seen = {}, {}
for d in range(1, 25):
    for view in VIEWS:
        s, az, el, r = best(d, view)
        shots[d, view], seen[d, view] = (az, el, r), s
    print('SHOTS', d, f'top {tops[d]:.2f}', {v: (seen[d, v], *shots[d, v]) for v in VIEWS}, flush=True)
text = ['"""Where the camera stands for each view of each house (Inspect houses). Written by find_inspect_shots.py; do not edit."""',
        '# door: (the height of its top above the ground, {view: (degrees round to the right, degrees up, metres away, share of the part that is in sight)})',
        'SHOTS = {']
for d in range(1, 25):
    body = ', '.join(f"'{v}': {(*shots[d, v], seen[d, v])}" for v in VIEWS)
    text.append(f'    {d}: ({tops[d] - L.building_origin(d)[2]:.2f}, {{{body}}}),')
(HERE / 'inspect_shots.py').write_text('\n'.join(text + ['}']) + '\n')

# The flights: how near the eye comes to anything solid on the way to the next house in each view and to the next view of each house.
import importlib  # noqa: E402
importlib.reload(sys.modules['inspect_shots']); importlib.reload(L)
import timeline as tl  # noqa: E402


def through(a, b):
    """Whether the eye passes through a wall between two polar poses."""
    _, lift = tl.hop(a, b)
    path = [Vector(tl.hop_pose(a, b, k / 60, lift)[0]) for k in range(61)]
    return any((q - p).length > 1e-6 and tree.ray_cast(p, (q - p).normalized(), (q - p).length)[0] is not None for p, q in zip(path, path[1:]))


wide = tl.polar(*tl.wide_cam(0))
blocked = []
for v, name in enumerate(L.INSPECT_VIEWS):
    for d in range(1, 25):
        here = tl.inspect_pose(d, v)
        for what, there in (('next house', tl.inspect_pose(d % 24 + 1, v)), ('next view', tl.inspect_pose(d, (v + 1) % 5)), ('wide', wide)):
            if through(here, there):
                blocked.append((d, name, what))
print('FLIGHTS through a wall:', len(blocked), 'of 360', blocked)
