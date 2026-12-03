"""The Cloudgate Gompa yaks: the stars of the level (Will, 2026-12-02: "the yaks are the star of this level").

Original procedural geometry with explicit UVs into the painted sheet in yaktex.py. A yak is made of the same parts the
director poses (see layout.py and town.py): a body (torso, shaggy skirt, mane, tail, load), a head that pivots at the
neck, and, for walkers, two leg pairs that pivot about the hip line. Every part faces -y (the camera) at heading 0.

`detail` = 2 for the yaks the camera passes close to (the stable yak, the caravan, the pack yak) and 1 for the herd on the far
terraces; the stable yak's head, which the hour call's close shot looks at, is built at detail 3. Faces are wound outward;
solids are single-sided (material slot 0), loose fur strips double-sided (slot 1), and on the close yaks the fur strips are
double-sided with an alpha cutout (slot 2), so the black texels of the sheet's ragged lock tips are holes in the engine.
"""
import math
import os
import random

from clock_mesh import Mesh

TAU = math.tau
# The head, scaled about its neck pivot (Will, 2026-12-03, after side-by-side stills: 10 % bigger). GOMPA_HEAD_SCALE
# overrides it for previews only.
HEAD_SCALE = float(os.environ.get('GOMPA_HEAD_SCALE', '1.1'))

# Regions of the sheet in yaktex.py (image space, v down), inset a little against bleeding.
REG = {'body': (0, 0, .5, .5), 'skirt': (.5, 0, 1, .5), 'face': (0, .5, .5, 1), 'horn': (.5, .5, .75, .75),
       'hoof': (.75, .5, 1, .75), 'cloth': (.5, .75, .75, 1), 'misc': (.75, .75, 1, 1)}
INSET = .004
SOLID, FUR, FURCUT = 0, 1, 2
V_OPAQUE = .6       # skirt-region rows below this are solid fur; the ragged, alpha-cut tips start here (yaktex.py)


def uvr(region, fu, fv):
    u0, v0, u1, v1 = REG[region]
    return (u0 + INSET + (u1 - u0 - 2 * INSET) * fu, v0 + INSET + (v1 - v0 - 2 * INSET) * fv)


MISC_BRASS = (0.0, 0.0, .25, .5)        # fractions of the misc region: u0, v0, u1, v1 (eight 64 px tiles, yaktex.py)
MISC_ROPE = (.25, 0.0, .5, .5)
MISC_NOSTRIL = (.5, 0.0, .75, .5)
MISC_EYE = (.75, 0.0, 1.0, .5)
MISC_EAR = (0.0, .5, .25, 1.0)
MISC_SKIN = (.25, .5, .5, 1.0)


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
def fur_slot(detail):
    """Close yaks' fur is alpha-cut (ragged tips); the far herd's stays opaque, where cut strands would only shimmer."""
    return FURCUT if detail >= 2 else FUR


def tuft(m, T, top, width, length, out, rng, segments=2, region='skirt', along=(0, 1, 0), slot=FUR, cross=False):
    """A drooping fur lock: a tapering strip from `top` (its middle edge), `length` down, bowed `out` (x, y) at the tip.
    With `cross` a second strip at right angles makes it a lock with body, which still reads when seen edge-on from above."""
    ax, ay, az = along
    uf = rng.uniform(0, .93)
    uw = .06
    vmax = 1.0 if slot == FURCUT else V_OPAQUE         # opaque locks keep off the alpha-cut tips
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
            uvs = [uvr(region, uf, vmax * r / segments), uvr(region, uf + uw, vmax * r / segments),
                   uvr(region, uf + uw, vmax * (r + 1) / segments), uvr(region, uf, vmax * (r + 1) / segments)]
            m.uface([T(*b0), T(*a0), T(*a1), T(*b1)], uvs, slot)


def drape(m, T, detail):
    """A continuous apron of hair under the locks, hanging from the flank and flaring to near the ground, so the skirt has a
    mass when seen from above and the gaps between locks show fur rather than the bare torso."""
    count = 14 if detail >= 2 else 7
    phis = (.55, .1, -.45) if detail >= 2 else (.35, -.4)
    slot = FURCUT if detail >= 2 else FUR
    vmax = 1.0 if slot == FURCUT else V_OPAQUE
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
                    v0, v1 = vmax * f / (len(pts) - 1), vmax * (f + 1) / (len(pts) - 1)
                    uvs = [uvr('skirt', (k - 1) / count * .9, v0), uvr('skirt', k / count * .9, v0),
                           uvr('skirt', k / count * .9, v1), uvr('skirt', (k - 1) / count * .9, v1)]
                    m.uface([T(*prev[f]), T(*pts[f]), T(*pts[f + 1]), T(*prev[f + 1])], uvs, slot)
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
                     cross=detail >= 2, slot=fur_slot(detail))
    # brisket and rump
    for y, sy in ((-.86, -1), (.92, 1)):
        for ix in range(5 if detail >= 2 else 3):
            x = (ix - (4 if detail >= 2 else 2) / 2) * .13
            z = torso_at(y, detail)[1] - .15
            tuft(m, T, (x, y + sy * .02, z), .16, rng.uniform(.4, .6), (rng.uniform(-.03, .03), sy * .08), rng, seg, along=(1, 0, 0), cross=detail >= 2, slot=fur_slot(detail))


def mane(m, T, detail, rng):
    """The long hair over the hump and along the back, falling to both sides."""
    for k in range(11 if detail >= 2 else 6):
        y = -.55 + k * (1.25 / (10 if detail >= 2 else 5))
        for side in (-1, 1):
            phi = math.radians(60) if side > 0 else math.radians(120)
            x, _, z = surface(y, phi, detail, .01)
            tuft(m, T, (x, y, z), .2, rng.uniform(.4, .6), (side * .09, 0), rng, 2 if detail >= 2 else 1, cross=detail >= 2, slot=fur_slot(detail))


def tail(m, T, detail, rng):
    top = (0, .98, .92)
    for k in range(9 if detail >= 2 else 4):
        spread = (k - 4) * .035
        tuft(m, T, (spread, top[1] + .02 + abs(k - 4) * .01, top[2] - abs(k - 4) * .02), .13, rng.uniform(.5, .7),
             (spread * 1.5, .1), rng, 2 if detail >= 2 else 1, along=(1, 0, 0), slot=fur_slot(detail))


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
        tuft(m, T, top, .07, .17, (.03 * math.cos(a), .03 * math.sin(a)), rng, 1, along=(-math.sin(a), math.cos(a), 0), slot=fur_slot(detail))
    # the hoof: two toes side by side
    for dx in (-.045, .045):
        hs = 7 if detail >= 2 else 5
        hr = [[T(x + dx + rr * math.cos(TAU * i / hs), y + rr * 1.35 * math.sin(TAU * i / hs) + yo, z) for i in range(hs)]
              for z, rr, yo in ((foot_z + .15, .065, 0), (foot_z + .06, .07, -.01), (foot_z + .0, .075, -.015))]
        loft(m, hr, 'hoof')


# ---- the head -----------------------------------------------------------------------------------------------------
# Proportions measured from Wikimedia Commons portraits and a 20-skull study (docs/plans/2026-12-03-yak-head-and-fur.md,
# "What a yak's head looks like"): the head hangs nose-down about 42 degrees in front of the hump; poll to nose is about
# 0.5 m at scale 1, the brow about 0.58 of that wide, the muzzle 0.33; the eyes sit at the edges of a broad flat forehead
# about 0.4 of the way from poll to nose; the horns leave the poll's upper corners sideways, then sweep up and in.
#
# The head is lofted along its midline spine, local to the neck pivot (it faces -y, z up). Each key station is
# (key, y, z, half-width, above, below, squareness above, squareness below): half-width, above and below are measured
# across the spine, and a squareness above 2 flattens the section toward a rounded box (the forehead is flat and broad).
HEAD_KEYS = [
    (0, .20, -.02, .200, .22, .30, 2.2, 2.0),      # the neck, inside the shoulders and ruff
    (1, .06, -.02, .190, .21, .28, 2.3, 2.0),
    (2, -.04, -.03, .166, .19, .25, 2.6, 2.1),     # behind the poll: the ears
    (3, -.10, -.06, .158, .17, .235, 3.0, 2.1),    # the poll: horn bases on its upper corners
    (4, -.17, -.11, .156, .155, .225, 3.0, 2.2),
    (5, -.25, -.18, .148, .135, .205, 2.9, 2.2),   # the brow: the eyes, at the edges of the forehead
    (6, -.32, -.25, .116, .105, .17, 2.6, 2.3),
    (7, -.38, -.31, .088, .088, .128, 2.4, 2.4),   # the muzzle
    (8, -.42, -.35, .085, .075, .108, 2.4, 2.5),   # the nose pad
    (9, -.44, -.37, .07, .058, .084, 2.4, 2.5),
    (10, -.452, -.382, .042, .034, .046, 2.2, 2.2),
    (11, -.457, -.387, .012, .009, .012, 2.0, 2.0),
]
HEAD_LAST = len(HEAD_KEYS) - 1
EYE_K, EYE_TH = 5.0, .40           # the eyes: key station, angle above the side (radians round the section from +x)
HORN_K, HORN_TH = 3.0, .80         # the horn bases
EAR_K, EAR_TH = 2.55, .10          # the ears, behind the eyes and under the horns
NOSTRIL_K, NOSTRIL_TH = 9.15, .95  # the nostrils, on the upper corners of the nose pad
MOUTH_TH = 1.02                    # the mouth line, this far either side of the underside
# Per level of detail: the key stations the rings sit at, sides round each ring, horn (sides, stations), ear (sides, rings).
HEAD_LOD = {
    1: ([0, 1.5, 3, 4, 5.3, 6.6, 8, 9.2, 10.3, 11], 10, (5, 6), (5, 3)),
    2: ([0, 1.2] + [2.6 + 8.4 * i / 15 for i in range(16)], 18, (8, 10), (7, 5)),
    3: ([0, 1.0, 1.8] + [2.4 + 8.6 * i / 33 for i in range(34)], 36, (12, 18), (10, 7)),
}


def _key_station(k):
    """The head section at fractional key k (Catmull-Rom between the key stations)."""
    k = min(max(k, 0.0), HEAD_LAST)
    i = min(int(k), HEAD_LAST - 1)
    t = k - i
    p = [HEAD_KEYS[max(i - 1, 0)], HEAD_KEYS[i], HEAD_KEYS[i + 1], HEAD_KEYS[min(i + 2, HEAD_LAST)]]
    return tuple(_catmull(p[0][c], p[1][c], p[2][c], p[3][c], t) for c in range(len(HEAD_KEYS[0])))


def _spine_frame(k):
    """The spine's tangent (ty, tz) at key k, in the y-z plane."""
    a, b = _key_station(max(k - .25, 0)), _key_station(min(k + .25, HEAD_LAST))
    if k > HEAD_LAST - .6:                         # the nose cap: keep the muzzle's direction as the sections shrink to a point
        a, b = _key_station(HEAD_LAST - 2.5), _key_station(HEAD_LAST - 1.0)
    ty, tz = b[1] - a[1], b[2] - a[2]
    ln = math.hypot(ty, tz) or 1.0
    return ty / ln, tz / ln


def _ssin(c, n):
    return math.copysign(abs(c) ** (2.0 / n), c)


def _g(d, s):
    return math.exp(-(d / s) ** 2)


def _dth(a, b):
    return (a - b + math.pi) % TAU - math.pi


def head_relief(k, th):
    """Displacement (m at scale 1, outward) of the head surface at key k, angle th: brow ridges over sunken eye sockets,
    a forehead boss under the forelock, cheek muscles, flared nostrils, the mouth line and the chin."""
    d = .012 * _g(k - 4.0, .8) * _g(_dth(th, math.pi / 2), .55)                 # forehead boss
    for side in (1, -1):
        def a(t):
            return t if side > 0 else math.pi - t
        d += -.010 * _g(k - EYE_K, .32) * _g(_dth(th, a(EYE_TH)), .19)          # eye socket
        d += .015 * _g(k - (EYE_K - .4), .32) * _g(_dth(th, a(EYE_TH + .3)), .2)   # brow ridge over it
        d += .02 * _g(k - 5.4, .9) * _g(_dth(th, a(-.5)), .4)                   # cheek
        d += .010 * _g(k - (NOSTRIL_K - .45), .35) * _g(_dth(th, a(NOSTRIL_TH - .1)), .3)   # the nostril's flared wing
        d += -.016 * _g(k - NOSTRIL_K, .28) * _g(_dth(th, a(NOSTRIL_TH)), .17)   # the nostril
        along = min(1.0, max(0.0, (k - 6.8) / 1.2))
        d += -.007 * along * _g(_dth(th, a(-math.pi / 2 + MOUTH_TH)), .12)   # the mouth line
    d += .008 * _g(k - 9.6, .5) * _g(_dth(th, -math.pi / 2), .45)              # chin
    return d


def head_surface(k, th, lift=0.0, relief=True):
    """A point on the head at key k and angle th (0 = +x side, pi/2 = top), raised `lift` off the surface."""
    _, y, z, w, up, dn, nt, nb = _key_station(k)
    ty, tz = _spine_frame(k)
    c, s = math.cos(th), math.sin(th)
    n = nt if s > 0 else nb
    x, h = _ssin(c, n) * w, _ssin(s, n) * (up if s > 0 else dn)
    grow = lift + (head_relief(k, th) if relief else 0.0)
    if grow:
        ln = math.hypot(x, h) or 1.0
        x, h = x + grow * x / ln, h + grow * h / ln
    return (x, y + h * tz, z - h * ty)               # across the spine: the in-plane normal (0, tz, -ty) points up-forward


def head_normal(k, th):
    """The outward unit normal of the head surface at (k, th), by finite differences."""
    p = head_surface(k, th)
    a, b = head_surface(min(k + .05, HEAD_LAST), th), head_surface(max(k - .05, 0), th)
    c, d = head_surface(k, th + .02), head_surface(k, th - .02)
    du, dv = _sub(a, b), _sub(c, d)
    n = (du[1] * dv[2] - du[2] * dv[1], du[2] * dv[0] - du[0] * dv[2], du[0] * dv[1] - du[1] * dv[0])
    st = _key_station(k)
    if _dot(n, _sub(p, (0.0, st[1], st[2]))) < 0:
        n = (-n[0], -n[1], -n[2])
    ln = math.sqrt(_dot(n, n)) or 1.0
    return (n[0] / ln, n[1] / ln, n[2] / ln)


def _arc_table(steps=440):
    pts = [_key_station(HEAD_LAST * i / steps) for i in range(steps + 1)]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.hypot(b[1] - a[1], b[2] - a[2]) + .35 * abs(b[3] - a[3]))   # shrinking sections count too
    return [x / acc[-1] for x in acc]


_ARC = _arc_table()


def head_v(k):
    """Texture v along the head (0 at the neck, 1 at the tip of the nose), by arc length: the same at every level of detail,
    so yaktex.py can paint the eyes, muzzle and nostrils where the model puts them."""
    f = min(max(k / HEAD_LAST, 0.0), 1.0) * (len(_ARC) - 1)
    i = min(int(f), len(_ARC) - 2)
    return _ARC[i] + (_ARC[i + 1] - _ARC[i]) * (f - i)


def head_u(th):
    """Texture u round the head: 0 under the jaw, .25 the right side, .5 the top, .75 the left side."""
    return ((th + math.pi / 2) / TAU) % 1.0


def face_marks():
    """Where the painted face features fall in the face region's (u, v), for yaktex.py."""
    return {'eye_r': (head_u(EYE_TH), head_v(EYE_K)), 'eye_l': (head_u(math.pi - EYE_TH), head_v(EYE_K)),
            'nostril_r': (head_u(NOSTRIL_TH), head_v(NOSTRIL_K)), 'nostril_l': (head_u(math.pi - NOSTRIL_TH), head_v(NOSTRIL_K)),
            'mouth_r': head_u(-math.pi / 2 + MOUTH_TH), 'mouth_l': head_u(math.pi * 1.5 - MOUTH_TH), 'mouth_v0': head_v(6.8),
            'horn_r': (head_u(HORN_TH), head_v(HORN_K)), 'horn_l': (head_u(math.pi - HORN_TH), head_v(HORN_K)),
            'muzzle_v': head_v(7.0), 'pad_v': head_v(8.6), 'brow_v': head_v(EYE_K - .4), 'poll_v': head_v(HORN_K)}


def _skull(m, T, detail):
    """The lofted head: rings round the spine at the LOD's key stations, the texture wrapped round (u) and along (v)."""
    keys, sides, _, _ = HEAD_LOD[detail]
    ths = [-math.pi / 2 + TAU * i / sides for i in range(sides + 1)]   # start under the jaw so the seam is hidden
    rings = [[head_surface(k, th) for th in ths] for k in keys]
    for r in range(len(keys) - 1):
        ca = _key_station((keys[r] + keys[r + 1]) / 2)
        mid = (0.0, ca[1], ca[2])
        for i in range(sides):
            pts = [rings[r][i], rings[r][i + 1], rings[r + 1][i + 1], rings[r + 1][i]]
            uvs = [uvr('face', i / sides, head_v(keys[r])), uvr('face', (i + 1) / sides, head_v(keys[r])),
                   uvr('face', (i + 1) / sides, head_v(keys[r + 1])), uvr('face', i / sides, head_v(keys[r + 1]))]
            emit(m, [T(*p) for p in pts], uvs, T(*mid))
    for ring, k, inward in ((rings[0], keys[0], keys[1]), (rings[-1], keys[-1], keys[-2])):
        ci = _key_station(inward)
        uv = [uvr('face', i / sides, head_v(k)) for i in range(sides)]
        emit(m, [T(*p) for p in ring[:-1]], uv, T(0.0, ci[1], ci[2]))


def _frame_from(n):
    ref = (0.0, 0.0, 1.0) if abs(n[2]) < .9 else (1.0, 0.0, 0.0)
    e1 = (n[1] * ref[2] - n[2] * ref[1], n[2] * ref[0] - n[0] * ref[2], n[0] * ref[1] - n[1] * ref[0])
    ln = math.sqrt(_dot(e1, e1)) or 1.0
    e1 = (e1[0] / ln, e1[1] / ln, e1[2] / ln)
    e2 = (n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2], n[0] * e1[1] - n[1] * e1[0])
    return e1, e2


def _eyes(m, T, detail):
    """Dark glossy eyes bulging a little from their sockets under the brow, each with a rim of skin at detail 3."""
    sides, rings = (10, 5) if detail >= 3 else (6, 3) if detail == 2 else (4, 2)
    r = .021
    for th in (EYE_TH, math.pi - EYE_TH):
        n = head_normal(EYE_K, th)
        p = head_surface(EYE_K, th)
        c = tuple(p[i] - n[i] * .45 * r for i in range(3))
        e1, e2 = _frame_from(n)
        cols = []
        for j in range(rings + 1):
            ph = (math.pi / 2) * (1 - j / rings) * 1.05
            ring_pts, ring_uv = [], []
            for i in range(sides):
                ps = TAU * i / sides
                d = [math.cos(ph) * n[a] + math.sin(ph) * (math.cos(ps) * e1[a] + math.sin(ps) * e2[a]) for a in range(3)]
                ring_pts.append(T(*(c[a] + r * d[a] for a in range(3))))
                ring_uv.append(misc(MISC_EYE, .5 + .46 * math.sin(ph) * math.cos(ps), .5 + .46 * math.sin(ph) * math.sin(ps)))
            cols.append((ring_pts, ring_uv))
        for j in range(rings):
            for i in range(sides):
                k2 = (i + 1) % sides
                pts = [cols[j][0][i], cols[j][0][k2], cols[j + 1][0][k2], cols[j + 1][0][i]]
                uvs = [cols[j][1][i], cols[j][1][k2], cols[j + 1][1][k2], cols[j + 1][1][i]]
                emit(m, pts, uvs, T(*c))
        if detail >= 3:                           # the eyelid: a rim of skin round the eye
            lid_in = [T(*(c[a] + r * 1.02 * (math.cos(.95) * n[a] + math.sin(.95) * (math.cos(TAU * i / sides) * e1[a] + math.sin(TAU * i / sides) * e2[a])) for a in range(3))) for i in range(sides)]
            lid_out = [T(*(c[a] + r * 1.45 * (math.cos(1.35) * n[a] + math.sin(1.35) * (math.cos(TAU * i / sides) * e1[a] + math.sin(TAU * i / sides) * e2[a])) for a in range(3))) for i in range(sides)]
            for i in range(sides):
                k2 = (i + 1) % sides
                emit(m, [lid_in[i], lid_in[k2], lid_out[k2], lid_out[i]],
                     [misc(MISC_SKIN, i / sides, 0), misc(MISC_SKIN, (i + 1) / sides, 0), misc(MISC_SKIN, (i + 1) / sides, 1), misc(MISC_SKIN, i / sides, 1)],
                     T(*c))


def horn_path(side, detail):
    """The horn's centre line from inside the poll: out sideways, then up, the tip turning in and back (Himalayan type)."""
    sides, stations = HEAD_LOD[detail][2]
    bx, by, bz = head_surface(HORN_K, HORN_TH)
    rel = [(-.03, .0, -.025), (.05, .0, .0), (.12, -.005, .02), (.19, -.015, .045), (.26, -.03, .08), (.32, -.045, .13),
           (.355, -.055, .19), (.36, -.055, .25), (.34, -.045, .30), (.31, -.025, .335)]
    pts = [(i, bx + .9 * x, by + y, bz + z) for i, (x, y, z) in enumerate(rel)]
    out = resample(pts, stations)
    return [(p[0], side * p[1], p[2], p[3]) for p in out]


def horns(m, T, detail):
    sides = HEAD_LOD[detail][2][0]
    for side in (-1, 1):
        pts = [p[1:] for p in horn_path(side, detail)]
        rings = []
        for k, p in enumerate(pts):
            nxt, prv = pts[min(k + 1, len(pts) - 1)], pts[max(k - 1, 0)]
            tan = _sub(nxt, prv)
            ln = math.sqrt(_dot(tan, tan)) or 1
            tan = (tan[0] / ln, tan[1] / ln, tan[2] / ln)
            u, v = _frame_from(tan)
            f = k / (len(pts) - 1)
            r = .05 * (1 - f) ** .72 + .006
            if detail >= 3:
                r *= 1 + .05 * math.cos(f * 46) * (1 - f)       # growth ridges toward the base
            rings.append([T(*(p[c] + r * (math.cos(TAU * i / sides) * u[c] + math.sin(TAU * i / sides) * v[c]) for c in range(3)))
                          for i in range(sides)])
        loft(m, rings, 'horn')


def ears(m, T, detail):
    """Small leaf-shaped ears held out sideways under the horns, a little down and back."""
    sides, n = HEAD_LOD[detail][3]
    for side in (-1, 1):
        th = EAR_TH if side > 0 else math.pi - EAR_TH
        base = head_surface(EAR_K, th, lift=-.01)
        axis = (side * .88, .08, -.36)
        ln = math.sqrt(_dot(axis, axis))
        axis = (axis[0] / ln, axis[1] / ln, axis[2] / ln)
        wide = (0.0, -.42, .91)                       # the ear's flat lies across the head's long axis, broad side forward
        thin = (axis[1] * wide[2] - axis[2] * wide[1], axis[2] * wide[0] - axis[0] * wide[2], axis[0] * wide[1] - axis[1] * wide[0])
        if side < 0:
            thin = (-thin[0], -thin[1], -thin[2])     # the pale inside of both ears faces forward (yaktex.py's ear tile)
        rings = []
        for j in range(n + 1):
            t = j / n
            e = max(.15, math.sin(math.pi * (.12 + .82 * t)) ** .8)
            c = tuple(base[a] + axis[a] * .165 * t for a in range(3))
            ring_pts = []
            for i in range(sides):
                ps = TAU * i / sides
                cup = -.008 * e * math.cos(ps) ** 2           # the open front of the ear is cupped
                ring_pts.append(T(*(c[a] + .05 * e * math.cos(ps) * wide[a] + (.012 * e * math.sin(ps) + cup) * thin[a] for a in range(3))))
            rings.append(ring_pts)
        loft(m, rings, None, tile=MISC_EAR)


def _hair_card(m, T, path, across, width, rng, slot, crossed=False, taper=.75):
    """A lock of hair as a strip along `path` (points, root first), `across` its broad direction; the texture's strands run
    root to tip with ragged ends (alpha cut) in the skirt region."""
    uf = rng.uniform(0, .93)
    vmax = 1.0 if slot == FURCUT else V_OPAQUE
    planes = [across]
    if crossed:
        d = _sub(path[-1], path[0])
        cx = (d[1] * across[2] - d[2] * across[1], d[2] * across[0] - d[0] * across[2], d[0] * across[1] - d[1] * across[0])
        ln = math.sqrt(_dot(cx, cx)) or 1.0
        planes.append((cx[0] / ln, cx[1] / ln, cx[2] / ln))
    n = len(path) - 1
    for pi_, ax in enumerate(planes):
        w0 = width * (1 if pi_ == 0 else .8)
        for r in range(n):
            f0, f1 = r / n, (r + 1) / n
            wa, wb = w0 * (1 - taper * f0 * f0), w0 * (1 - taper * f1 * f1)
            a, b = path[r], path[r + 1]
            pts = [tuple(a[i] + ax[i] * wa / 2 for i in range(3)), tuple(a[i] - ax[i] * wa / 2 for i in range(3)),
                   tuple(b[i] - ax[i] * wb / 2 for i in range(3)), tuple(b[i] + ax[i] * wb / 2 for i in range(3))]
            uvs = [uvr('skirt', uf + .06, f0 * vmax), uvr('skirt', uf, f0 * vmax), uvr('skirt', uf, f1 * vmax), uvr('skirt', uf + .06, f1 * vmax)]
            m.uface([T(*p) for p in pts], uvs, slot)


def head_hair(m, T, detail, rng):
    """The forelock falling over the brow between the eyes, the fringe along the cheeks and jaw, the beard under the chin
    and throat, and the ruff round the back of the head where it meets the shoulders."""
    slot = FURCUT if detail >= 2 else FUR
    counts = {3: (15, 9, 14, 16), 2: (7, 4, 6, 9), 1: (0, 0, 3, 6)}[detail]
    segs = 3 if detail >= 3 else 2
    # forelock: from the poll between the horns, lying on the forehead and lifting off it toward the eyes
    for i in range(counts[0]):
        th = math.pi / 2 + (i / max(1, counts[0] - 1) - .5) * 1.05 + rng.uniform(-.05, .05)
        k0 = rng.uniform(2.7, 3.2)
        length = rng.uniform(1.6, 2.3) * (1 - .3 * abs(th - math.pi / 2))
        path = []
        for j in range(segs + 1):
            f = j / segs
            k = k0 + length * f
            thj = th + (math.pi / 2 - th) * .25 * f          # the locks gather a little toward the middle
            p = head_surface(k, thj, lift=.012 + .022 * f * f)
            path.append((p[0], p[1], p[2] - .02 * f * f))
        a = head_surface(k0, th + .05)
        b = head_surface(k0, th - .05)
        across = _sub(a, b)
        ln = math.sqrt(_dot(across, across)) or 1.0
        _hair_card(m, T, path, (across[0] / ln, across[1] / ln, across[2] / ln), rng.uniform(.055, .08), rng, slot)
    # cheek fringe: long hair hanging from the side of the face below the eyes
    for side in (1, -1):
        for i in range(counts[1]):
            k = 3.5 + 3.2 * (i + rng.uniform(-.3, .3)) / max(1, counts[1])
            th = (-.32 if side > 0 else math.pi + .32) + rng.uniform(-.08, .08)
            root = head_surface(k, th, lift=.006)
            n = head_normal(k, th)
            length = rng.uniform(.07, .14) * (1.25 - .1 * (k - 3.5))
            path = [(root[0] + n[0] * .03 * (j / segs) ** 2, root[1] + n[1] * .03 * (j / segs) ** 2, root[2] - length * j / segs)
                    for j in range(segs + 1)]
            ty, tz = _spine_frame(k)
            _hair_card(m, T, path, (0.0, ty, tz), rng.uniform(.05, .07), rng, slot)
    # beard: from the throat forward to under the chin, longest at the throat
    for i in range(counts[2]):
        k = 1.4 + 6.0 * (i + rng.uniform(-.3, .3)) / max(1, counts[2])
        th = -math.pi / 2 + rng.uniform(-.38, .38)
        root = head_surface(k, th, lift=.004)
        length = rng.uniform(.12, .2) * (1.45 - .12 * k) + .04
        path = [(root[0] + .01 * math.cos(th) * j, root[1] + rng.uniform(-.01, .01) * j, root[2] - length * j / segs) for j in range(segs + 1)]
        ty, tz = _spine_frame(k)
        _hair_card(m, T, path, (1.0, 0.0, 0.0), rng.uniform(.05, .08), rng, slot, crossed=detail >= 2)
    # ruff round the back of the head and the top of the neck, falling down and back over the shoulders
    for i in range(counts[3]):
        th = -math.pi / 2 + .5 + (TAU - 1.0) * (i + .5) / counts[3]
        k = 1.25 + rng.uniform(-.15, .15)
        root = head_surface(k, th, lift=.01)
        n = head_normal(k, th)
        length = rng.uniform(.22, .36)
        path = []
        for j in range(segs + 1):
            f = j / segs
            path.append((root[0] + n[0] * .08 * f, root[1] + .1 * f + n[1] * .06 * f, root[2] - length * f * (.6 + .4 * f)))
        _hair_card(m, T, path, (-math.sin(th), 0.0, math.cos(th)) if abs(math.cos(th)) > .3 else (1.0, 0.0, 0.0), rng.uniform(.09, .12),
                   rng, slot)


def head(m, T, detail, rng, bell=False):
    """The head about its neck pivot. detail 3 is the stable yak's head, the one the hour call's close shot looks at."""
    _skull(m, T, detail)
    _eyes(m, T, detail)
    horns(m, T, detail)
    ears(m, T, detail)
    head_hair(m, T, detail, rng)
    if bell:
        k = 1.0
        _, y, z, w, up, dn, _, _ = _key_station(k)
        sides = 14
        band = [[T(*head_surface(k + .12 * j, -math.pi / 2 + TAU * i / sides, lift=.03, relief=False)) for i in range(sides)] for j in range(2)]
        loft(m, band, 'cloth')
        bottom = head_surface(k + .06, -math.pi / 2, lift=.03, relief=False)
        bells = 10
        rr = [[T(.085 * math.sin(math.pi * j / 6) * math.cos(TAU * i / bells), bottom[1] + .085 * math.sin(math.pi * j / 6) * math.sin(TAU * i / bells),
                 bottom[2] - .03 - .085 * math.cos(math.pi * j / 6)) for i in range(bells)] for j in range(1, 6)]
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
    s = s * HEAD_SCALE                                 # about the neck pivot, where the head joins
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
