"""Day / night / twilight panorama domes for a clock village.

One daylight panorama is the source; night and twilight are tints of it, so the three
layers stay aligned. The director crossfades them: night is opaque, day and twilight
sit just inside it and take an opacity mailbox. (The German village's alpine_sky.py
is the first version of this; it has not been moved here yet.)
"""
import math

import bpy
import bmesh
import numpy as np

SEGMENTS, RINGS = 64, 24
INSET = 2.5/1024                # texels of the widest layer
SEAM = 48                       # columns cross-faded so the panorama's two edges meet


def _dome(name, radius, centre_z, height, horizon_v, segments=SEGMENTS, rings=RINGS):
    """horizon_v: how far down the panorama (0 top, 1 bottom) its horizon is painted.
    rings: how many equal bands of latitude, or the latitudes themselves in degrees from -90 to 90: a level whose camera never sees
    the top and the bottom of its sky can leave rings out there, and the part it does see stays exactly as it was."""
    verts, uvs, faces = [], [], []
    latitudes = [-math.pi/2 + math.pi*i/rings for i in range(rings + 1)] if isinstance(rings, int) else [math.radians(d) for d in rings]
    if not isinstance(rings, int) and not (rings[0] == -90 and rings[-1] == 90 and list(rings) == sorted(set(rings))):
        raise ValueError('sky latitudes must rise from -90 to 90')
    rings = len(latitudes) - 1
    for i, phi in enumerate(latitudes):
        for j in range(segments + 1):
            theta = math.tau*j/segments
            verts.append((radius*math.cos(theta)*math.cos(phi), -radius*math.sin(theta)*math.cos(phi),
                          centre_z + height*math.sin(phi)))
            # inset by a texel: a picture's outermost columns blend with what lies beside it in the texture page, a dark line in the sky
            uvs.append((INSET + (1 - 2*INSET)*j/segments, max(.02, min(.95, horizon_v - (horizon_v - .02)*phi/(math.pi/2)))))
    cols = segments + 1
    for i in range(rings):
        for j in range(segments):
            a = i*cols + j
            b, d = a + 1, (i + 1)*cols + j
            c = d + 1
            faces.append((a, d, c) if i == 0 else (a, d, b) if i == rings - 1 else (a, d, c, b))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return mesh


def _seamless(pixels):
    """pixels: (rows, cols, 4). Fade the last SEAM columns into the first column's neighbourhood."""
    out = pixels.copy()
    ramp = np.linspace(0, 1, SEAM, dtype=np.float32)[None, :, None]
    mirrored = pixels[:, :SEAM][:, ::-1]
    out[:, -SEAM:] = pixels[:, -SEAM:]*(1 - ramp) + mirrored*ramp
    return out


def _flat_nadir(pixels):
    """The rows below the dome's lowest UV smear into radial streaks; fade the ground to one colour.
    Blender's pixel row 0 is the bottom of the picture."""
    out = pixels.copy()
    ground = pixels[:20].mean(axis=(0, 1))
    weight = np.clip((40 - np.arange(pixels.shape[0], dtype=np.float32))/24, 0, 1)[:, None, None]
    return out*(1 - weight) + ground*weight


def _save(here, name, pixels, size):
    image = bpy.data.images.new(name, width=pixels.shape[1], height=pixels.shape[0], alpha=True)
    image.pixels.foreach_set(pixels.astype(np.float32).ravel())
    if (image.size[0], image.size[1]) != size:
        image.scale(*size)
    image.filepath_raw = str(here/(name.lower() + '.tga'))
    image.file_format = 'TARGA'
    image.save()
    return image


def build(root, here, source, prefix, cells, radius, centre_z, height, horizon_v, dusk_source=None, alternate=None,
          layer_scales=None, transparent_base=False, flat_nadir=True, solid_colors=None):
    """Add <prefix>Night, <prefix>Day and <prefix>Warm actors; cells are their visibility mailboxes.
    solid_colors: optional RGB8 triples for Night, Day and Warm instead of image sources.
    dusk_source: an optional separately painted dusk panorama of the same composition for the Warm layer (otherwise a tint of the day).
    alternate: optional (prefix, cells, segments, rings) for a second mesh resolution sharing the same images and materials.
    layer_scales: optional night/day/warm scales, ordered from outermost to innermost.
    transparent_base: make the night layer translucent so it does not write depth.
    flat_nadir: fade the bottom rows of the day panorama (and of dusk_source) to one ground colour, so the nadir shows no
    radial streaks (the default); False keeps the panorama's own bottom rows, for a lower half that is scenery (a cloud sea).
    Each layer is a Mesh matte (Matte Type Mesh): the engine draws it round the camera, behind the world: after the
    solid faces, only where they left the screen empty, farthest Distance first, no depth written. Distance is the layer's radius after its scale, so Night is drawn first,
    then Day, then Warm. The dome is built round 0, not centre_z: a matte is centred on the camera's eye, so its horizon
    sits at eye level wherever the camera goes (plan 2026-12-16-mesh-mattes, D2)."""
    if layer_scales is not None and (len(layer_scales) != 3 or not 1 >= layer_scales[0] >= layer_scales[1] >= layer_scales[2] > 0
                                     or (not transparent_base and not layer_scales[0] > layer_scales[1] > layer_scales[2])):
        raise ValueError('sky layer scales must descend in (0, 1]; equality requires a transparent base')
    if solid_colors is not None:
        if source or dusk_source or len(solid_colors) != 3:
            raise ValueError('Supply three solid sky colours without image sources')
        layers = (('Night', None, None, 1.0, None), ('Day', None, None, .997, .999),
                  ('Warm', None, None, .994, .999))
    else:
        day = bpy.data.images.load(str(here/source), check_existing=True)
        day.scale(1024, 256)
        pixels = np.empty(1024*256*4, dtype=np.float32)
        day.pixels.foreach_get(pixels)
        flatten = _flat_nadir if flat_nadir else (lambda p: p)
        day_pixels = flatten(_seamless(pixels.reshape((256, 1024, 4))))
        night_pixels = day_pixels.copy()
        night_pixels[..., :3] *= np.array((.14, .20, .36), dtype=np.float32)
        warm_pixels = day_pixels.copy()
        warm_pixels[..., :3] = np.clip(warm_pixels[..., :3]*np.array((.95, .60, .38), dtype=np.float32)
                                       + np.array((.06, .015, 0), dtype=np.float32), 0, 1)
        if dusk_source:
            dusk = bpy.data.images.load(str(here/dusk_source), check_existing=True)
            dusk.scale(1024, 256)
            dpix = np.empty(1024*256*4, dtype=np.float32)
            dusk.pixels.foreach_get(dpix)
            warm_pixels = flatten(_seamless(dpix.reshape((256, 1024, 4))))
        layers = (('Night', night_pixels, (1024, 256), 1.0, None),
                  ('Day', day_pixels, (1024, 256), .997, .999),
                  ('Warm', warm_pixels, (512, 256), .994, .999))
    mesh = _dome(prefix.lower(), radius, 0, height, horizon_v)
    alternate_mesh = (_dome(alternate[0].lower(), radius, 0, height, horizon_v, alternate[2], alternate[3])
                      if alternate else None)
    for layer_index, ((kind, data, size, scale, opacity), cell) in enumerate(zip(layers, cells)):
        if layer_scales is not None:
            scale = layer_scales[layer_index]
        if layer_index == 0 and transparent_base:
            opacity = .999
        name = prefix + kind
        image = _save(here, name, data, size) if solid_colors is None else None
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.diffuse_color = (1, 1, 1, 1)
        mat['wf_prelit'] = True
        if opacity:
            mat['wf_opacity'] = opacity
        base = mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
        if image is None:
            base.default_value = tuple(c / 255 for c in solid_colors[layer_index]) + (1.0,)
        else:
            tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image = image
            mat.node_tree.links.new(tex.outputs['Color'], base)
        variants = [(name, mesh, cell)]
        if alternate:
            variants.append((alternate[0] + kind, alternate_mesh, alternate[1][('Night', 'Day', 'Warm').index(kind)]))
        for variant_name, variant_mesh, variant_cell in variants:
            part = variant_mesh.copy()
            part.materials.append(mat)
            obj = bpy.data.objects.new(variant_name, part)
            bpy.context.scene.collection.objects.link(obj)
            obj.scale = (scale, scale, scale)
            obj['wf_schema_path'] = str(root/'wfsource/source/oas/matte.oad')
            obj['wf_Mobility'] = 'Anchored'
            obj['wf_Model Type'] = 'Matte'
            obj['wf_Matte Type'] = 'Mesh'
            obj['wf_Distance'] = round(radius*scale, 3)
            obj['wf_Mass'] = 0.0
            obj['wf_Moves Between Rooms'] = 'True'
            obj['wf_Visibility Mailbox'] = variant_cell
            obj['wf_Mesh Name'] = variant_name + '.iff'
            obj['wf_original_mesh_name'] = variant_name + '.iff'
