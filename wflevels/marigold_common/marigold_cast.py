"""Marigold kit: the cast as plain data (no bpy): the guitarist, the violinist, the trumpeter, the catrina dancer and
the Xoloitzcuintli, each modelled at its final size (1.5x life, about 2.6 m to the hat) and textured from the plan's maps.

    f = musician('guitarist')      f.vertices, f.faces, f.uvs (a corner each), f.weights, f.joints
    posed(f, {('Head', 'z'): 0.05})     the vertices with joints turned, exactly as the engine's POSE does it

A figure faces -Y (the square), its own right hand is at -X, and its feet stand on z = 0 at the origin. Every performer
is modelled *in its playing position*, hands on the instrument: a zero pose holds and plays, the walk only moves the
legs, and a solo is small turns about that (docs/howto/pose-rigging.md). Bones are aligned with the mesh, so a channel
is a turn about the mesh's own X, Y or Z at the joint; the engine applies X, then Y, then Z, then the parent's.

Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "The cast" (Phase 3). Cultural care: original calavera designs,
affectionate, no religious artwork, no portrait of anyone.
"""
from __future__ import annotations

import math

import numpy as np

# ---- the atlas: 4 x 4 cells, each a quarter of one of the plan's maps, the last one flat colours --------------------
ATLAS = [('skull', 'mariachi', 0), ('jacket', 'mariachi', 1), ('trousers', 'mariachi', 2), ('brim', 'mariachi', 3),
         ('face', 'catrina', 0), ('skirt', 'catrina', 1), ('hat', 'catrina', 2), ('fan', 'catrina', 3),
         ('guitar', 'instruments', 0), ('violin', 'instruments', 1), ('brass', 'instruments', 2), ('neck', 'instruments', 3),
         ('skin', 'xolo', 0), ('dog', 'xolo', 1), ('flat', None, 0), ('garland', 'xolo', 3)]
CELLS = {name: i for i, (name, _, _) in enumerate(ATLAS)}
FLAT = {'bone': (238, 222, 190), 'shirt': (244, 238, 226), 'black': (34, 31, 36), 'silver': (188, 188, 194),
        'gold': (214, 164, 60), 'red': (190, 38, 44), 'turquoise': (38, 142, 148), 'orange': (240, 136, 26),
        'magenta': (178, 30, 96), 'violet': (106, 60, 138), 'rosewood': (70, 34, 28), 'honey': (206, 142, 62),
        'varnish': (134, 42, 22), 'hair': (56, 32, 38), 'dark': (46, 24, 36), 'skin': (112, 88, 92)}
INSET = 0.012                    # a cell's edge left unused, so a mip level never mixes two cells


def atlas_uv(cell, u, v):
    """Atlas (u, v) of a cell's own (u right, v down), both 0 to 1; v is down in the atlas too."""
    i = CELLS[cell]
    u, v = (INSET + (1 - 2 * INSET) * min(1, max(0, t)) for t in (u, v))
    return (i % 4 + u) / 4, (i // 4 + v) / 4


def flat_uv(colour):
    k = list(FLAT).index(colour)
    return atlas_uv('flat', (k % 4 + .5) / 4, (k // 4 + .5) / 4)


def atlas_image(textures, size=1024):
    """The cast's atlas as a PIL image, from the plan's maps."""
    from PIL import Image
    c = size // 4
    out = Image.new('RGB', (size, size))
    maps = {}
    for i, (name, source, quarter) in enumerate(ATLAS):
        if source:
            im = maps.setdefault(source, Image.open(textures / f'{source}.png').convert('RGB'))
            w, h = im.width // 2, im.height // 2
            if source == 'mariachi':                          # its grid sits a little above the middle
                h = [0, round(im.height * .479)][1]
            x, y = quarter % 2 * w, quarter // 2 * h
            e = 4                                             # the drawn line between two panels
            tile = im.crop((x + e, y + e, x + w - e, (y + h if quarter < 2 else im.height) - e)).resize((c, c), Image.LANCZOS)
        else:
            tile = Image.new('RGB', (c, c))
            for k, rgb in enumerate(FLAT.values()):
                tile.paste(rgb, (k % 4 * c // 4, k // 4 * c // 4, (k % 4 + 1) * c // 4, (k // 4 + 1) * c // 4))
        out.paste(tile, (i % 4 * c, i // 4 * c))
    return out


# ---- vectors --------------------------------------------------------------------------------------------------------
def V(*p):
    return np.array(p, float)


def unit(v):
    return v / np.linalg.norm(v)


def frame(axis, ref):
    """e1 (toward ref) and e2 with e1 x e2 = axis, both across the axis."""
    a = unit(axis)
    e1 = unit(ref - a * np.dot(ref, a))
    return e1, np.cross(a, e1)


def elbow(shoulder, wrist, upper, fore, pole):
    """Where the elbow goes: two links reaching from shoulder to wrist, bent toward pole."""
    d = wrist - shoulder
    r = np.linalg.norm(d)
    assert abs(upper - fore) < r < upper + fore - 1e-3, f'an arm of {upper + fore:.2f} m cannot reach {r:.2f} m'
    a = (upper ** 2 - fore ** 2 + r * r) / (2 * r)
    e1, _ = frame(d, pole)
    return shoulder + d / r * a + e1 * math.sqrt(upper ** 2 - a * a)


# ---- the figure -----------------------------------------------------------------------------------------------------
class Figure:
    def __init__(self, name):
        self.name = name
        self.vertices, self.faces, self.uvs, self.weights, self.joints = [], [], [], [], {}
        self.bone = None                         # the owner of the vertices made next

    def __eq__(self, other):
        return all(getattr(self, k) == getattr(other, k) for k in ('name', 'vertices', 'faces', 'uvs', 'weights', 'joints'))

    def joint(self, name, pivot, parent=None):
        assert parent is None or parent in self.joints
        self.joints[name] = (tuple(map(float, pivot)), parent)

    def own(self, bone):
        assert bone in self.joints, bone
        self.bone = bone
        return self

    def poly(self, pts, uvs, weights=None):
        """A convex polygon, counter-clockwise from its front. uvs are the atlas's, one a corner or one for all."""
        if isinstance(uvs, tuple):
            uvs = [uvs] * len(pts)
        pts = [np.asarray(p, float) for p in pts]
        for i in range(1, len(pts) - 1):
            t = (0, i, i + 1)
            if np.linalg.norm(np.cross(pts[i] - pts[0], pts[i + 1] - pts[0])) < 2e-4:     # the engine refuses 6e-5
                continue
            base = len(self.vertices)
            self.vertices += [tuple(pts[k]) for k in t]
            self.weights += [weights[k] if weights else [(self.bone, 1.0)] for k in t]
            self.faces.append((base, base + 1, base + 2))
            self.uvs.append(tuple(uvs[k] for k in t))

    def loft(self, rings, uv, cap0=None, cap1=None, weights=None):
        """A skin over rings of n points, counter-clockwise seen from the far end. uv(k, j) is the atlas uv of ring j's
        corner k (k runs to n, so a texture can close), or one flat uv. cap0, cap1: uvs that close the ends."""
        n = len(rings[0])
        at = uv if callable(uv) else (lambda k, j: uv)
        w = weights or (lambda k, j: [(self.bone, 1.0)])
        for j in range(len(rings) - 1):
            for k in range(n):
                q = [(k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)]
                self.poly([rings[b][a % n] for a, b in q], [at(a, b) for a, b in q], [w(a % n, b) for a, b in q])
        if cap0:
            self.poly(rings[0][::-1], cap0, [w(k, 0) for k in range(n)][::-1])
        if cap1:
            self.poly(rings[-1], cap1, [w(k, len(rings) - 1) for k in range(n)])

    def limb(self, points, radii, uv, n=6, ref=V(0, -1, 0), caps=(None, None), squash=1.0):
        """A tapered tube through points; side 0 is centred on ref. squash flattens it along ref."""
        rings = []
        for j, (p, r) in enumerate(zip(points, radii)):
            p = np.asarray(p, float)
            a = np.asarray(points[min(j + 1, len(points) - 1)], float) - np.asarray(points[max(j - 1, 0)], float)
            e1, e2 = frame(a, np.asarray(ref, float))
            rings.append([p + r * (squash * e1 * math.cos(t) + e2 * math.sin(t))
                          for t in (2 * math.pi * (k - .5) / n for k in range(n))])
        self.loft(rings, uv, *caps)

    def block(self, centre, right, up, size, uv):
        """A box: size = (along right, along up, thickness along right x up). uv: one flat uv, or the front's four."""
        r, u = unit(np.asarray(right, float)), unit(np.asarray(up, float))
        f = np.cross(r, u)
        w, h, d = (s / 2 for s in size)
        P = lambda a, b, c: np.asarray(centre, float) + a * w * r + b * h * u + c * d * f  # noqa: E731
        side = uv if isinstance(uv, tuple) else uv[0]
        self.poly([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], uv)
        for a in ([(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)], [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)],
                  [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)], [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)],
                  [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]):
            self.poly([P(*c) for c in a], side)

    def bloom(self, centre, normal, r, cell, at, size, n=7):
        """A flower: a low dome whose drawing is the circle of radius size round `at` in the cell."""
        nrm = unit(np.asarray(normal, float))
        e1, e2 = frame(nrm, V(0, 0, 1) if abs(nrm[2]) < .9 else V(0, 1, 0))
        ring = lambda q, lift: [np.asarray(centre, float) + nrm * lift + q * r * (-e2 * math.sin(t) + e1 * math.cos(t))  # noqa: E731
                                for t in (-2 * math.pi * k / n for k in range(n))]
        uv = lambda q: [atlas_uv(cell, at[0] + q * size * math.sin(2 * math.pi * k / n), at[1] - q * size * math.cos(2 * math.pi * k / n))  # noqa: E731
                        for k in range(n)]
        outer, inner, uo, ui = ring(1, 0), ring(.6, .45 * r), uv(1), uv(.6)
        if np.dot(np.cross(outer[1] - outer[0], outer[2] - outer[0]), nrm) < 0:
            outer, inner, uo, ui = outer[::-1], inner[::-1], uo[::-1], ui[::-1]
        for k in range(n):
            q = (k + 1) % n
            self.poly([outer[k], outer[q], inner[q], inner[k]], [uo[k], uo[q], ui[q], ui[k]])
        self.poly(inner, ui)

    def triangles(self):
        return len(self.faces)

    @property
    def colors(self):
        """Each face's atlas cell, where marigold_mesh.Mesh has its palette key."""
        return [ATLAS[int(f[0][1] * 4) * 4 + int(f[0][0] * 4)][0] for f in self.uvs]

    def weld(self):
        """One vertex where corners share a place and an owner; the exporter splits the texture seams again."""
        index, vertices, weights, to = {}, [], [], []
        for v, w in zip(self.vertices, self.weights):
            key = (tuple(round(c, 5) for c in v), tuple(w))
            if key not in index:
                index[key] = len(vertices)
                vertices.append(v)
                weights.append(w)
            to.append(index[key])
        self.vertices, self.weights = vertices, weights
        self.faces = [tuple(to[i] for i in face) for face in self.faces]
        return self

    def relief(self, cell, outline, rings, place, back, back_depth):
        """A head carved from its drawing. outline: the drawn edge in the cell, clockwise as drawn. rings: inner loops as
        (scale, centre, depth): the outline shrunk about a point of the cell and brought forward. place(u, v, depth)
        gives the mesh point. back: the flat uv of the round back."""
        loops = [([(u, v) for u, v in outline], 0.0)]
        for s, c, depth in rings:
            loops.append(([(c[0] + (u - c[0]) * s, c[1] + (v - c[1]) * s) for u, v in outline], depth))
        n = len(outline)
        for (a, da), (b, db) in zip(loops, loops[1:]):
            for k in range(n):
                q = (k + 1) % n
                # the outline runs clockwise as drawn (v down), so reversed it is counter-clockwise for the viewer
                uvs = [a[q], a[k], b[k], b[q]]
                self.poly([place(*a[q], da), place(*a[k], da), place(*b[k], db), place(*b[q], db)], [atlas_uv(cell, *t) for t in uvs])
        last, d = loops[-1]
        mid = tuple(sum(p[i] for p in last) / n for i in (0, 1))
        for k in range(n):
            q = (k + 1) % n
            self.poly([place(*last[q], d), place(*last[k], d), place(*mid, d * 1.03)], [atlas_uv(cell, *t) for t in (last[q], last[k], mid)])
        edge = loops[0][0]
        c = tuple(sum(p[i] for p in edge) / n for i in (0, 1))
        shrink = lambda s: [(c[0] + (u - c[0]) * s, c[1] + (v - c[1]) * s) for u, v in edge]  # noqa: E731
        prev, dp = edge, 0.0
        for s, dq in ((.86, -.6 * back_depth), (.45, -back_depth)):
            cur = shrink(s)
            for k in range(n):
                q = (k + 1) % n
                self.poly([place(*prev[k], dp), place(*prev[q], dp), place(*cur[q], dq), place(*cur[k], dq)], back)
            prev, dp = cur, dq
        for k in range(n):
            q = (k + 1) % n
            self.poly([place(*prev[k], dp), place(*prev[q], dp), place(*c, dp * 1.05)], back)


def ring(cx, cy, z, rx, ry, n=10):
    """A level ring seen counter-clockwise from above; its first side is centred on the front (-Y)."""
    return [V(cx + rx * math.sin(t), cy - ry * math.cos(t), z) for t in (2 * math.pi * (k - .5) / n for k in range(n))]


# ---- posing: the engine's own arithmetic (wfsource/source/renderassets/pose_deform.cc, ComputeJoint) -----------------
def transforms(f, pose, only=None):
    """pose: (bone, 'x' | 'y' | 'z') -> turns. Returns bone -> (3x3, translation) in mesh space (of the
    bones in `only`, which holds every one's parents)."""
    out = {}
    for name, (pivot, parent) in f.joints.items():
        if only is not None and name not in only:
            continue
        R = np.eye(3)
        for axis, k in zip('xyz', range(3)):
            t = 2 * math.pi * pose.get((name, axis), 0.0)
            if not t:
                continue
            c, s = math.cos(t), math.sin(t)
            i, j = (k + 1) % 3, (k + 2) % 3
            A = np.eye(3)
            A[i, i], A[i, j], A[j, i], A[j, j] = c, -s, s, c
            R = A @ R
        p = np.array(pivot)
        T = p - R @ p
        if parent:
            PR, PT = out[parent]
            R, T = PR @ R, PR @ T + PT
        out[name] = (R, T)
    return out


def posed(f, pose):
    tr = transforms(f, pose)
    unknown = {b for b, _ in pose} - set(tr)
    assert not unknown, f'{f.name} has no bone {unknown}'
    out = []
    for v, w in zip(f.vertices, f.weights):
        p = np.array(v)
        out.append(sum(k * (tr[b][0] @ p + tr[b][1]) for b, k in w))
    return [tuple(p) for p in out]


def reach(f, channels, bone, points, goals, start=(), steps=60):
    """Turns for channels [(bone, axis)] that bring `points` carried by `bone` to `goals`: a damped least-squares IK,
    used when authoring (the director gets the numbers). Returns (pose, the worst distance left)."""
    x = np.array([dict(start).get(c, 0.0) for c in channels])
    P, G = np.array(points, float), np.array(goals, float)
    chain, up = set(), bone
    while up:
        chain.add(up)
        up = f.joints[up][1]

    def miss(q):
        R, T = transforms(f, {**dict(start), **dict(zip(channels, q))}, chain)[bone]
        return ((P @ R.T + T) - G).ravel()
    for _ in range(steps):
        e = miss(x)
        J = np.array([(miss(x + 1e-5 * np.eye(len(x))[i]) - e) / 1e-5 for i in range(len(x))]).T
        step = np.linalg.solve(J.T @ J + 1e-5 * np.eye(len(x)), J.T @ e)
        x = x - step
        if np.abs(step).max() < 1e-10:
            break
    return {**dict(start), **dict(zip(channels, x))}, float(np.abs(miss(x)).max())


# ---- shared anatomy -------------------------------------------------------------------------------------------------
HIP, KNEE, ANKLE, WAIST, SHOULDER, NECK = 1.02, 0.57, 0.13, 1.16, 1.62, 1.72
HIP_X, SHOULDER_X, UPPER, FORE = 0.125, 0.25, 0.36, 0.36
CHIN = 1.70
# the drawn outlines, in their cells, clockwise from the top
SKULL = [(.50, .02), (.68, .05), (.84, .15), (.92, .30), (.925, .47), (.88, .62), (.78, .70), (.72, .84), (.64, .94),
         (.50, .965), (.36, .94), (.28, .84), (.22, .70), (.11, .62), (.075, .47), (.08, .30), (.16, .15), (.32, .05)]
FACE = [(.50, .02), (.66, .01), (.84, .04), (.96, .14), (.97, .36), (.93, .56), (.84, .66), (.79, .76), (.69, .86),
        (.51, .915), (.33, .86), (.24, .76), (.17, .66), (.08, .56), (.03, .36), (.04, .14), (.16, .04), (.34, .01)]


def trunk(f, neck_parent='Chest'):
    f.joint('Hips', (0, 0, HIP))
    f.joint('Chest', (0, 0, WAIST), 'Hips')
    return f


def arm(f, side, wrist, pole, parent='Chest', sleeve='trousers', grip=None, r=(.062, .05, .058)):
    """An arm from the shoulder to the wrist, bent toward pole, with a sleeve, and a bone hand reaching toward grip."""
    s = -1 if side == 'R' else 1
    sh, wr = V(s * SHOULDER_X, 0, SHOULDER - .01), np.asarray(wrist, float)
    el = elbow(sh, wr, UPPER, FORE, np.asarray(pole, float))
    f.joint('UpperArm' + side, sh, parent)
    f.joint('Forearm' + side, el, 'UpperArm' + side)
    f.joint('Hand' + side, wr, 'Forearm' + side)
    out = V(s, -.35, .1)
    if sleeve == 'trousers':                     # black cloth, its silver buttons down the outside
        uv = lambda k, j: atlas_uv('trousers', (.08, .33, .55, .75, .9, .75, .55)[k], .15 + .7 * j)  # noqa: E731
        end = flat_uv('black')
    else:
        uv, end = flat_uv('bone'), flat_uv('bone')
    f.own('UpperArm' + side).limb([sh, el], r[:2], uv, ref=out, caps=(end, end))
    f.own('Forearm' + side).limb([el, wr], (r[1], r[2]), uv, ref=out, caps=(end, end))
    d = unit((np.asarray(grip, float) if grip is not None else wr + (wr - el)) - wr)
    hand(f.own('Hand' + side), wr, d, cuff=sleeve == 'trousers')
    return el


def hand(f, wrist, d, cuff=True):
    bone = flat_uv('bone')
    if cuff:
        f.limb([wrist - d * .015, wrist + d * .03], (.05, .05), flat_uv('shirt'), caps=(None, flat_uv('shirt')))
    e1, e2 = frame(d, V(0, -1, .3) if abs(d[1]) < .9 else V(0, 0, 1))
    palm = wrist + d * .075
    f.limb([wrist + d * .02, palm, wrist + d * .12], (.026, .045, .04), bone, ref=e1, caps=(None, bone), squash=.6)
    for k in (-1, 0, 1):                         # three stout fingers, so they survive the TV's pixels
        base = wrist + d * .11 + e2 * k * .028
        f.limb([base, base + d * .05 + e1 * .008, base + d * .085 - e1 * .012], (.017, .016, .011), bone, n=4, ref=e1, caps=(None, bone))


def leg(f, side):
    s = -1 if side == 'R' else 1
    x = s * HIP_X
    f.joint('Thigh' + side, (x, 0, HIP), 'Hips')
    f.joint('Shin' + side, (x, 0, KNEE), 'Thigh' + side)
    f.joint('Foot' + side, (x, 0, ANKLE), 'Shin' + side)
    cloth = lambda a, b: lambda k, j: atlas_uv('trousers', (.06, .34, .5, .6, .7, .8, .7, .6, .5)[k], a + (b - a) * j)  # noqa: E731
    out, black = V(s, -.55, 0), flat_uv('black')
    # limbs run downward here, so their rings stay counter-clockwise about the axis
    f.own('Thigh' + side).limb([(x * .92, 0, HIP + .03), (x, 0, KNEE - .02)], (.105, .078), cloth(.02, .48), n=8, ref=out, caps=(black, black))
    f.own('Shin' + side).limb([(x, 0, KNEE + .03), (x, 0, .30), (x, 0, ANKLE - .045)], (.077, .078, .115), lambda k, j: cloth(.5, .98)(k, j / 2), n=8, ref=out, caps=(black, black))
    f.own('Foot' + side)
    f.loft([[V(x + a, b, z) for a, b in ((-.05, -.19), (.05, -.19), (.06, -.05), (.055, .09), (-.055, .09), (-.06, -.05))] if z < .05 else
            [V(x + a, b, z) for a, b in ((-.035, -.15), (.035, -.15), (.045, -.05), (.05, .07), (-.05, .07), (-.045, -.05))]
            for z in (0, .035, .10)], black, cap0=black, cap1=black)


def neck(f, head_parent='Chest'):
    """The neck bone and the head's joint."""
    f.limb([(0, .01, SHOULDER), (0, 0, CHIN + .08)], (.048, .042), flat_uv('bone'))
    f.joint('Head', (0, 0, NECK), head_parent)
    f.own('Head')


HEAD_W, HEAD_H = .50, .56


def skull(f, cell='skull', outline=SKULL, centre_z=CHIN + .27, y=-.05, back='bone', rings=None, back_depth=.24, w=HEAD_W, h=HEAD_H):
    place = lambda u, v, d: V((u - .5) * w, y - d, centre_z + (.5 - v) * h)  # noqa: E731
    f.relief(cell, outline, rings or [(.80, (.5, .47), .11), (.45, (.5, .50), .165)], place, flat_uv(back), back_depth)


def sombrero(f, z, tilt=.10, band='red'):
    """A wide brim, curled up at the edge, and a tall crown. Sits at z, tipped back a little so the face shows."""
    n = 16
    c, s = math.cos(tilt), math.sin(tilt)
    T = lambda x, y, h: V(x, .05 + y * c + h * s, z - y * s + h * c)  # noqa: E731
    R = lambda r, h: [T(r * math.sin(t), -r * math.cos(t), h) for t in (2 * math.pi * (k - .5) / n for k in range(n))]  # noqa: E731
    radii = [(.20, 0), (.50, .0), (.66, .07), (.70, .145)]
    drawn = [.21, .36, .45, .485]
    uv = lambda k, j: atlas_uv('brim', .5 + drawn[j] * math.sin(2 * math.pi * (k - .5) / n), .5 + drawn[j] * math.cos(2 * math.pi * (k - .5) / n))  # noqa: E731
    rings = [R(*q) for q in radii]
    black = flat_uv('black')
    f.loft(rings[::-1], lambda k, j: uv(k, 3 - j))                                   # the top, edge inward
    f.loft([R(r, h - .012) for r, h in radii[:3]], black, cap0=black)                            # the underside, its curl embroidered
    f.loft([R(r, h - .012) for r, h in radii[2:]], lambda k, j: uv(k, j + 2))
    f.loft([R(.70, .133), R(.70, .145)], flat_uv('silver'))
    f.loft([R(.205, -.01), R(.20, .085)], flat_uv(band))
    f.loft([R(.20, .085), R(.17, .26), R(.13, .35), R(.06, .39)], lambda k, j: atlas_uv('trousers', .5 + .3 * (k % 2), .2 + .2 * j), cap1=black)


def charro(f, accent):
    """The suit: short embroidered jacket, white shirt, a wide bow tie, a sash and a silver buckle."""
    black, n = flat_uv('black'), 12
    f.own('Hips').loft([ring(0, 0, z, rx, ry, n) for z, rx, ry in ((.93, .17, .12), (1.02, .215, .145), (1.12, .175, .125))], black, cap0=black, cap1=black)
    f.own('Chest').loft([ring(0, 0, z, rx, ry, n) for z, rx, ry in ((1.10, .18, .13), (1.19, .175, .125))], flat_uv(accent), cap0=flat_uv(accent))
    # two turns of the embroidery round the body, mirrored where they meet
    uv = lambda k, j: atlas_uv('jacket', abs((k * 2 / n) % 2 - 1), 1 - j / 3)  # noqa: E731
    f.loft([ring(0, 0, z, rx, ry, n) for z, rx, ry in ((1.17, .195, .145), (1.34, .215, .15), (1.54, .255, .145), (1.65, .20, .115))], uv, cap1=black)
    for s in (-1, 1):                            # shoulder caps
        f.limb([(s * .17, 0, 1.60), (s * .27, 0, 1.605), (s * .315, 0, 1.58)], (.075, .083, .04), flat_uv('black'), ref=V(0, 0, 1), caps=(None, flat_uv('silver')))
    f.poly([(-.05, -.151, 1.19), (.05, -.151, 1.19), (.075, -.158, 1.36), (.085, -.155, 1.60), (-.085, -.155, 1.60), (-.075, -.158, 1.36)], flat_uv('shirt'))
    f.block((0, -.15, 1.135), (1, 0, 0), (0, 0, 1), (.10, .075, .04), flat_uv('silver'))
    for s in (-1, 1):
        pts = [(0, -.20, 1.575), (s * .13, -.19, 1.625), (s * .14, -.19, 1.515)]
        f.poly(pts if s < 0 else pts[::-1], flat_uv(accent))
        tail = [(0, -.195, 1.56), (s * .03, -.19, 1.42), (s * .09, -.185, 1.43)]
        f.poly(tail if s > 0 else tail[::-1], flat_uv(accent))
    f.block((0, -.20, 1.57), (1, 0, 0), (0, 0, 1), (.045, .05, .03), flat_uv(accent))


# ---- instruments ----------------------------------------------------------------------------------------------------
GUITAR = [(.50, .0), (.72, .01), (.81, .08), (.80, .22), (.76, .34), (.82, .47), (.92, .60), (.96, .74), (.92, .88), (.80, .965),
          (.50, .995), (.20, .965), (.08, .88), (.04, .74), (.08, .60), (.18, .47), (.24, .34), (.20, .22), (.19, .08), (.28, .01)]
VIOLIN = [(.50, .0), (.68, .03), (.77, .15), (.75, .29), (.67, .37), (.66, .46), (.80, .53), (.865, .66), (.85, .84), (.70, .96),
          (.50, .99), (.30, .96), (.135, .84), (.12, .66), (.20, .53), (.32, .46), (.31, .37), (.24, .29), (.22, .15), (.31, .03)]


def soundbox(f, cell, outline, top, along, face, length, width, depth, side):
    """A guitar's or violin's body: its drawing on the front, `top` where the neck joins, along toward the head."""
    a = unit(along)
    n = unit(face - a * np.dot(face, a))
    r = np.cross(a, n)
    P = lambda u, v, d: top - a * v * length + r * (u - .5) * width + n * d  # noqa: E731
    front = [P(u, v, 0) for u, v in outline]
    back = [P(u, v, -depth) for u, v in outline]
    m, c = len(outline), (.5, .5)
    for k in range(m):
        q = (k + 1) % m
        f.poly([front[q], front[k], P(*c, 0)], [atlas_uv(cell, *outline[q]), atlas_uv(cell, *outline[k]), atlas_uv(cell, *c)])
        f.poly([back[k], back[q], P(*c, -depth)], flat_uv(side))
        f.poly([front[k], front[q], back[q], back[k]], flat_uv(side))
    return a, n, r


def guitar(f):
    along, face = unit(V(.85, -.10, .50)), V(0, -1, .10)
    top = V(-.06, -.31, 1.22) + along * .30
    a, n, r = soundbox(f, 'guitar', GUITAR, top, along, face, .62, .60, .11, 'honey')
    L = .58
    c = top + a * (L / 2 - .02) + n * .012
    f.block(c, r, a, (.075, L, .05), [atlas_uv('neck', u, v) for u, v in ((.34, 1), (.66, 1), (.66, 0), (.34, 0))])
    head = top + a * (L + .05)
    f.block(head, r, a, (.115, .15, .04), flat_uv('rosewood'))
    for s in (-1, 1):
        for k in (-1, 1):
            f.block(head + r * s * .075 + a * k * .04, r, a, (.05, .03, .025), flat_uv('silver'))
    return top, a, n, r


def musician(who):
    accent = {'guitarist': 'red', 'violinist': 'turquoise', 'trumpeter': 'orange'}[who]
    f = trunk(Figure(who))
    charro(f, accent)
    leg(f, 'L')
    leg(f, 'R')
    parent = 'Chest'
    if who == 'trumpeter':                       # everything above the shoulder line lifts as one: the bell to the sky
        f.joint('Raise', (0, 0, SHOULDER - .01), 'Chest')
        parent = 'Raise'
        f.own('Raise')
    else:
        f.own('Chest')
    neck(f, parent)
    skull(f)
    sombrero(f, CHIN + .455, tilt=.16, band=accent)
    if who == 'guitarist':
        f.joint('Prop', (-.06, -.25, 1.22), 'Chest')
        top, a, n, r = guitar(f.own('Prop'))
        fret = top + a * .40 + n * .04
        arm(f, 'L', fret - r * -.07 - n * .0 + V(0, -.02, -.03), V(.3, .1, -1), grip=fret + r * -.03)
        hole = top - a * .22 + n * .06
        arm(f, 'R', hole - V(.10, 0, -.05), V(-1, .25, -.25), grip=hole)
        f.facts = {'strings': hole, 'across': r, 'face': n}
    elif who == 'violinist':
        along, face = unit(V(.80, -.56, .10)), V(-.06, -.62, .78)
        chin = V(.045, -.17, CHIN - .005)
        f.joint('Prop', chin, 'Chest')
        f.own('Prop')
        top = chin + along * .50
        a, n, r = soundbox(f, 'violin', VIOLIN, top, along, face, .50, .36, .07, 'varnish')
        f.block(top + a * .10 + n * .012, r, a, (.045, .24, .035), flat_uv('rosewood'))
        f.limb([top + a * .21 - n * .01, top + a * .27 - n * .0, top + a * .29 - n * .035], (.02, .024, .022), flat_uv('varnish'), caps=(None, flat_uv('varnish')))
        arm(f, 'L', top + a * .13 - n * .085 + V(-.02, .03, -.02), V(.5, 0, -1), grip=top + a * .14 + n * .02)
        contact = top - a * .24 + n * .055
        b = r if r[0] < 0 else -r                # the bow lies across the strings, its heel toward the right hand
        b = unit(b + n * .10)
        heel = contact + b * .20
        arm(f, 'R', heel + b * .05 - n * -.03 + V(-.04, .07, .0), V(-.6, .1, -1), grip=heel)
        f.joint('Bow', heel, 'HandR')
        f.own('Bow').limb([heel + b * .05, heel - b * .70], (.014, .011), flat_uv('rosewood'), n=4, ref=n, caps=(flat_uv('silver'), flat_uv('rosewood')))
        f.limb([heel + b * .02 - n * .03, heel - b * .68 - n * .018], (.011, .011), flat_uv('shirt'), n=4, ref=n, caps=(flat_uv('shirt'), flat_uv('shirt')))
        f.block(heel - n * .018, b, n, (.06, .045, .025), flat_uv('black'))
        f.facts = {'heel': heel, 'bow': b, 'contact': contact}
    else:
        d = unit(V(.66, -.74, .08))
        mouth = V(0, -.225, CHIN + .085)
        f.joint('Prop', mouth, 'Raise')
        f.own('Prop')
        side, up = frame(d, V(1, 0, 0))[0], V(0, 0, 1)
        brass = lambda k, j: atlas_uv('brass', .1 + .8 * abs((k / 3) % 2 - 1), .1 + .15 * j)  # noqa: E731
        at = lambda t, h=0.0, s=0.0: mouth + d * t + up * h + side * s  # noqa: E731
        f.limb([at(0), at(.05), at(.48), at(.60), at(.68), at(.73)], (.028, .018, .02, .04, .09, .165), brass, n=8, ref=up)
        f.limb([at(.73), at(.66), at(.56)], (.163, .075, .02), flat_uv('gold'), n=8, ref=up)   # the bell's inside
        f.limb([at(.16, -.005), at(.13, -.05), at(.16, -.10), at(.44, -.10), at(.47, -.05), at(.44, -.005)], (.015,) * 6, brass, n=5, ref=side)
        for k in (0, 1, 2):
            f.limb([at(.25 + .05 * k, -.13), at(.25 + .05 * k, .055)], (.024, .022), brass, n=6, ref=side, caps=(flat_uv('gold'), flat_uv('silver')))
        arm(f, 'L', at(.235, -.10, .085), V(1, .2, -.9), parent='Raise', grip=at(.30, -.03, .02))
        arm(f, 'R', at(.25, -.02, -.12), V(-1, .1, -.9), parent='Raise', grip=at(.31, .06, -.03))
        f.facts = {'bell': at(.73), 'mouth': mouth, 'along': d}
    return f


# ---- the catrina ----------------------------------------------------------------------------------------------------
SKIRT_BONES = 8
SKIRT = [(1.17, .145), (1.06, .25), (.84, .40), (.58, .53), (.30, .66), (.04, .80)]      # height, radius


def catrina():
    f = trunk(Figure('catrina dancer'))
    magenta, violet = flat_uv('magenta'), flat_uv('violet')
    # the skirt: eight hinges round the waist, each owning a gore, blended with its neighbours
    for i in range(SKIRT_BONES):
        t = 2 * math.pi * i / SKIRT_BONES
        f.joint(f'Skirt{i}', (.14 * math.sin(t), -.14 * math.cos(t), 1.14), 'Hips')
    n = 2 * SKIRT_BONES

    def weights(k, j):
        down = (0, .35, .8, 1, 1, 1)[j]          # the waist stays with the hips
        w = [(f'Skirt{i % SKIRT_BONES}', down * s) for i, s in (((k // 2, 1.0),) if k % 2 == 0 else ((k // 2, .5), (k // 2 + 1, .5)))]
        return [q for q in [('Hips', 1 - down), *w] if q[1] > 0]

    def skirt_ring(z, r, scallop=0.0):
        # corner k at k/16 of a turn from the front, so the even ones sit on the hinges
        return [V(r * (1 + scallop * (k % 2)) * math.sin(2 * math.pi * k / n), -r * (1 + scallop * (k % 2)) * math.cos(2 * math.pi * k / n), z - scallop * .3 * (k % 2)) for k in range(n)]
    rings = [skirt_ring(z, r, .05 * (i / 5)) for i, (z, r) in enumerate(SKIRT)][::-1]
    last = len(rings) - 1
    w = lambda k, j: weights(k, last - j)  # noqa: E731
    # two full drawings round the skirt, mirrored so they meet
    uv = lambda k, j: atlas_uv('skirt', abs((k * 4 / n) % 2 - 1), (.99, .80, .55, .32, .12, 0)[j])  # noqa: E731
    f.own('Hips').loft(rings, uv, weights=w)
    inner = [p * V(.985, .985, 1) + V(0, 0, .004) for p in rings[0]], *([p * V(.96, .96, 1) for p in q] for q in rings[1:4])
    f.loft(inner[::-1], flat_uv('dark'), weights=lambda k, j: weights(k, last - (3 - j)))      # the lining, seen when it flares
    for s in (-1, 1):                            # her boots and ankles, seen under the hem when it lifts
        f.own('Hips').limb([(s * .11, 0, .62), (s * .11, 0, .17)], (.05, .04), flat_uv('bone'))
        f.limb([(s * .11, 0, .24), (s * .11, 0, .09)], (.055, .06), flat_uv('violet'), caps=(flat_uv('violet'), None))
        f.loft([[V(s * .11 + a * q, b * q, z) for a, b in ((-.045, -.20), (.045, -.20), (.06, -.05), (.055, .08), (-.055, .08), (-.06, -.05))] for z, q in ((0, 1), (.04, 1), (.10, .75))],
               flat_uv('violet'), cap0=flat_uv('violet'), cap1=flat_uv('violet'))
    # the bodice and its ruffle, bare shoulders of bone
    m = 12
    f.own('Chest').loft([ring(0, 0, z, rx, ry, m) for z, rx, ry in ((1.12, .145, .12), (1.20, .135, .11), (1.36, .17, .13), (1.50, .205, .135))],
                        lambda k, j: atlas_uv('skirt', abs((k * 4 / m) % 2 - 1), .33 - .1 * j), cap0=magenta, cap1=violet)
    f.loft([ring(0, 0, z, rx, ry, m) for z, rx, ry in ((1.39, .30, .20), (1.47, .29, .19), (1.545, .20, .125))],
           lambda k, j: atlas_uv('skirt', abs((k * 4 / m) % 2 - 1), (.27, .12, .02)[j]))
    f.loft([ring(0, 0, z, rx, ry, m)[::-1] for z, rx, ry in ((1.39, .295, .195), (1.47, .20, .12))], violet)
    f.loft([ring(0, 0, z, rx, ry, m) for z, rx, ry in ((1.09, .165, .14), (1.16, .16, .135))], flat_uv('orange'))
    bone = flat_uv('bone')
    f.limb([(-.27, 0, 1.60), (0, -.01, 1.625), (.27, 0, 1.60)], (.045, .05, .045), bone, ref=V(0, 0, 1), caps=(bone, bone))
    f.loft([ring(0, 0, z, rx, ry, 8) for z, rx, ry in ((1.52, .16, .09), (1.63, .07, .05))], bone)
    neck(f)
    # the face as drawn, hair, flowers and earrings; the back of the head is hair
    skull(f, 'face', FACE, centre_z=CHIN + .255, back='hair', rings=[(.66, (.5, .55), .10), (.40, (.5, .55), .155)], w=.56, h=.60)
    for s in (-1, 1):                            # earrings
        f.block((s * .205, -.05, CHIN + .125), (1, 0, 0), (0, 0, 1), (.036, .085, .036), flat_uv('gold'))
    hat(f)
    # the left arm offered to the square, the right one with the fan
    arm(f, 'L', V(.60, -.38, 1.84), V(.4, .1, -1), sleeve=None, grip=V(.70, -.50, 1.93), r=(.05, .04, .034))
    wrist = V(-.47, -.36, 1.50)
    arm(f, 'R', wrist, V(-.5, .2, -1), sleeve=None, grip=V(-.50, -.41, 1.62), r=(.05, .04, .034))
    for s, side in ((1, 'L'), (-1, 'R')):        # a violet puff at each shoulder
        f.own('UpperArm' + side)
        p, e = (np.array(f.joints[b + side][0]) for b in ('UpperArm', 'Forearm'))
        d = unit(e - p)
        f.limb([p - d * .03, p + d * .05, p + d * .15], (.05, .095, .055), violet, n=8, caps=(violet, violet))
    f.joint('Fan', wrist + V(-.03, -.05, .12), 'HandR')
    fan(f.own('Fan'), wrist + V(-.03, -.06, .11))
    f.facts = {}
    return f


def hat(f):
    """A very wide brim of silk flowers, dipping to one side, two plumes behind."""
    n, z = 18, CHIN + .47
    roll, back = .10, .17
    Rm = transforms(type('J', (), {'joints': {'h': ((0, 0, 0), None)}}), {('h', 'x'): -back / (2 * math.pi), ('h', 'y'): roll / (2 * math.pi)})['h'][0]
    T = lambda x, y, h: Rm @ V(x, y, h) + V(0, .04, z)  # noqa: E731
    R = lambda r, h: [T(r * math.sin(t), -r * math.cos(t), h + .03 * math.cos(2 * t) * (r / .7)) for t in (2 * math.pi * (k - .5) / n for k in range(n))]  # noqa: E731
    rings, drawn = [(.19, 0), (.48, .02), (.72, -.02)], [.18, .36, .47]
    uv = lambda k, j: atlas_uv('hat', .5 + drawn[j] * math.sin(2 * math.pi * (k - .5) / n), .5 + drawn[j] * math.cos(2 * math.pi * (k - .5) / n))  # noqa: E731
    f.loft([R(*q) for q in rings[::-1]], lambda k, j: uv(k, 2 - j))
    f.loft([R(r, h - .015) for r, h in rings], flat_uv('violet'), cap0=flat_uv('violet'))
    f.loft([R(.72, -.035), R(.72, -.02)], flat_uv('orange'))
    f.loft([R(.20, -.01), R(.20, .16), R(.15, .22)], lambda k, j: atlas_uv('hat', .5 + .12 * math.sin(2 * math.pi * k / n), .46 + .1 * (j / 2)),
           cap1=[atlas_uv('hat', .5 + .1 * math.sin(2 * math.pi * k / n), .44 + .1 * math.cos(2 * math.pi * k / n)) for k in range(n)])
    # silk flowers round the front of the crown: (turn from the front in degrees, size, which drawing)
    rose, peony = ('face', (.245, .075), .085), ('face', (.115, .215), .085)
    for deg, r, (cell, at, size) in ((0, .135, peony), (-34, .12, rose), (34, .125, rose), (-68, .11, peony), (70, .105, peony), (-102, .10, rose), (104, .10, rose)):
        t = math.radians(deg)
        out = V(math.sin(t), -math.cos(t), .55)
        f.bloom(T(.235 * math.sin(t), -.235 * math.cos(t), .085), Rm @ out, r, cell, at, size)
    for colour, x, lean in (('violet', -.10, -.30), ('orange', .02, -.12)):
        spine = [T(x, .10, .10), T(x + lean * .5, .18, .34), T(x + lean * 1.3, .24, .44), T(x + lean * 2.1, .28, .36)]
        f.limb(spine, (.035, .085, .085, .02), flat_uv(colour), n=6, ref=V(0, -1, .2), caps=(None, flat_uv(colour)), squash=.3)


def fan(f, pivot):
    """The open fan, its drawing on both sides, held upright and turned a little to the square."""
    size, hub = .70, (.5, .70)
    right, up = unit(V(1, -.25, .12)), unit(V(-.12, -.10, 1))
    face = np.cross(right, up)
    P = lambda u, v, d: pivot + right * (u - hub[0]) * size + up * (hub[1] - v) * size + face * d  # noqa: E731
    edge = [(.035, .47), (.08, .30), (.20, .155), (.35, .085), (.50, .065), (.65, .085), (.80, .155), (.92, .30), (.965, .47)]
    low = [(.56, .735), (.44, .735)]
    fold = lambda k: .012 * (k % 2)  # noqa: E731
    pts = [(e, fold(k)) for k, e in enumerate(edge)] + [(e, 0) for e in low]
    c = (.5, .62)
    for k in range(len(pts)):
        (a, da), (b, db) = pts[k], pts[(k + 1) % len(pts)]
        uvs = [atlas_uv('fan', *t) for t in (b, a, c)]
        f.poly([P(*b, db), P(*a, da), P(*c, 0)], uvs)
        f.poly([P(*a, da - .012), P(*b, db - .012), P(*c, -.012)], [uvs[1], uvs[0], uvs[2]])


# ---- the Xoloitzcuintli ---------------------------------------------------------------------------------------------
DOG = [(.50, .19), (.615, .235), (.70, .29), (.735, .46), (.715, .62), (.64, .76), (.58, .835), (.44, .835), (.37, .76), (.29, .62), (.27, .46), (.305, .29), (.385, .235)]
EARS = ([(.155, .015), (.24, .07), (.325, .215), (.385, .25), (.30, .42), (.17, .36), (.125, .15)],
        [(.865, .015), (.89, .15), (.84, .36), (.705, .42), (.615, .25), (.685, .215), (.78, .07)])
DOG_SCALE, DOG_CHIN = .66, .67


def xolo(part, neck_at=(-0.06, 0.74)):
    """The dog standing at its door, 1.2 m to its ears: the body with its marigold garland, or the head as drawn, which
    nods about neck_at (y, z). Two rigid models on the clock's pivots (marigold_clock.py)."""
    f = Figure('xolo ' + part)
    skin = lambda k, j: atlas_uv('skin', abs((k / 5) % 2 - 1), .1 + .8 * ((j * .37) % 1))  # noqa: E731
    if part == 'body':
        f.joint('Body', (0, 0, 0))
        f.own('Body')
        end = flat_uv('skin')
        f.limb([(0, .50, .44), (0, .42, .47), (0, .20, .46), (0, .0, .49), (0, -.10, .50)], (.07, .155, .135, .175, .09), skin, n=10, ref=V(0, 0, 1), caps=(end, end))
        f.limb([(0, -.0, .48), (0, -.05, .62), (0, -.06, .80)], (.165, .125, .115), skin, n=10, ref=V(0, -1, 0), caps=(end, end))
        for s in (-1, 1):
            f.limb([(s * .095, -.02, .54), (s * .115, -.05, .30), (s * .12, -.06, .05)], (.065, .05, .042), skin, n=6, caps=(end, end))
            f.limb([(s * .09, .38, .53), (s * .12, .40, .38), (s * .13, .46, .22), (s * .13, .40, .05)], (.07, .085, .045, .042), skin, n=6, caps=(end, end))
            for y in (-.09, .37):
                f.loft([[V(s * .12 + a * q, y + b * q, z) for a, b in ((-.04, -.075), (.04, -.075), (.055, -.02), (.05, .06), (-.05, .06), (-.055, -.02))] for z, q in ((0, 1), (.045, 1), (.075, .7))],
                       end, cap0=end, cap1=end)
        for k in range(12):                      # the marigold garland, heavier in front
            t = 2 * math.pi * k / 12
            x, y = .165 * math.sin(t), -.045 - .165 * math.cos(t)
            f.bloom((x, y, .655 - .055 * math.cos(t)), (math.sin(t), -math.cos(t), .55), .088, 'garland', (.51, .475), .10)
        return f.weld()
    f.joint('Head', (0, neck_at[0], neck_at[1]))
    f.own('Head')
    place = lambda u, v, d: V((u - .5) * DOG_SCALE, -.06 - d, DOG_CHIN + (.835 - v) * DOG_SCALE)  # noqa: E731
    # the brow comes forward, then the long muzzle with the drawn smile on it, then the nose
    f.relief('dog', DOG, [(.62, (.5, .58), .10), (.36, (.505, .74), .22), (.20, (.505, .64), .29)], place, flat_uv('skin'), .17)
    for ear in EARS:                             # thin ears, a little hollow in front and ridged behind
        c = tuple(sum(q[i] for q in ear) / len(ear) for i in (0, 1))
        for k in range(len(ear)):
            a, b = ear[k], ear[(k + 1) % len(ear)]
            f.poly([place(*b, -.02), place(*a, -.02), place(*c, -.045)], [atlas_uv('dog', *t) for t in (b, a, c)])
            f.poly([place(*a, -.02), place(*b, -.02), place(*c, -.085)], flat_uv('skin'))
    return f.weld()


PERFORMERS = {'guitarist': lambda: musician('guitarist').weld(), 'violinist': lambda: musician('violinist').weld(),
              'trumpeter': lambda: musician('trumpeter').weld(), 'catrina dancer': lambda: catrina().weld()}


# ---- each one's own move, as single poses for the design sheet and the tests -----------------------------------------
def bow_stroke(f, s):
    """The violinist's right arm with the bow drawn s metres along itself, its line across the strings unchanged."""
    heel, b = f.facts['heel'], f.facts['bow']
    pts = np.array([heel, heel - b * .5, heel + V(0, 0, .2)])
    chain = [(j + 'R', a) for j in ('UpperArm', 'Forearm', 'Hand') for a in 'xyz']
    return reach(f, chain, 'Bow', pts, pts + b * s)


def signature(f):
    """(name, pose) of the move that is this performer's alone."""
    if f.name == 'guitarist':
        return 'strums and sways', {('Hips', 'y'): .018, ('Chest', 'y'): -.03, ('Head', 'y'): .035, ('Head', 'x'): .02, ('ForearmR', 'y'): -.05, ('HandR', 'y'): -.05}
    if f.name == 'violinist':
        return 'draws a long bow, up on the toes', {**bow_stroke(f, .13)[0], ('Head', 'y'): .03, ('FootL', 'x'): .06, ('FootR', 'x'): .06}
    if f.name == 'trumpeter':
        return 'leans back, bell to the sky', {('Chest', 'x'): -.03, ('Raise', 'x'): -.085}
    flare = {}
    for i in range(SKIRT_BONES):                 # each gore swings out about the hinge's own tangent
        t = 2 * math.pi * i / SKIRT_BONES
        flare[f'Skirt{i}', 'x'], flare[f'Skirt{i}', 'y'] = -.035 * math.cos(t), -.035 * math.sin(t)
    return 'turns, the skirt flaring', {**flare, ('Chest', 'z'): .03, ('Head', 'z'): -.03, ('Head', 'y'): .02, ('UpperArmL', 'y'): .025}


def placed(f, at):
    """The figure standing at a point of the level (Scene.add then puts its origin back at its own pivot)."""
    f.vertices = [tuple(a + b for a, b in zip(v, at)) for v in f.vertices]
    return f


def problems(f):
    """What would stop the figure working: too many bones, a loose vertex, a sliver, a foot through the floor."""
    bad = []
    if not 1 <= len(f.joints) <= 30:
        bad.append(f'{len(f.joints)} bones')
    for w in f.weights:
        if not 1 <= len(w) <= 4 or abs(sum(k for _, k in w) - 1) > 1e-6 or any(b not in f.joints for b, _ in w):
            bad.append(f'weights {w}')
            break
    P = np.array(f.vertices)
    A = [np.linalg.norm(np.cross(P[b] - P[a], P[c] - P[a])) for a, b, c in f.faces]
    if min(A) < 1.5e-4:
        bad.append(f'a sliver of {min(A):.1e}')
    if 'Hips' in f.joints and P[:, 2].min() < -1e-6:
        bad.append(f'below the floor by {-P[:, 2].min():.3f} m')
    return [f'{f.name}: {b}' for b in bad]


if __name__ == '__main__':
    for f in [*(make() for make in PERFORMERS.values()), xolo('body'), xolo('head')]:
        P = np.array(f.vertices)
        print(f'{f.name:15} {f.triangles():5} triangles {len(f.vertices):5} vertices {len(f.joints):3} bones  {np.round(P.min(0), 2)} to {np.round(P.max(0), 2)}', *problems(f))
        if f.name == 'violinist':
            print('   bow strokes:', *(f'{s:+.2f} m misses by {bow_stroke(f, s)[1] * 1000:.1f} mm;' for s in (-.12, 0, .13)))
