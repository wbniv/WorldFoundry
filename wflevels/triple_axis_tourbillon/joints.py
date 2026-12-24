"""The tourbillon's clockwork as plain Python: what hangs from what, the geometry and the rotations.

Plan docs/plans/2026-12-24-tourbillon-ring-joints.md. generate.py turns these meshes into actors, and
tests/test_tourbillon_joints.py measures the same meshes, so no Blender is needed here.

Every part pivots on the one outside it, by a pin in a bearing at both ends of its axis:

    arms --(X, 60 s)--> outer --(Z, 120 s)--> middle --(X, 180 s)--> inner --(Y, swing)--> balance

A ring's mesh is authored round the clockwork's centre, in the pose where every angle is zero: the outer
and middle rings in x-z (facing the camera), the inner ring flat in x-y, the balance wheel in x-z.
"""
from __future__ import annotations

import math

from clock_mesh import Mesh

CENTRE = (0.0, 0.0, 4.15)
R_OUTER, R_MIDDLE, R_INNER, R_BALANCE = 3.0, 2.25, 1.55, .95
RAIL, TUBE = .13, .035          # a ring is two rails at radius -/+ RAIL, each a tube of radius TUBE
ARM_X = 3.45                    # where the arms' bearings are
BEAD_R = .20
SWING = .07                     # the balance's swing, in revolutions, once every 2 s
PLATE_Y = .68                   # the bar behind the balance that carries the small wheels
DIAL_POS = (0.0, -3.02, 1.25)

# Each moving joint: child, parent, the axis in the zero pose, and the radius of its two bearings.
JOINTS = (
    ('OuterCage', 'Pedestal', (1, 0, 0), ARM_X),
    ('MiddleCage', 'OuterCage', (0, 0, 1), R_OUTER - RAIL),
    ('InnerCage', 'MiddleCage', (1, 0, 0), R_MIDDLE - RAIL),
    ('Balance', 'InnerCage', (0, 1, 0), R_INNER - RAIL),
)
# (x, z, y, radius, colour, teeth) of the small wheels, all behind the balance wheel.
WHEELS = ((-.32, -.22, .40, .40, 'gold', 20), (.38, .16, .43, .28, 'steel', 16), (.02, .48, .45, .18, 'goldlight', 12),
          (.34, -.43, .50, .23, 'goldlight', 18), (-.54, .30, .54, .20, 'steel', 16), (.03, -.63, .57, .15, 'gold', 14),
          (.61, .46, .59, .13, 'gold', 12))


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
    return {'OuterCage': outer, 'MiddleCage': middle, 'InnerCage': inner, 'Balance': mul(inner, ry(swing))}


def bead_position(t):
    """The seconds bead: fixed at the top of the outer ring."""
    x, y, z = apply(rx(t / 60), (0, 0, R_OUTER))
    return (x + CENTRE[0], y + CENTRE[1], z + CENTRE[2])


# --- Geometry ------------------------------------------------------------------------------------------------------

def torus(mesh, r, tube, plane, colour, n=72, m=8):
    def point(a, b):
        u = math.tau * a / n
        v = math.tau * b / m
        x = (r + tube * math.cos(v)) * math.cos(u)
        y = (r + tube * math.cos(v)) * math.sin(u)
        z = tube * math.sin(v)
        return (x, z, y) if plane == 'xz' else (x, y, z)
    for i in range(n):
        for j in range(m):
            shade = colour
            if j in (3, 4) and colour in ('gold', 'goldlight'):
                shade = 'goldshade'
            if j in (3, 4) and colour == 'steel':
                shade = 'steelshade'
            quad = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            # mapping (x, y, z) to (x, z, y) mirrors the torus: reverse the winding so it still faces out
            mesh.face(quad[::-1] if plane == 'xz' else quad, shade)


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


def beveled_base(mesh, half_x, half_y, z0, z1, cut, colour):
    ring = [(-half_x + cut, -half_y), (half_x - cut, -half_y), (half_x, -half_y + cut), (half_x, half_y - cut),
            (half_x - cut, half_y), (-half_x + cut, half_y), (-half_x, half_y - cut), (-half_x, -half_y + cut)]
    mesh.face([(x, y, z0) for x, y in reversed(ring)], colour)
    mesh.face([(x, y, z1) for x, y in ring], colour)
    for i in range(len(ring)):
        x, y = ring[i]
        u, v = ring[(i + 1) % len(ring)]
        mesh.face([(x, y, z0), (u, v, z0), (u, v, z1), (x, y, z1)], colour)


def cage_web(mesh, r, plane, colour):
    """Two continuous rails connected by narrow ribs leave true open slots."""
    for edge in (r - RAIL, r + RAIL):
        torus(mesh, edge, TUBE, plane, colour)
    for i in range(24):
        a = math.tau * i / 24
        radial = (math.cos(a), math.sin(a))
        tangent = (-radial[1], radial[0])

        def pt(rad, tan, depth):
            x = rad * radial[0] + tan * tangent[0]
            y = rad * radial[1] + tan * tangent[1]
            return (x, depth, y) if plane == 'xz' else (x, y, depth)
        for depth in (-.065, .065):
            mesh.face([pt(r - RAIL, -.045, depth), pt(r + RAIL, -.045, depth), pt(r + RAIL, .045, depth), pt(r - RAIL, .045, depth)], colour)
        for tan in (-.045, .045):
            mesh.face([pt(r - RAIL, tan, -.065), pt(r + RAIL, tan, -.065), pt(r + RAIL, tan, .065), pt(r - RAIL, tan, .065)], colour)


def gear(mesh, r, z, colour, teeth=24):
    """An open wheel flat on the pedestal: a toothed rim and a small hub joined by narrow spokes."""
    for radius, tube in ((r - .08, .045), (r * .22, .035)):
        first = len(mesh.vertices)
        torus(mesh, radius, tube, 'xy', colour)
        for j in range(first, len(mesh.vertices)):
            x, y, h = mesh.vertices[j]
            mesh.vertices[j] = (x, y, h + z + .04)
    for i in range(8):
        a = math.tau * i / 8
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy * .035, dx * .035
        inner, outer = r * .18, r - .10
        for height in (z, z + .08):
            mesh.face([(inner * dx + nx, inner * dy + ny, height), (outer * dx + nx, outer * dy + ny, height),
                       (outer * dx - nx, outer * dy - ny, height), (inner * dx - nx, inner * dy - ny, height)], colour)
    for i in range(teeth):
        a = math.tau * i / teeth
        x, y = r * math.cos(a), r * math.sin(a)
        mesh.box((x - .055, y - .055, z), (x + .055, y + .055, z + .08), colour)


def movement_gear(mesh, cx, cy, cz, r, colour, teeth):
    """Open toothed wheel facing the camera, with hub and spokes."""
    def move(first, dx, dy, dz):
        for j in range(first, len(mesh.vertices)):
            x, y, z = mesh.vertices[j]
            mesh.vertices[j] = (x + dx, y + dy, z + dz)
    for radius, tube in ((r, .028), (r * .56, .018)):
        first = len(mesh.vertices)
        torus(mesh, radius, tube, 'xz', colour)
        move(first, cx, cy, cz)
    for i in range(teeth):
        a = math.tau * i / teeth
        mesh.beam((cx + (r - .015) * math.cos(a), cz + (r - .015) * math.sin(a)),
                  (cx + (r + .08) * math.cos(a), cz + (r + .08) * math.sin(a)), .045, cy - .025, cy + .025, colour)
    for i in range(8):
        a = math.tau * i / 8
        mesh.beam((cx, cz), (cx + r * .90 * math.cos(a), cz + r * .90 * math.sin(a)), .035, cy - .025, cy + .025, colour)
    # Open metal rings on the spokes provide visible perforations.
    for i in range(6):
        a = math.tau * i / 6
        first = len(mesh.vertices)
        torus(mesh, r * .065, .012, 'xz', colour, n=12, m=4)
        move(first, cx + r * .31 * math.cos(a), cy - .025, cz + r * .31 * math.sin(a))
    mesh.sphere((cx, cy, cz), .13, 'goldshade', segments=12, rings=6)
    mesh.sphere((cx, cy - .04, cz), .09, 'ruby', segments=12, rings=6)


def _ring(name, r, plane, colour, bezel):
    mesh = Mesh(name)
    cage_web(mesh, r, plane, colour)
    for i in range(8):
        a = math.tau * i / 8
        pos = (r * math.cos(a), 0, r * math.sin(a)) if plane == 'xz' else (r * math.cos(a), r * math.sin(a), 0)
        # A dark recessed bezel surrounds each coloured jewel.
        mesh.sphere(pos, .15, bezel, segments=12, rings=6)
        jewel = (pos[0], pos[1] - .09, pos[2]) if plane == 'xz' else (pos[0], pos[1], pos[2] + .09)
        mesh.sphere(jewel, .105, 'ruby' if i % 2 else 'goldlight', segments=12, rings=6)
    return mesh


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
    beveled_base(base, 3.9, 3.0, 0, .48, .35, 'base')
    beveled_base(base, 3.86, 2.96, .47, .54, .35, 'gold')
    beveled_base(base, 3.78, 2.88, .53, .63, .35, 'base')
    for side in (-1, 1):
        # A curved arm from the pedestal up to the outer ring's side bearing.
        points = [(side * (ARM_X + u * (1 - u)), .57 + (CENTRE[2] - .57) * u) for u in (i / 12 for i in range(13))]
        for p, q in zip(points, points[1:]):
            base.beam(p, q, .25, -.13, .13, 'gold')
        base.sphere((side * ARM_X, 0, CENTRE[2]), .18, 'goldlight', segments=12, rings=6)
    for x in (-2, 2):
        for y in (-1.8, 1.8):
            base.sphere((x, y, .65), .10, 'goldlight', segments=10, rings=5)
    gear(base, 1.25, .61, 'gold', 36)
    gear(base, .86, .69, 'steel', 28)
    gear(base, .51, .77, 'goldlight', 20)
    base.sphere((0, 0, .70), .12, 'goldshade', segments=12, rings=6)   # the hub the three wheels share
    rod(base, (0, 0, .57), (0, 0, .85), .06, 'steel')
    return base


def night_lamps():
    mesh = Mesh('night_lamps')
    for side in (-1, 1):
        mesh.sphere((side * ARM_X, -.22, CENTRE[2]), .13, 'night_glow', segments=12, rings=6)
    return mesh


def balance():
    mesh = Mesh('balance')
    torus(mesh, R_BALANCE, .055, 'xz', 'gold')
    torus(mesh, .68, .025, 'xz', 'steel')
    torus(mesh, .46, .025, 'xz', 'goldlight')
    for i in range(100):   # the hairspring, resting against the spokes
        a, b = i * math.tau * 3 / 100, (i + 1) * math.tau * 3 / 100
        r0, r1 = .10 + .0035 * i, .10 + .0035 * (i + 1)
        mesh.beam((r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(b), r1 * math.sin(b)), .012, -.055, -.035, 'steel')
    for angle in (0, math.pi / 3, 2 * math.pi / 3):
        x, z = R_BALANCE * math.cos(angle), R_BALANCE * math.sin(angle)
        mesh.beam((-x, -z), (x, z), .055, -.04, .04, 'steel')
    mesh.sphere((0, 0, 0), .16, 'ruby', segments=12, rings=6)
    return mesh


def movement():
    """The bar behind the balance and the small wheels it carries. Turns with the inner ring."""
    mesh = Mesh('movement')
    reach = math.sqrt((R_INNER - RAIL) ** 2 - PLATE_Y ** 2)   # a chord of the inner ring's inner rail
    mesh.box((-reach, PLATE_Y - .03, -.045), (reach, PLATE_Y + .03, .045), 'goldlight')
    for x, z, y, r, colour, teeth in WHEELS:
        mesh.beam((0, 0), (x, z), .07, PLATE_Y - .02, PLATE_Y + .02, 'steel')
        rod(mesh, (x, y, z), (x, PLATE_Y, z), .03, 'steel', sides=8)
        movement_gear(mesh, x, y, z, r, colour, teeth)
    return mesh


def parts():
    """name -> (body, pins). Pins are the joints: they alone may reach into a neighbouring part."""
    outer = _ring('outer_cage', R_OUTER, 'xz', 'gold', 'goldshade')
    _bearings(outer, (0, 0, 1), R_OUTER - RAIL, .07, 'ruby')
    middle = _ring('middle_cage', R_MIDDLE, 'xz', 'steel', 'steelshade')
    _bearings(middle, (1, 0, 0), R_MIDDLE - RAIL, .07, 'ruby')
    inner = _ring('inner_cage', R_INNER, 'xy', 'goldlight', 'steelshade')
    _bearings(inner, (0, 1, 0), R_INNER - RAIL, .07, 'ruby')
    return {
        'OuterCage': (outer, _pins('outer_pins', (1, 0, 0), R_OUTER, ARM_X, .065, 'steel')),
        'MiddleCage': (middle, _pins('middle_pins', (0, 0, 1), R_MIDDLE, R_OUTER - RAIL, .055, 'steel')),
        'InnerCage': (inner, _pins('inner_pins', (1, 0, 0), R_INNER, R_MIDDLE - RAIL, .055, 'steel')),
        'Balance': (balance(), _pins('staff', (0, 1, 0), 0, R_INNER - RAIL, .035, 'steel')),
    }


def bead():
    mesh = Mesh('bead')
    mesh.sphere((0, 0, 0), BEAD_R, 'bead', segments=16, rings=8)
    return mesh


def dial():
    mesh = Mesh('dial')
    mesh.disc_y(0, 0, 1.08, 0, 'gold', sides=48)
    mesh.disc_y(0, 0, .96, -.02, 'ivory', sides=48)
    for i in range(12):
        a = math.tau * i / 12
        mesh.beam((.78 * math.sin(a), .78 * math.cos(a)), (.89 * math.sin(a), .89 * math.cos(a)), .045, -.06, -.04, 'gold')
    return mesh


def hand(name, length, width):
    mesh = Mesh(name)
    mesh.beam((0, -.10), (0, length), width, -.01, .01, 'dark')
    mesh.sphere((0, 0, 0), .075, 'gold', segments=8, rings=4)
    return mesh


def merge(name, *meshes):
    whole = Mesh(name)
    for mesh in meshes:
        for face, colour in zip(mesh.faces, mesh.colors):
            whole.face([mesh.vertices[i] for i in face], colour)
    return whole


def split(mesh, limit=24000):
    """Pieces each under the engine's 32,000-vertex and 32,000-triangle limits, the geometry unchanged."""
    pieces = [Mesh(mesh.name)]
    triangles = 0
    for face, colour in zip(mesh.faces, mesh.colors):
        piece = pieces[-1]
        if piece.faces and (len(piece.vertices) + len(face) > limit or triangles + len(face) - 2 > limit):
            piece = Mesh(mesh.name)
            pieces.append(piece)
            triangles = 0
        piece.face([mesh.vertices[i] for i in face], colour)
        triangles += len(face) - 2
    return pieces
