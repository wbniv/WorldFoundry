"""Minimal test of shared meshes, local emission and light attachment."""
import math
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from preview_scene import actor, direct, finish

variant = sys.argv[-1]
assert variant in ("lit", "move", "blue", "both", "reject", "emission", "plain")


def box(name, dims, color, luminous=False):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    data = obj.data
    data.name = name
    for v in data.vertices:
        for i, scale in enumerate(dims):
            v.co[i] *= scale
    bpy.data.objects.remove(obj, do_unlink=True)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    if luminous:
        mat["wf_shader"] = "EMIS"
        mat["wf_ESTR"] = 3.0
        mat["wf_prelit"] = True
    data.materials.append(mat)
    return data


wall = actor("Wall", "platform", (0, -10, 8.75), box("Wall", (18, .2, 10), (.32, .32, .32)))
if variant == "reject":
    wall["wf_Receive local light"] = "False"
mesh = box("Lamp", (.65, .55, 1), (.98, .45, .08), variant != "plain")
left = actor("Left", "platform", (-1.6, -12, 8.75), mesh)
right = actor("Right", "platform", (1.6, -12, 8.75), mesh)
right["wf_Emission scale"] = float(variant == "both")
if variant not in ("plain", "emission"):
    light = bpy.data.lights.new("Bulb", "POINT")
    light.energy = 4 * math.pi * 2
    light.color = (.1, .35, 1) if variant == "blue" else (1, .3, .05)
    light.use_custom_distance = True
    light.cutoff_distance = 4
    actor("Bulb", "light", (1.6 if variant == "move" else -1.6, -11, 8.75), light)
    left["wf_Linked light"] = "Bulb"
idx = list(bpy.context.scene.objects).index(bpy.data.objects["cs_main"]) + 1
direct["wf_Script"] = f"{idx} INDEXOF_CAMSHOT write-mailbox"
bpy.context.view_layer.update()
finish()
