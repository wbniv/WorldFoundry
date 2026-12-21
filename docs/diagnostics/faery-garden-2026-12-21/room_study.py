"""Run with blender -b -t 4 --python-exit-code 1 -P room_study.py to reproduce the offline reference."""

from pathlib import Path
import json
import tempfile

import bpy
import numpy as np
from mathutils import Vector

OUT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.cycles.samples = 128
scene.cycles.seed = 17
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"


def matte(name, color):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 1
    bsdf.inputs["Specular IOR Level"].default_value = 0
    return material


lime = matte("Limewash", (0.62, 0.6, 0.56))
terracotta = matte("Clay", (0.8, 0.25, 0.06))
slate = matte("Slate", (0.26, 0.29, 0.33))


def block(name, loc, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    obj.data.materials.append(material)


block("Floor", (0, 0, -0.1), (9, 10, 0.2), slate)
block("Ceiling", (0, 0, 4.1), (9, 10, 0.2), lime)
block("Wall", (0, 3, 2), (9, 0.2, 4), lime)
block("Right", (4, 0, 2), (0.2, 7, 4), lime)
block("Jamb", (-4, 2, 2), (0.2, 2, 4), terracotta)
block("Reveal", (-4, -2, 2), (0.2, 2, 4), terracotta)
block("Lintel", (-4, 0, 3.6), (0.2, 2, 0.8), terracotta)
block("Sill", (-4, 0, 0.3), (0.2, 2, 0.6), terracotta)
block("Partition", (1.3, 1.9, 1.4), (0.24, 2.1, 2.8), lime)
block("Recess", (2.65, 2.1, 2.7), (2.7, 2, 0.24), lime)
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=64, ring_count=32, radius=0.93, location=(-0.25, 0.32, 0.93)
)
bpy.ops.object.shade_smooth()
bpy.context.object.data.materials.append(lime)


def aim(point):
    obj = bpy.context.object
    obj.rotation_euler = (
        (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


bpy.ops.object.light_add(type="AREA", location=(-5.5, -0.5, 3.1))
lamp = bpy.context.object.data
lamp.energy = 620
lamp.shape = "DISK"
lamp.size = 1.7
aim((0, 1, 0.2))
bpy.ops.object.camera_add(location=(2.6, -7.8, 2.2))
scene.camera = bpy.context.object
scene.camera.data.lens = 39
aim((-0.65, 0.4, 1.45))
# Measure scene-linear RGB in fixed patches before the display transform.
samples = {}
for bounce, name in [(0, "direct"), (4, "bounce")]:
    scene.cycles.max_bounces = bounce
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    # Background Blender may keep Render Result outside Python's pixel buffer.
    # Read a float EXR through Blender to avoid sampling display-encoded PNGs.
    with tempfile.TemporaryDirectory() as directory:
        path = str(Path(directory) / "linear.exr")
        scene.render.image_settings.file_format = "OPEN_EXR"
        scene.render.image_settings.color_depth = "32"
        bpy.data.images["Render Result"].save_render(path, scene=scene)
        image = bpy.data.images.load(path)
        rgb = np.asarray(image.pixels[:]).reshape(360, 640, 4)[::-1, :, :3]
        bpy.data.images.remove(image)
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"
    samples[name] = {
        label: dict(
            x=x, y=y, rgb=rgb[y - 4 : y + 4, x - 4 : x + 4].mean(axis=(0, 1)).tolist()
        )
        for label, x, y in [
            ("reveal", 156, 132),
            ("floor", 285, 323),
            ("sphere", 400, 215),
            ("recess", 572, 172),
        ]
    }
(OUT / "patches.json").write_text(json.dumps(samples, indent=2) + "\n")
