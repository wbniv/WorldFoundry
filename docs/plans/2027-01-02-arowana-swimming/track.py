"""Run in Blender on the exported arowana.blend. Project the recorded turn from above."""
from pathlib import Path
import bpy

scene = bpy.context.scene
mesh = bpy.data.objects["animal-00-ar_body"]
# Exclude the two projecting barbels when locating the snout.
nose = max((v for v in mesh.data.vertices if all(not mesh.vertex_groups[w.group].name.startswith("barbel") for w in v.groups)), key=lambda v: v.co.x).index
tail = min(mesh.data.vertices, key=lambda v: v.co.x).index
out = ["seconds\tnose_x\tnose_y\tcentre_x\tcentre_y\ttail_x\ttail_y"]
for frame in range(60, 181):
    scene.frame_set(frame)
    fish = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    world = fish.matrix_world
    centre = world.translation
    if frame == 60:
        base = centre.copy()
    points = [world @ fish.data.vertices[nose].co, centre, world @ fish.data.vertices[tail].co]
    cm = [v*10 for point in points for v in (point-base).xy]
    out.append("\t".join(f"{v:.3f}" for v in [(frame-60)/30, *cm]))
Path(__file__).with_name("turn-path.tsv").write_text("\n".join(out)+"\n")
