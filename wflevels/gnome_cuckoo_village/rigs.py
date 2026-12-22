"""Rigid weights on aligned local hinges, in parent-first exported order."""

import bpy
from mathutils import Vector
from wf_blender.pose_chunk import joint_order


def bind(obj, owners, layout):
    if obj.name.startswith("Worker"):
        x, y = layout["marks"][int(obj.name[-1])]
        pivots = {
            "Root": (x, y, 0.75),
            "HipL": (x - 0.18, y, 0.725),
            "HipR": (x + 0.18, y, 0.725),
            "ArmL": (x - 0.27, y, 1.075),
            "ArmR": (x + 0.27, y, 1.075),
        }
    else:
        head = -6.56 + (0.16 if obj.name.endswith("0") else 0.30)
        pivots = {
            "Root": (-6.56, -0.92, 5.32),
            "Tail": (-6.8, -0.82, 5.21),
            "Neck": (head, -0.96, 5.42),
            "Beak": (head + 0.227, -1, 5.61),
        }
    assert set(pivots) == set(owners) and len(owners) == len(obj.data.vertices)
    obj["wf_pose"] = True
    rig = bpy.data.objects.new(
        obj.name + "Rig", bpy.data.armatures.new(obj.name + "Rig")
    )
    bpy.context.scene.collection.objects.link(rig)
    rig.location = obj.location
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, pivot in pivots.items():
        bone = rig.data.edit_bones.new(name)
        bone.head = Vector(pivot) - obj.location
        bone.tail = bone.head + Vector((0, 0.15, 0))
        if name != "Root":
            bone.parent = rig.data.edit_bones["Neck" if name == "Beak" else "Root"]
        obj.vertex_groups.new(name=name).add(
            [i for i, owner in enumerate(owners) if owner == name], 1, "REPLACE"
        )
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.modifiers.new("Joints", "ARMATURE").object = rig
    return [b.name for b in joint_order(rig)]


def pose(actor, bones, motion, slot):
    values = ["0"] * (3 * len(bones))
    for name, (axis, value) in motion.items():
        values[3 * bones.index(name) + axis] = value
    return [f"{value} {1100 + i} bb!" for i, value in enumerate(values)] + [
        f"1100 {len(values)} 8 {actor} deform-block {1120 + slot} bb!"
    ]
