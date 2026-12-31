"""Architectural detail for the recessed balcony. Use the inspector for fittings."""
import bmesh
import bpy
import json
import math
from pathlib import Path


def build_window(x, y, z, dimensions, material, opacity, as_statplat, clean):
    spec = json.loads((Path(__file__).parents[1] / 'balcony_window/window-spec.json').read_text())
    w, h, depth = [spec['opening'][key] for key in ('width', 'height', 'depth')]
    assert (w, h, depth) == tuple(round(d * 1000) for d in dimensions)
    edge, rail = spec['perimeter_face'], spec['carrier_edge']
    pitch = (w - 2 * edge) / spec['carrier_count']
    pv = spec['variants']['solar60']
    metal = material('carrier metal', (.21, .23, .24))
    screen = opacity(material('mesh screen', (.12, .15, .16)), .32)
    rain = opacity(material('rain insert', (.45, .72, .85)), .38)
    panel = material('solar panel', (.025, .075, .18))

    # Bake millimetres into condo metres, inward toward negative Y.
    for mode, name, mats in [(151, 'frame', [metal]), (152, 'screens', [metal, screen]),
                             (153, 'rain', [rain]), (154, 'solar', [metal, panel])]:
        bm = bmesh.new()

        def box(left, bottom, width, height, front, thick, index=0, angle=0):
            verts = bmesh.ops.create_cube(bm, size=1)['verts']
            for v in verts:
                u, d, t = (value + .5 for value in v.co)
                dy = front + d * thick * math.cos(angle) + t * height * math.sin(angle)
                dz = bottom + t * height * math.cos(angle) - d * thick * math.sin(angle)
                assert 0 <= dy <= depth and 0 <= dz <= h
                v.co = (x + (left + u * width)/1000, y - dy/1000, z + dz/1000)
                for face in v.link_faces:
                    face.material_index = index

        def frame(left, bottom, width, height, face, front, thick):
            for dz in (bottom, bottom + height - face):
                box(left, dz, width, face, front, thick)
            for dx in (left, left + width - face):
                box(dx, bottom + face, face, height - 2 * face, front, thick)

        if mode == 151:
            frame(0, 0, w, h, edge, 0, depth)
        for i in range(spec['carrier_count']):
            left = edge + pitch * i
            if mode == 152:
                height = h - 2 * edge - spec['screen_head_gap']
                frame(left, edge, pitch, height, rail, 5, spec['screen_depth'] - 5)
                box(left + rail, edge + rail, pitch - 2 * rail, height - 2 * rail,
                    spec['mesh_plane'], 2, 1)
            elif mode == 153:
                box(left + 10, 40, pitch - 20, h - 80, 32, spec['rain_thickness'])
            elif mode == 154:
                frame(left + 10, 35, pitch - 20, h - 70, 10, spec['insert_rim_y'], 4)
                angle = math.radians(pv['angle'])
                box(left + (pitch-pv['width'])/2, spec['tray_bottom'] + pv['stack'] * math.sin(angle),
                    pv['width'], pv['length'], spec['tray_front'], pv['stack'], 1, angle)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new('balcony-' + name)
        bm.to_mesh(mesh)
        bm.free()
        for mat in mats:
            mesh.materials.append(mat)
        clean(mesh, recalc=False)
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        as_statplat(obj)
        obj['wf_Mass'] = 0.0
        obj['wf_Visibility Mailbox'] = mode
        obj.hide_render = True
        obj.hide_set(True)
