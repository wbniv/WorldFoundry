"""Draw a ragdoll's physics shapes as one jointed mesh. The rig format is in wf_blender/ragdoll_chunk.py."""

import json
import math

import bpy
from mathutils import Quaternion, Vector
from scene import Shape, tau


def capsule(shape, mat, half, top, bottom, at, turn, sides, rings):
    """A capsule along its own Y, as Jolt holds it."""
    # Where the cone between the two end balls leaves them.
    slope = math.asin(max(-1.0, min(1.0, (bottom - top) / (2 * half)))) if half else 0.0
    profile = []
    for i in range(rings + 1):
        angle = -math.pi / 2 + (math.pi / 2 + slope) * i / rings
        profile.append((bottom * math.cos(angle), -half + bottom * math.sin(angle)))
    for i in range(rings + 1):
        angle = slope + (math.pi / 2 - slope) * i / rings
        profile.append((top * math.cos(angle), half + top * math.sin(angle)))
    ends, middle = (profile[0], profile[-1]), profile[1:-1]
    verts = [(0, ends[0][1], 0), (0, ends[1][1], 0)]
    verts += [(r * math.sin(tau * k / sides), y, r * math.cos(tau * k / sides)) for r, y in middle for k in range(sides)]
    faces, last = [], 2 + (len(middle) - 1) * sides
    for k in range(sides):
        n = (k + 1) % sides
        faces += [(0, 2 + n, 2 + k), (1, last + k, last + n)]
        faces += [(2 + r * sides + k, 2 + r * sides + n, 2 + (r + 1) * sides + n, 2 + (r + 1) * sides + k)
                  for r in range(len(middle) - 1)]
    shape.add(mat, [Vector(at) + turn @ Vector(v) for v in verts], faces)


def box(shape, mat, half, at, turn):
    verts = [Vector(at) + turn @ Vector((x * half[0], y * half[1], z * half[2]))
             for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    shape.add(mat, verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def figure(name, rig, paint, at=(0, 0, 0), rot=(0, 0, 0), sides=8, rings=2, **fields):
    """Place a Ragdoll actor. ``paint(bone)`` gives each bone's material.

    Besides what the exporter reads, each part in ``rig`` says where its bone is ("at") and the
    number of its parent ("parent", -1 for the root).
    """
    names, shape, owners = list(rig["parts"]), Shape(), []
    for bone, part in rig["parts"].items():
        for s in part["shapes"]:
            x, y, z, w = s.get("turn", (0, 0, 0, 1))
            place, turn = s.get("at", (0, 0, 0)), Quaternion((w, x, y, z))
            if "box" in s:
                box(shape, paint(bone), s["box"], place, turn)
            else:
                capsule(shape, paint(bone), *s["capsule"], place, turn, sides, rings)
            owners += [bone] * (len(shape.verts) - len(owners))
    obj = shape.place(name, at, rot, **{"Mobility": "Ragdoll", "Moves Between Rooms": "True", **fields})
    for bone in names:
        obj.vertex_groups.new(name=bone).add([i for i, o in enumerate(owners) if o == bone], 1.0, "REPLACE")

    arm = bpy.data.objects.new(name + "Rig", bpy.data.armatures.new(name + "Rig"))
    bpy.context.scene.collection.objects.link(arm)
    arm.location, arm.rotation_euler = at, rot
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bone, part in rig["parts"].items():
        edit = arm.data.edit_bones.new(bone)
        edit.head = part["at"]
        edit.tail = Vector(part["at"]) + Vector((0, 0, 0.1))
        if part["parent"] >= 0:
            edit.parent = arm.data.edit_bones[names[part["parent"]]]
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.modifiers.new("Rig", "ARMATURE").object = arm
    obj["wf_pose"] = True
    obj["wf_ragdoll"] = json.dumps(rig)
    return obj
