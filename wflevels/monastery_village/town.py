"""Model Cloudgate Gompa as plain Python meshes (no Blender): the cliff, the village, the stair, the monastery with
its gate tower and dial, the cast, the yaks, the snow. Every model is (Mesh, origin, visibility cell); a moving actor is
modelled about its pivot, facing -y (the camera) at heading 0, as the director poses it. Original procedural assets.
Layout 2 (docs/plans/2026-12-03-gompa-layout-and-paths.md): the houses are shared meshes placed as actors (Town.place,
with a heading), one visibility cell per site, and also merged four at a time into block meshes; the 234 prayer wheels
are merged into static chunk meshes, with a few movable wheels and turning drums the director places ("Cost cut").
"""
import math
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'clock_common'))
from clock_mesh import Mesh  # noqa: E402
import layout as L  # noqa: E402
import yaks  # noqa: E402

TAU = math.tau


class Town:
    def __init__(self):
        self.models = {}
        self.headings = {}          # name -> heading in revolutions, for placed instances of shared meshes

    def mesh(self, name, at=(0, 0, 0), visibility=1, kind=Mesh):
        m = kind(name)
        self.models[name] = (m, tuple(at), visibility)
        return m

    def shared(self, name, kind=Mesh):
        """A mesh many actors share (one datablock, one .iff in the level): place it with place()."""
        return kind(name)

    def place(self, name, m, at, visibility, heading=0.0):
        self.models[name] = (m, tuple(at), visibility)
        self.headings[name] = heading


def merged(dst, src, at, heading=0.0):
    """Copy the faces of mesh src into dst, turned by heading (revolutions) about z and moved to at: a static merge of
    placed instances, drawn with one call."""
    c, sn = math.cos(TAU * heading), math.sin(TAU * heading)
    for f, colour in zip(src.faces, src.colors):
        dst.face([(at[0] + v[0] * c - v[1] * sn, at[1] + v[0] * sn + v[1] * c, at[2] + v[2])
                  for v in (src.vertices[i] for i in f)], colour)


def box(m, x0, y0, z0, x1, y1, z1, color):
    m.box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), color)


def ellipsoid(m, centre, size, color, segments=10, rings=6):
    first = len(m.vertices)
    m.sphere((0, 0, 0), 1, color, segments=segments, rings=rings)
    for i in range(first, len(m.vertices)):
        m.vertices[i] = tuple(centre[j] + v * size[j] for j, v in enumerate(m.vertices[i]))


def cone(m, cx, cy, z0, z1, r0, r1, color, sides=12):
    lo = [(cx + r0 * math.cos(TAU * i / sides), cy + r0 * math.sin(TAU * i / sides), z0) for i in range(sides)]
    hi = [(cx + r1 * math.cos(TAU * i / sides), cy + r1 * math.sin(TAU * i / sides), z1) for i in range(sides)]
    m.face(list(reversed(lo)), color)
    m.face(hi, color)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([lo[i], lo[j], hi[j], hi[i]], color)


def tower_crown(m, tx0, ty0, tx1, ty1, z0):
    """The gate tower's gilded crown, after the concept art: a broad eave sloping up from the tower's top with its four
    corners turned up, a short drum, a squat onion dome (14 segments, 7 rings, a lathe profile) and a slim spire with a
    ball. Elliptical in plan, to fit the tower's oblong top. Returns the lathe profile ((radius factor, height above the
    roof deck) per ring, the drum's two first) and the spire's top, for tests/test_monastery_tower_crown.py."""
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    hx, hy = (tx1 - tx0) / 2, (ty1 - ty0) / 2
    # the eave: an oblong skirt from 0.7 m beyond the walls up to the drum's footing, its corners lifted 0.35 m, with a
    # 0.3 m gilded fascia round its edge
    out = [(-hx - .7, -hy - .7), (hx + .7, -hy - .7), (hx + .7, hy + .7), (-hx - .7, hy + .7)]
    inn = [(-hx + .5, -hy + .5), (hx - .5, -hy + .5), (hx - .5, hy - .5), (-hx + .5, hy - .5)]
    lo = [(cx + u, cy + v, z0 + .35) for u, v in out]                 # the turned-up corners
    mid = []                                                             # the eave's edge between them, lower
    for i in range(4):
        a, b = out[i], out[(i + 1) % 4]
        mid.append((cx + (a[0] + b[0]) / 2, cy + (a[1] + b[1]) / 2, z0 + .05))
    up = [(cx + u, cy + v, z0 + .75) for u, v in inn]
    m.face([(cx + u, cy + v, z0 - .25) for u, v in reversed(out)], 'darkred')    # the eave's soffit, in shadow
    for i in range(4):                                                   # a gilded fascia: what the cameras below see
        j = (i + 1) % 4
        for p, q in ((lo[i], mid[i]), (mid[i], lo[j])):
            m.face([(p[0], p[1], z0 - .25), (q[0], q[1], z0 - .25), q, p], 'gold')
    for i in range(4):
        j = (i + 1) % 4
        m.face([lo[i], mid[i], up[i]], 'gold')
        m.face([mid[i], lo[j], up[j]], 'gold')
        m.face([mid[i], up[j], up[i]], 'gold')
    m.face(up, 'gold')                                                   # the roof deck under the drum
    # the drum and the dome: one lathe, elliptical in plan
    rx, ry = min(hx - 1.2, 3.0), min(hy - .45, 2.2)
    seg = 14
    prof = [(1.0, 0.0), (1.0, .45)]                                      # (radius factor, height above the deck): the drum
    rings = 7
    hd = 2.3                                                            # the dome's height
    for k in range(1, rings + 1):
        t = k / rings * math.pi / 2
        r = math.cos(t) * (1 + .3 * math.sin(2 * t))                   # a squat onion: swells past the drum, then closes
        prof.append((max(r, .06), .45 + hd * math.sin(t)))
    zd = z0 + .75
    loops = [[(cx + rx * f * math.cos(TAU * i / seg), cy + ry * f * math.sin(TAU * i / seg), zd + h) for i in range(seg)]
             for f, h in prof]
    for a, b in zip(loops, loops[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            m.face([a[i], a[j], b[j], b[i]], 'gold')
    m.face(loops[-1], 'gold')
    top = zd + prof[-1][1]
    cone(m, cx, cy, top, top + .6, .14, .04, 'gold', 8)                 # the spire: its tip stays inside the Still view
    ellipsoid(m, (cx, cy, top + .36), (.16, .16, .16), 'gold', 8, 5)      # its ball
    return prof, top + .6


def along_x(m, x0, x1, y, z, r0, r1, color, sides=10):
    """A tapering tube along x from radius r0 at x0 to r1 at x1."""
    lo = [(x0, y + r0 * math.cos(TAU * i / sides), z + r0 * math.sin(TAU * i / sides)) for i in range(sides)]
    hi = [(x1, y + r1 * math.cos(TAU * i / sides), z + r1 * math.sin(TAU * i / sides)) for i in range(sides)]
    m.face(hi, color)
    m.face(list(reversed(lo)), color)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([lo[j], lo[i], hi[i], hi[j]], color)


def quad_up(m, x0, y0, x1, y1, z, color):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], color)


# ---- layout 2 helpers ---------------------------------------------------------------------------------------------
def ear_clip(poly):
    """Triangles (index triples, counter-clockwise) covering a simple polygon."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside_tri(pt, a, b, c):
        return cross(a, b, pt) >= 0 and cross(b, c, pt) >= 0 and cross(c, a, pt) >= 0
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(inside_tri(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def prism(m, poly, z0, z1, top, side=None, bottom=False):
    """An upright prism over a simple polygon: its top (triangulated) and its walls, wound outward."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    ring = list(poly) if area > 0 else list(reversed(poly))
    for a, b, c in ear_clip(ring):
        m.face([(*ring[a], z1), (*ring[b], z1), (*ring[c], z1)], top)
        if bottom:
            m.face([(*ring[c], z0), (*ring[b], z0), (*ring[a], z0)], side or top)
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]
        m.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], side or top)


def obox(m, cx, cy, yaw, u0, v0, u1, v1, z0, z1, color, side=None):
    """A box in a frame turned yaw degrees about (cx, cy) (local u along its front, v toward its back)."""
    poly = [L.local_xy(cx, cy, yaw, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    prism(m, poly, z0, z1, color, side, bottom=True)


def faceted_rock_box(m, x0, y0, z0, x1, y1, z1, color, seed):
    """A closed crag with shared angular front vertices and an uneven outline."""
    width, height = x1 - x0, z1 - z0
    if width < 2 or height < 4:
        box(m, x0, y0, z0, x1, y1, z1, color)
        return
    nx, nz = max(1, min(12, math.ceil(width / 4))), max(2, min(8, math.ceil(height / 5)))
    rng = random.Random(seed)
    front = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + width * i / nx
            z = z0 + height * j / nz
            if 0 < j < nz:
                x += rng.uniform(-.16, .16)
                z += rng.uniform(-.20, .20)
                y = y0 - rng.uniform(.04, .27)
            else:
                y = y0
            row.append((x, y, z))
        front.append(row)
    for j in range(nz):
        for i in range(nx):
            a, b = front[j][i], front[j][i + 1]
            c, d = front[j + 1][i + 1], front[j + 1][i]
            m.face([a, b, c], color)
            m.face([a, c, d], color)
        zl, zh = z0 + height * j / nz, z0 + height * (j + 1) / nz
        l0, l1, r0, r1 = (x0, y1, zl), (x0, y1, zh), (x1, y1, zl), (x1, y1, zh)
        m.face([l0, front[j][0], front[j + 1][0], l1], color)
        m.face([front[j][-1], r0, r1, front[j + 1][-1]], color)
        m.face([r0, l0, l1, r1], color)
    m.face([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], color)
    m.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], color)


def faceted_terrace(m, poly, z0, z1, top, side, seed):
    """Keep the terrace top fixed while breaking its exposed sides into planes."""
    for a, b, c in ear_clip(poly):
        m.face([(*poly[a], z1), (*poly[b], z1), (*poly[c], z1)], top)
    rng = random.Random(seed)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        length = math.hypot(x1 - x0, y1 - y0)
        nx, nz = max(1, min(8, math.ceil(length / 4))), max(2, min(6, math.ceil((z1 - z0) / 6)))
        if length < 1e-8:
            continue
        ox, oy = (y1 - y0) / length, -(x1 - x0) / length
        rows = []
        for j in range(nz + 1):
            row = []
            z = z0 + (z1 - z0) * j / nz
            for i in range(nx + 1):
                u = i / nx
                displacement = rng.uniform(.02, .16) if 0 < i < nx and 0 < j < nz else 0
                row.append((x0 + u * (x1 - x0) + ox * displacement,
                            y0 + u * (y1 - y0) + oy * displacement, z))
            rows.append(row)
        for j in range(nz):
            for i in range(nx):
                a, b = rows[j][i:i+2]
                d, c = rows[j+1][i:i+2]
                m.face([a, b, c], side)
                m.face([a, c, d], side)


def _segment_gap(a, b, c, d):
    """Minimum distance between two 2-D segments, including crossings."""
    def cross(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if (max(min(a[0], b[0]), min(c[0], d[0])) <= min(max(a[0], b[0]), max(c[0], d[0])) and
        max(min(a[1], b[1]), min(c[1], d[1])) <= min(max(a[1], b[1]), max(c[1], d[1])) and
        cross(a, b, c) * cross(a, b, d) <= 0 and cross(c, d, a) * cross(c, d, b) <= 0):
        return 0.0
    return min(L.seg_dist(a, c, d), L.seg_dist(b, c, d), L.seg_dist(c, a, b), L.seg_dist(d, a, b))


def buried_terrace_face(points, band, margin=.25):
    """True only when another complete terrace covers this side face with a margin."""
    if max(p[2] for p in points) - min(p[2] for p in points) < 1e-7:
        return False  # preserve every top face
    xy = [p[:2] for p in points]
    for name, top, _, _ in L.BANDS:
        if name == band or top < max(p[2] for p in points) + margin:
            continue
        poly = L.BAND_POLY[name]
        if not all(L.pip(poly, *p) for p in xy):
            continue
        def cross(a, b, p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        # A simple polygon boundary entirely enclosed by the projected triangle
        # would not cross its edges; reject that rare case as well.
        def strictly_inside_triangle(p):
            sides = [cross(a, b, p) for a, b in zip(xy, xy[1:] + xy[:1])]
            return all(v > 1e-9 for v in sides) or all(v < -1e-9 for v in sides)
        if any(strictly_inside_triangle(p) for p in poly):
            continue
        if all(_segment_gap(a, b, c, d) > margin
               for a, b in zip(xy, xy[1:] + xy[:1])
               for c, d in zip(poly, poly[1:] + poly[:1])):
            return True
    return False


# ---- the mountain (layout 2) ----------------------------------------------------------------------------------------
def rock(t):
    r = t.mesh('Rock')
    for k, (x0, y0, x1, y1, z0, z1, color) in enumerate(L.PILLAR + L.VILLAGE_ROCK + L.FAR):
        faceted_rock_box(r, x0, y0, z0, x1, y1, z1, color, 4200 + k)
        if z1 - z0 > 14:                                    # a ledge low on the tall faces, out of every walker's way
            box(r, x0 + 2.0, y0 - .8, z0 + (z1 - z0) * .3, x0 + 5.5, y0 + .2, z0 + (z1 - z0) * .42, 'rockdark')
    s = t.mesh('Snowcaps')
    for x0, y0, x1, y1, z0, z1 in L.SNOWCAPS:
        box(s, x0, y0, z0, x1, y1, z1, 'snow')
    terr = t.mesh('Terraces')
    opt = t.mesh('TerracesOptimized', visibility=L.TERRACE_OPT_CELL)
    side = t.mesh('TerraceSides', visibility=L.TERRACE_SIDE_CELL)
    small_side = t.mesh('TerraceSidesSmall', visibility=L.TERRACE_SIDE_SMALL_CELL)
    for k, (name, z, front, back) in enumerate(L.BANDS):
        piece = Mesh('terrace-piece')
        faceted_terrace(piece, L.BAND_POLY[name], L.BASE, z, 'earth', 'stone' if k % 2 == 0 else 'wallshade', 4300 + k)
        for face, color in zip(piece.faces, piece.colors):
            points = [piece.vertices[i] for i in face]
            (terr if color == 'earth' else side).face(points, color)
            (opt if color == 'earth' else small_side).face(points, color)
    quad_up(r, *L.COURT[:2], *L.COURT[2:], L.COURT_Z + .01, 'court')
    c = L.DANCE_C
    ring = [(c[0] + 3.9 * math.cos(TAU * i / 24), c[1] + 3.9 * math.sin(TAU * i / 24), L.COURT_Z + .02) for i in range(24)]
    r.face(ring, 'stone')
    ring = [(c[0] + 3.5 * math.cos(TAU * i / 24), c[1] + 3.5 * math.sin(TAU * i / 24), L.COURT_Z + .03) for i in range(24)]
    r.face(ring, 'court')
    # dry-stone walls along the terrace edges, boulders and shrubs (fixed seeds in layout.py)
    walls = t.mesh('Walls')
    for cx, cy, z, length, hd in L.WALLS:
        obox(walls, cx, cy, hd, -length / 2, -.12, length / 2, .12, z, z + .5, 'stone')
    decor = t.mesh('Boulders')
    for decor_index, (kind, x, y, z, w_, d_, h_, hd) in enumerate(L.DECOR):
        if kind == 'boulder':
            # Irregular low-poly rock rather than a textured rectangular box.
            ellipsoid(decor, (x, y, z + h_ * .38), (w_ * .55, d_ * .5, h_ * .62),
                      'rockdark', 8, 4)
        else:
            # A low woody shrub with several distinct upright leafy sprays,
            # instead of three large, flower-textured balls.
            cone(decor, x, y, z - .02, z + h_ * .62, .045, .025, 'darkwood', 5)
            for dx, dy, scale in ((-.25, -.08, .70), (.22, -.12, .78),
                                  (-.12, .20, .85), (.18, .18, .67), (0., 0., 1.0)):
                ellipsoid(decor, (x + dx * w_, y + dy * d_, z + h_ * .52),
                          (w_ * .16 * scale, d_ * .18 * scale, h_ * .42 * scale), 'green', 6, 3)
            if decor_index % 3 == 0:
                for dx, dy in ((-.12, .2), (.18, .18), (0., 0.)):
                    ellipsoid(decor, (x + dx * w_, y + dy * d_, z + h_ * .86),
                              (.045, .045, .035), 'red', 5, 3)
    poles = t.mesh('FlagPoles')
    for x, y, z, hgt in L.FLAG_POLES:
        box(poles, x - .07, y - .07, z, x + .07, y + .07, z + hgt, 'darkwood')


def stair(t):
    m = t.mesh('Stair')
    # A winding line of individual, slightly uneven stone slabs follows the
    # terrain. The route and wheel positions use the very same centreline.
    path = L.STAIR_PATH
    slope = t.mesh('StairSlope')
    # Broken rock descends away from the exposed edge. Shared vertices keep
    # the facets connected; uneven offsets and heights break up the outline.
    for side in (-1, 1):
        bands = []
        for i, p in enumerate(path):
            nx, ny = L.stair_normal(i)
            row = []
            for k, offset in enumerate((.78, 1.12, 1.48, 1.85)):
                off = offset + (.0 if not k else .12 * math.sin(i*.71+k*2.3))
                x, y = p[0]+side*nx*off, p[1]+side*ny*off
                ground = L.top_z(x, y)
                bottom = min(p[2]-.12, ground if ground is not None else L.STAIR_BASE-.3)
                h = (1.0, .68, .31, 0.0)[k]
                z = bottom + (p[2]-.18-bottom)*h
                if 0 < k < 3:
                    z += .13 * math.sin(i*1.37+k*1.9)
                row.append((x, y, z))
            bands.append(row)
        for i in range(len(path)-1):
            for k in range(3):
                a, b, c, d = bands[i][k], bands[i+1][k], bands[i+1][k+1], bands[i][k+1]
                # Rock is visible from the mountainside as well as from the
                # valley, including beneath the overhanging stair treads.
                tris = ([a,b,c], [a,c,d]) if side < 0 else ([c,b,a], [d,c,a])
                for tri in tris:
                    slope.face(tri, 'rock')
                    slope.face(list(reversed(tri)), 'rock')
    for i, (a, b) in enumerate(zip(path, path[1:])):
        na, nb = L.stair_normal(i), L.stair_normal(i + 1)
        left_a = .82 + .16 * math.sin(i * 1.73)
        left_b = .82 + .16 * math.sin((i + 1) * 1.73)
        right_a = 1.25 + .05 * math.sin(i * 1.21)
        right_b = 1.25 + .05 * math.sin((i + 1) * 1.21)
        poly = [(a[0] - na[0]*left_a, a[1] - na[1]*left_a),
                (b[0] - nb[0]*left_b, b[1] - nb[1]*left_b),
                (b[0] + nb[0]*right_b, b[1] + nb[1]*right_b),
                (a[0] + na[0]*right_a, a[1] + na[1]*right_a)]
        top = b[2]
        # Two irregular stones per tread give the exposed edge and joints
        # some hand-laid variation while preserving a level walking surface.
        f0 = .48 + .16 * math.sin(i * 2.07)
        f1 = .48 + .16 * math.sin((i + 1) * 2.07)
        joint_a = tuple(poly[0][k]*(1-f0) + poly[3][k]*f0 for k in (0, 1))
        joint_b = tuple(poly[1][k]*(1-f1) + poly[2][k]*f1 for k in (0, 1))
        prism(m, [poly[0], poly[1], joint_b, joint_a], top - .18, top, 'rubble-step', 'wallshade')
        prism(m, [joint_a, joint_b, poly[2], poly[3]], top - .18, top, 'rubble-step', 'wallshade')
        # A low continuous retaining wall sits behind the recessed drums.
        # Its top rises with the slope, rather than stair-stepping into towers.
        pa = (a[0]+na[0]*1.40, a[1]+na[1]*1.40)
        pb = (b[0]+nb[0]*1.40, b[1]+nb[1]*1.40)
        qa = (a[0]+na[0]*1.60, a[1]+na[1]*1.60)
        qb = (b[0]+nb[0]*1.60, b[1]+nb[1]*1.60)
        m.face([(*pa, a[2]-.12), (*pb, b[2]-.12), (*pb, b[2]+1.57), (*pa, a[2]+1.57)], 'wallshade')
        m.face([(*qa, a[2]-.12), (*qa, a[2]+1.57), (*qb, b[2]+1.57), (*qb, b[2]-.12)], 'wallshade')
        m.face([(*pa, a[2]+1.57), (*pb, b[2]+1.57), (*qb, b[2]+1.57), (*qa, a[2]+1.57)], 'wallshade')
    # Small caps shelter the recessed drums; the downhill edge remains open.
    for x, y, z, fx, fy in L.stair_wheel_slots():
        tangent = (-fy, fx)
        for side in (-1, 1):
            cx, cy = x + tangent[0]*side*.29, y + tangent[1]*side*.29
            obox(m, cx, cy, math.degrees(math.atan2(tangent[1], tangent[0])),
                 -.035, -.22, .035, .22, z, z+1.6, 'stone')
        obox(m, x, y, math.degrees(math.atan2(tangent[1], tangent[0])),
             -.34, -.24, .34, .24, z+1.57, z+1.68, 'stone')
    # the village's own flights between terrace pieces
    for a, b, ln in L.LANE_SEGS:
        if not L.is_flight(a, b):
            continue
        top, bot = (a, b) if a[2] > b[2] else (b, a)
        n = max(1, round((top[2] - bot[2]) / L.STEP_RISE))
        rise = (top[2] - bot[2]) / n
        length = math.hypot(bot[0] - top[0], bot[1] - top[1])
        ux, uy = (bot[0] - top[0]) / length, (bot[1] - top[1]) / length
        nx, ny, hw = -uy, ux, .5
        tread = length / n
        for i in range(n - 1):
            s0, s1 = tread * i, tread * (i + 1)
            poly = [(top[0] + ux * s0 + nx * hw, top[1] + uy * s0 + ny * hw), (top[0] + ux * s1 + nx * hw, top[1] + uy * s1 + ny * hw),
                    (top[0] + ux * s1 - nx * hw, top[1] + uy * s1 - ny * hw), (top[0] + ux * s0 - nx * hw, top[1] + uy * s0 - ny * hw)]
            prism(m, poly, bot[2] - .02, top[2] - rise * (i + 1), 'rubble-step')


# ---- the village: 24 house sites on the terrace pieces --------------------------------------------------------------
def house_mesh(t, kind):
    """One house shape about its floor centre, its door on the local -y face (shared by every site of that shape):
    whitewashed walls, the dark-red band under the eaves, a flat roof, a dark doorway and dark windows by day."""
    w, d, h = L.HOUSE_TYPES[kind]
    byre = kind == 'byre'
    m = t.shared(f'house_{kind}')
    walls, roof = ('darkwood', 'wood') if byre else ('white', 'roofred')
    box(m, -w / 2, -d / 2, 0, w / 2, d / 2, h, walls)
    if not byre:
        box(m, -w / 2 - .02, -d / 2 - .02, h - .55, w / 2 + .02, d / 2 + .02, h - .1, 'darkred')
    box(m, -w / 2 - .3, -d / 2 - .3, h, w / 2 + .3, d / 2 + .3, h + .35, roof)
    dw, dh = (.7, 2.0) if byre else (.45, 1.9)
    m.face([(-dw, -d / 2 - .01, 0), (dw, -d / 2 - .01, 0), (dw, -d / 2 - .01, dh), (-dw, -d / 2 - .01, dh)], 'black')
    if not byre:
        for u0, u1, v, z0, z1 in window_quads(w, d, h):
            m.face(quad_on_wall(u0, u1, v, z0, z1, -.012 if v < 0 else .012, w, d), 'dark')
    return m


def window_quads(w, d, h):
    """(u0, u1, wall, z0, z1) of a house's windows: two on the front and the back, one on each end, and an upper row on
    the tall houses (wall -1 front, 1 back, -2 west end, 2 east end)."""
    wz = h * .55
    out = []
    for du in (-w * .3, w * .3):
        out += [(du - .25, du + .25, -1, wz, wz + .55), (du - .22, du + .22, 1, wz, wz + .5)]
        if h > 3.6:
            out.append((du - .25, du + .25, -1, h - 1.25, h - .75))
    out += [(-.22, .22, -2, wz, wz + .5), (-.22, .22, 2, wz, wz + .5)]
    return out


def quad_on_wall(u0, u1, wall, z0, z1, off, w, d):
    if abs(wall) == 1:
        y = wall * d / 2 + (off if wall > 0 else -abs(off))
        pts = [(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)]
        return pts if wall < 0 else list(reversed(pts))
    x = (wall / 2) * w / 2 + (abs(off) if wall > 0 else -abs(off))
    pts = [(x, u0, z0), (x, u1, z0), (x, u1, z1), (x, u0, z1)]
    return list(reversed(pts)) if wall < 0 else pts


def lit_mesh(t, kind):
    w, d, h = L.HOUSE_TYPES[kind]
    m = t.shared(f'lit_{kind}')
    for u0, u1, v, z0, z1 in window_quads(w, d, h):
        m.face(quad_on_wall(u0, u1, v, z0, z1, .03, w, d), 'glow')
    return m


def village(t):
    """Each house site is an actor (and its lit windows another), shown on its own only in the part-filled block of four;
    each whole block of four is one merged mesh (and its lit windows another), so 14 houses draw as 3 blocks and 2
    houses (timeline: the cells)."""
    shapes = {kind: (house_mesh(t, kind), lit_mesh(t, kind)) for kind in L.HOUSE_TYPES if kind != 'byre'}
    blocks = [(t.mesh(f'HouseBlock{b}', visibility=L.HOUSE_BLOCK_CELL0 + b),
               t.mesh(f'LitWindowsBlock{b}', visibility=L.LIT_BLOCK_CELL0 + b)) for b in range(L.HOUSES_MAX // L.HOUSE_BLOCK)]
    for k, (name, kind, cx, cy, yaw, w, d, h, z) in enumerate(L.HOUSES):
        hm, lm = shapes[kind]
        t.place(f'House{k}', hm, (cx, cy, z), L.HOUSE_CELL0 + k, yaw / 360)
        t.place(f'LitWindows{k}', lm, (cx, cy, z), L.LIT_CELL0 + k, yaw / 360)
        merged(blocks[k // L.HOUSE_BLOCK][0], hm, (cx, cy, z), yaw / 360)
        merged(blocks[k // L.HOUSE_BLOCK][1], lm, (cx, cy, z), yaw / 360)
    name, kind, cx, cy, yaw, w, d, h, z = L.BYRE
    t.place('Byre', house_mesh(t, 'byre'), (cx, cy, z), 1, yaw / 360)
    for i, k in enumerate(L.CHIMNEYS):
        x, y, top = L.chimney(k)
        m = t.mesh(f'Chimney{i}', (x, y, top - 1.15), L.HOUSE_CELL0 + k)       # with its house, on its own or in its block
        box(m, -.18, -.18, -.4, .18, .18, .7, 'stone')
        merged(blocks[k // L.HOUSE_BLOCK][0], m, (x, y, top - 1.15))


def chorten(t):
    cx, cy = L.CHORTEN
    z = L.COURT_Z
    m = t.mesh('Chorten')
    box(m, cx - 1.3, cy - 1.3, z, cx + 1.3, cy + 1.3, z + 1.0, 'white')
    box(m, cx - 1.0, cy - 1.0, z + 1.0, cx + 1.0, cy + 1.0, z + 1.6, 'white')
    prism(m, [(cx + .95 * math.cos(k * math.pi / 4 + math.pi / 8), cy + .95 * math.sin(k * math.pi / 4 + math.pi / 8)) for k in range(8)],
          z + 1.6, z + 3.0, 'white')
    box(m, cx - .45, cy - .45, z + 3.0, cx + .45, cy + .45, z + 3.5, 'gold')
    cone(m, cx, cy, z + 3.5, z + 5.6, .22, .08, 'gold', 8)
    box(m, cx - .5, cy - .5, z + 5.6, cx + .5, cy + .5, z + 5.75, 'gold')


def trade_road(t):
    """The gatehouse at the tunnel mouth, the far gate and tunnel, the stable's well and stalls (paths.py's portals)."""
    m = t.mesh('Gatehouse')
    gx0, gy0, gx1, gy1, gz0, gz1 = L.GATEHOUSE
    by = L.BRIDGE['y']
    box(m, gx0, gy0, gz0, gx1, gy1, gz1, 'white')
    box(m, gx0 - .3, gy0 - .3, gz1, gx1 + .35, gy1 + .3, gz1 + .45, 'roofred')
    box(m, gx0 - .1, gy0 - .1, gz1 + .45, gx1 + .1, gy1 + .1, gz1 + .7, 'gold')
    m.face([(gx1 + .01, by - 1.0, gz0), (gx1 + .01, by + 1.0, gz0), (gx1 + .01, by + 1.0, gz0 + 2.6), (gx1 + .01, by - 1.0, gz0 + 2.6)], 'black')
    fx0, fy0, fx1, fy1, fz0, fz1 = L.FAR_GATE
    box(m, fx0, fy0, fz0, fx1, fy0 + .55, fz1 - 1.2, 'white')
    box(m, fx0, fy1 - .55, fz0, fx1, fy1, fz1 - 1.2, 'white')
    box(m, fx0 - .2, fy0 - .2, fz1 - 1.2, fx1 + .2, fy1 + .2, fz1 - .6, 'darkred')
    box(m, fx0 - .4, fy0 - .4, fz1 - .6, fx1 + .4, fy1 + .4, fz1, 'gold')
    tx = L.FAR[0][0] - .01                                     # the far tunnel's mouth in the pinnacle's west face
    m.face([(tx, by + 1.0, 4.0), (tx, by - 1.0, 4.0), (tx, by - 1.0, 6.6), (tx, by + 1.0, 6.6)], 'black')
    wx0, wy0, wx1, wy1, wz0, wz1 = L.WELL
    quad_up(m, wx0, wy0, wx1, wy1, wz1 + .02, 'black')         # the stable well's opening in the floor
    for sx in (20.3, 21.7):                                    # stall partitions
        box(m, sx - .05, 7.6, wz1, sx + .05, 9.6, wz1 + 1.2, 'darkwood')
    hx, hy = L.HALL_WEST_DOOR                                  # the hall's west door
    m.face([(hx - 1.0, hy - .06, L.COURT_Z), (hx + 1.0, hy - .06, L.COURT_Z), (hx + 1.0, hy - .06, L.COURT_Z + 2.6),
            (hx - 1.0, hy - .06, L.COURT_Z + 2.6)], 'black')


TURNER_R = L.WHEEL_R + .022       # a turning drum's corner radius: its flat faces clear the resting drum's corners


def drum(m, r, z0, z1):
    """An eight-sided drum about the spindle, banded gold, red, gold, with a gold stripe on its -y face (to show it
    turning) laid 3 mm proud of that face, and its top (the bottom is never seen)."""
    sides = 8
    ring = lambda rad, z: [(rad * math.cos(TAU * (i + .5) / sides), rad * math.sin(TAU * (i + .5) / sides), z) for i in range(sides)]
    bands = [(z0, .62, 'gold'), (.62, 1.18, 'red'), (1.18, z1, 'gold')]
    for a, b, colour in bands:                                 # the drum's side, one ring of quads a band
        lo, hi = ring(r, a), ring(r, b)
        for i in range(sides):
            j = (i + 1) % sides
            m.face([lo[i], lo[j], hi[j], hi[i]], colour)
    m.face(ring(r, z1), 'gold')
    y = -r * math.cos(math.pi / sides) - .003
    m.face([(-.04, y, .66), (.04, y, .66), (.04, y, 1.14), (-.04, y, 1.14)], 'gold')


def turner_mesh(t):
    """The drum alone, a little wider (2 cm at its corners) so that turned to any angle it covers the resting drum of
    the wheel it is placed on; the director shows it only while that wheel turns."""
    m = t.shared('wheel_turner')
    drum(m, TURNER_R, .545, 1.255)
    return m


def wheel_mesh(t, roof=True):
    """One hand prayer wheel at rest: a red drum banded in gold with a gold stripe on a spindle under a little round
    roof, about 86 triangles. Every slot is merged into its chunk's static mesh; the movable wheels share this mesh."""
    m = t.shared('prayer_wheel' if roof else 'prayer_wheel_lower')
    sides, r = 8, L.WHEEL_R
    ring = lambda rad, z: [(rad * math.cos(TAU * (i + .5) / sides), rad * math.sin(TAU * (i + .5) / sides), z) for i in range(sides)]
    drum(m, r, .55, 1.25)
    for k in range(4):                                         # the spindle above and below it
        a0, a1 = TAU * k / 4, TAU * (k + 1) / 4
        for z0, z1 in ((0, .55), (1.25, 1.6)):
            m.face([(.035 * math.cos(a0), .035 * math.sin(a0), z0), (.035 * math.cos(a1), .035 * math.sin(a1), z0),
                    (.035 * math.cos(a1), .035 * math.sin(a1), z1), (.035 * math.cos(a0), .035 * math.sin(a0), z1)], 'darkwood')
    if roof:
        rim, apex = ring(.3, 1.6), (0, 0, 1.74)                # only the top drum carries a roof
        for i in range(sides):
            m.face([rim[i], rim[(i + 1) % sides], apex], 'roofred')
        m.face(list(reversed(rim)), 'darkwood')
    return m


def wheels(t):
    m = wheel_mesh(t)
    lower = wheel_mesh(t, roof=False)
    for c, (a, b) in enumerate(zip(L.WHEEL_CHUNKS, L.WHEEL_CHUNKS[1:])):
        g = t.mesh(f'PrayerWheels{c}', visibility=L.WHEEL_CHUNK_CELL0 + c)
        for x, y, z, fx, fy, run in L.WHEELS[a:b]:
            merged(g, lower if run.endswith(' lower') or run == L.STAIR_RUN else m, (x, y, z))
    for j in range(L.WHEEL_PARTS):
        t.place(f'WheelPart{j}', m, L.WHEELS[j][:3], L.WHEEL_PART_CELL0 + j, 0.0)
    tm = turner_mesh(t)
    for i in range(sum(L.WHEEL_TURNERS)):
        t.place(f'WheelTurn{i}', tm, L.WHEELS[i][:3], L.WHEEL_TURN_CELL0 + i, 0.0)


def monastery(t):
    m = t.mesh('Monastery')
    x0, y0, x1, y1 = L.HALL
    z = L.COURT_Z
    box(m, x0, y0, z, x1, y1, z + 3.0, 'white')
    box(m, x0 - .05, y0 - .05, z + 3.0, x1 + .05, y1 + .05, z + 5.0, 'darkred')
    box(m, x0 - .8, y0 - .8, z + 5.0, x1 + .8, y1 + .8, z + 5.7, 'gold')
    box(m, x0 + .8, y0 + .2, z + 5.7, x1 - .8, y1 - .2, z + 6.9, 'darkred')
    box(m, x0 + .2, y0 + .2, z + 6.9, x1 - .2, y1 - .2, z + 7.6, 'gold')
    # the doors' recess and pillars along the front
    for i in range(6):
        box(m, x0 + .6 + i * 2.5, y0 - .4, z, x0 + .9 + i * 2.5, y0, z + 3.0, 'darkwood')
    dx = L.DOOR[0]
    box(m, dx - L.DOOR_W, y0 - .05, z, dx + L.DOOR_W, y0, z + L.DOOR_H, 'black')                  # the dark doorway
    for name, (hx, hy, way) in L.DOOR_LEAVES.items():
        leaf = t.mesh(name, (hx, hy, z))
        box(leaf, 0, -.08, 0, way * L.DOOR_W, 0, L.DOOR_H, 'darkwood')
        box(leaf, way * .08, -.1, .15, way * (L.DOOR_W - .08), -.08, L.DOOR_H - .15, 'wood')
        ellipsoid(leaf, (way * (L.DOOR_W - .25), -.13, L.DOOR_H * .45), (.07, .05, .07), 'gold', 6, 4)
    tx0, ty0, tx1, ty1 = L.TOWER
    base = z + 7.6
    box(m, tx0, ty0, base, tx1, ty1, base + 9.6, 'darkred')
    tower_crown(m, tx0, ty0, tx1, ty1, base + 9.6)          # was two gold boxes and a ball; a dome as in the concept (Will)
    for sx in (x0 - .5, x1 + .5):
        for sy in (y0 - .4, y1 + .4):
            ellipsoid(m, (sx, sy, z + 6.2), (.3, .3, .5), 'gold', 8, 4)
    # the dial: a face on the tower, its numerals as discs
    d = L.DIAL
    dial = t.mesh('Dial')
    dial.disc_y(d['x'], d['z'], d['r'] + .2, d['y'] + .03, 'gold', 36)
    dial.disc_y(d['x'], d['z'], d['r'], d['y'] + .015, 'cream', 36)
    for i in range(12):
        a = TAU * i / 12
        r = d['r'] * .84
        s = .14 if i % 3 == 0 else .09
        dial.disc_y(d['x'] + r * math.sin(a), d['z'] + r * math.cos(a), s, d['y'], 'dark', 8)
    dial.disc_y(d['x'], d['z'], .11, d['y'] - .1, 'gold', 10)
    lit = t.mesh('DialLit', visibility=L.DIALLIT_CELL)                       # the face glows from dusk (self-lit)
    lit.disc_y(d['x'], d['z'], d['r'], d['y'] + .008, 'cream', 36)
    for name, length, width, dy in (('hour_hand', 1.1, .17, -.03), ('minute_hand', 1.6, .11, -.06)):
        h = t.mesh(name, (d['x'], d['y'], d['z']))
        h.box((-width / 2, dy - .03, -.2), (width / 2, dy, length), 'dark')
    # the yak stable
    sx0, sy0, sx1, sy1 = L.STABLE
    s = t.mesh('Stable')
    box(s, sx0, sy1 - .4, z, sx1, sy1, z + 3.0, 'wood')
    box(s, sx1 - .4, sy0, z, sx1, sy1, z + 3.0, 'wood')
    box(s, sx0, sy0, z, sx1, sy0 + .4, z + 3.0, 'wood')
    box(s, sx0, sy0 - .1, z + 3.0, sx1 + .3, sy1 + .3, z + 3.5, 'roofred')


def bridge(t):
    b = L.BRIDGE
    x0, x1, y, z, hw = b['x0'], b['x1'], b['y'], b['z'], b['half_w']
    cx = (x0 + x1) / 2
    m = t.mesh('Bridge', (cx, y, z))
    x0, x1 = x0 - cx, x1 - cx
    n = 24
    for i in range(n):
        a, e = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        u = (i + .5) / n
        sag = -4 * b['sag'] * u * (1 - u)
        box(m, a, -hw, sag, e - .04, hw, sag + .1, 'wood')
        for side in (-1, 1):
            box(m, a, side * hw - .03, sag + 1.0, e, side * hw + .03, sag + 1.06, 'darkwood')
    # End posts are anchored to the ledges.  Only the deck and ropes sway.
    posts = t.mesh('BridgePosts', (cx, y, z))
    for px in (x0, x1):
        for side in (-1, 1):
            box(posts, px - .14, side * hw - .14, 0, px + .14, side * hw + .14, 1.7, 'darkred')
    for px in (x0 + .20, x1 + .35):
        box(posts, px - .045, -hw - .045, 0, px + .045, -hw + .045, 4.65, 'darkwood')


def clouds(t):
    """The Cloud sea setting's two looks: translucent mist layers over an opaque floor (the rock runs down through them),
    or one opaque sea at the cloud top; and the drifting puffs."""
    def disc(m, z, r=75):
        m.face([(r * math.cos(TAU * (k + .5) / 20), r * math.sin(TAU * (k + .5) / 20), z) for k in range(20)], 'cloud')
    for i, (z, opacity) in enumerate(L.CLOUD_LAYERS):
        disc(t.mesh(f'CloudLayer{i}', visibility=L.CLOUD_TRANSLUCENT_CELL), z)
    disc(t.mesh('CloudFloor', visibility=L.CLOUD_TRANSLUCENT_CELL), L.CLOUD_FLOOR)
    disc(t.mesh('CloudSea', visibility=L.CLOUD_OPAQUE_CELL), L.CLOUD_Z)
    rng = random.Random(7)
    for i, (cx, cy, z, r) in enumerate(L.CLOUDS):
        m = t.mesh(f'Cloud{i}', (cx, cy, z))
        for _ in range(7):
            ox, oy = rng.uniform(-r * .6, r * .6), rng.uniform(-r * .4, r * .4)
            rr = r * rng.uniform(.25, .45)
            m.face([(ox + rr * math.cos(TAU * k / 12), oy + rr * .7 * math.sin(TAU * k / 12), 0) for k in range(12)], 'cloud')


# ---- the cast ---------------------------------------------------------------------------------------------------
def dancer(t, k):
    robes = ('robe',) * 6
    m = t.mesh(f'Dancer{k}', visibility=L.SOLO_CELL if k == 0 else L.DANCER_CELL)
    cone(m, 0, 0, 0, 1.1, .6, .2, robes[k % 6])
    cone(m, 0, 0, 0, .2, .62, .6, 'gold')
    cone(m, 0, 0, 1.1, 1.45, .22, .16, robes[(k + 1) % 6])
    box(m, -.95, -.05, 1.15, .95, .05, 1.28, robes[k % 6])           # sleeves, wide, so a spin reads
    box(m, -.95, -.05, 1.28, -.7, .05, 1.34, 'gold')
    box(m, .7, -.05, 1.28, .95, .05, 1.34, 'gold')
    ellipsoid(m, (0, 0, 1.62), (.2, .2, .22), 'skin', 8, 5)
    ellipsoid(m, (0, -.14, 1.62), (.17, .08, .2), ('orange', 'yakpale', 'horn', 'green', 'yellow', 'blue')[k % 6], 8, 5)   # a calm carved mask
    cone(m, 0, 0, 1.78, 2.05, .2, .06, 'robe', 8)


def drummer(t):
    m = t.mesh('Drummer', visibility=L.DRUM_CELL)
    cone(m, 0, 0, 0, 1.0, .5, .24, 'robe')
    ellipsoid(m, (0, 0, 1.3), (.2, .2, .22), 'skin', 8, 5)
    box(m, -.14, -.16, 1.5, .14, .16, 1.7, 'gold')
    m.cylinder_y(0, .9, .42, -.75, -.5, 'brass', 14)         # a big drum on a frame, in front
    m.cylinder_y(0, .9, .42, -.5, -.3, 'wood', 14)
    box(m, -.5, -.9, 0, -.4, -.6, .5, 'darkwood')
    box(m, .4, -.9, 0, .5, -.6, .5, 'darkwood')


def horn(t, name):
    base_x, base_y, base_z, d = L.HORNS[name]
    m = t.mesh(name, (base_x, base_y, base_z))
    along_x(m, 0, d * L.HORN_LEN * .92, 0, 0, .13, .2, 'brass')
    along_x(m, d * L.HORN_LEN * .92, d * L.HORN_LEN, 0, 0, .2, .52, 'gold')


def yak(t, name, scale=1.0, visibility=1, legs=True, detail=2, head_detail=None):
    """A yak about its ground-contact centre, facing -y; the head is a second model pivoting at the neck (yaks.py).
    `head_detail` 3 is for the stable yak, whose head the hour call's close shot fills the frame with."""
    rng = random.Random(sum(map(ord, name)))
    m = t.mesh(name, visibility=visibility, kind=yaks.UVMesh)
    yaks.build_body(m, scale, detail, rng, with_legs=legs)
    h = t.mesh(name + 'Head', (0, -.85 * scale, 1.15 * scale), visibility, kind=yaks.UVMesh)
    yaks.build_head(h, scale, head_detail or detail, rng, bell=(name == 'Yak0'))


def snow(t):
    rng = random.Random(41)
    for g in range(L.SNOW_GROUPS):
        m = t.mesh(f'SnowFlight{g:02}', visibility=L.SNOW_CELL0 + g)
        for _ in range(70):
            x, y, z = rng.uniform(-47, 58), rng.uniform(-30, 24), rng.uniform(0, 4.5)
            w = rng.uniform(.07, .12)
            m.face([(x - w, y, z), (x + w, y, z), (x, y, z + w * 1.6)], 'snowflake')
            m.face([(x, y - w, z), (x, y + w, z), (x, y, z + w * 1.6)], 'snowflake')



# ---- the second pass --------------------------------------------------------------------------------------------
def smoke(t):
    for i, k in enumerate(L.CHIMNEYS):
        m = t.mesh(f'Smoke{i}', L.chimney(k), L.SMOKE_CELLS[i])
        # Two crossing cards retain a soft plume from different viewpoints,
        # without hundreds of individually sorted translucent triangles.
        m.face([(-.8, 0, 0), (.8, 0, 0), (.8, 0, 2.2), (-.8, 0, 2.2)], 'cloud')
        m.face([(0, -.8, 0), (0, .8, 0), (0, .8, 2.2), (0, -.8, 2.2)], 'cloud')


def lamps(t):
    for g, points in enumerate(L.LAMPS):
        m = t.mesh(f'Lamps{g}', visibility=L.LAMP_CELL0 + g)
        for x, y, z in points:
            box(m, x - .09, y - .09, z, x + .09, y + .09, z + .26, 'glow')


def waterfall(t):
    f = L.FALL
    # Keep a continuous lip behind the falling streaks so their periodic
    # wrap cannot expose the cliff at the top of the cascade.
    lip = t.mesh('WaterfallLip')
    lip.face([(f['x'] - f['w']/2, f['y'] + .04, f['z0']),
              (f['x'] + f['w']/2, f['y'] + .04, f['z0']),
              (f['x'] + f['w']/2, f['y'] + .04, f['z0'] - 2.4),
              (f['x'] - f['w']/2, f['y'] + .04, f['z0'] - 2.4)], 'water')
    x0, x1 = f['x'] - f['w'] / 2, f['x'] + f['w'] / 2
    # The water spills over a rounded foam lip, so the top of the streaks and sheets is never a bare edge.
    ledge = t.mesh('WaterfallLedge')
    ledge.box((x0 - .12, f['y'] - .12, f['z0'] - .3), (x1 + .12, f['y'] + .04, f['z0'] + .06), 'foam')
    # One continuous translucent sheet under the streaks: the water reads as a single curtain, not separate streams.
    base = t.mesh('FallSheet0')
    base.face([(x0 - .05, f['y'] - .005, f['z0'] - .3), (x1 + .05, f['y'] - .005, f['z0'] - .3),
               (x1 + .05, f['y'] - .005, f['z1'] - .5), (x0 - .05, f['y'] - .005, f['z1'] - .5)], 'water')
    for optimized, ncol, half_width, cell in ((False, 7, .14, L.FALL_ORIGINAL_CELL),
                                               (True, 3, .31, L.FALL_SIMPLIFIED_CELL)):
        for g in range(L.FALL_GROUPS):
            m = t.mesh(f'FallFast{g}' if optimized else f'Fall{g}', visibility=cell)
            spacing, height = L.FALL_SPACING, 1.5
            layer_y = f['y'] - .01 * (g + 1) - .02
            for col in range(ncol):
                # Wider overlapping strips preserve the curtain across its width.
                x = x0 + f['w'] * (col + .5) / ncol + (g - 1) * .09
                z = f['z0']
                k = col % 3
                while z - height > f['z1'] - 2.4:
                    m.face([(x - half_width, layer_y, z), (x + half_width, layer_y, z),
                            (x + half_width, layer_y, z - height + k * .2),
                            (x - half_width, layer_y, z - height + k * .2)], 'foam' if col % 2 else 'water')
                    z -= spacing
    # A translucent sheet of foam bands falls in front of the streaks and softens them (Will: "add some alpha sheets on top").
    front = t.mesh('FallSheet1')
    z = f['z0']
    while z - 1.0 > f['z1'] - 2.0:
        front.face([(x0 - .03, f['y'] - .09, z), (x1 + .03, f['y'] - .09, z),
                    (x1 + .03, f['y'] - .09, z - 1.0), (x0 - .03, f['y'] - .09, z - 1.0)], 'foam')
        z -= L.FALL_SHEET_SPACING
    # The glassy brink: smooth water bending over the lip, opaque and unlit like the streaks, in front of every moving
    # layer for the top FALL_BRINK, so no layer's wrap shows there (Will, 2026-12-04: "the waterfall has a gap at the
    # top"). Its top hides inside the foam ledge; thin foam lines run down it and widen where it breaks into streaks.
    brink = t.mesh('WaterfallBrink')
    yb, zb = f['y'] - .11, f['z0'] - L.FALL_BRINK
    brink.face([(x0 - .06, yb, f['z0'] - .1), (x0 - .06, yb, zb), (x1 + .06, yb, zb), (x1 + .06, yb, f['z0'] - .1)], 'water')
    for k in range(6):
        cx = x0 + f['w'] * (k + .5) / 6
        brink.face([(cx - .02, yb - .005, f['z0'] - .3), (cx - .07, yb - .005, zb), (cx + .07, yb - .005, zb),
                    (cx + .02, yb - .005, f['z0'] - .3)], 'foam')
    # The overshot water wheel (Will, 2026-12-04: D1 = A): a timber flume takes water from the fall's east edge and
    # carries it over the wheel's top, pouring onto the buckets just past the top, on the far side, so that side
    # descends; the director turns it +b, the direction Will confirmed on cast1 with the flume in view.
    # The wheel stands on its trestle on the crag below.
    cx, cy, cz, r = L.WATERWHEEL
    wh = t.mesh('WaterWheel', (cx, cy, cz))
    seg, ri, depth = 16, r - .3, .45
    ring = lambda rr, k: (rr * math.sin(TAU * k / seg), rr * math.cos(TAU * k / seg))
    for k in range(seg):                                                 # the rim: a solid annulus 0.3 m deep, 0.45 m wide
        (ox0, oz0), (ox1, oz1) = ring(r, k), ring(r, k + 1)
        (ix0, iz0), (ix1, iz1) = ring(ri, k), ring(ri, k + 1)
        wh.face([(ox0, 0, oz0), (ox1, 0, oz1), (ox1, -depth, oz1), (ox0, -depth, oz0)], 'darkwood')      # outer face
        wh.face([(ix1, 0, iz1), (ix0, 0, iz0), (ix0, -depth, iz0), (ix1, -depth, iz1)], 'darkwood')      # inner face
        wh.face([(ox0, -depth, oz0), (ox1, -depth, oz1), (ix1, -depth, iz1), (ix0, -depth, iz0)], 'wood')  # front
        wh.face([(ix0, 0, iz0), (ix1, 0, iz1), (ox1, 0, oz1), (ox0, 0, oz0)], 'wood')                  # back
        a = TAU * (k + .5) / seg                                         # a bucket board, raked into the turn
        b0 = (ri * math.sin(a), ri * math.cos(a))
        b1 = ((r + .25) * math.sin(a + .22), (r + .25) * math.cos(a + .22))
        wh.face([(b0[0], -.02, b0[1]), (b1[0], -.02, b1[1]), (b1[0], -depth + .02, b1[1]), (b0[0], -depth + .02, b0[1])], 'wood')
    for k in range(8):                                                   # eight square spokes
        a = TAU * k / 8 + .2
        ux, uz, nx, nz = math.sin(a), math.cos(a), math.cos(a) * .06, -math.sin(a) * .06
        p0, p1 = (.15 * ux, .15 * uz), (ri * ux, ri * uz)
        y0, y1 = -.12, -.33
        for (sx, sz), (ya, yb) in (((nx, nz), (y0, y1)), ((-nx, -nz), (y1, y0))):
            wh.face([(p0[0] + sx, ya, p0[1] + sz), (p1[0] + sx, ya, p1[1] + sz), (p1[0] + sx, yb, p1[1] + sz), (p0[0] + sx, yb, p0[1] + sz)], 'darkwood')
        for y in (y0, y1):
            wh.face([(p0[0] + nx, y, p0[1] + nz), (p0[0] - nx, y, p0[1] - nz), (p1[0] - nx, y, p1[1] - nz), (p1[0] + nx, y, p1[1] + nz)], 'darkwood')
    box(wh, -.16, .05, -.16, .16, -.5, .16, 'gold')                      # the hub
    box(wh, -.07, .2, -.07, .07, -.62, .07, 'darkwood')                  # the axle through it
    # the trestle on the crag: two posts and a sill each side, the axle in their bearings (static: not on the wheel)
    tr = t.mesh('WheelTrestle', (cx, cy, cz))
    foot = L.WHEEL_FOOT - cz
    for y0 in (.25, -depth - .25):
        box(tr, -.5, y0 - .07, foot, -.36, y0 + .07, .12, 'darkwood')
        box(tr, .36, y0 - .07, foot, .5, y0 + .07, .12, 'darkwood')
        box(tr, -.6, y0 - .09, .1, .6, y0 + .09, .24, 'darkwood')           # the bearing beam under the axle
        box(tr, -.9, y0 - .1, foot, .9, y0 + .1, foot + .15, 'darkwood')     # the sill on the rock
    # the flume: a timber trough from the fall's east edge over the wheel's top, its water, and the pour from its lip
    fx0, fx1, fy, fz0, fz1 = L.FLUME
    hw, wall = .22, .18
    fl = t.mesh('WaterFlume')
    def trough(x, z):
        return [(x, fy - hw, z), (x, fy + hw, z), (x, fy + hw, z + wall), (x, fy - hw, z + wall)]
    a0, a1 = trough(fx0, fz0), trough(fx1, fz1)
    fl.face([a0[0], a1[0], a1[1], a0[1]][::-1], 'wood')                  # the floor (seen from below: faces down)
    fl.face([a0[0], a1[0], a1[1], a0[1]], 'wood')                        # and its top
    fl.face([a0[0], a0[3], a1[3], a1[0]], 'darkwood')                    # the front board
    fl.face([a0[1], a1[1], a1[2], a0[2]], 'darkwood')                    # the back board
    for k in range(4):                                                   # props under it down to the trestle and the crag
        x = fx0 + (fx1 - fx0) * (k + .5) / 4
        z = fz0 + (fz1 - fz0) * (k + .5) / 4
        if x > cx - .6:
            continue
        box(fl, x - .05, fy - .05, L.WHEEL_FOOT, x + .05, fy + .05, z, 'darkwood')
    fw = t.mesh('FallFlume')                                             # the water in it and its pour: the streaks' material
    fw.face([(fx0, fy - hw + .03, fz0 + .1), (fx1, fy - hw + .03, fz1 + .1), (fx1, fy + hw - .03, fz1 + .1), (fx0, fy + hw - .03, fz0 + .1)], 'water')
    fw.face([(fx0, fy + hw - .03, fz0 + .1), (fx1, fy + hw - .03, fz1 + .1), (fx1, fy - hw + .03, fz1 + .1), (fx0, fy - hw + .03, fz0 + .1)], 'water')
    px = fx1 + .05
    fw.face([(px, fy - hw + .03, fz1 + .12), (px + .18, fy - hw + .03, fz1 - .45), (px + .18, fy + hw - .03, fz1 - .45), (px, fy + hw - .03, fz1 + .12)], 'foam')
    fw.face([(px, fy + hw - .03, fz1 + .12), (px + .18, fy + hw - .03, fz1 - .45), (px + .18, fy - hw + .03, fz1 - .45), (px, fy - hw + .03, fz1 + .12)], 'foam')
    spray = t.mesh('Spray', (f['x'], f['y'] - .2, f['z1'] + .3), 1)
    for j in range(4):
        ellipsoid(spray, (.35 * math.cos(TAU * j / 4), 0, .15 * j), (.7, .5, .45), 'cloud', 8, 5)


def plume(t):
    px, py, pz = L.PLUME
    for i in range(2):
        m = t.mesh(f'Plume{i}', (px, py, pz), 1)
        for j in range(2):
            ellipsoid(m, (1.1 * j, 0, .3 * j), (1.2, .8, .5), 'cloud', 8, 5)


def walker_yak(t, name, scale=1.0, load=False, visibility=1, detail=2):
    """A yak that walks as one piece, head included (the head lowered a little, as it plods)."""
    rng = random.Random(sum(map(ord, name)))
    m = t.mesh(name, visibility=visibility, kind=yaks.UVMesh)
    yaks.build_body(m, scale, detail, rng, load_on=load, head_at=(0, -.85, 1.0), bell=load and name == 'CaravanYak0')


def person(t, name, hat='roofred', basket=False, visibility=1):
    m = t.mesh(name, visibility=visibility)
    cone(m, 0, 0, L.PERSON_HEM, 1.0, .3, .18, 'plum' if hat == 'roofred' else 'blue')
    ellipsoid(m, (0, 0, 1.2), (.15, .15, .17), 'skin', 8, 5)
    cone(m, 0, 0, 1.3, 1.5, .24, .05, hat, 8)
    if basket:
        box(m, -.2, .12, .5, .2, .38, 1.05, 'wood')
        box(m, -.2, .12, 1.05, .2, .38, 1.1, 'gold')
    else:
        box(m, .16, -.08, 0, .2, -.04, 1.5, 'darkwood')              # a herder's staff


def vulture(t, i):
    m = t.mesh(f'Vulture{i}', visibility=L.VULTURE_CELL)
    ellipsoid(m, (0, 0, 0), (.14, .45, .12), 'vulture', 8, 5)
    ellipsoid(m, (0, -.5, .05), (.07, .1, .07), 'skin', 6, 4)
    for sx in (-1, 1):
        m.face([(sx * .1, -.2, 0), (sx * 1.35, -.3, .1), (sx * 1.3, .3, .06), (sx * .1, .35, 0)], 'vulture')
        m.face([(sx * .1, -.2, 0), (sx * .1, .35, 0), (sx * 1.3, .3, .06), (sx * 1.35, -.3, .1)], 'vulture')
    m.face([(-.12, .4, 0), (.12, .4, 0), (.05, .85, 0), (-.05, .85, 0)], 'vulture')



YAK_LEGS = (('FL', -.3, -.55), ('FR', .3, -.55), ('RL', -.3, .6), ('RR', .3, .6))


def yak_legs(t, name, scale, visibility, detail=2):
    """A walking yak's four legs, each its own model pivoting about its hip (pitched and lifted by the director)."""
    rng = random.Random(sum(map(ord, name)) + 7)
    for tag, sx, sy in YAK_LEGS:
        m = t.mesh(f'{name}Legs{tag}', (sx * scale, sy * scale, L.YAK_HIP * scale), visibility, kind=yaks.UVMesh)
        yaks.build_single_leg(m, scale, sx, sy, detail, rng)


def person_legs(t, name, visibility):
    for tag, sx in (('L', -.09), ('R', .09)):
        m = t.mesh(f'{name}Leg{tag}', (sx, 0, L.PERSON_HEM + .03), visibility)
        m.column_z(0, 0, -L.PERSON_HEM - .03, 0, .06, 'darkwood', 6)
        box(m, -.07, -.14, -L.PERSON_HEM - .03, .07, .06, -L.PERSON_HEM + .04, 'darkwood')      # a boot


def cymbalist(t):
    m = t.mesh('Cymbalist', visibility=L.DRUM_CELL)
    cone(m, 0, 0, 0, 1.0, .5, .24, 'robe')
    ellipsoid(m, (0, 0, 1.3), (.2, .2, .22), 'skin', 8, 5)
    box(m, -.14, -.16, 1.5, .14, .16, 1.7, 'gold')
    for tag in 'LR':
        c = t.mesh(f'Cymbal{tag}', visibility=L.DRUM_CELL)
        along_x(c, -.02, .02, 0, 0, .3, .3, 'brass', 14)
        along_x(c, .02, .05, 0, 0, .06, .06, 'gold', 8)


def millwheel(t):
    """A prayer drum on the water wheel's own axle, so the wheel turns it."""
    cx, cy, cz, r = L.WATERWHEEL
    m = t.mesh('MillWheel', (cx, cy - 1.0, cz))
    m.cylinder_y(0, 0, .5, -.28, .28, 'red', 12)
    m.cylinder_y(0, 0, .53, -.32, -.28, 'gold', 12)
    m.cylinder_y(0, 0, .53, .28, .32, 'gold', 12)
    for i in range(6):
        a = TAU * i / 6
        box(m, .5 * math.sin(a) - .07, -.2, .5 * math.cos(a) - .07, .56 * math.sin(a) + .07, .2, .56 * math.cos(a) + .07, 'gold')
    box(m, -.1, 0, -.1, .1, .95, .1, 'gold')


def build():
    t = Town()
    rock(t)
    stair(t)
    village(t)
    monastery(t)
    chorten(t)
    trade_road(t)
    bridge(t)
    clouds(t)
    wheels(t)
    for k in range(L.DANCERS):
        dancer(t, k)
    drummer(t)
    cymbalist(t)
    millwheel(t)
    for name in L.HORNS:
        horn(t, name)
    yak(t, 'Yak0', 1.3, legs=False, head_detail=3)
    yak_legs(t, 'Yak0', 1.3, 1)
    for i, (_, _, _, _, s) in enumerate(L.HERD):
        yak(t, f'HerdYak{i}', s, detail=1)
    snow(t)
    smoke(t)
    lamps(t)
    waterfall(t)
    plume(t)
    for i in range(L.CARAVAN_YAKS):
        walker_yak(t, f'CaravanYak{i}', 1.0 - .05 * i, load=True, visibility=L.CARAVAN_CELLS[i])
        yak_legs(t, f'CaravanYak{i}', 1.0 - .05 * i, L.CARAVAN_CELLS[i])
    person(t, 'Herder', 'blue', visibility=L.CARAVAN_CELLS[3])
    person_legs(t, 'Herder', L.CARAVAN_CELLS[3])
    walker_yak(t, 'PackYak', .9, load=True, visibility=L.PACK_CELL)
    yak_legs(t, 'PackYak', .9, L.PACK_CELL)
    for i in range(L.VILLAGERS):
        person(t, f'Villager{i}', ('roofred', 'blue')[i % 2], basket=True, visibility=L.VILLAGER_CELL0 + i)
        person_legs(t, f'Villager{i}', L.VILLAGER_CELL0 + i)
    for i in range(len(L.VULTURES)):
        vulture(t, i)
    return t


if __name__ == '__main__':
    t = build()
    tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in t.models.values())
    print(len(t.models), 'models', tris, 'triangles')
