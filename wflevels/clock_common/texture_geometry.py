"""Split convex faces at world-space texture-repeat boundaries.

The cooked textile atlas cannot wrap an individual image, so each fragment is
mapped to a single tile.  Vertices are interpolated in 3D, preserving the face
plane and winding.
"""
import math


def _clip(poly, axis, bound, keep_greater):
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = a[axis] - bound, b[axis] - bound
        ia = da >= -1e-9 if keep_greater else da <= 1e-9
        ib = db >= -1e-9 if keep_greater else db <= 1e-9
        if ia:
            out.append(a)
        if ia != ib:
            t = da / (da - db)
            out.append(tuple(x + t * (y - x) for x, y in zip(a, b)))
    return out


def fragments(vertices, axes, repeat=4.0):
    """Yield (vertices, UVs) for a face; texture origin is stable across faces."""
    poly = [tuple(v) for v in vertices]
    lo = [math.floor(min(v[a] for v in poly) / repeat) for a in axes]
    hi = [math.ceil(max(v[a] for v in poly) / repeat) for a in axes]
    for x in range(lo[0], max(lo[0] + 1, hi[0])):
        for y in range(lo[1], max(lo[1] + 1, hi[1])):
            p = poly
            for axis, n in zip(axes, (x, y)):
                p = _clip(p, axis, n * repeat, True)
                if not p:
                    break
                p = _clip(p, axis, (n + 1) * repeat, False)
                if not p:
                    break
            p = [v for i, v in enumerate(p) if i == 0 or math.dist(v, p[i - 1]) > 1e-8]
            if len(p) > 1 and math.dist(p[0], p[-1]) < 1e-8:
                p.pop()
            if len(p) >= 3:
                area = abs(sum(a[axes[0]] * b[axes[1]] - b[axes[0]] * a[axes[1]]
                               for a, b in zip(p, p[1:] + p[:1])))
                if area < 1e-8:
                    continue
                uv = [(max(0., min(1., (v[axes[0]] - x * repeat) / repeat)),
                       max(0., min(1., (v[axes[1]] - y * repeat) / repeat))) for v in p]
                yield p, uv
