"""Z-fighting checks for a cuckoo clock village: faces that share a plane, and flat layers stacked too close.

The standard is docs/howto/cuckoo-clock-village/smoke-and-translucency.md ("Coplanar faces and stacked layers").
Plain Python on any mesh with `vertices`, `faces` and `colors` (wflevels/clock_common/clock_mesh.py), so a village's
tests can run them on the generator's output before a Blender build.

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/smoke-and-translucency')
    import zfight as Z
    Z.check_scene([('Tower', mesh, (0, 0, 0))])                  # strict export check
    assert Z.coplanar_overlaps(mesh) == []                          # within one model
    assert Z.stacked_problems(Z.upward_faces(water, colors={'water'}), Z.upward_faces(glints)) == []

`coplanar_overlaps` is Yule Lads' Cove's check (tests/test_iceland_cuckoo_village_faces.py), copied unchanged.
`stacked_problems` generalises the rule the Dutch village, Lantern Bridge and Cloudgate Gompa each fixed by hand
(decals and paving a centimetre over what they lie on flickered on cast1) into one check across models.
"""
from __future__ import annotations

from collections import defaultdict
import math
from typing import Iterable, List, Optional, Sequence, Tuple

PLANE = 1e-4          # metres: faces this close to one plane are coplanar for a 24-bit depth buffer at TV distance
AREA = 1e-6           # square metres of overlap that count
GAP = .03             # metres: the least height between stacked flat layers. 1 cm flickered on cast1 at about 25 m
                      # (Lantern Bridge, the Dutch village); 3 cm is what every fixed layer uses. Not a measured threshold.


# ---- polygon helpers (from the Yule Lads' Cove check) ---------------------------------------------------------------
def _normal(points):
    """Newell's normal of a planar polygon, unit length."""
    nx = ny = nz = 0.0
    for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:] + points[:1]):
        nx += (y0 - y1) * (z0 + z1)
        ny += (z0 - z1) * (x0 + x1)
        nz += (x0 - x1) * (y0 + y1)
    n = math.sqrt(nx * nx + ny * ny + nz * nz)
    return None if n < 1e-12 else (nx / n, ny / n, nz / n)


def _project(points, n):
    """The polygon in the plane's two dominant axes, counter-clockwise."""
    drop = max(range(3), key=lambda k: abs(n[k]))
    a, b = [k for k in range(3) if k != drop]
    poly = [(p[a], p[b]) for p in points]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return poly if area > 0 else poly[::-1]


def _clip(subject, clipper):
    """Sutherland-Hodgman: the part of convex polygon `subject` inside convex counter-clockwise `clipper`."""
    out = subject
    for (ax, ay), (bx, by) in zip(clipper, clipper[1:] + clipper[:1]):
        if not out:
            break
        side = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)  # noqa: E731
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def _area(poly):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))) / 2


def check_scene(models):
    """Reject overlapping, equally oriented faces within and across solid models.

    Supply (name, mesh, world origin) for one simultaneously visible pose.
    Apply rotations and scale to vertices first. Faces must be convex and planar.
    Check even matching colours (UVs can differ) and downward-facing polygons.
    """
    faces = []
    for name, mesh, origin in models:
        for index, face in enumerate(mesh.faces):
            points = [tuple(p + offset for p, offset in zip(mesh.vertices[i], origin)) for i in face]
            normal = _normal(points)
            if normal is None:
                continue
            bounds = tuple((min(axis), max(axis)) for axis in zip(*points))
            faces.append((bounds, normal, points, f'{name}[{index}] {mesh.colors[index]}'))

    # Sweep in X. Bounding boxes include the plane tolerance so bucket
    # boundaries cannot hide a nearly flush pair.
    active = []
    errors = []
    for bounds, normal, points, label in sorted(faces, key=lambda item: item[0][0][0]):
        x = bounds[0][0]
        active = [f for f in active if f[0][0][1] >= x - PLANE]
        y0, y1 = bounds[1]
        z0, z1 = bounds[2]
        for (_, (v0, v1), (w0, w1)), n, pts, tag in active:
            if y1 < v0 - PLANE or v1 < y0 - PLANE or z1 < w0 - PLANE or w1 < z0 - PLANE:
                continue
            if sum(a * b for a, b in zip(normal, n)) < 1 - 1e-8:
                continue
            if any(abs(sum((p[k] - points[0][k]) * normal[k] for k in range(3))) > PLANE for p in pts):
                continue
            overlap = _area(_clip(_project(points, normal), _project(pts, normal)))
            if overlap > AREA:
                errors.append(f'{tag} and {label} near {points[0]} (projected overlap {overlap:.6g} m^2)')
        active.append((bounds, normal, points, label))
    if errors:
        raise ValueError(f'{len(errors)} coplanar face overlaps\n' + '\n'.join(errors[:12]))


# ---- within one model ------------------------------------------------------------------------------------------------
def coplanar_overlaps(mesh, undersides=False):
    """Pairs of differently coloured faces of one model that face the same way in the same plane and overlap:
    [(face i, face j, colour i, colour j, overlap m2, plane point)]. Faces pointing straight down are skipped unless
    `undersides`: they are the bottoms of parts resting on the ground or on another part, which no camera sees.
    Same-coloured pairs are allowed: they sample the same atlas tile, so whichever wins looks the same."""
    buckets = defaultdict(list)
    for i, (face, colour) in enumerate(zip(mesh.faces, mesh.colors)):
        pts = [tuple(mesh.vertices[v]) for v in face]
        n = _normal(pts)
        if n is None or (n[2] < -0.99 and not undersides):
            continue
        d = sum(n[k] * pts[0][k] for k in range(3))
        key = (round(n[0], 3), round(n[1], 3), round(n[2], 3), round(d / PLANE / 10))
        buckets[key].append((i, colour, _project(pts, n), d, pts[0]))
    found = []
    for faces in buckets.values():
        for a in range(len(faces)):
            for b in range(a + 1, len(faces)):
                (i, ci, pi, di, at), (j, cj, pj, dj, _) = faces[a], faces[b]
                if ci == cj or abs(di - dj) > PLANE:
                    continue
                overlap = _area(_clip(pi, pj))
                if overlap > AREA:
                    found.append((i, j, ci, cj, overlap, at))
    return found


# ---- across models: flat layers stacked too close --------------------------------------------------------------------
Flat = Tuple[str, int, float, List[Tuple[float, float]]]      # (model, face index, world z, xy polygon ccw)


def upward_faces(mesh, origin=(0.0, 0.0, 0.0), colors: Optional[Iterable[str]] = None, name: str = '') -> List[Flat]:
    """Every flat, upward-facing face of a model in world space (the model's origin added), optionally only those of
    the given colours. A face counts as flat when its normal is within about 8 degrees of straight up and its corners
    lie within PLANE of one height."""
    keep = set(colors) if colors is not None else None
    ox, oy, oz = origin
    out = []
    for i, (face, colour) in enumerate(zip(mesh.faces, mesh.colors)):
        if keep is not None and colour not in keep:
            continue
        pts = [tuple(mesh.vertices[v]) for v in face]
        n = _normal(pts)
        zs = [p[2] for p in pts]
        if n is None or n[2] < .99 or max(zs) - min(zs) > PLANE:
            continue
        out.append((name or getattr(mesh, 'name', ''), i, sum(zs) / len(zs) + oz,
                    _project([(p[0] + ox, p[1] + oy, 0.0) for p in pts], (0, 0, 1))))
    return out


def stacked_problems(lower: Sequence[Flat], upper: Sequence[Flat], gap: float = GAP):
    """Pairs (lower face, upper face) of flat upward faces that overlap in plan and lie less than `gap` apart in
    height, coplanar included: [(lower model, face, upper model, face, dz m, overlap m2)]. A face is never compared
    with itself. Use it for decals over water, paving over a block, a door's sill over a plinth."""
    found = []
    for lm, li, lz, lp in lower:
        for um, ui, uz, up in upper:
            if (lm, li) == (um, ui):
                continue
            dz = uz - lz
            if abs(dz) >= gap - 1e-9:
                continue
            overlap = _area(_clip(lp, up))
            if overlap > AREA:
                found.append((lm, li, um, ui, dz, overlap))
    return found
