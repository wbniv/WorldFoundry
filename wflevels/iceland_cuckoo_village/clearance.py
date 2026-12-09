"""Build gate: the Journey and its near plane clear the scenery, and the front view sees the whole show.

Plan "Shape and camera" and HOWTO D3 and D5. Samples every leg of the route (timeline.coefficients): the eye keeps
EYE_CLEAR from every surface (all 24 houses standing, the worst case of the Houses setting), and rays through the
desktop near plane's corners and centre hit nothing. Then, from the front eye, nothing static stands between the
eye and the dial, the hatch, the puffin's shelf, each lad at home and each mark. NumPy only, so it runs inside the
Blender export (generate.py) and in the test container alike.

    report = check(scene.build().models)      # raises ValueError on a failure
"""
import math

import numpy as np

import layout as L
import timeline as tl

EYE_CLEAR = 0.6
STATIC_MOVERS = ('Boat', 'Sea')               # moving, but only by centimetres: kept as obstacles at rest


def triangles(models):
    tris = []
    for name, (mesh, origin, _) in models.items():
        if name.startswith(('Lad', 'Prop', 'Gate', 'Hatch', 'Puffin', 'minute_hand', 'hour_hand', 'Lit', 'Dial', 'Wave',
                            'FallStreaks')):
            continue
        pts = [tuple(a + b for a, b in zip(p, origin)) for p in mesh.vertices]
        for face in mesh.faces:
            for i in range(1, len(face) - 1):
                tris.append((pts[face[0]], pts[face[i]], pts[face[i + 1]]))
    t = np.array(tris, dtype=float)
    return t[:, 0], t[:, 1], t[:, 2]


class World:
    def __init__(self, models):
        self.a, self.b, self.c = triangles(models)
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
        # barycentric test of the projection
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
        return float(best.min())


def frame_axes(eye, look):
    f = np.asarray(look, float) - np.asarray(eye, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, (0.0, 0.0, 1.0))
    r /= np.linalg.norm(r)
    return f, r, np.cross(r, f)


def check(models, verbose=True):
    world = World(models)
    nearest, samples, bad, dome = float('inf'), 0, {}, 0.0
    half = math.tan(math.radians(L.FOV_V / 2))
    for leg in range(len(L.JOURNEY)):
        co = tl.coefficients(leg)
        for step in range(161):
            u = step / 160
            pose = [((a * u + b) * u + c) * u + d for a, b, c, d in co]
            eye = np.array(pose[:3])
            f, r, up = frame_axes(eye, pose[3:])
            distance = world.nearest(eye)
            nearest = min(nearest, distance)
            sky = L.SKY
            inside = (eye[0] ** 2 + eye[1] ** 2) / sky['radius'] ** 2 + ((eye[2] - sky['centre_z']) / sky['height']) ** 2
            dome = max(dome, inside)
            if inside > 0.8:                                  # well inside the dome, so its far side is never close
                bad.setdefault(leg, []).append((round(u, 3), tuple(round(c, 2) for c in eye), f'dome {inside:.2f}'))
            if distance < EYE_CLEAR:
                bad.setdefault(leg, []).append((round(u, 3), tuple(round(c, 2) for c in eye), f'eye {distance:.2f} m'))
                continue
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    ray = f + r * (x * half * 16 / 9) + up * (y * half)
                    length = float(np.linalg.norm(ray))
                    samples += 1
                    if world.hit(eye, ray / length, length + .10):
                        bad.setdefault(leg, []).append((round(u, 3), tuple(round(c, 2) for c in eye), f'near plane {x},{y}'))
    for leg, hits in bad.items():
        print(f'Journey leg {leg}: {len(hits)} failing samples, u {hits[0][0]:.2f}..{hits[-1][0]:.2f}; first {hits[0]}, '
              f'last {hits[-1]}')
    if bad:
        raise ValueError(f'Journey clearance failed on legs {sorted(bad)}')
    # the front view: nothing static between the eye and what the show needs seen
    eye = np.array(L.FRONT[:3])
    d = L.DIAL
    targets = [('dial centre', (d['x'], d['y'] - 0.1, d['z']))]
    targets += [(f'dial rim {i}', (d['x'] + 0.9 * d['r'] * math.sin(i * math.tau / 8), d['y'] - 0.1,
                                    d['z'] + 0.9 * d['r'] * math.cos(i * math.tau / 8))) for i in range(8)]
    h = L.HATCH
    targets += [('hatch', (h['x'], h['y'] - 0.1, h['z'])), ('puffin', (h['x'], L.PUFFIN_READY_Y, L.SHELF_Z + 0.35))]
    for k, cast in enumerate(L.CAST):
        hx, hy = L.HOME[k]
        targets.append((f'lad {k + 1} at home', (hx, hy, cast['height'] * 0.75)))
        mx, my = L.MARKS[k]
        targets.append((f'mark {k + 1}', (mx, my, 0.6)))
    hidden = []
    for label, target in targets:
        ray = np.asarray(target) - eye
        length = float(np.linalg.norm(ray))
        if world.hit(eye, ray / length, length - 0.15):
            hidden.append(label)
    if hidden:
        raise ValueError(f'the front view does not see: {hidden}')
    report = {'eye_min': nearest, 'near_plane_samples': samples, 'front_targets': len(targets),
              'triangles': len(world.a), 'dome': dome}
    if verbose:
        print(f'Journey clearance: {nearest:.2f} m minimum eye distance; {samples} near-plane samples clear; '
              f'the front view sees all {len(targets)} targets (dial, hatch, puffin, 13 lads, 13 marks); '
              f'{len(world.a)} static triangles; the route stays within {math.sqrt(dome) * 100:.0f} % of the skydome\'s radius')
    return report


if __name__ == '__main__':
    import scene
    check(scene.build().models)
