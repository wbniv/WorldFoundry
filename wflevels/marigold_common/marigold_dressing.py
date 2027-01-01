"""Marigold kit: what moves or can be switched off: papel picado, candles and their glow, marigold beds, the fountain's
water, glints on the lake, and the seasonal sets. Plain data (no bpy); marigold_life.py moves and switches them.

Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, "World and life" (Phase 5). Nothing here knows which village it is.
"""
from __future__ import annotations

import math
import random

import marigold_life as LIFE
from marigold_kit import BASIN_WALL, BASIN_WATER, BOWL_Z, lean_to  # noqa: F401
from marigold_mesh import Mesh, box, turn

CS = LIFE.CS


def picture(m, pts, key, crop):
    """One quarter of a picture sheet on a quad: pts from the lower left, counter-clockwise; crop x0, y0, x1, y1."""
    x0, y0, x1, y1 = crop
    m.poly(pts, key, [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])


def card(m, x, y, z, w, h, facing, key, crop, across=0.0):
    """An upright card w wide and h high, its foot's middle at (x, y, z), facing `facing` degrees (0 is toward -y)."""
    P = turn(x, y, facing)
    picture(m, [P(-w / 2, across, z), P(w / 2, across, z), P(w / 2, across, z + h), P(-w / 2, across, z + h)], key, crop)


# ---- papel picado (the HOWTO's cloth module) ---------------------------------------------------------------------------
def strings(D):
    """(name, mesh, place, turn in degrees, which set) for each string: authored along its local x from its first end,
    so the deformer's ripple, along the mesh's y, runs across the cord, and the actor is turned to the cord's heading."""
    out = []
    for i, (name, a, b, sag, kind, which) in enumerate(D.PAPEL_PICADO):
        w, h = D.FLAG_SIZE[kind]
        cloth = kind == 'cloth'
        s = CS.build_string(name, (0, 0, 0), (math.dist(a[:2], b[:2]), 0, b[2] - a[2]), sag, shape=kind, width=w, height=h,
                            seed=f'{D.STRING_SEED}:papel:{i}', designs=8 if cloth else 3, design_offset=3 * i)
        assert not CS.gap_problems(s), CS.gap_problems(s)
        m = Mesh()
        for face in s.faces:
            m.poly([s.vertices[k] for k in face], 'papel-picado-strip' if cloth else 'pennants-tricolour', [s.uvs[k] for k in face])
        for k in range(12):                                  # the cord itself: v = 0, so it stays where it hangs
            p, q = (CS.cord_point(s.a, s.b, s.sag, u / 12) for u in (k, k + 1))
            m.poly([p, q, (q[0], q[1], q[2] + .025), (p[0], p[1], p[2] + .025)], 'papel-picado-strip' if cloth else 'pennants-tricolour',
                   [(CORD[cloth], 0.0)] * 4)
        out.append((name, m, tuple(a), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), which))
    return out


CORD = {True: 0.06, False: 0.5}                              # where the cord takes its colour in each picture


# ---- candles -----------------------------------------------------------------------------------------------------------
CANDLE, FLAMES = (.156, .015, .344, .486), ((.636, .015, .848, .47), (.173, .597, .326, .87))
HALO = (.538, .537, .949, .947)


def candles(sites):
    """Clusters of three candles at (x, y, z). Returns the meshes: the wax; the two flame shapes of two groups, in
    marigold_life.FLAME_CELLS' order; and the glow, the sheet's painted halo on two crossed cards round each cluster."""
    wax, glow = Mesh(), Mesh()
    flames = [[Mesh(), Mesh()], [Mesh(), Mesh()]]
    for n, (x, y, z) in enumerate(sites):
        for k, (ox, oy, h) in enumerate(((-.17, .03, .46), (.16, -.08, .34), (.03, .19, .58))):
            for facing in (20, 110):
                card(wax, x + ox, y + oy, z, h * .42, h, facing, 'candles', CANDLE)
            for pair, (shape, size) in zip(flames[n % 2], ((0, .27), (1, .23))):
                for facing in (20, 110):
                    card(pair, x + ox, y + oy, z + h - .01, size * .52, size, facing, 'flame', FLAMES[shape])
        for facing in (20, 110):
            card(glow, x, y, z + .26, .86, .86, facing, 'glow', HALO)
    return wax, flames, glow


def ball(m, x, y, z, r, key, n=6):
    """A round shape of three bands."""
    at = lambda j, k: (x + r * math.cos(j) * math.cos(math.tau * k / n), y + r * math.cos(j) * math.sin(math.tau * k / n), z + r * math.sin(j))  # noqa: E731
    lo, hi = -math.pi / 7, math.pi / 7
    for k in range(n):
        m.poly([at(lo, k), at(lo, k + 1), at(hi, k + 1), at(hi, k)], key)
        m.poly([at(hi, k), at(hi, k + 1), (x, y, z + r)], key)
        m.poly([at(lo, k + 1), at(lo, k), (x, y, z - r)], key)


# ---- marigolds ---------------------------------------------------------------------------------------------------------
BOUQUET, POT = (.539, .022, .96, .477), (.065, .513, .43, .983)


def bed(m, x, y, z, rx, ry, h=.5, flowers=2):
    """A marigold bed: an opaque mound in a low stone kerb, with a bunch or two standing in it."""
    n = 10
    ring = lambda q, up: [(x + rx * q * math.cos(math.tau * k / n), y + ry * q * math.sin(math.tau * k / n), z + up) for k in range(n + 1)]  # noqa: E731
    a, b, c, d = ring(1.12, -.05), ring(1.08, .16), ring(1, .12), ring(.62, h * .8)
    for k in range(n):
        m.poly([a[k], a[k + 1], b[k + 1], b[k]], 'stone-cantera')
        m.poly([b[k], b[k + 1], c[k + 1], c[k]], 'stone-cantera')
        m.poly([c[k], c[k + 1], d[k + 1], d[k]], 'marigold-mass')
        m.poly([d[k], d[k + 1], (x, y, z + h)], 'marigold-mass')
    for k in range(flowers):
        t = (k - (flowers - 1) / 2) * rx * .9
        for facing in (35, 125):
            card(m, x + t, y, z + h * .55, .62, .62, facing, 'flowers', BOUQUET)


def beds(sites, ground_z):
    m = Mesh()
    for x, y, rx, ry in sites:
        bed(m, x, y, ground_z(x, y), rx, ry)
    return m


# ---- water -------------------------------------------------------------------------------------------------------------
def basin_water(D):
    """The still water in the fountain's basin and bowl: there with the Fountain setting on or off."""
    F, m = D.FOUNTAIN, Mesh()
    for r, z, n in ((F['r'] - BASIN_WALL, BASIN_WATER, 16), (.64, BOWL_Z - .04, 12)):
        ring = [(F['x'] + r * math.cos(math.tau * k / n), F['y'] + r * math.sin(math.tau * k / n)) for k in range(n)]
        m.poly([(x, y, z) for x, y in ring], 'water', [(.5 + .45 * math.cos(math.tau * k / n), .5 + .45 * math.sin(math.tau * k / n)) for k in range(n)])
    return m


def falling(D):
    """The fountain's falling water: a thin translucent curtain from the bowl's lip, a small spout, and two layers of
    drops. The drops' spacing is marigold_life.DROP; the lowest ones sink under the basin's water, so a layer that has
    slid one spacing down looks as it did at the start."""
    F = D.FOUNTAIN
    x, y, sheet = F['x'], F['y'], Mesh()
    n, lip = 12, BOWL_Z + .01
    at = lambda r, k, z: (x + r * math.cos(math.tau * k / n), y + r * math.sin(math.tau * k / n), z)  # noqa: E731
    for k in range(n):
        q = [at(.95, k, BASIN_WATER), at(.95, k + 1, BASIN_WATER), at(.90, k + 1, 1.1), at(.90, k, 1.1)]
        sheet.poly(q, 'spray', [(k / n, .5), ((k + 1) / n, .5), ((k + 1) / n, .1), (k / n, .1)])
        q = [at(.90, k, 1.1), at(.90, k + 1, 1.1), at(.79, k + 1, lip), at(.79, k, lip)]
        sheet.poly(q, 'spray', [(k / n, .1), ((k + 1) / n, .1), ((k + 1) / n, 0), (k / n, 0)])
        if k % 2 == 0:
            sheet.poly([at(.22, k, BOWL_Z - .03), at(.22, k + 2, BOWL_Z - .03), (x, y, BOWL_Z + .55)], 'spray', [(0, .3), (.2, .3), (.1, 0)])
    rng = random.Random(1212)
    layers = []
    for layer in range(2):
        m = Mesh()
        for k in range(14):
            a = math.tau * (k + .5 * layer) / 14
            start = rng.uniform(0, .3)
            for j in range(3):
                z = lip - start - j * LIFE.DROP
                r = .93
                P = turn(x + r * math.cos(a), y + r * math.sin(a), math.degrees(a) + 90)
                m.poly([P(-.018, 0, z - .14), P(.018, 0, z - .14), P(.012, 0, z), P(-.012, 0, z)], 'glint')
        layers.append(m)
    return sheet, layers


def glints(rect, z, count=70, seed=592):
    """Short bright strokes on the lake, drawn from above, 3 cm over it (the water HOWTO's least gap is 1 cm)."""
    rng, m = random.Random(seed), Mesh()
    x0, y0, x1, y1 = rect
    for _ in range(count):
        x, y, w = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(.25, .8)
        m.poly([(x - w / 2, y, z), (x, y - .03, z), (x + w / 2, y, z), (x, y + .03, z)], 'glint')
    return m


# ---- seasonal sets -----------------------------------------------------------------------------------------------------
ALTAR, FRAMES, SKULLS, BREAD = ((x + .012, y + .012, x + .488, y + .488) for y in (0, .5) for x in (0, .5))


def ofrendas(D, path, ground_z):
    """Día de Muertos: two ofrendas beside the square, each three steps of the painted sheet under an arch of marigolds,
    with flower frames (no portraits, no religious images), and a path of petals along `path`."""
    m = Mesh()
    for x, y in D.OFRENDAS:
        P = turn(x, y, 90)                                   # facing the square, east
        for depth, z, h, w, crop in ((.55, .02, .80, 2.0, ALTAR), (.15, .82, .52, 1.8, SKULLS), (-.25, 1.34, .52, 1.6, FRAMES)):
            box(m, *P(0, -depth + .35, 0)[:2], z, w, .7, h, 90, 'plaster-rose')
            picture(m, [P(-w / 2, -depth - .035, z), P(w / 2, -depth - .035, z), P(w / 2, -depth - .035, z + h), P(-w / 2, -depth - .035, z + h)], 'ofrenda', crop)
        for sx in (-.55, .55):
            picture(m, [P(sx - .3, -.53, .86), P(sx + .3, -.53, .86), P(sx + .3, -.53, 1.26), P(sx - .3, -.53, 1.26)], 'ofrenda', BREAD)
        arc = [(1.15 * math.cos(math.pi * k / 8), 1.1 + 0.92 * math.sin(math.pi * k / 8)) for k in range(9)]
        arc = [(1.15, .02), *arc, (-1.15, .02)]
        for (ax, az), (bx, bz) in zip(arc, arc[1:]):
            for y0, y1, flip in ((.12, .12, 0), (.42, .42, 1)):
                c = [(ax * .9, y0, 1.1 + (az - 1.1) * .87 if az > 1.1 else az), (ax * 1.1, y0, 1.1 + (az - 1.1) * 1.1 if az > 1.1 else az),
                     (bx * 1.1, y1, 1.1 + (bz - 1.1) * 1.1 if bz > 1.1 else bz), (bx * .9, y1, 1.1 + (bz - 1.1) * .87 if bz > 1.1 else bz)]
                m.poly([P(*q) for q in (c if flip else c[::-1])], 'marigold-mass')
            m.poly([P(ax * 1.1, .12, 1.1 + max(0, az - 1.1) * 1.1 + min(0, az - 1.1)), P(ax * 1.1, .42, 1.1 + max(0, az - 1.1) * 1.1 + min(0, az - 1.1)),
                    P(bx * 1.1, .42, 1.1 + max(0, bz - 1.1) * 1.1 + min(0, bz - 1.1)), P(bx * 1.1, .12, 1.1 + max(0, bz - 1.1) * 1.1 + min(0, bz - 1.1))], 'marigold-mass')
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        length = math.dist((ax, ay), (bx, by))
        nx, ny = -(by - ay) / length * .35, (bx - ax) / length * .35
        up = lambda px, py: ground_z(px, py) + .06  # noqa: E731
        m.poly([(ax - nx, ay - ny, up(ax, ay)), (bx - nx, by - ny, up(bx, by)), (bx + nx, by + ny, up(bx, by)), (ax + nx, ay + ny, up(ax, ay))], 'marigold-mass')
    return m


TONES = ('star-pink', 'star-blue', 'star-gold', 'star-green')


def posadas(D):
    """The posadas season: star lanterns under both arcades and a piñata, a star of seven points, by the fountain."""
    m = Mesh()
    for q in D.PORTALS:
        side = 1 if q['side'] == 'west' else -1
        for k in range(5):
            y = q['y0'] + 1.4 + k * (q['y1'] - q['y0'] - 2.8) / 4
            star(m, q['x'] + side * .55, y, 2.62, .24, 5, TONES[k % 4], TONES[(k + 2) % 4])
    x, y, z = D.FOUNTAIN['x'] - 2.6, D.FOUNTAIN['y'] - 1.6, 3.35
    star(m, x, y, z, .75, 7, 'star-pink', 'star-gold')
    for w in ((.012, 0), (0, .012)):
        for flip in (1, -1):
            pts = [(x - w[0], y - w[1], z + .3), (x + w[0], y + w[1], z + .3), (x + w[0], y + w[1], 4.5), (x - w[0], y - w[1], 4.5)]
            m.poly(pts[::flip], 'trunk')
    return m


def star(m, x, y, z, r, points, body, tip):
    """A paper star: a ball with cones standing out round it, and its tips in a second colour."""
    ball(m, x, y, z, r * .48, body)
    for k in range(points):
        a = math.tau * k / points + math.pi / 2
        d = (math.cos(a), 0.0, math.sin(a))
        side = (-math.sin(a), 0.0, math.cos(a))
        base = [tuple(c + d[i] * r * .36 + (side[i] * math.cos(t) + (0, 1, 0)[i] * math.sin(t)) * r * .24 for i, c in enumerate((x, y, z)))
                for t in (math.tau * j / 4 for j in range(4))]
        end = (x + d[0] * r, y, z + d[2] * r)
        for j in range(4):
            m.poly([base[(j + 1) % 4], base[j], end], tip if k % 2 else body)
