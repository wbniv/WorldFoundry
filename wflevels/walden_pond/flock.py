"""Mirror Cove's fixed-eye routes. Share the study's actors, joints and visibility gates."""

# One similarity transform about the camera for the entire physical group.
# The upper arch and birds retain their true relative positions and sizes.
SPACE = 0.28
SIZE = 0.49 * SPACE
WAKE_GATE = 1232  # four independent gates after the seasonal canopy


def wakes(batch, material, birds):
    """Use the study's crest geometry in the smaller clock coordinate system."""
    shape = birds.cove.wake()
    foam = material("FeatherWake", tuple(bytes.fromhex(shape.colours[0])))
    foam["wf_opacity"] = birds.cove.WAKE_OPACITY
    for i in range(4):
        mesh = batch()
        for face in shape.faces:
            # The close-up study uses a long, straight wake. Keep the near
            # crests here so the wake follows the tighter turns.
            if min(shape.points[j][0] for j in face) < -0.61:
                continue
            mesh.face(foam, [tuple(SIZE * x for x in shape.points[j]) for j in face])
        mesh.emit(f"FeatherWake{i}", gate=WAKE_GATE + i)


def waterline(birds):
    """Clip only the pond copies where the opaque lake used to hide the legs."""
    import bmesh
    import bpy

    for model in sorted({m for _, m in birds.CAST.values()}):
        data = bpy.data.objects[model + "Source"].data
        mesh = bmesh.new()
        mesh.from_mesh(data)
        bmesh.ops.bisect_plane(
            mesh,
            geom=[*mesh.verts, *mesh.edges, *mesh.faces],
            plane_co=(0, 0, 0),
            plane_no=(0, 0, 1),
            clear_inner=True,
        )
        bmesh.ops.triangulate(mesh, faces=list(mesh.faces))
        mesh.to_mesh(data)
        mesh.free()
        data.update()


def words(ids, fields, units, birds, eye):
    tl = birds.tl
    first = ids["Hen"]
    for i, key in enumerate(tl.ACTORS):
        assert ids[birds.CAST[key][0]] == first + i
    wake = ids["FeatherWake0"]
    assert all(ids[f"FeatherWake{i}"] == wake + i for i in range(4))
    visible = birds.stage.VISIBLE
    assert visible == 1150 and tl.MAX_DUCKLINGS == 12

    # Separate pose blocks, in exporter joint order. Unused rotations stay at zero.
    def joint(name, axis, chick=False):
        base, order = (1135, tl.DUCKLING_JOINTS) if chick else (1170, tl.ADULT_JOINTS)
        return base + 3 * order.index(name) + "xyz".index(axis)

    return f"""
: bird 1166 read-mailbox ;
: bird-id bird {first} + ;
: bird-time INDEXOF_TIME read-mailbox ;
: bird-phase 1167 read-mailbox ;
: chick bird 0 > bird 13 < & ;
: bird-put ( value field -- )
  chick 0 = if
    over over bird 12 - 0 max {wake} + write-actor-mailbox
  then bird-id write-actor-mailbox ;
: bird-joints
  {fields["Paddle"]} setting if
    bird-time 1.3 * bird .37 * + sin-rev 1168 write-mailbox
    bird-time .13 * bird .26 * + sin-rev 1169 write-mailbox
  else 0 1168 write-mailbox 0 1169 write-mailbox then
  chick if
    1168 read-mailbox .085 * dup {joint("leg_l", "y", True)} write-mailbox
    negate {joint("leg_r", "y", True)} write-mailbox
    1169 read-mailbox .09 * {joint("head", "z", True)} write-mailbox
    1135 12
  else
    1168 read-mailbox .09 * dup {joint("leg_l", "y")} write-mailbox
    negate {joint("leg_r", "y")} write-mailbox
    1168 read-mailbox .08 * dup 0 max {joint("foot_l", "y")} write-mailbox
    negate 0 max {joint("foot_r", "y")} write-mailbox
    1169 read-mailbox .10 * {joint("head", "z")} write-mailbox
    1169 read-mailbox .025 * {joint("neck", "y")} write-mailbox
    1170 27
  then 8 bird-id deform-block drop ;
: save-wake ( position axis -- position )
  chick if drop else
    over over if 1508 read-mailbox sin-rev else 1508 read-mailbox cos-rev then
    .18 * - swap bird 12 - 0 max 2 * + 1500 + write-mailbox
  then ;
: bird-loop ( x y rx ry phase -- )
  fraction 1167 write-mailbox
  over over bird-phase cos-rev * swap bird-phase sin-rev * negate
  atan2-rev 1 + fraction dup 1508 write-mailbox INDEXOF_ROTATION_C bird-put
  bird-phase sin-rev * rot + 1 save-wake {units * SPACE} * {eye.y * units * (1 - SPACE)} + INDEXOF_Y_POS bird-put
  bird-phase cos-rev * + 0 save-wake {units * SPACE} * INDEXOF_X_POS bird-put
  {eye.z * units * (1 - SPACE)} dup INDEXOF_Z_POS bird-put
  bird-time .7 * bird .31 * + sin-rev {units * SPACE * 0.004} * + INDEXOF_Z_POS bird-id write-actor-mailbox ;
: bird-swim
  bird 13 < if
    .05 -1.03 1.22 .39 bird-time 36 / .685 + bird .019 * -
    chick if .023 - then
  else bird 15 = if
    2.45 1.74 .84 .84 bird-time 63 / .14 +
  else
    -.15 .41 2.02 .66 bird-time 49 / .12 + bird 14 = if .063 - then
  then then bird-loop
  bird-joints ;
: adult-enabled
  bird 0 = if {fields["Black duck hen"]} else
  bird 13 = if {fields["Wood duck drake"]} else
  bird 14 = if {fields["Wood duck hen"]} else {fields["Merganser"]}
  then then then setting ;
: flock-tick
  {fields["Ducks"]} setting ice 0 = & if 1 else 0 then 1148 write-mailbox
  1148 read-mailbox {fields["Wakes"]} setting * 1147 write-mailbox
  {fields["Adult ducks"]} setting 1149 write-mailbox
  0 1166 write-mailbox
  begin
    1148 read-mailbox
    chick if
      {visible} read-mailbox & {fields["Show ducklings"]} setting & bird {fields["Ducklings"]} setting <= &
    else
      adult-enabled & 1149 read-mailbox 0 > &
      dup if 1149 read-mailbox 1 - 1149 write-mailbox then
      dup 1147 read-mailbox & bird 12 - 0 max {WAKE_GATE} + write-mailbox
    then
    dup if bird-swim then
    if 1 else 0 then {visible} bird + write-mailbox
    bird 1 + dup 1166 write-mailbox 16 =
  until ;
"""
