"""Static irradiance atlas. Run blender -b -t 4 --python-exit-code 1 -P lightmaps.py to rebake."""

from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
SIZE = (1024, 512)
RECEIVERS = ("Garden", "Bridge", "OldOak", "Bench")
CELL = 16
SAMPLES = 24
FILE = HERE / "textures" / "irradiance.png"


def charts(scene):
    """One padded chart per triangle, independent of repeating surface UVs."""
    from materials import TILES

    coords = {}
    index = 0
    digest = hashlib.sha256()
    for name in RECEIVERS:
        mesh, origin, _ = scene.models[name]
        digest.update(
            repr((name, origin, mesh.vertices, mesh.faces, mesh.colors)).encode()
        )
        layer = {}
        for i, key in enumerate(mesh.colors):
            if key not in TILES or key == "pond":
                continue
            row, col = divmod(index, SIZE[0] // CELL)
            if row >= SIZE[1] // CELL:
                raise ValueError("irradiance atlas exhausted")
            layer[i] = [
                ((col * CELL + x) / SIZE[0], (row * CELL + y) / SIZE[1])
                for x, y in ((3, 3), (13, 3), (3, 13))
            ]
            index += 1
        coords[name] = layer
    return coords, digest.hexdigest()


def verified(scene):
    coords, key = charts(scene)
    data = json.loads(FILE.with_suffix(".json").read_text())
    if (
        data["geometry"] != key
        or hashlib.sha256(FILE.read_bytes()).hexdigest() != data["image"]
    ):
        raise ValueError("Stale garden bake. Run blender -b -P lightmaps.py")
    return coords


def bake():
    import bpy
    import numpy as np

    sys.path.insert(0, str(HERE))
    import scene

    garden = scene.build()
    coords, key = charts(garden)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    world = bpy.data.worlds.new("Diffuse sky")
    view = bpy.context.scene
    view.world = world
    world.use_nodes = True
    world.node_tree.nodes.get("Background").inputs[0].default_value = (
        0.48,
        0.53,
        0.61,
        1,
    )
    view.render.engine = "CYCLES"
    view.cycles.samples = SAMPLES
    view.cycles.max_bounces = 3
    view.cycles.seed = 17
    image = bpy.data.images.new("Diffuse", *SIZE, float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    mat = bpy.data.materials.new("Matte")
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs[0].default_value = (
        0.45,
        0.32,
        0.18,
        1,
    )
    target = mat.node_tree.nodes.new("ShaderNodeTexImage")
    target.image = image
    mat.node_tree.nodes.active = target
    # Omit optional cottages, water, residents and moving vegetation.
    vertices, triangles, pairs = [], [], []
    for name in RECEIVERS:
        m, origin, _ = garden.models[name]
        start = len(vertices)
        vertices += [tuple(a + b for a, b in zip(p, origin)) for p in m.vertices]
        for i, uv in coords[name].items():
            triangles.append(tuple(start + j for j in m.faces[i]))
            pairs.extend(uv)
    mesh = bpy.data.meshes.new("Receivers")
    mesh.from_pydata(vertices, [], triangles)
    mesh.materials.append(mat)
    layer = mesh.uv_layers.new(name="Lightmap")
    for loop, pair in zip(layer.data, pairs, strict=True):
        loop.uv = pair
    obj = bpy.data.objects.new("Static garden", mesh)
    view.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(
        type="DIFFUSE",
        pass_filter={"DIRECT", "INDIRECT"},
        margin=2,
        margin_type="EXTEND",
    )
    # Linear RGB, neutral = 0.5. Blender's first pixel row is UV v=0.
    pixels = np.array(image.pixels[:], dtype=np.float32).reshape(SIZE[1], SIZE[0], 4)
    pixels[:, :, :3] = np.clip(pixels[:, :, :3], 0.10, 0.94)
    pixels[:, :, 3] = 1
    image.pixels[:] = pixels.reshape(-1)
    image.file_format = "PNG"
    image.filepath_raw = str(FILE)
    image.save()
    FILE.with_suffix(".json").write_text(
        json.dumps(
            dict(
                geometry=key,
                image=hashlib.sha256(FILE.read_bytes()).hexdigest(),
                samples=SAMPLES,
                blender=bpy.app.version_string,
                charts=len(triangles),
                size=SIZE,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    bake()
