"""Local salvage experiment: retopo one TRELLIS seed and project four views."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

RUN = Path(__file__).resolve().parent
FW = RUN.parents[3].parent / "finding-your-way" / "game" / "parmenides-slice"
sys.path.insert(0, str(FW))
import player_route_c as rc
import route_c_build as build


def main(candidates, projection_inputs, output):
    candidates, projection_inputs, output = map(Path, (candidates, projection_inputs, output))
    output.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.device = "CPU"
    bpy.context.scene.cycles.samples = 1
    rc.HEIGHT = 2.2
    obj = rc.import_glb(candidates / "seed-42-colour.glb", "Snowgoon_seed_42")
    rc.orient(obj, 90, "-Y")
    raw_triangles = rc.tri_count(obj)
    retopo_method = rc.retopo(obj, 2800, seed=42, triangulate=True, mode="collapse")
    after_triangles = rc.tri_count(obj)

    rc.only_select([obj])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.004, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=0.006)
    bpy.ops.object.mode_set(mode="OBJECT")

    points = [v.co for v in obj.data.vertices]
    bounds = {
        "X": [min(v.x for v in points), max(v.x for v in points)],
        "Y": [min(v.y for v in points), max(v.y for v in points)],
        "Z": [min(v.z for v in points), max(v.z for v in points)],
    }
    figure_boxes = json.loads((projection_inputs / "manifest.json").read_text())
    cameras = [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)]
    view_specs = (
        ("front", (1, 0, 0), ("Y", 1)),
        ("left", (0, 1, 0), ("X", -1)),
        ("back", (-1, 0, 0), ("Y", -1)),
        ("right", (0, -1, 0), ("X", 1)),
    )
    views = []
    for name, camera, u_axis in view_specs:
        image_path = projection_inputs / f"{name}.png"
        w, h = bpy.data.images.load(str(image_path), check_existing=True).size
        axis = u_axis[0]
        views.append({
            "image": image_path,
            "figureBox": figure_boxes[name]["figureBox"],
            "cropSize": (w, h),
            "modelBox": [*bounds[axis], *bounds["Z"]],
            "uAxis": u_axis,
            "camera": camera,
            "zBand": [bounds["Z"][0] - 0.01, bounds["Z"][1] + 0.01],
            "groupCameras": [other for other in cameras if other != camera],
            "minFacing": 0.1,
        })

    size = 512
    base = bpy.data.images.new("snowgoon_projection_base", size, size, alpha=False)
    base.generated_color = (0.93, 0.95, 1.0, 1.0)
    final = bpy.data.images.new("snowgoon_projected_texture", size, size, alpha=False)
    final.generated_color = (0.93, 0.95, 1.0, 1.0)
    mat = bpy.data.materials.new("snowgoon_projected_albedo")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    output_node = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
    emission = mat.node_tree.nodes.new("ShaderNodeEmission")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = final
    mat.node_tree.links.new(tex.outputs["Color"], emission.inputs["Color"])
    mat.node_tree.links.new(emission.outputs["Emission"], output_node.inputs["Surface"])
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    build.project_views([obj], base, final, views, facing=(0.2, 0.65), depth_test=True)
    final.filepath_raw = str(output / "snowgoon-seed42-projected.png")
    final.file_format = "PNG"
    final.save()
    build.pad_texture(final, [obj], rounds=24)
    final.save()

    scene = bpy.context.scene
    scene.render.resolution_x = 512
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Snowgoon review background")
    scene.world.color = (0.12, 0.12, 0.12)
    scene.view_settings.view_transform = "Standard"
    camera_data = bpy.data.cameras.new("Snowgoon review camera")
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 2.7
    camera_obj = bpy.data.objects.new("Snowgoon review camera", camera_data)
    scene.collection.objects.link(camera_obj)
    scene.camera = camera_obj
    center_z = (bounds["Z"][0] + bounds["Z"][1]) / 2
    entries = []
    for label, angle in (("front", 0), ("left", math.pi / 2), ("back", math.pi), ("right", 3 * math.pi / 2)):
        camera_obj.location = (8 * math.cos(angle), 8 * math.sin(angle), center_z)
        camera_obj.rotation_euler = (Vector((0, 0, center_z)) - camera_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(output / f"seed-42-{label}.png")
        bpy.ops.render.render(write_still=True)
        entries.append(f'<figure><img src="seed-42-{label}.png"><figcaption>Seed 42, {label} — projected source-art albedo</figcaption></figure>')
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "seed-42-projected-review.blend"))
    (output / "stats.json").write_text(json.dumps({
        "seed": 42,
        "orientation": {"up": "-Y", "yaw_degrees": 90, "height_m": 2.2},
        "raw_triangles": raw_triangles,
        "retopo_method": retopo_method,
        "retopo_triangles": after_triangles,
        "bounds": bounds,
        "texture_px": [size, size],
        "projection_views": [v["image"].name for v in views],
        "projection_cameras": [v["camera"] for v in views],
        "depth_test": True,
        "review_only": True,
    }, indent=2) + "\n")
    (output / "index.html").write_text("<!doctype html><meta charset='utf-8'><title>Snowgoon projection salvage</title><style>body{background:#24252a;color:#eee;font:16px sans-serif}main{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}img{width:100%}</style><h1>Snowgoon seed 42: four-view projection salvage</h1><p>Local Blender review only; not accepted for integration.</p><main>" + "\n".join(entries) + "</main>")
    print(json.dumps({"raw_triangles": raw_triangles, "retopo_triangles": after_triangles, "retopo_method": retopo_method, "bounds": bounds}, indent=2), flush=True)


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1:])
