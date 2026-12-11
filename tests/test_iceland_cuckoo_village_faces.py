"""Yule Lads' Cove: no two differently coloured faces share a plane where they overlap (they would fight in the depth
buffer and flicker), and the chimney smoke is the only translucent model.

Will, 2026-12-11: "fix flicker on chimney tops": the basalt stack's top face lay in the plane of the wider dark cap's
top face. Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md, "Chimneys and smoke".

Same-coloured coplanar faces are allowed: they sample the same atlas tile, so whichever wins the depth test looks the
same (the dial's label strokes overlap at their joints, for example).

    python3 -m pytest -q tests/test_iceland_cuckoo_village_faces.py
    python3 tests/test_iceland_cuckoo_village_faces.py        # lists every coplanar overlap in every model
"""
from __future__ import annotations

from collections import defaultdict
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

L, S, M = level_modules.load("iceland_cuckoo_village", "layout", "scene", "materials")
PLANE = 1e-4          # metres: faces this close to one plane are coplanar for a 24-bit depth buffer at TV distance
AREA = 1e-6           # square metres of overlap that count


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


def coplanar_overlaps(mesh, undersides=False):
    """Pairs of differently coloured faces of one model that face the same way in the same plane and overlap:
    [(face i, face j, colour i, colour j, overlap m2, plane point)]. Faces pointing straight down are skipped unless
    `undersides`: they are the bottoms of parts resting on the ground or on another part, which no camera sees."""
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


def chimney_mesh():
    m = S.Mesh("chimney")
    S.chimney(m, 0.0, 0.0, 2.0, 3.0)
    return m


def test_a_chimney_has_no_coplanar_faces_and_its_stack_ends_inside_the_cap():
    m = chimney_mesh()
    assert coplanar_overlaps(m) == []
    top = max(m.vertices[v][2] for f, c in zip(m.faces, m.colors) if c == "basalt" for v in f)
    assert 3.0 - S.CHIMNEY_CAP < top < 3.0, top


def test_the_check_finds_the_old_chimney_top():
    """Mutation: the stack ending at the cap's top plane, as before the fix, is caught."""
    m = S.Mesh("old")
    S.box(m, -0.18, -0.18, 2.0, 0.18, 0.18, 3.0, "basalt")
    S.box(m, -0.22, -0.22, 3.0 - S.CHIMNEY_CAP, 0.22, 0.22, 3.0, "dark")
    found = coplanar_overlaps(m)
    assert len(found) == 1 and {found[0][2], found[0][3]} == {"basalt", "dark"} and abs(found[0][5][2] - 3.0) < 1e-9


def test_houses_and_smoke_have_no_coplanar_faces():
    models = S.build().models
    for name, (mesh, _, _) in models.items():
        if name.startswith(("House", "Smoke")):
            assert coplanar_overlaps(mesh) == [], name


def test_the_smoke_alone_is_translucent():
    """Will, 2026-12-11: "make them translucent". Only the Smoke models take the translucent material, every smoking
    chimney has one, and generate.py gives that material layout.SMOKE_OPACITY."""
    assert 0.0 < L.SMOKE_OPACITY < 1.0
    models = S.build().models
    smoke = sorted(n for n in models if M.material_for(n) == "smoke")
    assert smoke == sorted(f"Smoke{i + 1:02}" for i in L.SMOKES) and smoke
    assert all(M.material_for(n) == "glow" for n in ("DialAM", "DialPM", "RunesAM", "RunesPM", "RomanAM", "RomanPM"))
    source = (ROOT / "wflevels/iceland_cuckoo_village/generate.py").read_text()
    assert re.search(r"smoke\['wf_opacity'\] = L\.SMOKE_OPACITY", source)
    assert "smoke['wf_prelit']" not in source, "the smoke takes the day and night light"


if __name__ == "__main__":
    for name, (mesh, at, _) in S.build().models.items():
        for i, j, ci, cj, area, p in coplanar_overlaps(mesh, undersides="--undersides" in sys.argv):
            print(f"{name}: faces {i} ({ci}) and {j} ({cj}) share a plane at "
                  f"({p[0] + at[0]:.2f}, {p[1] + at[1]:.2f}, {p[2] + at[2]:.2f}), {area * 1e4:.1f} cm2")
