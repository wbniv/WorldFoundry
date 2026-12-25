"""Reproduce the Færy Garden oak bounds check from the generated mesh."""
from collections import Counter
from pathlib import Path
from random import Random
import sys

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[2] / "wflevels/faery_garden"))
import scene  # noqa: E402


def bounds(points):
    return [(min(values), max(values)) for values in zip(*points)]


def near_porch(box, light):
    # The authored radius is sqrt(30). Pad the squared range for rounding.
    return sum(max(0, lo - x, x - hi) ** 2
               for (lo, hi), x in zip(box, light, strict=True)) <= 30.01


garden = scene.Scene()
scene.oak(garden, Random(121))
mesh, origin, _ = garden.models["OldOak"]
points = [tuple(x + c for x, c in zip(v, origin, strict=True)) for v in mesh.vertices]
faces = [[points[i] for i in face] for face in mesh.faces]
lights = [scene.L.porch_position(i) for i in range(12)]

# Front elevation. The renderer tests conservative boxes in eye space,
# so the following world-space counts are diagnostic only.
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="416" viewBox="0 0 960 416" role="img" aria-labelledby="title desc">
<title id="title">Old oak lighting bounds</title>
<desc id="desc">The old oak originally shared one bounding box. Separate boxes fit the upper branches, the trunk with its door and the spreading roots. The geometry stays in place.</desc>
<rect width="960" height="416" rx="12" fill="#f3f6f8"/>
<g font-family="sans-serif" fill="#173746" text-anchor="middle">
<text x="240" y="36" font-size="21" font-weight="bold">Whole oak · default</text>
<text x="720" y="36" font-size="21" font-weight="bold">Three sections · test</text>''']

parts = [
    ("OakBranches", "#35649b", "Branches"),
    ("OakTrunk", "#945209", "Trunk and door"),
    ("OakRoots", "#147151", "Roots"),
]
for offset, groups in [(240, [("OldOak", "#526272", "Whole oak")]), (720, parts)]:
    shapes = []
    for name, color, label in groups:
        ids = garden.oak_faces[name] if name in garden.oak_faces else range(len(faces))
        triangles = [faces[i] for i in ids]
        candidates = Counter(sum(near_porch(bounds(f), light) for light in lights)
                             for f in triangles)
        print(name, len(ids), "triangles,", candidates[0], "clear of all porch lights")
        (x0, x1), _, (z0, z1) = bounds(p for f in triangles for p in f)

        def project(x, z):
            return offset + (x - origin[0]) * 10.6, 340 - z * 10.6

        path = "".join("M" + " ".join("%.1f,%.1f" % project(x, z) for x, _, z in f) + "Z"
                       for f in triangles)
        # Draw the silhouettes with a thin stroke so adjacent faces meet.
        svg.append(f'<path fill="{color}" stroke="{color}" stroke-width=".9" d="{path}"/>')
        x, y = project(x0, z1)
        shapes.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{(x1-x0)*10.6:.1f}" '
                      f'height="{(z1-z0)*10.6:.1f}" stroke="{color}" fill="none" '
                      'stroke-width="2" stroke-dasharray="6 3"/>')
    svg.extend(shapes)
for x, (_, color, label) in zip((592, 721, 854), parts, strict=True):
    svg.append(f'<text x="{x}" y="371" font-size="16" font-weight="bold" fill="{color}">{label}</text>')
svg.append('''<text x="240" y="371" font-size="16">951 triangles in both layouts</text>
<text x="480" y="400" font-size="14">Front elevation · dashed bounds in world space · foliage is a separate mesh group</text>
</g></svg>''')
(OUT / "oak-bounds.svg").write_text("\n".join(svg) + "\n")
