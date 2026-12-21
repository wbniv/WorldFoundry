"""Regenerate review data from the built level. Run in this directory."""

import sys, json, math, struct, collections, csv
from pathlib import Path

base = Path(__file__).resolve().parents[3] / "wflevels/faery_garden"
sys.path.insert(0, str(base))
import layout as L, scene, timeline as tl, materials

new = [
    (-33, 2, 6, 1),
    (35, 13, 6, 0),
    (-30, 24, 6, 2),
    (36, 2, 6, 3),
    (-42, 14, 7, 3),
    (41, 23, 6, 2),
    (-43, 3, 6, 0),
    (34, 24, 5, 1),
]
route = [
    L.FRONT,
    (-15, -20, 10, -19, 5, 4),
    (-28, -11, 6, -28, 6, 3),
    (-43, -8, 7, -41, 7, 3),
    (-51, 6, 8, -40, 16, 3),
    (-50, 15, 9, -30, 21, 3),
    (-50, 0, 10, -27, 12, 3),
    (-34, -6, 10, -22, 10, 3),
    (-17, -5, 10, -12, 6, 8),
    (-3, -13, 8, -3, 10, 6),
    (5, -5, 8, 1, 15, 4),
    (8, 9, 11, 5, 24, 8),
    (11, 1, 10, 16, 16, 3),
    (21, -5, 9, 20, 13, 3),
    (32, -9, 6, 31, 6, 3),
    (46, -8, 7, 38, 12, 4),
    (50, 10, 9, 35, 22, 4),
    (47, 1, 10, 30, 13, 3),
    (32, -7, 10, 24, 15, 3),
    (19, -5, 11, 8, 10, 6),
    (11, -16, 9, -6, 5, 8),
]
data = dict(
    sites=L.SITES + new,
    knots=[L.JOURNEY, route],
    paths=[],
    lengths=[],
    pal={k: "#" + bytes(v).hex() for k, v in materials.PALETTE.items()},
)
original = L.JOURNEY
for pts in data["knots"]:
    L.JOURNEY = pts
    path = [tl.journey(i / 800) for i in range(801)]
    data["paths"].append([[round(x, 3) for x in pt] for pt in path])
    data["lengths"].append(
        round(sum(math.dist(a[:3], b[:3]) for a, b in zip(path, path[1:])))
    )
L.JOURNEY = original


def save():
    Path("survey.js").write_text(
        "const data=" + json.dumps(data, separators=(",", ":")) + ";\n"
    )


import re

flowers = []
bloom = scene.bloom


def track(m, x, y, z, r, key, front=False):
    flowers.append((id(m), x, y, z, r, key, front))
    bloom(m, x, y, z, r, key, front)


scene.bloom = track
s = scene.build()
scene.bloom = bloom
ids = json.loads((base / "actor-map.json").read_text())["indices"]
packed = re.findall(
    r'\[ "([a-z0-9]+)\.iff" \]', (base / "faery_garden.iff.txt").read_text()
)
names = {k.lower(): k for k in ids if k.lower() in packed}
assert (
    set(names)
    == set(packed)
    == {k.lower() for k in s.models}
    | {"gardenskynight", "gardenskyday", "gardenskywarm"}
)
rows = []
wire = {}
# Compare integer export coordinates before any thumbnail rounding.
shapes, files = {}, {}
data["groups"] = {"shape": {}, "file": {}}
for name in names.values():
    d = (base / (name.lower() + ".iff")).read_bytes()
    assert d[:4] == b"MODL"
    i = 8
    ch = {}
    while i < len(d):
        key, n = struct.unpack_from("<4sI", d, i)
        ch[key] = d[i + 8 : i + 8 + n]
        i += 8 + ((n + 3) // 4) * 4
    v = len(ch[b"VRTX"]) // 24
    count = len(ch[b"FACE"]) // 8
    mats = len(ch[b"MATL"]) // 264
    shaders = ch.get(b"MSHD", b"")
    tex = sorted(
        {k.decode() for k in re.findall(rb"[\w]+\.tga", ch[b"MATL"] + shaders)}
    )
    fx = [k for k in ["EMIS", "LMAP", "WATR"] if k.encode() in shaders]
    poses = 1 + struct.unpack_from("<I", ch[b"MRPH"], 4)[0] if b"MRPH" in ch else 0
    # Collapse UV seams for the untextured inspection view, retaining every face.
    verts = list(struct.iter_unpack("<iiIiii", ch[b"VRTX"]))
    origin = tuple(map(min, zip(*(v[3:] for v in verts))))
    positions = [tuple(q - o for q, o in zip(v[3:], origin)) for v in verts]
    oriented = []
    points = {}
    faces = []
    for a, b, c, slot in struct.iter_unpack("<HHHH", ch[b"FACE"]):
        tri = (positions[a], positions[b], positions[c])
        oriented.append(min(tri, tri[1:] + tri[:1], tri[2:] + tri[:2]))
        rgb = struct.unpack_from("<I", ch[b"MATL"], 264 * slot + 4)[0]
        if poses:
            rgb = verts[a][2]
        faces.append(
            [
                *[points.setdefault(verts[i][3:], len(points)) for i in (a, b, c)],
                rgb & 0xFFFFFF,
            ]
        )
    # Preserve winding, scale, and local orientation. Ignore vertex order and UV splits.
    data["groups"]["shape"][name] = shapes.setdefault(tuple(sorted(oriented)), name)
    data["groups"]["file"][name] = files.setdefault(d, name)
    wire[name] = [[[round(v / 65536, 4) for v in xyz] for xyz in points], faces]
    if name in s.models:
        mesh, origin, cell = s.models[name]
        assert count == mesh.triangles() and len(s.poses.get(name, [])) == poses, name
        keys = ", ".join(sorted(set(mesh.colors)))
    else:
        cell = L.SKY[ids[name] - 11]
        keys = "sky"
    rows.append(
        [
            name,
            ids[name],
            count,
            v,
            mats,
            ", ".join(tex) or "—",
            ", ".join(fx) or "—",
            len(ch.get(b"UV2 ", b"")) // 4,
            poses,
            len(d),
            cell,
            keys,
        ]
    )
data["head"] = [
    "Mesh",
    "Actor",
    "Triangles",
    "Vertices",
    "Slots",
    "Textures",
    "Shader",
    "UV2",
    "Poses",
    "IFF bytes",
    "Gate",
    "Source colours / tiles",
]
data["models"] = rows
with open("models.csv", "w") as f:
    csv.writer(f, lineterminator="\n").writerows(
        [data["head"] + ["Shape representative", "File representative"]]
        + [row + [data["groups"][k][row[0]] for k in ("shape", "file")] for row in rows]
    )
with open("unique.csv", "w") as f:
    groups = data["groups"]["shape"]
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(data["head"] + ["Uses", "Names"])
    for name in dict.fromkeys(groups.values()):
        members = [r for r in rows if groups[r[0]] == name]
        group = members[0].copy()
        for idx in [1, 5, 6, 10, 11]:
            group[idx] = ", ".join(
                dict.fromkeys(t for r in members for t in str(r[idx]).split(", "))
            )
        group[9] = sum(r[9] for r in members)
        writer.writerow(group + [len(members), ", ".join(r[0] for r in members)])
print(len(shapes), len(files))
byid = {id(m): k for k, (m, _, _) in s.models.items()}
cnt = collections.Counter()
data["beds"] = []
for i, x, y, z, r, key, front in flowers:
    part = re.sub("[0-9]", "", byid[i])
    cnt[part, key] += 1
    if part in ["Flowers", "Lilies", "Bridge"]:
        data["beds"].append([round(x, 2), round(y, 2)])
data["flowers"] = [[a, b, n] for (a, b), n in sorted(cnt.items())]
data["flowers"] += [["Bell", c, 36] for c in ["lilac", "pink"]]
data["near"] = []
for i, (x, y, w, k) in enumerate(data["sites"]):
    near = []
    for path in data["paths"]:
        best = 0
        for u, v, z, a, b, c in path:
            dx, dy, dz = x - u, y - v, 3 - z
            l = math.hypot(a - u, b - v)
            theta = math.atan2(c - z, l)
            f = ((a - u) * dx + (b - v) * dy) / l
            depth = math.cos(theta) * f + math.sin(theta) * dz
            if dy <= 0 or depth <= 0:
                continue
            sy = (math.cos(theta) * dz - math.sin(theta) * f) / depth
            sx = ((b - v) * dx - (a - u) * dy) / l / depth
            if abs(sx) < 0.72 and abs(sy) < 0.46:
                best = max(
                    best,
                    100
                    * 1.39
                    * 0.86
                    * w
                    / depth
                    / (2 * math.tan(math.pi / 6) * 16 / 9),
                )
        near.append(round(best, 1))
    data["near"].append(near)
    print(
        i + 1,
        near,
        round(
            min(math.hypot(x - u, y - v) - w * 0.5 for u, v, *_ in data["paths"][1]), 1
        ),
    )
data["totals"] = [sum(r[i] for r in rows) for i in (2, 3, 4, 9)]
print(len(rows), data["totals"], data["flowers"], data["lengths"])
import base64, gzip

# Ray-cast the centre of each door through static garden triangles.
import numpy as np

for i, site in enumerate(new):
    scene.house(s, i + 8, *site)
data["origins"] = {k: list(origin) for k, (_, origin, _) in s.models.items()}
for i in range(8, len(data["sites"])):
    for label in ("Cap", "Window"):
        name = label + str(i)
        m, origin, cell = s.models[name]

        def tint(k):
            return int(data["pal"].get(k.lstrip("+"), "#c5b59c")[1:], 16)

        wire[name] = [
            m.vertices,
            [list(face) + [tint(k)] for face, k in zip(m.faces, m.colors)],
        ]

data["views"] = []
for j, path in enumerate(data["paths"]):
    obstacles = []
    for name, (mesh, origin, cell) in s.models.items():
        if name.startswith(
            (
                "Hills",
                "Garden",
                "Crown",
                "Window",
                "Labels",
                "Hand",
                "Hour",
                "Spark",
                "Faery",
                "Tool",
                "Ripple",
                "Fall",
                "Boat",
                "Porch",
            )
        ):
            continue
        if name.startswith("Cap") and int(name[3:]) >= 8 and not j:
            continue
        p = np.array(mesh.vertices) + origin
        if j and name == "Cap3":
            p[:, 2] += 7.5
        obstacles.extend(p[mesh.faces])
    triangles = np.array(obstacles)
    data["views"].append([])
    for x, y, w, k in data["sites"][: 16 if j else 8]:
        door = np.array(
            [x, y - w * 0.43 - 0.27, 1.46 + (7.5 if j and (x, y) == (6, 26) else 0)]
        )
        # Cull geometry above, behind or below all rays.
        tr = (
            triangles[
                (triangles[:, :, 2].min(axis=1) < 12)
                & (triangles[:, :, 1].min(axis=1) < door[1])
                & (triangles[:, :, 2].max(axis=1) > 1.45)
            ]
            - door
        )
        a, b, c = tr.transpose(1, 0, 2)
        normal = np.cross(b - a, c - a)
        determinant = (normal * a).sum(axis=1)
        edges = np.stack([np.cross(a, b), np.cross(b, c), np.cross(c, a)])
        vis = []
        for step in range(0, 800, 4):
            eye = np.array(path[step][:3])
            direction = eye - door
            if direction[1] >= 0:
                continue
            look = np.array(path[step][3:]) - eye
            look /= np.linalg.norm(look)
            side = np.cross(look, [0, 0, 1])
            side /= np.linalg.norm(side)
            depth = -direction @ look
            if (
                depth <= 0
                or abs(direction @ side) > 0.72 * depth
                or abs(direction @ np.cross(side, look)) > 0.46 * depth
            ):
                continue
            edges_hit = edges @ direction
            mask = (edges_hit >= 0).all(axis=0) | (edges_hit <= 0).all(axis=0)
            normal_hit = normal[mask] @ direction
            ratios = determinant[mask] / np.where(normal_hit == 0, 1e-12, normal_hit)
            if not np.any((ratios > 0) & (ratios < 1)):
                vis.append((np.linalg.norm(direction), step))
        data["views"][j].append([len(vis), min(vis)[1] if vis else None])
    print("views", j, data["views"][j])
save()

raw = json.dumps(wire, separators=(",", ":")).encode()
Path("geometry.js").write_text(
    "const compressed='"
    + base64.b64encode(gzip.compress(raw, mtime=0)).decode()
    + "';\n"
)
