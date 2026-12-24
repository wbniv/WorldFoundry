"""Quarter-hour cast. Dimensions in pixels of the 960 x 540 Still study."""

from math import cos, sin, sqrt, tau

import bpy
from mathutils import Vector
from wf_blender.pose_chunk import joint_order

CAST = (("Squirrel", "Red squirrel"), ("Kingfisher", "Kingfisher"), ("Doe", "Deer"))
GATE = 1236
POSE = 1250  # shared by mutually exclusive solos
DEPTH = 0.85
PIXEL = DEPTH / (270 * sqrt(3))


class Skin:
    """Loft elliptical rings along a limb. Blend the rings at the joints."""

    def __init__(self):
        self.joints = {}
        self.points, self.faces, self.weights, self.colours = [], [], [], []

    def bone(self, name, head, parent=None):
        self.joints[name] = (Vector(head), parent)
        return name

    def loft(self, colour, rows, sides=8):
        # Each station has centre, lateral radius, vertical radius and weights.
        centers = [Vector(row[0]) for row in rows]
        last = None
        for i, (center, width, height, bind) in enumerate(rows):
            axis = (
                centers[min(i + 1, len(rows) - 1)] - centers[max(0, i - 1)]
            ).normalized()
            lateral = Vector((0, 1, 0)) if abs(axis.y) < 0.8 else Vector((0, 0, 1))
            up = axis.cross(lateral).normalized()
            side = up.cross(axis)
            ring = []
            for j in range(sides):
                angle = tau * j / sides
                ring.append(len(self.points))
                self.points.append(
                    centers[i]
                    + side * (width * cos(angle))
                    + up * (height * sin(angle))
                )
                self.weights.append({bind: 1} if isinstance(bind, str) else bind)
            if last is None:
                self.faces.append(ring[::-1])
            else:
                for j in range(sides):
                    self.faces.append([last[j - 1], last[j], ring[j], ring[j - 1]])
            last = ring
        self.faces.append(last)
        self.colours.extend([colour] * (len(self.faces) - len(self.colours)))

    def oval(self, bone, colour, a, b, width, height=None, sides=8):
        self.loft(
            colour,
            [
                (Vector(a).lerp(Vector(b), t), width * r, (height or width) * r, bone)
                for t, r in ((0, 0.15), (0.2, 0.83), (0.5, 1), (0.8, 0.83), (1, 0.15))
            ],
            sides,
        )

    def finish(self, name, gate, actor, material, units):
        scale = PIXEL * units
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([tuple(v * scale) for v in self.points], [], self.faces)
        slots = {}
        for face, colour in zip(mesh.polygons, self.colours):
            if colour not in slots:
                slots[colour] = len(slots)
                mesh.materials.append(
                    material(name + str(len(slots)), colour, lit=True)
                )
            face.material_index = slots[colour]
            face.use_smooth = True
        body = actor(name, "platform", mesh=mesh, **{"Visibility Mailbox": gate})
        body["wf_pose"] = True
        arm = bpy.data.armatures.new(name + "Bones")
        rig = bpy.data.objects.new(name + "Rig", arm)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for key, (head, parent) in self.joints.items():
            bone = arm.edit_bones.new(key)
            bone.head = head * scale
            # Rest axes match world axes, including for the mirrored wing.
            bone.tail = bone.head + Vector((0, 5 * scale, 0))
            if parent:
                bone.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        groups = {key: body.vertex_groups.new(name=key) for key in self.joints}
        for i, weights in enumerate(self.weights):
            for key, value in weights.items():
                groups[key].add([i], value, "REPLACE")
        body.modifiers.new("Skeleton", "ARMATURE").object = rig
        return [b.name for b in joint_order(rig)]


DARK = (30, 22, 22)
CREAM = (247, 222, 174)
RUST = (177, 72, 26)


def squirrel():
    s = Skin()
    back = s.bone("back", (-6, 0, 0))
    head = s.bone("head", (7, 0, 2), back)
    s.oval(back, RUST, (-14, 0, 0), (11, 0, 1), 6, 7)
    s.oval(back, CREAM, (-9, 0, -4), (10, 0, -3), 4.8, 3.7)
    s.oval(head, RUST, (6, 0, 3), (20, 0, 1), 5.5, 5.6)
    s.oval(head, CREAM, (12, 0, -0.6), (20, 0, 0.4), 3, 2)
    s.oval(head, DARK, (18, 0, 1), (21, 0, 1), 1.4)
    for k, y in enumerate((-1, 1)):
        s.oval(head, RUST, (10, y * 3, 5), (8, y * 3, 13), 1.8, 2.5, 6)
        s.oval(head, DARK, (12, y * 5, 4), (16, y * 5, 4), 1.2, 1.9)
        s.oval(head, CREAM, (14, y * 6, 4.5), (15, y * 6, 4.5), 0.5)
        for limb, x in (("hip", -8), ("arm", 6)):
            a = (x, y * 4, 0)
            b = (x + (4 if x < 0 else -3), y * 5, -6)
            c = (x + (0 if x < 0 else 3), y * 5, -10)
            upper = s.bone(limb + str(k), a, back)
            paw = s.bone(limb + "paw" + str(k), b, upper)
            s.oval(upper, RUST, a, b, 3 if x < 0 else 2, 4 if x < 0 else 2)
            s.oval(paw, (135, 54, 26), b, c, 1.6)
            s.oval(paw, DARK, (c[0] - 1, c[1], -10), (c[0] + 6, c[1], -10), 1.1)
    root = s.bone("tail", (-10, 0, 1), back)
    end = s.bone("plume", (-23, 0, 14), root)
    s.loft(
        (145, 54, 20),
        [
            ((-9, 0, 0), 2, 2, root),
            ((-19, 0, 4), 3, 4, root),
            ((-23, 0, 14), 5, 6, {root: 0.55, end: 0.45}),
            ((-20, 0, 23), 6, 7, end),
            ((-11, 0, 27), 5, 6, end),
            ((-3, 0, 24), 3, 4, end),
            ((1, 0, 19), 0.45, 0.6, end),
        ],
    )
    s.oval(end, (224, 122, 48), (-22, -3, 22), (-8, -3, 29), 2, 3)
    return s


def kingfisher():
    s = Skin()
    blue = (49, 86, 108)
    ink = (21, 43, 61)
    body = s.bone("body", (0, 0, 0))
    head = s.bone("head", (8, 0, 1), body)
    tail = s.bone("tail", (-10, 0, 0), body)
    s.oval(body, blue, (-16, 0, 0), (12, 0, 1), 5, 6)
    s.oval(body, (242, 239, 211), (-11, 0, -2), (11, 0, -2), 4.7, 4.5)
    s.oval(body, blue, (3, 0, -1), (8, 0, -1), 5.4, 5.8)
    s.oval(body, CREAM, (7, 0, 1), (12, 0, 1), 5.5, 6)
    s.oval(head, blue, (7, 0, 4), (21, 0, 4), 5, 5.4)
    s.loft(ink, [((18, 0, 3), 2, 2, head), ((31, 0, 2), 0.2, 0.2, head)])
    for j in range(5):
        s.oval(head, blue, (15, 0, 7), (3 + j, 0, 6 + j * 1.5), 2, 1.2, 6)
        s.oval(tail, ink, (-9, j - 2, 0), (-28, (j - 2) * 2, 1), 1.5, 0.9, 6)
    for k, y in enumerate((-1, 1)):
        s.oval(head, CREAM, (11, y * 4, 3), (18, y * 4, 3), 1.3, 1.6)
        s.oval(head, DARK, (14, y * 5, 4), (17, y * 5, 4), 1, 1.5)
        wing = s.bone("wing" + str(k), (3, y * 3, 2), body)
        tip = s.bone("tip" + str(k), (1, y * 20, 3), wing)
        s.loft(
            blue,
            [
                ((2, y * 2, 2), 2, 8, wing),
                ((1, y * 12, 4), 2, 10, wing),
                ((1, y * 20, 3), 1.6, 7, {wing: 0.6, tip: 0.4}),
                ((0, y * 32, 1), 0.7, 4, tip),
            ],
        )
        for j in range(10):
            dist = 7 + 2.45 * j
            s.oval(
                wing if j < 5 else tip,
                ink if j % 2 else blue,
                (3, dist * y, 3),
                (-14 + 0.12 * j * j, (dist + 3 + j * 0.85) * y, 0),
                1.9,
                1.3,
                6,
            )
    return s


def doe():
    s = Skin()
    coat = (155, 95, 55)
    shadow = (100, 58, 39)
    back = s.bone("back", (0, 0, 35))
    neck = s.bone("neck", (-15, 0, 39), back)
    head = s.bone("head", (-28, 0, 56), neck)
    s.loft(
        coat,
        [
            ((-26, 0, 37), 3, 5, back),
            ((-19, 0, 36), 9, 13, back),
            ((-5, 0, 36), 10, 12, back),
            ((11, 0, 37), 8, 10, back),
            ((19, 0, 38), 9, 11, back),
            ((25, 0, 38), 2, 5, back),
        ],
    )
    s.oval(back, CREAM, (-18, 0, 29), (16, 0, 30), 7, 4.3)
    s.loft(
        coat,
        [
            ((-14, 0, 35), 8, 10, back),
            ((-20, 0, 42), 7, 9, {neck: 0.65, back: 0.35}),
            ((-25, 0, 51), 5, 6, neck),
            ((-29, 0, 57), 4, 5, neck),
        ],
    )
    s.oval(neck, CREAM, (-26, 0, 41), (-32, 0, 55), 3, 2)
    s.loft(
        coat,
        [
            ((-42, 0, 51), 2.5, 2.5, head),
            ((-35, 0, 54), 4, 4, head),
            ((-29, 0, 57), 5, 6, head),
            ((-24, 0, 58), 2, 3, head),
        ],
    )
    s.oval(head, DARK, (-44, 0, 51), (-40, 0, 51), 2.7, 2)
    tail = s.bone("tail", (21, 0, 43), back)
    s.oval(tail, CREAM, (20, 0, 44), (29, 0, 35), 3, 3)
    for k, y in enumerate((-1, 1)):
        ear = s.bone("ear" + str(k), (-28, 3 * y, 60), head)
        s.oval(ear, coat, (-28, y * 3, 59), (-20 - 8 * k, y * 7, 69), 2, 3)
        s.oval(head, DARK, (-36, y * 4, 56), (-32, y * 4, 57), 1.3, 1.6)
        for front, x in enumerate((16, -17)):
            limb = str(k * 2 + front)
            a = (x, y * 5, 36)
            b = (x + (-5 if front else 5), y * 5, 21)
            c = (x + (1 if front else 5), y * 5, 13)
            d = (x + 1, y * 5, 2)
            hip = s.bone("hip" + limb, a, back)
            knee = s.bone("knee" + limb, b, hip)
            ankle = s.bone("ankle" + limb, c, knee)
            shade = coat if k == 0 else shadow
            s.loft(
                shade,
                [
                    (a, 4, 5 if front else 8, hip),
                    (b, 2.2, 2.6, {hip: 0.5, knee: 0.5}),
                    (c, 1.4, 1.5, {knee: 0.6, ankle: 0.4}),
                    (d, 1, 1.1, ankle),
                ],
            )
            s.oval(ankle, DARK, (d[0] - 4, y * 5, 1), (d[0] + 2, y * 5, 1), 1.5, 1.6)
    return s


def build(actor, material, units, batch):
    shadow = batch()
    shade = material("BankShadow", (39, 37, 34))
    shade["wf_opacity"] = 0.46
    shadow.face(
        shade,
        [
            (34 * PIXEL * cos(tau * j / 20), 0, 2.1 * PIXEL * sin(tau * j / 20))
            for j in range(20)
        ],
    )
    shadow.emit("DoeShadow", gate=GATE + 2)

    return [
        make().finish(name, GATE + i, actor, material, units)
        for i, ((name, _), make) in enumerate(zip(CAST, (squirrel, kingfisher, doe)))
    ]


def placement(name, units, eye, distance=1):
    """Scale the mesh and its offsets about the eye by the same depth factor."""
    depth = DEPTH * distance
    pitch = 0.63 / 3.35
    length = sqrt(1 + pitch * pitch)
    scale = units * PIXEL * distance
    return f""": {name} ( screen-x screen-y actor -- )
    1243 write-mailbox
    270 swap - {scale / length:.9f} *
    dup {pitch:.9f} * {(eye.y + depth / length) * units:.9f} +
    INDEXOF_Y_POS 1243 read-mailbox write-actor-mailbox
    {(eye.z - pitch * depth / length) * units:.9f} +
    INDEXOF_Z_POS 1243 read-mailbox write-actor-mailbox
    480 - {scale:.9f} * INDEXOF_X_POS 1243 read-mailbox write-actor-mailbox ;
"""


def words(ids, fields, orders, units, eye):
    """Use wall seconds for every channel so seeking never replays a cue."""
    code = f"""
: solo-t 1240 read-mailbox ;
: solo-minute 1241 read-mailbox ;
: solo-phase 1242 read-mailbox ;
: solo-step solo-phase sin-rev ;
: solo-return solo-t 4 - abs ;
{placement("solo-place", units, eye)}: oak-run solo-return 1 - 3 / ease ;
: oak-turn solo-t 3.45 - 1.1 / ease ;
: wing-beat solo-t 3.7 * ;
: bank-turn solo-t 3.2 - 1.6 / ease ;
: approach solo-return .95 - 3.05 / ease ;
: drink solo-return 1.18 / 1 swap - ease ;
: quarters
    {fields["Wildlife timing"]} setting if
        elapsed 30 / fraction 30 * dup 10 / floor
        dup 1 + 15 * 1241 write-mailbox
        10 * - 1240 write-mailbox
    else
        INDEXOF_WALL_MINUTE read-mailbox 1241 write-mailbox
        INDEXOF_WALL_SECOND read-mailbox 1240 write-mailbox
    then
"""
    for i, ((name, setting), order) in enumerate(zip(CAST, orders)):
        actor = ids[name]
        channels = {}

        def pose(bone, axis, value):
            channels[order.index(bone) * 3 + "xyz".index(axis)] = value

        code += f"""    solo-minute {15 * (i + 1)} = solo-t 8 < &
    {fields["Parade"]} setting & {fields[setting]} setting &
"""
        if i == 0:
            code += f"""    {fields["Bank trees"]} setting &
    dup {GATE + i} show-gate if
        oak-run 7 * 1242 write-mailbox
        117 oak-run .29 - 0 max 96 * +
        oak-turn .5 * sin-rev 17 * - solo-step 1.5 * +
        229 oak-run 279 * - {actor} solo-place
        .25 oak-turn .5 * - {actor} turn
        oak-turn .5 * INDEXOF_ROTATION_C {actor} write-actor-mailbox
"""
            pose("back", "y", "solo-step .018 *")
            pose("head", "y", "solo-return 1.5 / ease 1 - .068 *")
            pose("head", "z", "solo-t .7 * sin-rev .038 *")
            pose("tail", "y", "solo-t 1.47 * sin-rev .037 *")
            pose("plume", "y", "solo-t 1.47 * .16 - sin-rev .06 *")
            for k in range(2):
                for limb, sign in (("hip", 1), ("arm", -1)):
                    swing = f"solo-step {sign * (1 - 2 * k)} *"
                    pose(limb + str(k), "y", swing + " .078 *")
                    pose(limb + "paw" + str(k), "y", swing + " 0 max -.096 *")
        elif i == 1:
            code += f"""    dup {GATE + i} show-gate if
        592 solo-return dup * .16 + sqrt 114 * + 215 solo-return dup * 8 * -
        bank-turn .5 * sin-rev 52 * - {actor} solo-place
        .5 bank-turn .5 * + INDEXOF_ROTATION_C {actor} write-actor-mailbox
"""
            pose("body", "x", "bank-turn .5 * sin-rev .145 *")
            pose("body", "y", "solo-t 4 - -.012 *")
            pose("head", "y", "solo-t 4 - .012 * .025 +")
            pose("tail", "y", "wing-beat .18 - sin-rev .022 *")
            for k, sign in enumerate((-1, 1)):
                pose("wing" + str(k), "x", f"wing-beat sin-rev .15 * .04 + {sign} *")
                pose(
                    "tip" + str(k),
                    "x",
                    f"wing-beat .14 - sin-rev .09 * .045 - {sign} *",
                )
        else:
            code += f"""    dup {GATE + i} show-gate if
        approach 5 * 1242 write-mailbox
        841 approach 170 * + dup 190 {ids["DoeShadow"]} solo-place
        190 solo-phase 2 * sin-rev .55 * + {actor} solo-place
"""
            pose("neck", "y", "drink -.32 *")
            pose("head", "y", "drink .16 * solo-t .62 * sin-rev .012 * +")
            pose("tail", "y", "solo-t .82 * sin-rev .032 *")
            for k in range(2):
                pose("ear" + str(k), "x", f"solo-t 1.2 * {k * 0.35} + sin-rev .038 *")
            for leg, phase in enumerate((0, 0.25, 0.5, 0.75)):
                # A planted half-stride spans 17 px. Fold the knee on recovery.
                t = f"solo-phase {phase} + fraction"
                pose("hip" + str(leg), "y", t + " .5 - abs 4 * 1 - -.04 *")
                lift = t + " .5 - 0 max sin-rev"
                pose(
                    "knee" + str(leg), "y", lift + (" .09 *" if leg % 2 else " -.09 *")
                )
                pose(
                    "ankle" + str(leg), "y", lift + (" -.12 *" if leg % 2 else " .12 *")
                )
        # Clear every unused axis as another solo may have used this block.
        for j in range(3 * len(order)):
            code += f"        {channels.get(j, '0')} {POSE + j} write-mailbox\n"
        code += (
            f"        {POSE} {3 * len(order)} 8 {actor} deform-block drop\n    then\n"
        )
    return code + ";\n"
