"""What an engine capture of an exported duck should look like, worked out without the engine.

Reads the exported mesh .iff, turns its joints, turns the actor and draws it with the same camera,
in numpy. The pose is written from the rule in docs/howto/pose-rigging.md (rotate about each hinge
on local X, then Y, then Z; children inherit), not from the engine's source, and the drawing samples
the painted atlas, not the cooked one. When a capture and this agree, export, cook, UVs, rig and
heading are all right together.
"""

import struct
from math import cos, pi, radians, sin, tan

import numpy as np

FOV = 60.0  # the engine's vertical field of view, gfx/authored_view.hp
NEAR = 1.0


def chunk(data, name):
    """The payload of a chunk inside MODL."""
    at, end = 8, 8 + struct.unpack_from("<I", data, 4)[0]
    while at < end:
        size = struct.unpack_from("<I", data, at + 4)[0]
        if data[at : at + 4] == name:
            return data[at + 8 : at + 8 + size]
        at += 8 + (size + 3) // 4 * 4
    raise KeyError(name)


def turn(axis, turns):
    c, s = cos(2 * pi * turns), sin(2 * pi * turns)
    return np.array([[[1, 0, 0], [0, c, -s], [0, s, c]], [[c, 0, s], [0, 1, 0], [-s, 0, c]], [[c, -s, 0], [s, c, 0], [0, 0, 1]]][axis])


class Duck:
    def __init__(self, path):
        data = path.read_bytes()
        assert data[:4] == b"MODL", path
        vertices = np.array(list(struct.iter_unpack("<iiIiii", chunk(data, b"VRTX"))), dtype=float)
        self.uv = vertices[:, :2] / 65536
        self.rest = vertices[:, 3:] / 65536
        faces = np.array(list(struct.iter_unpack("<4h", chunk(data, b"FACE"))))
        self.faces = faces[:, :3]
        self.material_flags = struct.unpack_from("<i", chunk(data, b"MATL"))[0]
        self.texture = chunk(data, b"MATL")[8:264].split(b"\0")[0].decode()
        pose = chunk(data, b"POSE")
        version, count, joints, stages = struct.unpack_from("<4I", pose)
        assert (version, count, stages) == (1, len(vertices), 0)
        rows = [struct.unpack_from("<13i", pose, 16 + 52 * j) for j in range(joints)]
        self.parents = [r[0] for r in rows]
        self.pivots = np.array([r[1:4] for r in rows]) / 65536
        self.axes = np.array([r[4:] for r in rows]).reshape(-1, 3, 3) / 65536
        skin = np.frombuffer(pose, np.uint8, count * 8, 16 + 52 * joints).reshape(-1, 8)
        self.weights = np.zeros((count, joints))
        for k in range(4):
            self.weights[np.arange(count), skin[:, k]] += skin[:, 4 + k] / 255

    def posed(self, turns):
        """Vertices in the actor's own frame. turns maps (joint, axis) to turns."""
        frames = []
        for j, (parent, pivot) in enumerate(zip(self.parents, self.pivots)):
            assert np.allclose(self.axes[j], np.eye(3), atol=1e-4)  # bound to the object's own axes
            r = np.eye(3)
            for axis in range(3):
                r = turn(axis, turns.get((j, axis), 0)) @ r
            t = pivot - r @ pivot
            if parent >= 0:
                pr, pt = frames[parent]
                r, t = pr @ r, pr @ t + pt
            frames.append((r, t))
        moved = np.stack([self.rest @ r.T + t for r, t in frames], 1)
        return (moved * self.weights[..., None]).sum(1)

    def owned(self, joint):
        """Vertices carried whole by one joint."""
        return np.flatnonzero(self.weights[:, joint] > 0.999)


class Camera:
    """The engine's fixed 60 degree lens, looking from eye to aim with +Z up."""

    def __init__(self, eye, aim, width, height):
        self.eye, self.width, self.height = np.array(eye, float), width, height
        back = self.eye - np.array(aim, float)
        back /= np.linalg.norm(back)
        right = np.cross((0, 0, 1), back)
        right /= np.linalg.norm(right)
        self.basis = np.array([right, np.cross(back, right), back])
        self.focal = height / 2 / tan(radians(FOV) / 2)

    def project(self, points):
        """Pixel x, pixel y (down) and depth."""
        p = (np.asarray(points) - self.eye) @ self.basis.T
        depth = -p[..., 2]
        return np.stack([self.width / 2 + self.focal * p[..., 0] / depth, self.height / 2 - self.focal * p[..., 1] / depth, depth], -1)

    def on_plane(self, pixel, point, normal):
        """Where the ray through a pixel meets the plane through point: a measurement in world metres."""
        x, y = pixel
        ray = np.array([(x - self.width / 2) / self.focal, (self.height / 2 - y) / self.focal, -1]) @ self.basis
        normal = np.array(normal, float)
        return self.eye + ray * ((np.array(point) - self.eye) @ normal) / (ray @ normal)


def draw(camera, vertices, uv, faces, atlas, ground):
    """Unlit, textured, depth-tested triangles. Returns the picture and the triangle seen at each pixel."""
    h, w = camera.height, camera.width
    picture = np.empty((h, w, 3))
    picture[:] = ground
    nearest, seen = np.full((h, w), np.inf), np.full((h, w), -1)
    screen = camera.project(vertices)
    assert screen[:, 2].min() > NEAR, "nearer than the engine's near plane"
    size = np.array([atlas.shape[1], atlas.shape[0]])
    for index, face in enumerate(faces):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = screen[face]
        area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        x0, x1 = max(int(min(ax, bx, cx)), 0), min(int(max(ax, bx, cx)) + 2, w)
        y0, y1 = max(int(min(ay, by, cy)), 0), min(int(max(ay, by, cy)) + 2, h)
        if abs(area) < 1e-9 or x0 >= x1 or y0 >= y1:
            continue
        px, py = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        b = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / area
        c = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / area
        a = 1 - b - c
        inside = (a >= 0) & (b >= 0) & (c >= 0)
        inverse = a / az + b / bz + c / cz
        depth = 1 / np.where(inside, inverse, 1)
        window = nearest[y0:y1, x0:x1]
        hit = inside & (depth < window)
        if not hit.any():
            continue
        window[hit] = depth[hit]
        at = (a[hit, None] / az * uv[face[0]] + b[hit, None] / bz * uv[face[1]] + c[hit, None] / cz * uv[face[2]]) * depth[hit, None]
        # v counts down from the top of the atlas, as the README says the engine reads it
        u, v = np.clip(at * size, 0, size - 1).astype(int).T
        picture[y0:y1, x0:x1][hit] = atlas[v, u]
        seen[y0:y1, x0:x1][hit] = index
    return picture, seen
