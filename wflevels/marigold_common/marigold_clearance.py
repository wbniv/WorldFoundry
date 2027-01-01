"""Marigold kit: the build gate that the Journey and its near plane clear the scenery, and the front view sees the whole show.

Both villages run it on their own layout, camera and models.

Plan "Shape and camera" (Clearance) and HOWTO D3 and D5. Samples every leg of the director's spline
(Camera.coefficients, 161 samples a leg): the eye keeps EYE_CLEAR from every surface (every house standing, the
maximum, and any backdrop trial standing), and rays through the corners, edge midpoints and centre of the view
pyramid at the engine's 60 degree vertical field and 16:9 frame hit nothing within NEAR_DEPTH along the view axis.
NEAR_DEPTH is the plan's pad (0.6 m), five times the 0.12 m hither, so the near plane never meets geometry and no
wall comes nearer than that into the frame. Yule Lads' Cove tests the pyramid's first metre; here that is not
possible on the plan's route, whose west alley and back lane are about 2 m wide beside the clock house's 11 m walls
(the side rays reach 1.03 m off the axis at 1 m), so the report also counts the rays that meet something within
1 m, for information. Then, from the front eye, nothing static stands between the eye
and the dial, the aperture, the hatch, each bay's figure and each mark. The figures are left out as obstacles (they
move from Phase 3). NumPy only, so it runs inside the Blender export (generate.py) and in the test container alike;
the ray and distance code is Yule Lads' Cove's (wflevels/iceland_cuckoo_village/clearance.py).

    report = check(layout, camera, models)      # raises ValueError on a failure
"""
import math

import numpy as np

from marigold_mesh import turn

EYE_CLEAR = 0.6                   # the plan's CAM_PAD
NEAR_DEPTH = 0.6                  # how far ahead the frustum must be empty (see the module doc)
MOVERS = ('Performer', 'Xolo')   # not obstacles: the figures leave their bays and the niche


def triangles(models):
    tris = []
    for name, (mesh, origin, _, *turned) in models.items():
        if name.startswith(MOVERS):
            continue
        P = turn(origin[0], origin[1], turned[0] if turned else 0)
        pts = [P(x, y, z + origin[2]) for x, y, z in mesh.vertices]
        for face in mesh.faces:
            for i in range(1, len(face) - 1):
                tris.append((pts[face[0]], pts[face[i]], pts[face[i + 1]]))
    t = np.array(tris, dtype=float)
    return t[:, 0], t[:, 1], t[:, 2]


REACH = 2.0                      # the longest view-pyramid ray is 1.55 m, so a leg needs only the triangles this near it


class World:
    def __init__(self, models):
        self._set(*triangles(models))

    def near(self, points, reach=REACH):
        """The triangles whose boxes come within reach of the points' box, as a World of their own."""
        lo, hi = np.min(points, axis=0) - reach, np.max(points, axis=0) + reach
        t = np.stack([self.a, self.b, self.c])
        keep = np.all((t.max(0) >= lo) & (t.min(0) <= hi), axis=1)
        out = World.__new__(World)
        out._set(self.a[keep], self.b[keep], self.c[keep])
        return out

    def _set(self, a, b, c):
        self.a, self.b, self.c = a, b, c
        self.e1, self.e2 = self.b - self.a, self.c - self.a
        n = np.cross(self.e1, self.e2)
        self.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

    def hit(self, origin, direction, length):
        """Does the segment origin + s * direction (|direction| = 1, 0 < s < length) touch any triangle?"""
        o, d = np.asarray(origin, float), np.asarray(direction, float)
        p = np.cross(d, self.e2)
        det = np.einsum('ij,ij->i', self.e1, p)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        tv = o - self.a
        u = np.einsum('ij,ij->i', tv, p) * inv
        q = np.cross(tv, self.e1)
        v = (q @ d) * inv
        s = np.einsum('ij,ij->i', self.e2, q) * inv
        return bool(np.any(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (s > 1e-6) & (s < length)))

    def nearest(self, point):
        """Distance from point to the nearest triangle."""
        p = np.asarray(point, float)
        dist = np.einsum('ij,ij->i', p - self.a, self.n)
        proj = p - dist[:, None] * self.n
        v0, v1, v2 = self.e1, self.e2, proj - self.a
        d00, d01, d11 = (np.einsum('ij,ij->i', v0, v0), np.einsum('ij,ij->i', v0, v1), np.einsum('ij,ij->i', v1, v1))
        d20, d21 = np.einsum('ij,ij->i', v2, v0), np.einsum('ij,ij->i', v2, v1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        bv, bw = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        inside = (bv >= 0) & (bw >= 0) & (bv + bw <= 1)
        best = np.where(inside, np.abs(dist), np.inf)

        def seg(a, b):
            ab = b - a
            t = np.clip(np.einsum('ij,ij->i', p - a, ab) / np.maximum(np.einsum('ij,ij->i', ab, ab), 1e-18), 0, 1)
            return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
        best = np.minimum(best, np.minimum(seg(self.a, self.b), np.minimum(seg(self.b, self.c), seg(self.c, self.a))))
        return float(best.min(initial=REACH))


def frame_axes(eye, look):
    f = np.asarray(look, float) - np.asarray(eye, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, (0.0, 0.0, 1.0))
    r /= np.linalg.norm(r)
    return f, r, np.cross(r, f)


def check(L, camera, models, verbose=True):
    D = L.D
    world = World(models)
    nearest, samples, bad, within_1m = float('inf'), 0, {}, 0
    half = math.tan(math.radians(L.FOV_V / 2))
    for leg in range(len(L.JOURNEY)):
        co = camera.coefficients(leg)
        poses = [[((a * u + b) * u + c) * u + d for a, b, c, d in co] for u in (step / 160 for step in range(161))]
        near = world.near([pose[:3] for pose in poses])
        for step, pose in enumerate(poses):
            u = step / 160
            eye = np.array(pose[:3])
            f, r, up = frame_axes(eye, pose[3:])
            distance = near.nearest(eye)
            nearest = min(nearest, distance)
            if distance < EYE_CLEAR:
                bad.setdefault(leg, []).append((round(u, 3), tuple(round(c, 2) for c in eye), f'eye {distance:.2f} m'))
                continue
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    ray = f + r * (x * half * 16 / 9) + up * (y * half)
                    length = float(np.linalg.norm(ray))
                    samples += 1
                    if near.hit(eye, ray / length, length * NEAR_DEPTH):
                        bad.setdefault(leg, []).append((round(u, 3), tuple(round(c, 2) for c in eye), f'near plane {x},{y}'))
                    elif near.hit(eye, ray / length, length):
                        within_1m += 1
    for leg, hits in bad.items():
        print(f'Journey leg {leg} ({L.JOURNEY_NAMES[leg]} to {L.JOURNEY_NAMES[(leg + 1) % len(L.JOURNEY)]}): '
              f'{len(hits)} failing samples, u {hits[0][0]:.2f}..{hits[-1][0]:.2f}; first {hits[0]}, last {hits[-1]}')
    if bad:
        raise ValueError(f'Journey clearance failed on legs {sorted(bad)}')
    # the front view: nothing static between the eye and what the show needs seen (D3)
    eye = np.array(L.FRONT[:3])
    C, H, A = D.CLOCK, D.HATCH, D.DAYNIGHT
    targets = [('dial centre', (C['x'], C['face_y'] - 0.2, C['dial_z']))]
    targets += [(f'dial rim {i}', (C['x'] + 0.9 * C['dial_r'] * math.sin(i * math.tau / 8), C['face_y'] - 0.2,
                                    C['dial_z'] + 0.9 * C['dial_r'] * math.cos(i * math.tau / 8))) for i in range(8)]
    targets += [('aperture', (A['x'], C['face_y'] - 0.2, A['z'])), ('hatch', (H['x'], C['face_y'] - 0.2, H['z']))]
    targets += [(f'bay {b["n"]} figure', (b['x'], b['y'] - 0.4, 1.9)) for b in D.BAYS]
    targets += [(f'mark {k + 1}', (x, y, 0.6)) for k, (x, y) in enumerate(D.MARKS)]
    targets += [(f'loop {k}', (x, y, 1.0)) for k, (x, y) in enumerate(D.LOOP)]
    hidden = []
    for label, target in targets:
        ray = np.asarray(target) - eye
        length = float(np.linalg.norm(ray))
        if world.hit(eye, ray / length, length - 0.15):
            hidden.append(label)
    if hidden:
        raise ValueError(f'the front view does not see: {hidden}')
    report = {'eye_min': nearest, 'near_plane_samples': samples, 'within_1m': within_1m, 'front_targets': len(targets),
              'triangles': len(world.a), 'legs': len(L.JOURNEY), 'samples_per_leg': 161}
    if verbose:
        print(f'Journey clearance: {len(L.JOURNEY)} legs x 161 samples of the spline; {nearest:.2f} m minimum eye '
              f'distance (>= {EYE_CLEAR}); {samples} view-pyramid rays clear within {NEAR_DEPTH} m ({within_1m} meet '
              f'something between {NEAR_DEPTH} and 1 m); the front view sees all {len(targets)} '
              f'targets (dial, aperture, hatch, 4 bays, 4 marks, 16 loop points); {len(world.a)} static triangles')
    return report

