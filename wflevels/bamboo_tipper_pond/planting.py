"""Seeded clumps and a stone tōrō for the far rim. Dimensions in metres."""
import math
import random

from clock_mesh import Mesh
from scatter import scatter


def sites(seed=42):
    beds = []
    for side in (-1, 1):
        polygon = [(side*x, y) for x, y in [(1.1, 6), (7, 4), (8, 6), (5, 9), (1.1, 10)]]
        centres, _ = scatter(str(side), seed, polygon, 4, .68, .45,
                             holes=[(0, 0, 4.7), (0, 5.12, .6), (-6.2, .95, 2), (5.55, 0, 2)])
        if len(centres) != 4:
            raise ValueError(f'Only {len(centres)} groups on bank {side}')
        beds.append(centres)
    for index, centre in enumerate(p for pair in zip(*beds) for p in pair):
        patch = [(centre.x + .65*math.cos(j*math.pi/10), centre.y + .65*math.sin(j*math.pi/10))
                 for j in range(20)]
        shoots, _ = scatter(f'shoot{index}', seed, patch, 6, .11, .05)
        if len(shoots) != 6:
            raise ValueError(f'Only {len(shoots)} stalks in cluster {index}')
        for slot, shoot in enumerate(shoots):
            yield index, slot, shoot


def stalk(group, slot, site):
    rng = random.Random(f'culm:{group}:{slot}')
    mesh = Mesh('stalk')
    height = rng.uniform(3.4, 5.6)
    radius = rng.uniform(.052, .084)
    angle = site.heading
    dx, dy = .24*math.cos(angle), .24*math.sin(angle)

    def ring(t, scale):
        r = radius * (1 - .45*t) * scale
        return [(dx*t + r*math.cos(a), dy*t + r*math.sin(a), height*t)
                for a in (math.tau*i/6 for i in range(6))]

    last = ring(0, 1)
    for node in range(1, 9):
        t = node / 8
        for row, colour in [(ring(t-.008, 1.18), 'culm'), (ring(t, 1), 'joint')]:
            for i in range(6):
                mesh.face([last[i-1], last[i], row[i], row[i-1]], colour)
            last = row
        if node < 4:
            continue
        a = angle + node * 2.4
        u, v = math.cos(a), math.sin(a)
        length = rng.uniform(.76, 1.10) * (1.35-t)
        def point(s, w, z):
            return (dx*t + s*u - w*v, dy*t + s*v + w*u, height*t + z)
        mesh.face([point(0, -.024, 0), point(length, 0, .29), point(0, .024, 0)], 'joint')
        for k in range(7):
            side = (-1)**k
            s = (k+1)/8
            w = side*rng.uniform(.15, .33)
            z = s*.29
            leaf = rng.choice(('leaf', 'leaf', 'tip'))
            base = point(s*length, 0, z)
            left = point(s*length+.05, w*.42, z+.065)
            right = point(s*length+.17, w*.42, z+.005)
            end = point(s*length+.31, w, z-rng.uniform(.07, .19))
            mesh.face([base, left, right], leaf)
            mesh.face([left, end, right], leaf)
    mesh.face(last, 'joint')
    return mesh


def lantern():
    frame = Mesh('stone lamp')
    glass = Mesh('paper')
    # Flared eaves with raised corners, over an octagonal pedestal.
    for z0, z1, r0, r1, material, sides, curl in [
        (-.16, .06, .38, .38, 'granite', 8, 0),
        (.06, .17, .38, .19, 'lichen', 8, 0),
        (.17, .62, .15, .12, 'granite', 8, 0),
        (.62, .71, .16, .37, 'granite', 8, 0),
        (.71, .8, .37, .34, 'lichen', 8, 0),
        (1.24, 1.31, .42, .42, 'granite', 8, .065),
        (1.31, 1.39, .42, .22, 'lichen', 8, .065),
        (1.39, 1.48, .22, .1, 'granite', 8, 0),
        (1.48, 1.52, .1, .1, 'granite', 8, 0)]:
        def ring(z, r):
            return [(r*math.cos(a), r*math.sin(a), z + curl*(r/.42)**2*(i%2))
                    for i, a in enumerate(math.tau*j/sides for j in range(sides))]
        bottom, top = ring(z0, r0), ring(z1, r1)
        for i in range(sides):
            frame.face([bottom[i-1], bottom[i], top[i], top[i-1]], material)
        frame.face(top, material)
        frame.face(bottom[::-1], material)
    frame.sphere((0, 0, 1.60), .08, 'granite', segments=8, rings=4)
    for x in (-.20, .20):
        for y in (-.20, .20):
            frame.box((x-.035, y-.035, .8), (x+.035, y+.035, 1.24), 'granite')
    for x, y in ((.014, .204), (.204, .014), (.204, .204)):
        z = .018 if x == y else .22
        frame.box((-x,-y,1.02-z), (x,y,1.02+z), 'joint')
    frame.box((-.18,-.18,.8), (.18,.18,1.24), 'granite')
    glass.box((-.19,-.19,.8), (.19,.19,1.24), 'amber')
    return frame, glass
