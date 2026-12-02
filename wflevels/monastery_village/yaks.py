"""The Cloudgate Gompa yaks: the stars of the level (Will, 2026-12-02: "the yaks are the star of this level").

Original procedural geometry with explicit UVs into the painted sheet in yaktex.py. A yak is made of the same parts the
director poses (see layout.py and town.py): a body (torso, shaggy skirt, mane, tail, load), a head that pivots at the
neck, and, for walkers, two leg pairs that pivot about the hip line. Every part faces -y (the camera) at heading 0.

`detail` = 2 for the yaks the camera passes close to (the stable yak, the caravan, the pack yak) and 1 for the herd on the far
terraces. Faces are wound outward; loose fur strips are double-sided (material slot 1), solids single-sided (slot 0).
"""
import math
import random

from clock_mesh import Mesh

TAU = math.tau

# Regions of the sheet in yaktex.py (image space, v down), inset a little against bleeding.
REG = {'body': (0, 0, .5, .5), 'skirt': (.5, 0, 1, .5), 'face': (0, .5, .5, 1), 'horn': (.5, .5, .75, .75),
       'hoof': (.75, .5, 1, .75), 'cloth': (.5, .75, .75, 1), 'misc': (.75, .75, 1, 1)}
INSET = .004
SOLID, FUR = 0, 1


def uvr(region, fu, fv):
    u0, v0, u1, v1 = REG[region]
    return (u0 + INSET + (u1 - u0 - 2 * INSET) * fu, v0 + INSET + (v1 - v0 - 2 * INSET) * fv)


MISC_BRASS = (0.0, 0.0, .5, .5)         # fractions of the misc region: u0, v0, u1, v1
MISC_ROPE = (.5, 0.0, 1.0, .5)
MISC_NOSTRIL = (0.0, .5, .5, 1.0)
MISC_EYE = (.5, .5, 1.0, 1.0)


def misc(tile, fu, fv):
    a, b, c, d = tile
    return uvr('misc', a + (c - a) * fu, b + (d - b) * fv)


class UVMesh(Mesh):
    """A Mesh whose faces carry their own UVs (image space, v down) and a material slot (0 solid, 1 double-sided fur)."""

    def __init__(self, name):
        super().__init__(name)
        self.uvs = []
        self.slots = []

    def uface(self, pts, uvs, slot=SOLID):
        Mesh.face(self, pts, 'yak')
        self.uvs.append(list(uvs))
        self.slots.append(slot)

    def face(self, pts, color):
        """Loose faces (boxes and the like) take the woven cloth tile."""
        n = len(pts)
        corners = [uvr('cloth', 0, 0), uvr('cloth', 1, 0), uvr('cloth', 1, 1), uvr('cloth', 0, 1)]
        self.uface(pts, [corners[i % 4] for i in range(n)])


# ---- helpers ------------------------------------------------------------------------------------------------------
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _normal(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return nx, ny, nz


def _centre(pts):
    n = len(pts)
    return tuple(sum(p[i] for p in pts) / n for i in range(3))


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def emit(m, pts, uvs, outward_from=None, slot=SOLID):
    """Add a face, flipped if its normal points toward `outward_from` (a point inside the solid)."""
    if outward_from is not None and _dot(_normal(pts), _sub(_centre(pts), outward_from)) < 0:
        pts, uvs = pts[::-1], uvs[::-1]
    m.uface(pts, uvs, slot)


def loft(m, rings, region, tile=None, slot=SOLID, caps=True, u_span=(0, 1), v_span=(0, 1), dorsal=False):
    """Join a list of equal-sized rings of 3D points into a closed tube with outward faces; the texture runs round the
    tube along u and along the tube along v within `region`."""
    n, k = len(rings[0]), len(rings)
    cs = [_centre(r) for r in rings]
    for r in range(k - 1):
        for i in range(n):
            j = (i + 1) % n
            pts = [rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]]
            fu0 = u_span[0] + (u_span[1] - u_span[0]) * i / n
            fu1 = u_span[0] + (u_span[1] - u_span[0]) * (i + 1) / n
            fv0 = v_span[0] + (v_span[1] - v_span[0]) * r / (k - 1)
            fv1 = v_span[0] + (v_span[1] - v_span[0]) * (r + 1) / (k - 1)
            f = (lambda a, b: misc(tile, a, b)) if tile else (lambda a, b: uvr(region, a, b))
            uvs = [f(fu0, fv0), f(fu1, fv0), f(fu1, fv1), f(fu0, fv1)]
            if dorsal:                           # hair hangs from the spine: u runs along the body, v down either flank
                def dv(idx):
                    phi = TAU * idx / n
                    return abs(((phi - math.pi / 2 + math.pi) % TAU) - math.pi) / math.pi
                ua, ub = r / (k - 1), (r + 1) / (k - 1)
                uvs = [f(ua, dv(i)), f(ua, dv(i + 1)), f(ub, dv(i + 1)), f(ub, dv(i))]
            mid = tuple((cs[r][a] + cs[r + 1][a]) / 2 for a in range(3))
            emit(m, pts, uvs, mid, slot)
    if caps:
        for ring, c, inward in ((rings[0], cs[0], cs[1]), (rings[-1], cs[-1], cs[-2])):
            f = (lambda a, b: misc(tile, a, b)) if tile else (lambda a, b: uvr(region, a, b))
            uv = [f(.5 + .35 * math.cos(TAU * i / n), .5 + .35 * math.sin(TAU * i / n)) for i in range(n)]
            emit(m, list(ring), uv, inward, slot)


def ring(centre, a, up, down, y=None, sides=12, tilt=0.0):
    """An egg-shaped ring in the x/z plane at `centre`: half-width a, `up` above, `down` below."""
    cx, cy, cz = centre
    out = []
    for i in range(sides):
        phi = TAU * i / sides
        sn = math.sin(phi)
        out.append((cx + a * math.cos(phi), cy + tilt * sn * 0, cz + (up if sn > 0 else down) * sn))
    return out


def _catmull(p0, p1, p2, p3, t):
    return .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t)


def resample(stations, n):
    """Catmull-Rom smooth a list of tuples (first element is the key) to n stations."""
    pts = [stations[0]] + list(stations) + [stations[-1]]
    out = []
    for i in range(n):
        f = i * (len(stations) - 1) / (n - 1)
        k = min(int(f), len(stations) - 2)
        t = f - k
        out.append(tuple(_catmull(pts[k][c], pts[k + 1][c], pts[k + 2][c], pts[k + 3][c], t) for c in range(len(stations[0]))))
    return out


# ---- the torso ----------------------------------------------------------------------------------------------------
# (y, half-width, centre z, height above centre, depth below centre), rear to front, at scale 1.
TORSO = [(.99, .16, .92, .16, .16), (.9, .33, .93, .25, .3), (.6, .49, .94, .31, .38), (.2, .55, .95, .36, .4),
         (-.15, .55, 1.0, .46, .38), (-.4, .52, 1.03, .52, .35), (-.65, .43, 1.05, .43, .33), (-.85, .32, 1.06, .32, .3),
         (-.97, .22, 1.07, .22, .22)]


def torso_stations(detail):
    return resample(TORSO, 15 if detail >= 2 else 9)


def torso_at(y, detail=2):
    """(half-width, centre z, up, down) of the torso at y, by interpolating the fine stations."""
    st = torso_stations(detail)
    for a, b in zip(st, st[1:]):
        if (a[0] - y) * (b[0] - y) <= 0:
            t = 0 if a[0] == b[0] else (a[0] - y) / (a[0] - b[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 5))
    return st[0][1:] if y > st[0][0] else st[-1][1:]


def surface(y, phi, detail=2, grow=0.0):
    a, zc, up, dn = torso_at(y, detail)
    sn = math.sin(phi)
    return (a * math.cos(phi) * (1 + grow), y, zc + (up if sn > 0 else dn) * sn * (1 + grow))


def torso(m, T, detail):
    sides = 18 if detail >= 2 else 10
    rings = [ring((0, y, zc), a, up, dn, sides=sides) for (y, a, zc, up, dn) in torso_stations(detail)]
    rings = [[T(*p) for p in r] for r in rings]
    loft(m, rings, 'body', dorsal=True)


# ---- fur strips ---------------------------------------------------------------------------------------------------
def tuft(m, T, top, width, length, out, rng, segments=2, region='skirt', along=(0, 1, 0), slot=FUR, cross=False):
    """A drooping fur lock: a tapering strip from `top` (its middle edge), `length` down, bowed `out` (x, y) at the tip.
    With `cross` a second strip at right angles makes it a lock with body, which still reads when seen edge-on from above."""
    ax, ay, az = along
    uf = rng.uniform(0, .93)
    uw = .06
    directions = [(ax, ay, 0.0)]
    if cross:
        directions.append((-ay, ax, 0.0) if (ax or ay) else (1.0, 0.0, 0.0))
        if not (ax or ay):
            directions[0] = (0.0, 1.0, 0.0)
    for di, (dx, dy, dz) in enumerate(directions):
        rows = []
        for r in range(segments + 1):
            f = r / segments
            w = width * (1 - .78 * f * f) * (1 if di == 0 else .8)
            drop = length * f
            bow = f * f
            cx, cy, cz = top[0] + out[0] * bow, top[1] + out[1] * bow, top[2] - drop
            rows.append(((cx - dx * w / 2, cy - dy * w / 2, cz), (cx + dx * w / 2, cy + dy * w / 2, cz)))
        for r in range(segments):
            a0, b0 = rows[r]
            a1, b1 = rows[r + 1]
            uvs = [uvr(region, uf, r / segments), uvr(region, uf + uw, r / segments),
                   uvr(region, uf + uw, (r + 1) / segments), uvr(region, uf, (r + 1) / segments)]
            m.uface([T(*b0), T(*a0), T(*a1), T(*b1)], uvs, slot)


def drape(m, T, detail):
    """A continuous apron of hair under the locks, hanging from the flank and flaring to near the ground, so the skirt has a
    mass when seen from above and the gaps between locks show fur rather than the bare torso."""
    count = 14 if detail >= 2 else 7
    phis = (.55, .1, -.45) if detail >= 2 else (.35, -.4)
    for side in (-1, 1):
        prev = None
        for k in range(count + 1):
            y = .86 - k * (1.7 / count)
            pts = []
            for ang in phis:
                phi = ang if side > 0 else math.pi - ang
                x, _, z = surface(y, phi, detail, .045)
                pts.append((x, y, z))
            x, _, z = pts[-1]
            pts.append((x + side * .2, y, .16))                   # the hem: out and down, nearly to the ground
            if prev is not None:
                for f in range(len(pts) - 1):
                    uvs = [uvr('skirt', (k - 1) / count * .9, f / (len(pts) - 1)), uvr('skirt', k / count * .9, f / (len(pts) - 1)),
                           uvr('skirt', k / count * .9, (f + 1) / (len(pts) - 1)), uvr('skirt', (k - 1) / count * .9, (f + 1) / (len(pts) - 1))]
                    m.uface([T(*prev[f]), T(*pts[f]), T(*pts[f + 1]), T(*prev[f + 1])], uvs, FUR)
            prev = pts


def skirt(m, T, detail, rng):
    """Three rows of drooping locks along each flank, reaching almost to the ground."""
    drape(m, T, detail)
    layers = (.25, -.15, -.55, -.95) if detail >= 2 else (0, -.7)
    count = 18 if detail >= 2 else 8
    seg = 2 if detail >= 2 else 1
    for side in (-1, 1):
        for li, ang in enumerate(layers):
            for k in range(count):
                y = .86 - (k + .5 * (li % 2) + rng.uniform(-.2, .2)) * (1.7 / count)
                a, zc, up, dn = torso_at(y, detail)
                phi = ang if side > 0 else math.pi - ang
                x, _, z = surface(y, phi, detail, .02 + .03 * li)
                length = max(.3, z - rng.uniform(.1, .26)) * (1 - .04 * li)
                flare = 1 + .55 * li
                tuft(m, T, (x, y, z), .13 * (1 + .1 * li), length, (side * rng.uniform(.03, .16) * flare, rng.uniform(-.09, .09)), rng, seg,
                     cross=detail >= 2)
    # brisket and rump
    for y, sy in ((-.86, -1), (.92, 1)):
        for ix in range(5 if detail >= 2 else 3):
            x = (ix - (4 if detail >= 2 else 2) / 2) * .13
            z = torso_at(y, detail)[1] - .15
            tuft(m, T, (x, y + sy * .02, z), .16, rng.uniform(.4, .6), (rng.uniform(-.03, .03), sy * .08), rng, seg, along=(1, 0, 0), cross=detail >= 2)


def mane(m, T, detail, rng):
    """The long hair over the hump and along the back, falling to both sides."""
    for k in range(11 if detail >= 2 else 6):
        y = -.55 + k * (1.25 / (10 if detail >= 2 else 5))
        for side in (-1, 1):
            phi = math.radians(60) if side > 0 else math.radians(120)
            x, _, z = surface(y, phi, detail, .01)
            tuft(m, T, (x, y, z), .2, rng.uniform(.4, .6), (side * .09, 0), rng, 2 if detail >= 2 else 1, cross=detail >= 2)


def tail(m, T, detail, rng):
    top = (0, .98, .92)
    for k in range(9 if detail >= 2 else 4):
        spread = (k - 4) * .035
        tuft(m, T, (spread, top[1] + .02 + abs(k - 4) * .01, top[2] - abs(k - 4) * .02), .13, rng.uniform(.5, .7),
             (spread * 1.5, .1), rng, 2 if detail >= 2 else 1, along=(1, 0, 0))


# ---- legs ---------------------------------------------------------------------------------------------------------
HIP = .6


def leg(m, T, x, y, detail, rng, foot_z=0.0):
    """One leg as a tapering column from the hip line (z = HIP) down to a cloven hoof at foot_z, with fetlock feathering."""
    sides = 9 if detail >= 2 else 6
    prof = ((HIP, .17), (HIP - .1, .15), (HIP - .24, .095), (HIP - .38, .08), (HIP - .46, .095), (HIP - .52, .105))
    prof = [(z + foot_z, r) for z, r in prof]
    if detail < 2:
        prof = [prof[0], prof[2], prof[4], prof[5]]
    rings = [[T(x + r * math.cos(TAU * i / sides), y + r * math.sin(TAU * i / sides) * 1.05, z) for i in range(sides)] for z, r in prof]
    loft(m, rings, 'body', u_span=(0, 1), v_span=(0, 1))
    # feathering over the fetlock
    for i in range(7 if detail >= 2 else 3):
        a = TAU * i / (7 if detail >= 2 else 3) + rng.uniform(-.2, .2)
        top = (x + .1 * math.cos(a), y + .105 * math.sin(a), HIP - .44 + foot_z)
        tuft(m, T, top, .07, .17, (.03 * math.cos(a), .03 * math.sin(a)), rng, 1, along=(-math.sin(a), math.cos(a), 0))
    # the hoof: two toes side by side
    for dx in (-.045, .045):
        hs = 7 if detail >= 2 else 5
        hr = [[T(x + dx + rr * math.cos(TAU * i / hs), y + rr * 1.35 * math.sin(TAU * i / hs) + yo, z) for i in range(hs)]
              for z, rr, yo in ((foot_z + .15, .065, 0), (foot_z + .06, .07, -.01), (foot_z + .0, .075, -.015))]
        loft(m, hr, 'hoof')


# ---- the head -----------------------------------------------------------------------------------------------------
# Local to the neck pivot: (y, half-width, centre z, above, below), skull to muzzle (faces -y).
HEAD = [(.22, .22, -.05, .23, .26), (.05, .25, -.07, .26, .27), (-.12, .25, -.1, .22, .25), (-.28, .235, -.17, .17, .2),
        (-.42, .225, -.24, .14, .17), (-.52, .22, -.29, .12, .15), (-.58, .19, -.31, .09, .1)]


def horn_path(side, detail):
    pts = [(.2, .04, .1), (.34, .02, .13), (.48, -.02, .17), (.58, -.08, .27), (.6, -.15, .42), (.54, -.2, .55), (.46, -.22, .62)]
    pts = [(side * x, y, z) for x, y, z in pts]
    return resample([(i,) + p for i, p in enumerate(pts)], 9 if detail >= 2 else 6)


def horns(m, T, detail):
    sides = 9 if detail >= 2 else 6
    path = horn_path(1, detail)
    for side in (-1, 1):
        pts = [tuple((side * c if i == 0 else c) for i, c in enumerate(p[1:])) for p in path]
        rings = []
        for k, p in enumerate(pts):
            nxt = pts[min(k + 1, len(pts) - 1)]
            prv = pts[max(k - 1, 0)]
            tan = _sub(nxt, prv)
            ln = math.sqrt(_dot(tan, tan)) or 1
            tan = (tan[0] / ln, tan[1] / ln, tan[2] / ln)
            ref = (0, 0, 1) if abs(tan[2]) < .9 else (1, 0, 0)
            u = (tan[1] * ref[2] - tan[2] * ref[1], tan[2] * ref[0] - tan[0] * ref[2], tan[0] * ref[1] - tan[1] * ref[0])
            lu = math.sqrt(_dot(u, u)) or 1
            u = (u[0] / lu, u[1] / lu, u[2] / lu)
            v = (tan[1] * u[2] - tan[2] * u[1], tan[2] * u[0] - tan[0] * u[2], tan[0] * u[1] - tan[1] * u[0])
            f = k / (len(pts) - 1)
            r = .078 * (1 - f) ** .8 + .01
            rings.append([T(*(p[c] + r * (math.cos(TAU * i / sides) * u[c] + math.sin(TAU * i / sides) * v[c]) for c in range(3)))
                          for i in range(sides)])
        loft(m, rings, 'horn')


def ears(m, T, detail):
    """Two drooping ears at the sides of the poll."""
    sides = 8 if detail >= 2 else 6
    for side in (-1, 1):
        base, tip = (side * .26, .12, -.0), (side * .46, .16, -.2)
        rings = []
        for k in range(5):
            t = k / 4
            e = max(.12, math.sin(math.pi * (t * .9 + .05)))
            c = tuple(base[i] + (tip[i] - base[i]) * t for i in range(3))
            rings.append([T(c[0], c[1] + .05 * e * math.cos(TAU * i / sides), c[2] + .075 * e * math.sin(TAU * i / sides))
                          for i in range(sides)])
        loft(m, rings, 'face')


def head(m, T, detail, rng, bell=False):
    sides = 18 if detail >= 2 else 8
    n = 11 if detail >= 2 else 6
    st = resample(HEAD, n)
    rings = [[T(*p) for p in ring((0, y, zc), a, up, dn, sides=sides)] for (y, a, zc, up, dn) in st]
    # the face map runs toward the nose
    loft(m, rings, 'face')
    # muzzle pad and nostrils
    for side in (-1, 1):
        nos = [[T(side * .07 + .03 * math.cos(TAU * i / 6), -.592 - .006 * j, -.31 + .025 * math.sin(TAU * i / 6)) for i in range(6)]
               for j in range(2)]
        loft(m, nos, None, tile=MISC_NOSTRIL, caps=True)
    # eyes: small domed buttons at the sides of the face
    for side in (-1, 1):
        rr = [[T(side * (.247 + .014 * j), -.2 + .04 * math.cos(TAU * i / 8), -.1 + .04 * math.sin(TAU * i / 8)) for i in range(8)]
              for j in range(2)]
        loft(m, rr, None, tile=MISC_EYE)
    horns(m, T, detail)
    ears(m, T, detail)
    if detail >= 2:
        for k in range(9):                       # the forelock
            x = (k - 4) * .045
            tuft(m, T, (x, -.12 + abs(k - 4) * .02, .1 - abs(k - 4) * .01), .07, rng.uniform(.18, .3), (0, -.1 - rng.uniform(0, .05)),
                 rng, 2, along=(1, 0, 0))
        for k in range(8):                       # beard under the chin
            x = (k - 3.5) * .035
            tuft(m, T, (x, -.5 + rng.uniform(-.04, .04), -.45), .05, rng.uniform(.2, .32), (0, rng.uniform(-.05, .03)), rng, 2,
                 along=(1, 0, 0))
        for k in range(14):                      # ruff round the back of the head and neck
            a = TAU * k / 14
            tuft(m, T, (.22 * math.cos(a), .27, -.04 + .24 * math.sin(a)), .1, rng.uniform(.25, .42), (.1 * math.cos(a), .12), rng, 2,
                 along=(math.cos(a + 1.57), 0, math.sin(a + 1.57)))
    if bell:
        band = [[T(.26 * math.cos(TAU * i / 12) * (1 + .0 * j), .2 + .035 * j, -.08 + .27 * math.sin(TAU * i / 12) - 0) for i in range(12)]
                for j in range(2)]
        loft(m, band, 'cloth')
        bells = 10
        rr = [[T(.085 * math.sin(math.pi * j / 6) * math.cos(TAU * i / bells), .2 + .085 * math.sin(math.pi * j / 6) * math.sin(TAU * i / bells),
                 -.42 - .085 * math.cos(math.pi * j / 6)) for i in range(bells)] for j in range(1, 6)]
        loft(m, rr, None, tile=MISC_BRASS)


# ---- load ---------------------------------------------------------------------------------------------------------
def load(m, T, detail, rng):
    """A woven blanket over the back with two bulging packs roped on either side."""
    ys = [.5 - .09 * k for k in range(10)]
    rings = []
    for y in ys:
        a, zc, up, dn = torso_at(y, detail)
        ring_pts = []
        for i in range(13):
            phi = math.radians(-25 + 230 * i / 12)
            ring_pts.append(T(*surface(y, phi, detail, .09)))
        rings.append(ring_pts)
    # an open arch: loft without caps, then its two ends are left open under the skirt
    n = len(rings[0])
    for r in range(len(rings) - 1):
        for i in range(n - 1):
            pts = [rings[r][i], rings[r][i + 1], rings[r + 1][i + 1], rings[r + 1][i]]
            uvs = [uvr('cloth', i / (n - 1), r / (len(rings) - 1)), uvr('cloth', (i + 1) / (n - 1), r / (len(rings) - 1)),
                   uvr('cloth', (i + 1) / (n - 1), (r + 1) / (len(rings) - 1)), uvr('cloth', i / (n - 1), (r + 1) / (len(rings) - 1))]
            emit(m, pts, uvs, T(0, ys[r], torso_at(ys[r], detail)[1]), SOLID)
    for side in (-1, 1):
        c = (side * .62, 0.0, 1.15)
        sides = 12
        packs = []
        for j in range(1, 6):
            ang = math.pi * j / 6
            rx, ry = .2 * math.sin(ang), .34 * math.sin(ang)
            packs.append([T(c[0] + rx * math.cos(TAU * i / sides), c[1] + ry * math.sin(TAU * i / sides), c[2] - .27 * math.cos(ang))
                          for i in range(sides)])
        loft(m, packs, 'cloth', caps=True)
        for y in (-.14, .14):                    # the rope bands round each pack
            rx = .2 * math.sqrt(max(.0, 1 - (y / .34) ** 2)) * 1.06
            rz = .27 * math.sqrt(max(.0, 1 - (y / .34) ** 2)) * 1.06
            band = [[T(c[0] + (rx + .01 * j) * math.cos(TAU * i / sides), y + .012 * j, c[2] + (rz + .01 * j) * math.sin(TAU * i / sides))
                     for i in range(sides)] for j in range(2)]
            loft(m, band, None, tile=MISC_ROPE)


# ---- the models town.py asks for ---------------------------------------------------------------------------------
def build_body(m, s, detail, rng, with_legs=False, load_on=False, head_at=None, bell=False, with_head=True):
    """Torso, skirt, mane and tail (and optionally legs, load, head), scaled by s about the ground-contact centre."""
    T = lambda x, y, z: (x * s, y * s, z * s)
    torso(m, T, detail)
    skirt(m, T, detail, rng)
    mane(m, T, detail, rng)
    tail(m, T, detail, rng)
    if with_legs:
        for sx in (-.3, .3):
            for sy in (-.55, .6):
                leg(m, T, sx, sy, detail, rng)
    if load_on:
        load(m, T, detail, rng)
    if head_at is not None:
        ox, oy, oz = head_at
        head(m, lambda x, y, z: ((x + ox) * s, (y + oy) * s, (z + oz) * s), detail, rng, bell)


def build_head(m, s, detail, rng, bell=False):
    head(m, lambda x, y, z: (x * s, y * s, z * s), detail, rng, bell)


def build_single_leg(m, s, sx, sy, detail, rng):
    """One leg about its own hip at (sx, sy): z = 0 at the hip, the ground at -HIP, as the director pivots it."""
    T = lambda x, y, z: ((x - sx) * s, (y - sy) * s, (z - HIP) * s)
    leg(m, T, sx, sy, detail, rng)


def build_leg_pair(m, s, sy, detail, rng):
    """A pair of legs about the hip line at y = sy, as the director pivots them: z = 0 at the hip, the ground at -HIP."""
    T = lambda x, y, z: (x * s, (y - sy) * s, (z - HIP) * s)
    for sx in (-.3, .3):
        leg(m, T, sx, sy, detail, rng)
