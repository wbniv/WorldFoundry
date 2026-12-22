"""Split only the winter ground. Keep the separate burrow cutaway intact."""

import bmesh
import bpy
from mathutils import Vector
from mathutils.interpolate import poly_3d_calc
import beech_scene as scene

# Four small cells under the lantern path. All borders share the same transform.
XS = (-300, -4, 6, 16, 300)
YS = (-200, -13, -3, 7, 200)


def tiles(original, boxes, gate, xs=XS, ys=YS, *, shared=True):
    area = 0
    src_uv = original.data.uv_layers.active
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            vertices, faces, uvs = [], [], []
            for box, (lo, hi) in enumerate(boxes):
                left, right = max(x0, lo.x), min(x1, hi.x)
                low, high = max(y0, lo.y), min(y1, hi.y)
                if right <= left or high <= low:
                    continue
                area += (right - left) * (high - low)
                # Retain the source winding and diagonal. Do not add internal walls.
                for p in original.data.polygons[12 * box : 12 * box + 12]:
                    corners = [
                        original.matrix_world @ original.data.vertices[v].co
                        for v in p.vertices
                    ]
                    if any(
                        all(abs(v[axis] - edge) < 0.001 for v in corners)
                        and abs(edge - cut) > 0.001
                        for axis, edge, cut in [
                            (0, lo.x, left),
                            (0, hi.x, right),
                            (1, lo.y, low),
                            (1, hi.y, high),
                        ]
                    ):
                        continue
                    faces.append(tuple(range(len(vertices), len(vertices) + 3)))
                    clipped = [
                        Vector(
                            (
                                left if abs(v.x - lo.x) < 0.001 else right,
                                low if abs(v.y - lo.y) < 0.001 else high,
                                v.z,
                            )
                        )
                        for v in corners
                    ]
                    vertices.extend(clipped)
                    if src_uv:
                        # The optional snow texture spans the whole source slab.
                        # Interpolate on its face plane, keeping the same UV scale.
                        a, b, c = corners
                        u, v, w = (src_uv.data[t].uv.copy() for t in p.loop_indices)
                        for point in clipped:
                            wa, wb, wc = poly_3d_calc([a, b, c], point)
                            uvs.append(wa * u + wb * v + wc * w)
            assert faces
            center = (
                original.location.copy()
                if shared
                else Vector([(min(a) + max(a)) / 2 for a in zip(*vertices)])
            )
            name = f"Tile{gate - 790}{i}{j}"
            data = bpy.data.meshes.new(name)
            data.from_pydata([v - center for v in vertices], [], faces)
            data.update()
            if uvs:
                uv = data.uv_layers.new(name="UVMap")
                for loop, xy in zip(uv.data, uvs, strict=True):
                    loop.uv = xy
            data.materials.append(
                original.data.materials[original.data.polygons[0].material_index]
            )
            obj = scene.actor(name, "platform", center, data)
            obj["wf_Visibility Mailbox"] = gate
    assert abs(area - (600 * 400 - 25 * 13)) < 0.1, area


def separate(original, decor_gate):
    """geometry.js places four snow slabs before the winter decorations."""
    assert original["wf_Visibility Mailbox"] == 710
    original["wf_Visibility Mailbox"] = 790
    boxes = []
    for i in range(4):
        vs = [
            original.matrix_world @ original.data.vertices[v].co
            for p in original.data.polygons[12 * i : 12 * i + 12]
            for v in p.vertices
        ]
        boxes.append(
            (Vector(list(map(min, zip(*vs)))), Vector(list(map(max, zip(*vs)))))
        )
    assert all(
        abs(lo.z + 0.89) < 0.001 and abs(hi.z + 0.01) < 0.001 for lo, hi in boxes
    )
    assert len({f.material_index for f in original.data.polygons[:48]}) == 1
    data = original.data.copy()
    mesh = bmesh.new()
    mesh.from_mesh(data)
    mesh.faces.ensure_lookup_table()
    bmesh.ops.delete(mesh, geom=mesh.faces[:48], context="FACES")
    mesh.to_mesh(data)
    mesh.free()
    data.update()
    assert len(data.polygons) == len(original.data.polygons) - 48
    decor = scene.actor("SnowDecor", "platform", original.location.copy(), data)
    decor["wf_Visibility Mailbox"] = decor_gate
    return boxes
