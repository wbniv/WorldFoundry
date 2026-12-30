"""The tourbillon's clockwork as plain Python: what hangs from what, the geometry and the rotations.

Plan docs/plans/2026-12-24-tourbillon-ring-joints.md. generate.py turns these meshes into actors, and
tests/test_tourbillon_joints.py measures the same meshes, so no Blender is needed here.

Every part pivots on the one outside it, by a pin in a bearing at both ends of its axis:

    arms --(X, 60 s)--> outer --(Z, 120 s)--> middle --(X, 180 s)--> inner --(Y, swing)--> balance

The middle one of the seven small wheels is fixed to the balance and swings with it. The six round it sit on arms from
the inner ring and rock the other way, each by its own number of teeth.

A ring's mesh is authored round the clockwork's centre, in the pose where every angle is zero: the outer
and middle rings in x-z (facing the camera), the inner ring flat in x-y, the balance wheel in x-z.

The surfaces carry painted textures (textures.py; plan docs/plans/2026-12-24-tourbillon-textures.md). A face's
colour key is either a flat colour or a texture's name, and a textured face has its own corner coordinates in the
texture: (u, v) from 0 to 1, v down from the top row. The slots in the bands and the gaps in the wheels are holes
in the textures, not geometry.
"""
from __future__ import annotations

import math

import clock_mesh
from clock_mesh import face_normal

CENTRE = (0.0, 0.0, 4.15)
R_OUTER, R_MIDDLE, R_INNER, R_BALANCE = 3.0, 2.25, 1.55, .95
RAIL, TUBE = .13, .035          # a ring's bearings sit RAIL inside its radius
HALF, THICK = RAIL + TUBE, .05  # a ring is a flat band: HALF each side of its radius, THICK each side of its plane
ARM_X = 3.45                    # where the arms' bearings are
BEAD_R = .20
SWING = .07                     # the balance's swing, in revolutions, once every 2 s
PLATE_Y = .34                   # the bar behind the balance that carries the small wheels
DIAL_POS = (0.0, -3.02, 1.25)
TOP = (3.9, 3.0)                # half the base's top, which the plate texture covers
ARM_LENGTH = 3.62

# Each moving joint: child, parent, the axis in the zero pose, and the radius of its two bearings.
JOINTS = (
    ('OuterCage', 'Pedestal', (1, 0, 0), ARM_X),
    ('MiddleCage', 'OuterCage', (0, 0, 1), R_OUTER - RAIL),
    ('InnerCage', 'MiddleCage', (1, 0, 0), R_MIDDLE - RAIL),
    ('Balance', 'InnerCage', (0, 1, 0), R_INNER - RAIL),
)
# The small wheels close behind the balance: one fixed on the balance's own axle and six round it, all in one plane, their
# teeth in the middle one's gaps, however far the balance has swung. The balance's jewel reaches .09 back. Teeth of one size mesh, so a wheel's radius follows from how many its picture has.
TRAIN_Y, MODULE = .17, .0165
TEETH = {'geara': 24, 'gearb': 20, 'gearc': 16, 'geard': 14}     # as textures.py paints them
TIP, ROOT = .98, .84                                             # of a wheel's radius, in its picture
HUB = 'geara'
AROUND = ('gearb', 'gearc', 'geard', 'gearc', 'geard', 'gearc')  # every 60 degrees from +x: steel, brass, steel...
EDGE = {'geara': 'brass', 'gearb': 'steel', 'gearc': 'brass', 'geard': 'steel'}   # what a wheel's rim is made of


def train():
    """(x, z, radius, turn, texture) of each small wheel; `turn` is how far its picture is turned, in radians."""
    hub = MODULE * TEETH[HUB]
    wheels = [(0.0, 0.0, hub, 0.0, HUB)]
    for n, key in enumerate(AROUND):
        a, r = math.tau * n / len(AROUND), MODULE * TEETH[key]
        reach = max(TIP * hub + ROOT * r, TIP * r + ROOT * hub) + .012      # tips clear of the other's roots all through the swing
        # The middle wheel has a gap at every sixth of a turn, so this one needs a tooth pointing back at it.
        wheels.append((reach * math.cos(a), reach * math.sin(a), r, a + math.pi - math.pi / TEETH[key], key))
    return wheels


GEARS = tuple(f'Gear{n}' for n in range(1, len(AROUND) + 1))     # the six, each an actor of its own that turns about its middle
RATIO = {key: -TEETH[HUB] / n for key, n in TEETH.items() if key != HUB}    # turns of a wheel for one of the middle wheel's


def gear_offset(n):
    """Where the n-th of the six (from 0) sits on the inner ring, from the rings' centre, in the zero pose."""
    x, z, *_ = train()[1 + n]
    return x, TRAIN_Y, z


# --- Rotations, in revolutions: the engine builds an actor's matrix as Rz(c) . Ry(b) . Rx(a) -----------------------

def _cs(turns):
    return math.cos(math.tau * turns), math.sin(math.tau * turns)


def rx(t):
    c, s = _cs(t)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def ry(t):
    c, s = _cs(t)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def rz(t):
    c, s = _cs(t)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def apply(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def euler(m):
    """(a, b, c) in revolutions with Rz(c) . Ry(b) . Rx(a) == m. Not for |b| = a quarter turn, never reached here."""
    return (math.atan2(m[2][1], m[2][2]) / math.tau, math.asin(max(-1.0, min(1.0, -m[2][0]))) / math.tau,
            math.atan2(m[1][0], m[0][0]) / math.tau)


def pose(t, second):
    """Each ring's rotation matrix. t: seconds into the six-minute cycle; second: the wall clock's second."""
    swing = SWING * math.sin(math.tau * second / 2)
    outer = rx(t / 60)
    middle = mul(outer, rz(t / 120))
    inner = mul(middle, rx(t / 180))
    return {'OuterCage': outer, 'MiddleCage': middle, 'InnerCage': inner, 'Balance': mul(inner, ry(swing)),
            **{name: mul(inner, ry(RATIO[key] * swing)) for name, key in zip(GEARS, AROUND)}}


def gear_position(t, n):
    """The middle of the n-th of the six wheels in the level: carried round by the inner ring."""
    return tuple(p + c for p, c in zip(apply(pose(t, 0)['InnerCage'], gear_offset(n)), CENTRE))


def bead_position(t):
    """The seconds bead: fixed at the top of the outer ring."""
    x, y, z = apply(rx(t / 60), (0, 0, R_OUTER))
    return (x + CENTRE[0], y + CENTRE[1], z + CENTRE[2])


# --- Geometry ------------------------------------------------------------------------------------------------------

class Mesh(clock_mesh.Mesh):
    """The clocks' mesh, plus where each face's corners are in its texture (None on a face of one flat colour)."""

    def __init__(self, name):
        super().__init__(name)
        self.uvs = []

    def face(self, points, color, uv=None):
        super().face(points, color)
        self.uvs.append(None if uv is None else [tuple(p) for p in uv])

    def facing(self, points, color, uv, out):
        """A face wound so that its lit side looks along `out`."""
        if sum(a * b for a, b in zip(face_normal(points), out)) < 0:
            points, uv = points[::-1], (uv[::-1] if uv else uv)
        self.face(points, color, uv)


def _edge_uv(material, n):
    """A patch of the plain brass for a wall's n-th quad; other wall materials are flat colours."""
    if material != 'brass':
        return None
    u0, u1 = (n % 4) / 4, (n % 4 + 1) / 4
    return [(u0, .3), (u0, .7), (u1, .7), (u1, .3)]


def band(mesh, r, plane, material, edge, segments=48, tiles=8):
    """A ring: a flat band with the tile `tiles` times round it. A tile's ends, where its jewel is painted, land on
    the multiples of 45 degrees, so every pivot meets a jewel."""
    per = segments // tiles
    axis = (0, 1, 0) if plane == 'xz' else (0, 0, 1)

    def pt(rad, a, depth):
        x, y = rad * math.cos(a), rad * math.sin(a)
        return (x, depth, y) if plane == 'xz' else (x, y, depth)
    for i in range(segments):
        a0, a1 = math.tau * i / segments, math.tau * (i + 1) / segments
        u0, u1 = (i % per) / per, (i % per + 1) / per
        for side in (-1, 1):
            quad = [pt(r - HALF, a0, side * THICK), pt(r + HALF, a0, side * THICK),
                    pt(r + HALF, a1, side * THICK), pt(r - HALF, a1, side * THICK)]
            mesh.facing(quad, material, [(u0, 0), (u0, 1), (u1, 1), (u1, 0)], tuple(side * v for v in axis))
        out = pt(1, (a0 + a1) / 2, 0)
        for rad, sign in ((r + HALF, 1), (r - HALF, -1)):
            quad = [pt(rad, a0, -THICK), pt(rad, a0, THICK), pt(rad, a1, THICK), pt(rad, a1, -THICK)]
            mesh.facing(quad, edge, _edge_uv(edge, i), tuple(sign * v for v in out))


def _circle(centre, r, axis, a):
    k = 'xyz'.index(axis)
    i, j = ((1, 2), (0, 2), (0, 1))[k]
    p = list(centre)
    p[i] += r * math.cos(a)
    p[j] += r * math.sin(a)
    return tuple(p)


def disc(mesh, centre, r, axis, material, out, sides=16, turn=0.0):
    """A polygon with a whole round texture on it, turned by `turn` radians: the texture's edge is the circle through
    the corners."""
    angles = [math.tau * n / sides for n in range(sides)]
    mesh.facing([_circle(centre, r, axis, a) for a in angles], material,
                [(.5 + .5 * math.cos(a - turn), .5 - .5 * math.sin(a - turn)) for a in angles], out)


def tube(mesh, centre, r, axis, length, material, sides=16):
    """The wall of a cylinder, without its ends."""
    k = 'xyz'.index(axis)
    for n in range(sides):
        a0, a1 = math.tau * n / sides, math.tau * (n + 1) / sides
        quad = []
        for a, end in ((a0, -1), (a0, 1), (a1, 1), (a1, -1)):
            p = list(_circle(centre, r, axis, a))
            p[k] += end * length / 2
            quad.append(tuple(p))
        out = _circle((0, 0, 0), 1, axis, (a0 + a1) / 2)
        mesh.facing(quad, material, _edge_uv(material, n), out)


def wheel(mesh, centre, r, axis, material, thick, sides=16, turn=0.0, faces=(-1, 1)):
    """A toothed wheel: its two painted faces and the wall between them at the root of the teeth."""
    k = 'xyz'.index(axis)
    for side in faces:
        c, out = list(centre), [0, 0, 0]
        c[k] += side * thick / 2
        out[k] = side
        disc(mesh, tuple(c), r, axis, material, tuple(out), sides, turn)
    tube(mesh, centre, r * .84, axis, thick, EDGE[material], sides)


def rod(mesh, p0, p1, r, colour, sides=10):
    """A closed cylinder between two points: a pin, a staff or an arbor."""
    axis = [b - a for a, b in zip(p0, p1)]
    length = math.sqrt(sum(v * v for v in axis))
    w = [v / length for v in axis]
    u = (-w[1], w[0], 0.0) if abs(w[2]) < .9 else (0.0, -w[2], w[1])
    norm = math.sqrt(sum(v * v for v in u))
    u = [v / norm for v in u]
    v = (w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0])
    ends = [[tuple(p[k] + r * (math.cos(math.tau * i / sides) * u[k] + math.sin(math.tau * i / sides) * v[k]) for k in range(3))
             for i in range(sides)] for p in (p0, p1)]
    mesh.face(ends[0][::-1], colour)
    mesh.face(ends[1], colour)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([ends[0][i], ends[0][j], ends[1][j], ends[1][i]], colour)


def octagon(half_x, half_y, cut):
    """A rectangle with its corners cut, counter-clockwise seen from above."""
    return [(-half_x + cut, -half_y), (half_x - cut, -half_y), (half_x, -half_y + cut), (half_x, half_y - cut),
            (half_x - cut, half_y), (-half_x + cut, half_y), (-half_x, half_y - cut), (-half_x, -half_y + cut)]


def walls(mesh, outline, z0, z1, material, tile):
    """Upright walls round an outline, cut into pieces about `tile` long so that each shows one tile."""
    for (px, py), (qx, qy) in zip(outline, outline[1:] + outline[:1]):
        length = math.hypot(qx - px, qy - py)
        count = max(1, round(length / tile))
        w = min(1.0, length / count / tile)
        for k in range(count):
            a = (px + (qx - px) * k / count, py + (qy - py) * k / count)
            b = (px + (qx - px) * (k + 1) / count, py + (qy - py) * (k + 1) / count)
            mesh.facing([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], material, [(0, 1), (w, 1), (w, 0), (0, 0)],
                        (qy - py, px - qx, 0))


def ribbon(mesh, points, width, depth):
    """An arm: a strip along the points in x-z, `width` across and `depth` each way in y. Its two faces carry the
    arm texture, top row at the last point."""
    n = len(points)
    sides = []
    for i, (x, z) in enumerate(points):
        ax, az = points[max(i - 1, 0)]
        bx, bz = points[min(i + 1, n - 1)]
        length = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / length * width / 2, (bx - ax) / length * width / 2
        sides.append(((x - nx, z - nz), (x + nx, z + nz)))
    for i in range(n - 1):
        v0, v1 = 1 - i / (n - 1), 1 - (i + 1) / (n - 1)
        (l0, r0), (l1, r1) = sides[i], sides[i + 1]
        for y in (-depth, depth):
            mesh.facing([(l0[0], y, l0[1]), (r0[0], y, r0[1]), (r1[0], y, r1[1]), (l1[0], y, l1[1])], 'armface',
                        [(0, v0), (1, v0), (1, v1), (0, v1)], (0, y, 0))
        for (p0, p1), sign in (((l0, l1), -1), ((r0, r1), 1)):
            mesh.facing([(p0[0], -depth, p0[1]), (p0[0], depth, p0[1]), (p1[0], depth, p1[1]), (p1[0], -depth, p1[1])],
                        'brass', [(0, .3), (1, .3), (1, .7), (0, .7)], (sign * (r0[0] - l0[0]), 0, sign * (r0[1] - l0[1])))


def _bearings(mesh, axis, radius, size, colour):
    for side in (-1, 1):
        mesh.sphere(tuple(side * radius * v for v in axis), size, colour, segments=12, rings=6)


def _pins(name, axis, start, end, r, colour):
    """The child's two pins (or, with start = 0, one staff right through)."""
    mesh = Mesh(name)
    if not start:
        rod(mesh, tuple(-end * v for v in axis), tuple(end * v for v in axis), r, colour)
    else:
        for side in (-1, 1):
            rod(mesh, tuple(side * start * v for v in axis), tuple(side * end * v for v in axis), r, colour)
    return mesh


def pedestal():
    base = Mesh('pedestal')
    body = octagon(*TOP, .35)
    walls(base, body, 0, .63, 'leather', 1.3)
    trim = octagon(TOP[0] + .04, TOP[1] + .04, .37)                 # a brass belt, a little proud of the leather
    walls(base, trim, .40, .50, 'brass', 1.0)
    for z in (.40, .50):
        base.facing([(x, y, z) for x, y in trim], 'brass', [((x + 4) / 8, (y + 3.1) / 6.2) for x, y in trim], (0, 0, z - .45))
    base.facing([(x, y, .63) for x, y in body], 'plate',
                [((x + TOP[0]) / (2 * TOP[0]), (TOP[1] - y) / (2 * TOP[1])) for x, y in body], (0, 0, 1))
    for side in (-1, 1):
        # A curved arm from the pedestal up to the outer ring's side bearing, and the round cover over the bearing.
        ribbon(base, [(side * (ARM_X + u * (1 - u)), .57 + (CENTRE[2] - .57) * u) for u in (i / 12 for i in range(13))], .25, .13)
        cover = (side * (ARM_X + .01), 0, CENTRE[2])
        tube(base, cover, .36, 'x', .32, 'brass')
        for end in (-.16, .16):
            disc(base, (cover[0] + end, 0, CENTRE[2]), .36, 'x', 'bearcap', (end, 0, 0))
        base.sphere((side * ARM_X, 0, CENTRE[2]), .17, 'goldlight', segments=12, rings=6)   # the ball the pin runs in
    # Air between the wheels, and under them: two faces in one plane flicker as the camera moves. No undersides: the
    # camera is always above, and through the gaps they showed as a second row of teeth.
    for r, z, material in ((1.25, .67, 'geara'), (.86, .74, 'gearb'), (.51, .81, 'geara')):
        wheel(base, (0, 0, z), r, 'z', material, .05, sides=24, faces=(1,))
    base.sphere((0, 0, .70), .12, 'goldshade', segments=12, rings=6)   # the hub the three wheels share
    rod(base, (0, 0, .57), (0, 0, .85), .06, 'steel')
    return base


def night_lamps():
    mesh = Mesh('night_lamps')
    for side in (-1, 1):
        mesh.sphere((side * (ARM_X + .01), 0, CENTRE[2] + .45), .11, 'night_glow', segments=12, rings=6)
    return mesh


def balance():
    mesh = Mesh('balance')
    for side in (-1, 1):
        disc(mesh, (0, side * .03, 0), R_BALANCE / .955, 'y', 'balwheel', (0, side, 0), sides=24)
    tube(mesh, (0, 0, 0), R_BALANCE, 'y', .06, 'brass', 24)
    mesh.sphere((0, 0, 0), .09, 'ruby', segments=12, rings=6)
    rod(mesh, (0, 0, 0), (0, TRAIN_Y, 0), .055, 'steel', sides=12)       # the collar that carries the middle small wheel
    _, _, r, turn, material = train()[0]
    wheel(mesh, (0, TRAIN_Y, 0), r, 'y', material, .05, turn=turn)
    return mesh


def gear(n):
    """The n-th of the six wheels round the middle one, about its own middle."""
    _, _, r, turn, material = train()[1 + n]
    mesh = Mesh(GEARS[n])
    wheel(mesh, (0, 0, 0), r, 'y', material, .05, turn=turn)
    return mesh


def movement():
    """The bar behind the balance, and the arms and axles of the six small wheels. Turns with the inner ring."""
    mesh = Mesh('movement')
    reach = math.sqrt((R_INNER - RAIL) ** 2 - PLATE_Y ** 2)   # a chord that ends inside the inner ring's band
    mesh.box((-reach, PLATE_Y - .03, -.045), (reach, PLATE_Y + .03, .045), 'brass')
    rod(mesh, (0, PLATE_Y - .045, 0), (0, PLATE_Y + .045, 0), .11, 'steel', sides=16)      # the boss the arms leave from
    for x, z, *_ in train()[1:]:
        d = math.hypot(x, z)
        if abs(z) > .05:             # the wheels on the bar itself need no arm
            mesh.beam((.08 * x / d, .08 * z / d), (x, z), .07, PLATE_Y - .02, PLATE_Y + .02, 'steel')
        rod(mesh, (x, TRAIN_Y, z), (x, PLATE_Y, z), .03, 'steel', sides=8)
    return mesh


def parts():
    """name -> (body, pins). Pins are the joints: they alone may reach into a neighbouring part."""
    bodies = {}
    for name, r, plane, material, edge, axis in (('OuterCage', R_OUTER, 'xz', 'bandout', 'brass', (0, 0, 1)),
                                                 ('MiddleCage', R_MIDDLE, 'xz', 'bandmid', 'steel', (1, 0, 0)),
                                                 ('InnerCage', R_INNER, 'xy', 'bandin', 'brass', (0, 1, 0))):
        bodies[name] = Mesh(name)
        band(bodies[name], r, plane, material, edge)
        _bearings(bodies[name], axis, r - RAIL, .07, 'ruby')         # where the next ring's pins run
    return {
        'OuterCage': (bodies['OuterCage'], _pins('outer_pins', (1, 0, 0), R_OUTER, ARM_X, .065, 'steel')),
        'MiddleCage': (bodies['MiddleCage'], _pins('middle_pins', (0, 0, 1), R_MIDDLE, R_OUTER - RAIL, .055, 'steel')),
        'InnerCage': (bodies['InnerCage'], _pins('inner_pins', (1, 0, 0), R_INNER, R_MIDDLE - RAIL, .068, 'steel')),
        'Balance': (balance(), _pins('staff', (0, 1, 0), 0, R_INNER - RAIL, .035, 'steel')),
    }


def bead():
    mesh = Mesh('bead')
    mesh.sphere((0, 0, 0), BEAD_R, 'bead', segments=16, rings=8)
    return mesh


def dial():
    """The dial's painted face, and a shallow drum behind it so the part above the base has a back."""
    mesh = Mesh('dial')
    disc(mesh, (0, 0, 0), 1.08, 'y', 'dialface', (0, -1, 0), sides=48)
    tube(mesh, (0, .09, 0), 1.08, 'y', .18, 'brass', 48)
    disc(mesh, (0, .18, 0), 1.08, 'y', 'brass', (0, 1, 0), sides=48)
    return mesh


def hand(name, length, width):
    mesh = Mesh(name)
    mesh.beam((0, -.10), (0, length), width, -.01, .01, 'dark')
    mesh.sphere((0, 0, 0), .075, 'goldlight', segments=8, rings=4)
    return mesh


def merge(name, *meshes):
    whole = Mesh(name)
    for mesh in meshes:
        for face, colour, uv in zip(mesh.faces, mesh.colors, mesh.uvs):
            whole.face([mesh.vertices[i] for i in face], colour, uv)
    return whole


def split(mesh, limit=24000):
    """Pieces each under the engine's 32,000-vertex and 32,000-triangle limits, the geometry unchanged."""
    pieces = [Mesh(mesh.name)]
    triangles = 0
    for face, colour, uv in zip(mesh.faces, mesh.colors, mesh.uvs):
        piece = pieces[-1]
        if piece.faces and (len(piece.vertices) + len(face) > limit or triangles + len(face) - 2 > limit):
            piece = Mesh(mesh.name)
            pieces.append(piece)
            triangles = 0
        piece.face([mesh.vertices[i] for i in face], colour, uv)
        triangles += len(face) - 2
    return pieces
