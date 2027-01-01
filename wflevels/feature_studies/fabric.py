"""Author generated pigment and height-map textures inside the build directory."""

import sys
from pathlib import Path
import bpy
import numpy as np
from scene import material, Shape


def texture(name, data):
    h, w, _ = data.shape
    image = bpy.data.images.new(name, width=w, height=h, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((h, w, 4), dtype=np.float32)
    pixels[:, :, :3] = np.clip(data, 0, 1)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(Path(sys.argv[-1]) / name)
    image.file_format = "TARGA_RAW"
    image.save()
    return image


def panel(name, colors, w, h, relief=None):
    mat = material(name, (1, 1, 1))
    nodes = mat.node_tree.nodes
    node = nodes.new("ShaderNodeTexImage")
    node.image = texture("paint.tga", colors)
    mat.node_tree.links.new(
        node.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"]
    )
    if relief is not None:
        texture("ridge.tga", relief)
        mat.wf_shader_picker = "IMPA"
        mat.wf_relief = "ridge.tga"
        mat.wf_STRN, mat.wf_GLOS, mat.wf_RGHN = 1.0, 0.67, 0.32
    mesh = (
        Shape()
        .add(mat, [(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [(0, 1, 2, 3)])
        .mesh(name)
    )
    uv = mesh.uv_layers.new(name="UVMap")
    for i, coord in enumerate([(0, 1), (1, 1), (1, 0), (0, 0)]):
        uv.data[i].uv = coord
    return mesh
