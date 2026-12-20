"""POSE v1. See docs/plans/2026-12-21-unified-animation.md for the channel order."""
import math
import struct

MAX_JOINTS = 30


def fixed(value):
    if not -32768 <= value < 32768 or round(value * 65536) >= 2**31:
        raise ValueError(f"POSE value outside 16.16 range: {value}")
    return round(value * 65536)


def binding(influences):
    """Four indices then four weights. Largest remainders give exactly 255."""
    active = []
    for index, weight in influences:
        if not math.isfinite(weight) or weight < 0:
            raise ValueError("POSE needs finite nonnegative weights")
        if not 0 <= index < MAX_JOINTS:
            raise ValueError("POSE joint index outside the supported range")
        if weight:
            active.append((index, weight))
    if not 1 <= len(active) <= 4:
        raise ValueError("POSE needs one to four nonzero joint weights per vertex")
    active.sort()
    total = sum(w for _, w in active)
    scaled = [255 * w / total for _, w in active]
    weights = [int(v) for v in scaled]
    order = sorted(range(len(active)), key=lambda i: weights[i] - scaled[i])
    for i in order[:255-sum(weights)]:
        weights[i] += 1
    pad = [0] * (4 - len(active))
    return tuple([j for j, _ in active] + pad + weights + pad)


def joint_order(armature):
    """Parent first, siblings sorted by name. All bones are channels."""
    bones = armature.data.bones
    if not 1 <= len(bones) <= MAX_JOINTS:
        raise ValueError(f"POSE requires 1..{MAX_JOINTS} bones per armature")
    result = []

    def visit(group):
        for bone in sorted(group, key=lambda b: b.name):
            result.append(bone)
            visit(bone.children)

    visit(b for b in bones if b.parent is None)
    return result


def collect(obj):
    """Return the skeleton and per-source-vertex metadata before seam splitting."""
    mesh = obj.data
    if obj.get("wf_dfrm_rig") or obj.get("wf_lion_rig"):
        raise ValueError("POSE cannot be combined with DFRM or LRIG")
    arms = [m for m in obj.modifiers if m.type == 'ARMATURE']
    if len(arms) > 1 or (arms and (arms[0].object is None or arms[0].object.type != 'ARMATURE')):
        raise ValueError("POSE needs a single valid Armature modifier")
    wave = mesh.attributes.get("wf_wave_offset")
    phase = mesh.attributes.get("wf_wave_delay")
    if not arms and wave is None:
        raise ValueError("POSE needs an Armature modifier or wf_wave_offset")
    if wave is not None and (wave.domain, wave.data_type) != ('POINT', 'FLOAT_VECTOR'):
        raise ValueError("wf_wave_offset must be a point vector")
    if phase is not None and (wave is None or (phase.domain, phase.data_type) != ('POINT', 'FLOAT')):
        raise ValueError("wf_wave_delay must be a point float with wf_wave_offset")

    joints = []
    if arms:
        modifier = arms[0]
        if (not modifier.use_vertex_groups or modifier.use_bone_envelopes or
                modifier.use_deform_preserve_volume or modifier.vertex_group):
            raise ValueError("POSE uses linear skinning with vertex groups and no modifier mask")
        arm = modifier.object
        bones = joint_order(arm)
        indices = {b.name: i for i, b in enumerate(bones)}
        groups = {g.index: indices[g.name] for g in obj.vertex_groups if g.name in indices}
        # Keep the pivot in mesh space. Only a rigid or uniformly scaled change
        # of basis can represent a bone rotation without introducing shear.
        relative = obj.matrix_world.inverted() @ arm.matrix_world
        basis = relative.to_3x3()
        scales = [axis.length for axis in basis.col]
        if min(scales) <= 0 or max(scales) > min(scales) * 1.00001 or basis.determinant() <= 0:
            raise ValueError("POSE armature transform must have positive uniform scale")
        for b in bones:
            parent = indices[b.parent.name] if b.parent else -1
            pivot = relative @ b.head_local
            axes = (basis @ b.matrix_local.to_3x3()).normalized()
            if any(abs(axes.col[i].dot(axes.col[j])) > 1e-5 for i in range(3) for j in range(i)):
                raise ValueError("POSE cannot represent sheared bind axes")
            joints.append((parent, *map(fixed, pivot), *(fixed(c) for axis in axes.col for c in axis)))

    vertices = []
    for v in mesh.vertices:
        row = ()
        if arms:
            try:
                row = binding((groups[g.group], g.weight) for g in v.groups if g.group in groups)
            except ValueError as error:
                raise ValueError(f"{obj.name} vertex {v.index}: {error}") from error
        if wave is not None:
            delay = phase.data[v.index].value if phase is not None else 0
            row += (*map(fixed, wave.data[v.index].vector), fixed(delay % 1))
        vertices.append(row)
    return joints, wave is not None, vertices


def encode(joints, wave, vertices, morph):
    """Write metadata in exactly the same order as the final VRTX array."""
    if not 1 <= len(vertices) <= 32767:
        raise ValueError("POSE needs 1..32767 exported vertices")
    if len(joints) > MAX_JOINTS or not (joints or wave):
        raise ValueError("POSE requires a supported joint count or a wave")
    width = (8 if joints else 0) + (4 if wave else 0)
    if any(len(row) != width for row in vertices):
        raise ValueError("POSE vertex data does not match its stages")
    flags = int(morph) | (int(wave) << 1)
    payload = bytearray(struct.pack('<4I', 1, len(vertices), len(joints), flags))
    if joints:
        for index, joint in enumerate(joints):
            if not -1 <= joint[0] < index:
                raise ValueError("POSE parent must precede its child")
            payload.extend(struct.pack('<13i', *joint))
        for row in vertices:
            if max(row[:4]) >= len(joints) or sum(row[4:8]) != 255:
                raise ValueError("POSE invalid skin binding")
            payload.extend(bytes(row[:8]))
    if wave:
        for row in vertices:
            payload.extend(struct.pack('<4i', *row[-4:]))
    return bytes(payload)
