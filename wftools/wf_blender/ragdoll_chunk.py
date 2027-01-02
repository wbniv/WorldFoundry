"""RAGD v1: the physics rig of a ragdoll, beside POSE in its mesh. Binary layout:
wfsource/source/physics/jolt/jolt_ragdoll.hp.

An author sets ``obj["wf_ragdoll"]`` on a mesh that has ``wf_pose`` and an armature, to JSON text.
Everything is in the mesh object's own space, in its rest pose, in metres, kilograms and radians:

    {"parts": {"<bone>": {
         "mass": 4.0,
         "shapes": [{"capsule": [half length, top radius, bottom radius], "at": [x, y, z], "turn": [x, y, z, w]},
                    {"box": [half x, half y, half z], "at": ..., "turn": ...}],
         "touches_not": ["<bone>", ...],       parts of the same figure it passes through
         "joint": {"twist": [x, y, z], "plane": [x, y, z],      axes of the limits, perpendicular
                   "own_twist": ..., "own_plane": ...,          the same on the child, if they differ
                   "swing": [normal, plane], "turn": [least, most],
                   "friction": 0.0, "motor": [frequency, damping, torque]}}},
     "poses": [{"<bone>": [x, y, z, w]}, ...]}

A capsule runs along its own Y axis. The one root bone has no joint. A pose gives each bone's turn
away from rest, in mesh space; a bone left out keeps its rest turn. The level's actor places and
turns the root. A script picks a pose by its number (mailbox KEYFRAME).
"""
import json
import math
import struct

NO_TURN = [0.0, 0.0, 0.0, 1.0]


def _numbers(where, values, count):
    values = [float(v) for v in values]
    if len(values) != count or not all(math.isfinite(v) for v in values):
        raise ValueError(f"RAGD {where} needs {count} finite numbers")
    return values


def _unit(where, values, count):
    values = _numbers(where, values, count)
    length = math.sqrt(sum(v * v for v in values))
    if abs(length - 1) > 1e-3:
        raise ValueError(f"RAGD {where} must have length 1")
    return [v / length for v in values]


def _shape(name, shape):
    place = _numbers(f"{name} shape place", shape.get("at", (0, 0, 0)), 3)
    turn = _unit(f"{name} shape turn", shape.get("turn", NO_TURN), 4)
    kinds = [k for k in ("box", "capsule") if k in shape]
    if len(kinds) != 1:
        raise ValueError(f"RAGD {name}: a shape is one box or one capsule")
    size = _numbers(f"{name} {kinds[0]}", shape[kinds[0]], 3)
    if min(size[1:]) <= 0 or size[0] < 0 or (kinds[0] == "box" and size[0] == 0):
        raise ValueError(f"RAGD {name}: a {kinds[0]} needs a size")
    return struct.pack("<I10f", ("box", "capsule").index(kinds[0]), *place, *turn, *size)


def encode(rig, bones):
    """``bones``: (name, parent index or -1, pivot) in POSE joint order."""
    parts, names = rig["parts"], [b[0] for b in bones]
    if set(parts) != set(names):
        raise ValueError("RAGD parts must match the armature's bones: " + ", ".join(sorted(set(parts) ^ set(names))))
    if [b[1] for b in bones].count(-1) != 1:
        raise ValueError("RAGD needs exactly one root bone")
    poses = rig.get("poses", [])
    out = bytearray(struct.pack("<4I", 1, len(bones), len(poses), 0))
    for index, (name, parent, pivot) in enumerate(bones):
        part = parts[name]
        mass = _numbers(f"{name} mass", [part["mass"]], 1)[0]
        shapes = part["shapes"]
        if mass <= 0 or not 1 <= len(shapes) <= 16:
            raise ValueError(f"RAGD {name} needs a mass and 1 to 16 shapes")
        apart = 0
        for other, (theirs, *_) in enumerate(bones):
            if theirs in part.get("touches_not", ()) or name in parts[theirs].get("touches_not", ()):
                apart |= 1 << other
        out += struct.pack("<i4f2I", parent, *_numbers(f"{name} pivot", pivot, 3), mass, apart, len(shapes))
        if parent < 0:
            out += struct.pack("<20f", *[0.0] * 20)
        else:
            joint = part["joint"]
            twist, plane = (_unit(f"{name} {k}", joint[k], 3) for k in ("twist", "plane"))
            own = [_unit(f"{name} own_{k}", joint.get("own_" + k, joint[k]), 3) for k in ("twist", "plane")]
            for a, b in ((twist, plane), own):
                if abs(sum(x * y for x, y in zip(a, b))) > 1e-3:
                    raise ValueError(f"RAGD {name}: twist and plane must be perpendicular")
            out += struct.pack("<20f", *twist, *plane, *own[0], *own[1],
                               *_numbers(f"{name} swing", joint["swing"], 2), *_numbers(f"{name} turn", joint["turn"], 2),
                               *_numbers(f"{name} friction", [joint.get("friction", 0)], 1),
                               *_numbers(f"{name} motor", joint["motor"], 3))
        for shape in shapes:
            out += _shape(name, shape)
    for number, pose in enumerate(poses):
        if set(pose) - set(names):
            raise ValueError(f"RAGD pose {number} turns bones that do not exist: " + ", ".join(sorted(set(pose) - set(names))))
        for name, parent, _ in bones:
            turn = _unit(f"pose {number} {name}", pose.get(name, NO_TURN), 4)
            if parent < 0 and abs(turn[3]) < 1 - 1e-6:
                raise ValueError(f"RAGD pose {number} turns the root: turn the actor instead")
            out += struct.pack("<4f", *turn)
    return bytes(out)


def collect(obj, joints, bone_names):
    """RAGD payload for a mesh object, or None. ``joints`` are pose_chunk's rows."""
    text = obj.get("wf_ragdoll")
    if not text:
        return None
    if not joints:
        raise ValueError(f"{obj.name}: wf_ragdoll needs wf_pose and an Armature modifier")
    return encode(json.loads(text), [(name, row[0], [v / 65536 for v in row[1:4]])
                                     for name, row in zip(bone_names, joints)])
