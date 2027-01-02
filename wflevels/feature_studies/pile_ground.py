"""Make pile_ground.json from Jolt's Terrain2, under Blender.

blender -b --factory-startup --python pile_ground.py -- ground.json pile_ground.json

ground.json comes from `wf_jolt_assets ground terrain2.bof ground.json 30`. The
source has 187,000 triangles in 60 x 60 m. Each of its bodies keeps its shape and
loses detail, most of it beyond the area where the figures land.
"""

import json
import math
import sys

import bmesh
import bpy
import numpy as np

def drop_small(bm):
    """Remove loose pieces that are small for their distance from the middle."""
    left = set(bm.verts)
    while left:
        piece, todo = [], [left.pop()]
        while todo:
            piece.append(todo.pop())
            for edge in piece[-1].link_edges:
                other = edge.other_vert(piece[-1])
                if other in left:
                    left.remove(other)
                    todo.append(other)
        at = np.array([v.co for v in piece])
        size, away = np.linalg.norm(np.ptp(at, axis=0)), np.hypot(*at[:, :2].T).min()
        if away > 26 or size < max(0.25, 0.17 * away) or len(piece) < 4:
            bmesh.ops.delete(bm, geom=piece, context="VERTS")


source, out = sys.argv[sys.argv.index("--") + 1 :]
data = json.load(open(source))
corners = np.array(data["corners"])
faces = np.array(data["triangles"]).reshape(-1, 3)
starts = data["bodies"] + [len(faces)]
result = []
for body, (first, last) in enumerate(zip(starts, starts[1:])):
    used, local = np.unique(faces[first:last], return_inverse=True)
    at = corners[used]
    near = np.hypot(*at[:, :2].T).min()
    ground = np.ptp(at, axis=0)[:2].min() > 45
    if np.ptp(at, axis=0).max() < (0.15 if near < 10 else 1.0):
        continue  # pebbles
    mesh = bpy.data.meshes.new("Body")
    bm = bmesh.new()
    points = [bm.verts.new(p) for p in at]
    for face in local.reshape(-1, 3):
        try:
            bm.faces.new([points[i] for i in face])
        except ValueError:
            pass  # the source lists some faces twice
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    # Flat sides become single faces, so beams and walls stay straight.
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(8 if near < 10 else 14), verts=bm.verts, edges=bm.edges)
    if not ground:
        drop_small(bm)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Body", mesh)
    bpy.context.scene.collection.objects.link(obj)
    if ground and len(mesh.polygons) > 3000:
        obj.modifiers.new("Thin", "DECIMATE").ratio = 3000 / len(mesh.polygons)
    if not mesh.polygons:
        continue
    done = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    done.calc_loop_triangles()
    result.append(
        {
            "kind": "ground" if ground else "loose" if near < 10 and np.ptp(at, axis=0).max() < 9 else "built",
            "size": [round(float(v), 2) for v in np.ptp(at, axis=0)],
            "corners": [[round(c, 3) for c in v.co] for v in done.vertices],
            "triangles": [list(t.vertices) for t in done.loop_triangles],
        }
    )
    bpy.data.objects.remove(obj)
result.sort(key=lambda b: -b["size"][0] * b["size"][1])
json.dump(result, open(out, "w"), separators=(",", ":"))
print("bodies", len(result), "triangles", sum(len(b["triangles"]) for b in result), [(b["size"], len(b["triangles"])) for b in result[:12]])
